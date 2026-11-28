from datetime import datetime
import json
from pathlib import Path

from models import DURUM_AKTIF, randevu_nesnesi_olustur

VARSAYILAN_DOSYA_YOLU = Path(__file__).resolve().parent / "randevular.json"
ACILIS_SAATI = 8
KAPANIS_SAATI = 21


def tarih_dogrula(tarih_metni):
    temiz = tarih_metni.strip()
    try:
        gecerli_tarih = datetime.strptime(temiz, "%Y-%m-%d")
    except ValueError as exc:
        raise ValueError(
            "Geçersiz tarih formatı! Lütfen 'YYYY-AA-GG' formatında girin (ör. 2026-12-10)."
        ) from exc
    return gecerli_tarih.strftime("%Y-%m-%d")


def saat_dogrula(saat_metni):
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


def saat_dakikaya_cevir(saat_metni):
    saat, dakika = map(int, saat_metni.split(":"))
    return saat * 60 + dakika


def cakisma_kontrol_et(randevular, tarih, saat):
    yeni_baslangic = saat_dakikaya_cevir(saat)
    for mevcut in randevular:
        if mevcut.durum != DURUM_AKTIF or mevcut.tarih != tarih:
            continue
        mevcut_baslangic = saat_dakikaya_cevir(mevcut.saat)
        sure_dakika = max(1, mevcut.sure_saat) * 60
        if abs(yeni_baslangic - mevcut_baslangic) < sure_dakika:
            return mevcut
    return None


def yeni_id_uret(randevular):
    if not randevular:
        return 1
    return max(r.randevu_id for r in randevular) + 1


def randevulari_yukle(dosya_yolu=VARSAYILAN_DOSYA_YOLU):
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

    randevular = []
    for indeks, veri in enumerate(ham_liste, start=1):
        try:
            if not isinstance(veri, dict):
                raise ValueError("Kayıt sözlük formatında değil.")
            randevular.append(randevu_nesnesi_olustur(veri))
        except (KeyError, TypeError, ValueError) as hata:
            print(f"[Uyarı] {indeks}. kayıt hatalı olduğu için atlandı: {hata}")
    return randevular


def randevulari_kaydet(randevular, dosya_yolu=VARSAYILAN_DOSYA_YOLU):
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
