import sys
import json
from datetime import datetime
from pathlib import Path
import numpy as np
import pandas as pd


DURUM_AKTIF = "Aktif"
DURUM_TAMAMLANDI = "Tamamlandı"
DURUM_IPTAL = "İptal Edildi"
GECERLI_DURUMLAR = {DURUM_AKTIF, DURUM_TAMAMLANDI, DURUM_IPTAL}

HIZMET_KATALOGU = {
    "1": {"ad": "Masaj Terapisi", "ucret": 1200.0, "maliyet": 400.0},
    "2": {"ad": "Spa & Hamam", "ucret": 1500.0, "maliyet": 550.0},
    "3": {"ad": "Pilates & Fitness", "ucret": 900.0, "maliyet": 250.0},
    "4": {"ad": "Cilt Bakımı", "ucret": 1400.0, "maliyet": 500.0},
    "5": {"ad": "Diyetisyen Danışmanlığı", "ucret": 1000.0, "maliyet": 200.0},
    "6": {"ad": "Sauna & Detoks", "ucret": 800.0, "maliyet": 220.0},
}

VARSAYILAN_DOSYA_YOLU = Path(__file__).resolve().parent / "randevular.json"
ACILIS_SAATI = 8
KAPANIS_SAATI = 21


class Randevu:
    randevu_tipi = "Genel"

    def __init__(self, randevu_id, musteri_adi, tarih, saat, hizmet_turu,
                 ucret, maliyet, durum=DURUM_AKTIF, sure_saat=1):
        if not musteri_adi or not musteri_adi.strip():
            raise ValueError("Müşteri adı boş bırakılamaz.")
        if durum not in GECERLI_DURUMLAR:
            raise ValueError(f"Geçersiz randevu durumu: {durum}")
        if ucret < 0 or maliyet < 0:
            raise ValueError("Ücret ve maliyet negatif olamaz.")

        self.randevu_id = int(randevu_id)
        self.musteri_adi = musteri_adi.strip()
        self.tarih = tarih.strip()
        self.saat = saat.strip()
        self.hizmet_turu = hizmet_turu.strip()
        self.ucret = float(ucret)
        self.maliyet = float(maliyet)
        self.durum = durum
        self.sure_saat = int(sure_saat)

    def kar_hesapla(self):
        return self.ucret - self.maliyet

    def kar_yuzdesi_hesapla(self):
        if self.ucret <= 0:
            return 0.0
        return (self.kar_hesapla() / self.ucret) * 100.0

    def tamamla(self):
        if self.durum == DURUM_TAMAMLANDI:
            raise ValueError("Bu randevu zaten tamamlanmış durumda.")
        if self.durum == DURUM_IPTAL:
            raise ValueError("İptal edilmiş bir randevu tamamlanamaz.")
        self.durum = DURUM_TAMAMLANDI

    def iptal_et(self):
        if self.durum == DURUM_IPTAL:
            raise ValueError("Bu randevu zaten iptal edilmiş durumda.")
        if self.durum == DURUM_TAMAMLANDI:
            raise ValueError("Tamamlanmış bir randevu iptal edilemez.")
        self.durum = DURUM_IPTAL

    def to_dict(self):
        return {
            "randevu_id": self.randevu_id,
            "randevu_tipi": self.randevu_tipi,
            "musteri_adi": self.musteri_adi,
            "tarih": self.tarih,
            "saat": self.saat,
            "hizmet_turu": self.hizmet_turu,
            "ucret": self.ucret,
            "maliyet": self.maliyet,
            "durum": self.durum,
            "sure_saat": self.sure_saat,
        }

    def ozet_satiri(self):
        return (
            f"#{self.randevu_id:<3} | {self.tarih} {self.saat} | "
            f"{self.musteri_adi:<20} | {self.hizmet_turu:<24} | "
            f"{self.randevu_tipi:<8} | {self.ucret:>8.2f} TL | {self.durum}"
        )

    @classmethod
    def from_dict(cls, veri):
        return cls(
            randevu_id=veri["randevu_id"],
            musteri_adi=veri["musteri_adi"],
            tarih=veri["tarih"],
            saat=veri["saat"],
            hizmet_turu=veri["hizmet_turu"],
            ucret=veri["ucret"],
            maliyet=veri["maliyet"],
            durum=veri.get("durum", DURUM_AKTIF),
            sure_saat=veri.get("sure_saat", 1),
        )


class StandartRandevu(Randevu):
    randevu_tipi = "Standart"

    def __init__(self, randevu_id, musteri_adi, tarih, saat, hizmet_turu,
                 ucret, maliyet, durum=DURUM_AKTIF, sure_saat=1):
        super().__init__(randevu_id, musteri_adi, tarih, saat, hizmet_turu,
                         ucret, maliyet, durum, sure_saat)


class VipRandevu(Randevu):
    randevu_tipi = "VIP"
    VIP_EK_UCRET = 300.0
    VIP_EK_MALIYET = 100.0

    def __init__(self, randevu_id, musteri_adi, tarih, saat, hizmet_turu,
                 ucret, maliyet, durum=DURUM_AKTIF, sure_saat=1,
                 ek_hizmet_ucreti=VIP_EK_UCRET,
                 ozel_not="Özel oda ve bitki çayı ikramı"):
        super().__init__(randevu_id, musteri_adi, tarih, saat, hizmet_turu,
                         ucret, maliyet, durum, sure_saat)
        self.ek_hizmet_ucreti = float(ek_hizmet_ucreti)
        self.ozel_not = ozel_not.strip() if ozel_not else "VIP Paket"

    def to_dict(self):
        veri = super().to_dict()
        veri["ek_hizmet_ucreti"] = self.ek_hizmet_ucreti
        veri["ozel_not"] = self.ozel_not
        return veri

    def ozet_satiri(self):
        return f"{super().ozet_satiri()} | Not: {self.ozel_not}"

    @classmethod
    def from_dict(cls, veri):
        return cls(
            randevu_id=veri["randevu_id"],
            musteri_adi=veri["musteri_adi"],
            tarih=veri["tarih"],
            saat=veri["saat"],
            hizmet_turu=veri["hizmet_turu"],
            ucret=veri["ucret"],
            maliyet=veri["maliyet"],
            durum=veri.get("durum", DURUM_AKTIF),
            sure_saat=veri.get("sure_saat", 1),
            ek_hizmet_ucreti=veri.get("ek_hizmet_ucreti", cls.VIP_EK_UCRET),
            ozel_not=veri.get("ozel_not", "Özel oda ve bitki çayı ikramı"),
        )


def randevu_nesnesi_olustur(veri):
    tip = str(veri.get("randevu_tipi", "Standart")).strip().upper()
    if tip == "VIP":
        return VipRandevu.from_dict(veri)
    return StandartRandevu.from_dict(veri)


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


def hizmetleri_listele():
    print("\n--- HİZMET LİSTESİ (Her Seans 1 Saat) ---")
    print(f"{'No':<4} | {'Hizmet Türü':<25} | {'Ücret (TL)':>10}")
    print("-" * 46)
    for anahtar, bilgi in HIZMET_KATALOGU.items():
        print(f"{anahtar:<4} | {bilgi['ad']:<25} | {bilgi['ucret']:>10.2f}")
    print(f"\nNot: VIP randevuda +{VipRandevu.VIP_EK_UCRET:.2f} TL eklenir.")


def randevu_id_ile_bul(randevular, randevu_id):
    for randevu in randevular:
        if randevu.randevu_id == randevu_id:
            return randevu
    return None


def randevu_ekle(randevular, musteri_adi, tarih, saat, hizmet_anahtari,
                 vip=False, ozel_not=""):
    temiz_ad = musteri_adi.strip()
    if not temiz_ad:
        raise ValueError("Müşteri adı boş olamaz.")

    gecerli_tarih = tarih_dogrula(tarih)
    gecerli_saat = saat_dogrula(saat)

    anahtar = hizmet_anahtari.strip()
    if anahtar not in HIZMET_KATALOGU:
        raise ValueError("Geçersiz hizmet numarası seçtiniz.")

    cakisan = cakisma_kontrol_et(randevular, gecerli_tarih, gecerli_saat)
    if cakisan is not None:
        raise ValueError(
            f"Çakışma tespit edildi! {gecerli_tarih} tarihinde {cakisan.saat} saatinde "
            f"({cakisan.musteri_adi} - {cakisan.hizmet_turu}) zaten aktif bir randevu var."
        )

    hizmet = HIZMET_KATALOGU[anahtar]
    yeni_id = yeni_id_uret(randevular)

    if vip:
        yeni_randevu = VipRandevu(
            randevu_id=yeni_id,
            musteri_adi=temiz_ad,
            tarih=gecerli_tarih,
            saat=gecerli_saat,
            hizmet_turu=hizmet["ad"],
            ucret=hizmet["ucret"] + VipRandevu.VIP_EK_UCRET,
            maliyet=hizmet["maliyet"] + VipRandevu.VIP_EK_MALIYET,
            ozel_not=ozel_not or "Özel oda ve bitki çayı ikramı",
        )
    else:
        yeni_randevu = StandartRandevu(
            randevu_id=yeni_id,
            musteri_adi=temiz_ad,
            tarih=gecerli_tarih,
            saat=gecerli_saat,
            hizmet_turu=hizmet["ad"],
            ucret=hizmet["ucret"],
            maliyet=hizmet["maliyet"],
        )

    randevular.append(yeni_randevu)
    return yeni_randevu


def randevulari_listele(randevular, durum_filtresi=None):
    if durum_filtresi:
        liste = [r for r in randevular if r.durum == durum_filtresi]
    else:
        liste = list(randevular)

    return sorted(liste, key=lambda r: (r.tarih, r.saat, r.randevu_id))


def _turkce_kucuk_harf(metin):
    return metin.replace("İ", "i").replace("I", "ı").lower()


def randevu_ara(randevular, musteri_adi):
    aranan = _turkce_kucuk_harf(musteri_adi.strip())
    if not aranan:
        raise ValueError("Aramak için en az bir karakter girmelisiniz.")

    eslesenler = [
        r for r in randevular if aranan in _turkce_kucuk_harf(r.musteri_adi)
    ]
    return sorted(eslesenler, key=lambda r: (r.tarih, r.saat, r.randevu_id))


def randevu_iptal_et(randevular, randevu_id):
    randevu = randevu_id_ile_bul(randevular, randevu_id)
    if randevu is None:
        raise ValueError(f"#{randevu_id} numaralı randevu bulunamadı.")
    randevu.iptal_et()
    return randevu


def randevu_tamamla(randevular, randevu_id):
    randevu = randevu_id_ile_bul(randevular, randevu_id)
    if randevu is None:
        raise ValueError(f"#{randevu_id} numaralı randevu bulunamadı.")
    randevu.tamamla()
    return randevu


def gelir_kar_hesapla(randevular):
    tamamlananlar = [r for r in randevular if r.durum == DURUM_TAMAMLANDI]
    if not tamamlananlar:
        bos_tablo = pd.DataFrame(
            columns=[
                "Hizmet Türü",
                "Tamamlanan Adet",
                "Toplam Gelir (TL)",
                "Toplam Maliyet (TL)",
                "Toplam Kâr (TL)",
                "Kâr Yüzdesi (%)",
            ]
        )
        return {
            "tamamlanan_sayisi": 0,
            "toplam_gelir": 0.0,
            "toplam_maliyet": 0.0,
            "toplam_kar": 0.0,
            "kar_yuzdesi": 0.0,
            "ortalama_ucret": 0.0,
            "hizmet_tablosu": bos_tablo,
        }

    ucretler = np.array([r.ucret for r in tamamlananlar], dtype=float)
    maliyetler = np.array([r.maliyet for r in tamamlananlar], dtype=float)

    toplam_gelir = float(np.sum(ucretler))
    toplam_maliyet = float(np.sum(maliyetler))
    toplam_kar = float(toplam_gelir - toplam_maliyet)
    kar_yuzdesi = float((toplam_kar / toplam_gelir) * 100.0) if toplam_gelir > 0 else 0.0
    ortalama_ucret = float(np.mean(ucretler))

    kayit_satirlari = [
        {
            "Hizmet Türü": r.hizmet_turu,
            "Ücret": r.ucret,
            "Maliyet": r.maliyet,
            "Kâr": r.kar_hesapla(),
        }
        for r in tamamlananlar
    ]
    df = pd.DataFrame(kayit_satirlari)
    hizmet_tablosu = (
        df.groupby("Hizmet Türü", as_index=False)
        .agg(
            **{
                "Tamamlanan Adet": ("Ücret", "count"),
                "Toplam Gelir (TL)": ("Ücret", "sum"),
                "Toplam Maliyet (TL)": ("Maliyet", "sum"),
                "Toplam Kâr (TL)": ("Kâr", "sum"),
            }
        )
        .sort_values(by="Toplam Gelir (TL)", ascending=False)
        .reset_index(drop=True)
    )
    hizmet_tablosu["Kâr Yüzdesi (%)"] = (
        (hizmet_tablosu["Toplam Kâr (TL)"] / hizmet_tablosu["Toplam Gelir (TL)"]) * 100.0
    ).round(2)

    return {
        "tamamlanan_sayisi": len(tamamlananlar),
        "toplam_gelir": toplam_gelir,
        "toplam_maliyet": toplam_maliyet,
        "toplam_kar": toplam_kar,
        "kar_yuzdesi": kar_yuzdesi,
        "ortalama_ucret": ortalama_ucret,
        "hizmet_tablosu": hizmet_tablosu,
    }


def randevu_tablosu_yazdir(randevular, baslik="RANDEVU LİSTESİ"):
    print(f"\n=== {baslik} ({len(randevular)} kayıt) ===")
    if not randevular:
        print("Gösterilecek randevu kaydı bulunamadı.")
        return

    print(
        f"{'ID':<4} | {'Tarih & Saat':<16} | {'Müşteri Adı':<20} | "
        f"{'Hizmet Türü':<24} | {'Tip':<8} | {'Ücret':>11} | {'Durum'}"
    )
    print("-" * 112)
    for randevu in randevular:
        print(randevu.ozet_satiri())


def gelir_raporu_yazdir(rapor):
    print("\n================ GELİR VE KÂR RAPORU ================")
    if rapor["tamamlanan_sayisi"] == 0:
        print("Henüz tamamlanmış randevu bulunmadığı için gelir hesaplanamadı.")
        return

    print(f"Tamamlanan Randevu Sayısı : {rapor['tamamlanan_sayisi']}")
    print(f"Toplam Gelir              : {rapor['toplam_gelir']:,.2f} TL")
    print(f"Toplam Maliyet            : {rapor['toplam_maliyet']:,.2f} TL")
    print(f"Toplam Net Kâr            : {rapor['toplam_kar']:,.2f} TL")
    print(f"Genel Kâr Yüzdesi         : %{rapor['kar_yuzdesi']:.2f}")
    print(f"Ortalama Hizmet Ücreti    : {rapor['ortalama_ucret']:,.2f} TL (NumPy)")
    print("\n--- Hizmet Türlerine Göre Dağılım (Pandas) ---")
    print(rapor["hizmet_tablosu"].to_string(index=False))
    print("=====================================================")


def konsol_kodlamasini_ayarla():
    for akis in (sys.stdout, sys.stderr):
        if hasattr(akis, "reconfigure"):
            try:
                akis.reconfigure(encoding="utf-8")
            except OSError:
                pass


def menu_goster():
    print("\n====================================================")
    print("  SAĞLIKLI YAŞAM KOMPLEKSİ - RANDEVU TAKİP SİSTEMİ")
    print("====================================================")
    print("1. Randevu Ekle")
    print("2. Randevuları Listele")
    print("3. Randevu Ara (Müşteri Adına Göre)")
    print("4. Randevu İptal Et")
    print("5. Randevu Tamamla")
    print("6. Gelir / Kâr Hesapla")
    print("0. Çıkış")
    print("----------------------------------------------------")


def tam_sayi_al(mesaj):
    girdi = input(mesaj).strip()
    try:
        return int(girdi)
    except ValueError:
        print("[Uyarı] Lütfen geçerli bir tam sayı girin.")
        return None


def islem_randevu_ekle(randevular):
    hizmetleri_listele()
    musteri_adi = input("\nMüşteri Adı Soyadı: ").strip()
    tarih = input("Tarih (YYYY-AA-GG, örn. 2026-12-10): ").strip()
    saat = input("Saat (SS:DD, 08:00 - 21:00 arası, örn. 14:00): ").strip()
    hizmet_anahtari = input(
        f"Hizmet Numarası (1-{len(HIZMET_KATALOGU)}): "
    ).strip()

    vip_secim = input("VIP randevu olsun mu? (E/H, varsayılan H): ").strip().casefold()
    vip = vip_secim in {"e", "evet"}
    ozel_not = ""
    if vip:
        ozel_not = input("VIP özel notu (boş bırakılabilir): ").strip()

    try:
        yeni = randevu_ekle(
            randevular=randevular,
            musteri_adi=musteri_adi,
            tarih=tarih,
            saat=saat,
            hizmet_anahtari=hizmet_anahtari,
            vip=vip,
            ozel_not=ozel_not,
        )
        if randevulari_kaydet(randevular, VARSAYILAN_DOSYA_YOLU):
            print(f"\n[Başarılı] Randevu eklendi: #{yeni.randevu_id} - {yeni.musteri_adi}")
    except ValueError as hata:
        print(f"\n[Uyarı] Randevu eklenemedi: {hata}")


def islem_randevulari_listele(randevular):
    print("\nFiltre Seçimi:")
    print("  1. Tümü")
    print("  2. Sadece Aktif Randevular")
    print("  3. Sadece Tamamlanan Randevular")
    print("  4. Sadece İptal Edilen Randevular")
    secim = input("Seçiminiz (varsayılan 1): ").strip() or "1"

    filtre_haritasi = {
        "1": (None, "TÜM RANDEVULAR"),
        "2": (DURUM_AKTIF, "AKTİF RANDEVULAR"),
        "3": (DURUM_TAMAMLANDI, "TAMAMLANAN RANDEVULAR"),
        "4": (DURUM_IPTAL, "İPTAL EDİLEN RANDEVULAR"),
    }
    if secim not in filtre_haritasi:
        print("[Uyarı] Geçersiz filtre seçimi, tüm randevular gösteriliyor.")
        secim = "1"

    filtre, baslik = filtre_haritasi[secim]
    sonuc = randevulari_listele(randevular, durum_filtresi=filtre)
    randevu_tablosu_yazdir(sonuc, baslik=baslik)


def islem_randevu_ara(randevular):
    musteri_adi = input("\nAranacak müşteri adı (veya bir kısmı): ").strip()
    try:
        eslesenler = randevu_ara(randevular, musteri_adi)
        randevu_tablosu_yazdir(
            eslesenler,
            baslik=f"ARAMA SONUÇLARI: '{musteri_adi}'",
        )
    except ValueError as hata:
        print(f"[Uyarı] {hata}")


def islem_randevu_iptal_et(randevular):
    aktifler = randevulari_listele(randevular, durum_filtresi=DURUM_AKTIF)
    randevu_tablosu_yazdir(aktifler, baslik="İPTAL EDİLEBİLECEK AKTİF RANDEVULAR")
    if not aktifler:
        return

    randevu_id = tam_sayi_al("\nİptal etmek istediğiniz Randevu ID: ")
    if randevu_id is None:
        return

    try:
        guncellenen = randevu_iptal_et(randevular, randevu_id)
        if randevulari_kaydet(randevular, VARSAYILAN_DOSYA_YOLU):
            print(
                f"[Başarılı] #{guncellenen.randevu_id} numaralı "
                f"{guncellenen.musteri_adi} randevusu iptal edildi."
            )
    except ValueError as hata:
        print(f"[Uyarı] {hata}")


def islem_randevu_tamamla(randevular):
    aktifler = randevulari_listele(randevular, durum_filtresi=DURUM_AKTIF)
    randevu_tablosu_yazdir(aktifler, baslik="TAMAMLANABİLECEK AKTİF RANDEVULAR")
    if not aktifler:
        return

    randevu_id = tam_sayi_al("\nTamamlandı olarak işaretlenecek Randevu ID: ")
    if randevu_id is None:
        return

    try:
        guncellenen = randevu_tamamla(randevular, randevu_id)
        if randevulari_kaydet(randevular, VARSAYILAN_DOSYA_YOLU):
            print(
                f"[Başarılı] #{guncellenen.randevu_id} numaralı "
                f"{guncellenen.musteri_adi} randevusu tamamlandı olarak işaretlendi."
            )
    except ValueError as hata:
        print(f"[Uyarı] {hata}")


def islem_gelir_kar_hesapla(randevular):
    rapor = gelir_kar_hesapla(randevular)
    gelir_raporu_yazdir(rapor)


def ana_dongu():
    konsol_kodlamasini_ayarla()
    randevular = randevulari_yukle(VARSAYILAN_DOSYA_YOLU)
    print(f"Sistem başlatıldı. Yüklenen kayıt sayısı: {len(randevular)}")

    while True:
        menu_goster()
        try:
            secim = input("Yapmak istediğiniz işlemi seçin (0-6): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nProgramdan güvenli şekilde çıkılıyor...")
            break

        if secim == "1":
            islem_randevu_ekle(randevular)
        elif secim == "2":
            islem_randevulari_listele(randevular)
        elif secim == "3":
            islem_randevu_ara(randevular)
        elif secim == "4":
            islem_randevu_iptal_et(randevular)
        elif secim == "5":
            islem_randevu_tamamla(randevular)
        elif secim == "6":
            islem_gelir_kar_hesapla(randevular)
        elif secim == "0":
            randevulari_kaydet(randevular, VARSAYILAN_DOSYA_YOLU)
            print("Veriler kaydedildi. İyi günler dileriz!")
            break
        else:
            print("[Uyarı] Geçersiz seçim! Lütfen 0 ile 6 arasında bir numara girin.")


if __name__ == "__main__":
    ana_dongu()
