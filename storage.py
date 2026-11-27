"""
JSON dosya okuma/yazma ve veri doğrulama yardımcı fonksiyonları.
"""

from datetime import datetime
import json
from pathlib import Path

from models import DURUM_AKTIF, Randevu, randevu_nesnesi_olustur

VARSAYILAN_DOSYA_YOLU = Path(__file__).resolve().parent / "randevular.json"
ACILIS_SAATI = 8
KAPANIS_SAATI = 21  # Son randevu başlangıç saati 21:00 (22:00 kapanış)


def tarih_dogrula(tarih_metni: str) -> str:
    """Tarihi YYYY-AA-GG formatında doğrular ve normalize edilmiş halini döndürür."""
    temiz = tarih_metni.strip()
    try:
        gecerli_tarih = datetime.strptime(temiz, "%Y-%m-%d")
    except ValueError as exc:
        raise ValueError(
            "Geçersiz tarih formatı! Lütfen 'YYYY-AA-GG' formatında girin (ör. 2026-12-10)."
        ) from exc
    return gecerli_tarih.strftime("%Y-%m-%d")


def saat_dogrula(saat_metni: str) -> str:
    """Saati SS:DD formatında ve çalışma saatleri (08:00-21:00) içinde doğrular."""
    temiz = saat_metni.strip()
    try:
        gecerli_saat = datetime.strptime(temiz, "%H:%M")
    except ValueError as exc:
        raise ValueError(
            "Geçersiz saat formatı! Lütfen 'SS:DD' formatında girin (ör. 14:00)."
        ) from exc

    if gecerli_saat.hour < ACILIS_SAATI or gecerli_saat.hour > KAPANIS_SAATI:
        raise ValueError(
            f"Çalışma saatleri {ACILIS_SAATI:02d}:00 - {KAPANIS_SAATI:02d}:00 arasındadır."
        )
    if gecerli_saat.hour == KAPANIS_SAATI and gecerli_saat.minute > 0:
        raise ValueError("Son randevu başlangıç saati en geç 21:00 olabilir.")
    return gecerli_saat.strftime("%H:%M")


def saat_dakikaya_cevir(saat_metni: str) -> int:
    """SS:DD formatındaki saati gün başından itibaren toplam dakikaya çevirir."""
    saat, dakika = map(int, saat_metni.split(":"))
    return saat * 60 + dakika


def cakisma_kontrol_et(randevular: list[Randevu], tarih: str, saat: str) -> Randevu | None:
    """
    Aynı gün ve saatte (1 saatlik seans aralığı içinde) aktif randevu olup olmadığını kontrol eder.
    Çakışma varsa çakışan Randevu nesnesini, yoksa None döndürür.
    """
    yeni_baslangic = saat_dakikaya_cevir(saat)
    for mevcut in randevular:
        if mevcut.durum != DURUM_AKTIF or mevcut.tarih != tarih:
            continue
        mevcut_baslangic = saat_dakikaya_cevir(mevcut.saat)
        sure_dakika = max(1, mevcut.sure_saat) * 60
        if abs(yeni_baslangic - mevcut_baslangic) < sure_dakika:
            return mevcut
    return None


def yeni_id_uret(randevular: list[Randevu]) -> int:
    """Mevcut randevulara göre sıradaki benzersiz randevu ID'sini üretir."""
    if not randevular:
        return 1
    return max(r.randevu_id for r in randevular) + 1


def randevulari_yukle(dosya_yolu: str | Path = VARSAYILAN_DOSYA_YOLU) -> list[Randevu]:
    """
    JSON dosyasından randevuları yükler.
    Dosya yoksa veya bozuksa programın çökmesini engeller ve boş liste döndürür.
    """
    yol = Path(dosya_yolu)
    if not yol.exists():
        return []

    try:
        icerik = yol.read_text(encoding="utf-8").strip()
        if not icerik:
            return []
        ham_liste = json.loads(icerik)
        if not isinstance(ham_liste, list):
            print("[Uyarı] JSON dosya formatı liste değil; kayıtlar yüklenemedi.")
            return []
    except (OSError, json.JSONDecodeError) as hata:
        print(f"[Uyarı] Randevu dosyası okunurken hata oluştu ({hata}).")
        return []

    randevular: list[Randevu] = []
    for indeks, veri in enumerate(ham_liste, start=1):
        try:
            if not isinstance(veri, dict):
                raise ValueError("Kayıt sözlük formatında değil.")
            randevular.append(randevu_nesnesi_olustur(veri))
        except (KeyError, TypeError, ValueError) as hata:
            print(f"[Uyarı] {indeks}. kayıt hatalı olduğu için atlandı: {hata}")
    return randevular


def randevulari_kaydet(
    randevular: list[Randevu],
    dosya_yolu: str | Path = VARSAYILAN_DOSYA_YOLU,
) -> bool:
    """Randevu listesini UTF-8 JSON dosyasına kaydeder."""
    yol = Path(dosya_yolu)
    try:
        yol.parent.mkdir(parents=True, exist_ok=True)
        veriler = [r.to_dict() for r in randevular]
        yol.write_text(
            json.dumps(veriler, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        return True
    except OSError as hata:
        print(f"[Hata] Dosyaya yazma işlemi başarısız oldu: {hata}")
        return False
