"""
Sağlıklı Yaşam Kompleksi Randevu Takip Sistemi - Veri Modelleri (OOP ve Kalıtım).
"""

from typing import Any

DURUM_AKTIF = "Aktif"
DURUM_TAMAMLANDI = "Tamamlandı"
DURUM_IPTAL = "İptal Edildi"
GECERLI_DURUMLAR = {DURUM_AKTIF, DURUM_TAMAMLANDI, DURUM_IPTAL}

# Hizmet türleri, seans ücretleri ve işletme maliyetleri (TL)
HIZMET_KATALOGU: dict[str, dict[str, Any]] = {
    "1": {
        "ad": "Masaj Terapisi",
        "ucret": 1200.0,
        "maliyet": 400.0,
        "aciklama": "60 dakikalık klasik veya aromaterapi masajı",
    },
    "2": {
        "ad": "Spa & Hamam",
        "ucret": 1500.0,
        "maliyet": 550.0,
        "aciklama": "Geleneksel Türk hamamı, kese ve köpük bakımı",
    },
    "3": {
        "ad": "Pilates & Fitness",
        "ucret": 900.0,
        "maliyet": 250.0,
        "aciklama": "Birebir eğitmen eşliğinde 1 saatlik pilates/fitness dersi",
    },
    "4": {
        "ad": "Cilt Bakımı",
        "ucret": 1400.0,
        "maliyet": 500.0,
        "aciklama": "Derinlemesine medikal cilt temizliği ve nem terapisi",
    },
    "5": {
        "ad": "Diyetisyen Danışmanlığı",
        "ucret": 1000.0,
        "maliyet": 200.0,
        "aciklama": "Vücut analizi ve kişiye özel beslenme programı",
    },
    "6": {
        "ad": "Sauna & Detoks",
        "ucret": 800.0,
        "maliyet": 220.0,
        "aciklama": "Sauna, buhar odası ve detoks içecek seansı",
    },
}


class Randevu:
    """Tüm randevu türleri için temel (taban) sınıf."""

    randevu_tipi: str = "Genel"

    def __init__(
        self,
        randevu_id: int,
        musteri_adi: str,
        tarih: str,
        saat: str,
        hizmet_turu: str,
        ucret: float,
        maliyet: float,
        durum: str = DURUM_AKTIF,
        sure_saat: int = 1,
    ) -> None:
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

    def kar_hesapla(self) -> float:
        """Randevudan elde edilen net kârı döndürür."""
        return self.ucret - self.maliyet

    def kar_yuzdesi_hesapla(self) -> float:
        """Randevunun kâr yüzdesini (gelire göre) döndürür."""
        if self.ucret <= 0:
            return 0.0
        return (self.kar_hesapla() / self.ucret) * 100.0

    def tamamla(self) -> None:
        """Aktif randevuyu tamamlandı olarak işaretler."""
        if self.durum == DURUM_TAMAMLANDI:
            raise ValueError("Bu randevu zaten tamamlanmış durumda.")
        if self.durum == DURUM_IPTAL:
            raise ValueError("İptal edilmiş bir randevu tamamlanamaz.")
        self.durum = DURUM_TAMAMLANDI

    def iptal_et(self) -> None:
        """Aktif randevuyu iptal edildi olarak işaretler."""
        if self.durum == DURUM_IPTAL:
            raise ValueError("Bu randevu zaten iptal edilmiş durumda.")
        if self.durum == DURUM_TAMAMLANDI:
            raise ValueError("Tamamlanmış bir randevu iptal edilemez.")
        self.durum = DURUM_IPTAL

    def to_dict(self) -> dict[str, Any]:
        """Randevu bilgilerini JSON kaydı için sözlüğe dönüştürür."""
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

    def ozet_satiri(self) -> str:
        """Terminal tablosunda gösterilecek tek satırlık özet metni döndürür."""
        return (
            f"#{self.randevu_id:<3} | {self.tarih} {self.saat} | "
            f"{self.musteri_adi:<20} | {self.hizmet_turu:<24} | "
            f"{self.randevu_tipi:<8} | {self.ucret:>8.2f} TL | {self.durum}"
        )

    @classmethod
    def from_dict(cls, veri: dict[str, Any]) -> "Randevu":
        """Sözlük verisinden Randevu nesnesi üretir."""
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
    """Standart 1 saatlik sağlıklı yaşam kompleksi randevusu."""

    randevu_tipi: str = "Standart"

    def __init__(
        self,
        randevu_id: int,
        musteri_adi: str,
        tarih: str,
        saat: str,
        hizmet_turu: str,
        ucret: float,
        maliyet: float,
        durum: str = DURUM_AKTIF,
        sure_saat: int = 1,
    ) -> None:
        super().__init__(
            randevu_id=randevu_id,
            musteri_adi=musteri_adi,
            tarih=tarih,
            saat=saat,
            hizmet_turu=hizmet_turu,
            ucret=ucret,
            maliyet=maliyet,
            durum=durum,
            sure_saat=sure_saat,
        )


class VipRandevu(Randevu):
    """Özel oda, ikram ve öncelikli terapist içeren VIP randevu sınıfı."""

    randevu_tipi: str = "VIP"
    VIP_EK_UCRET: float = 300.0
    VIP_EK_MALIYET: float = 100.0

    def __init__(
        self,
        randevu_id: int,
        musteri_adi: str,
        tarih: str,
        saat: str,
        hizmet_turu: str,
        ucret: float,
        maliyet: float,
        durum: str = DURUM_AKTIF,
        sure_saat: int = 1,
        ek_hizmet_ucreti: float = VIP_EK_UCRET,
        ozel_not: str = "Özel oda ve bitki çayı ikramı",
    ) -> None:
        super().__init__(
            randevu_id=randevu_id,
            musteri_adi=musteri_adi,
            tarih=tarih,
            saat=saat,
            hizmet_turu=hizmet_turu,
            ucret=ucret,
            maliyet=maliyet,
            durum=durum,
            sure_saat=sure_saat,
        )
        self.ek_hizmet_ucreti = float(ek_hizmet_ucreti)
        self.ozel_not = ozel_not.strip() if ozel_not else "VIP Paket"

    def to_dict(self) -> dict[str, Any]:
        """VIP ek alanlarını da içeren sözlük çıktısı üretir."""
        veri = super().to_dict()
        veri["ek_hizmet_ucreti"] = self.ek_hizmet_ucreti
        veri["ozel_not"] = self.ozel_not
        return veri

    def ozet_satiri(self) -> str:
        """VIP randevu için özel notu da gösteren satır döndürür."""
        temel_satir = super().ozet_satiri()
        return f"{temel_satir} | Not: {self.ozel_not}"

    @classmethod
    def from_dict(cls, veri: dict[str, Any]) -> "VipRandevu":
        """Sözlük verisinden VipRandevu nesnesi üretir."""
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


def randevu_nesnesi_olustur(veri: dict[str, Any]) -> Randevu:
    """JSON'dan okunan sözlüğün tipine göre uygun Randevu alt sınıfını döndürür."""
    tip = str(veri.get("randevu_tipi", "Standart")).strip().upper()
    if tip == "VIP":
        return VipRandevu.from_dict(veri)
    return StandartRandevu.from_dict(veri)
