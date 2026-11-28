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


class Randevu:
    randevu_tipi = "Genel"

    def __init__(
        self,
        randevu_id,
        musteri_adi,
        tarih,
        saat,
        hizmet_turu,
        ucret,
        maliyet,
        durum=DURUM_AKTIF,
        sure_saat=1,
    ):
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

    def __init__(
        self,
        randevu_id,
        musteri_adi,
        tarih,
        saat,
        hizmet_turu,
        ucret,
        maliyet,
        durum=DURUM_AKTIF,
        sure_saat=1,
    ):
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
    randevu_tipi = "VIP"
    VIP_EK_UCRET = 300.0
    VIP_EK_MALIYET = 100.0

    def __init__(
        self,
        randevu_id,
        musteri_adi,
        tarih,
        saat,
        hizmet_turu,
        ucret,
        maliyet,
        durum=DURUM_AKTIF,
        sure_saat=1,
        ek_hizmet_ucreti=VIP_EK_UCRET,
        ozel_not="Özel oda ve bitki çayı ikramı",
    ):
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
