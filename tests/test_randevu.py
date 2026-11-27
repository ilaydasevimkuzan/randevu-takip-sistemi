"""
Randevu Takip Sistemi için birim testleri.
"""

from pathlib import Path
import tempfile
import unittest

from models import (
    DURUM_AKTIF,
    DURUM_IPTAL,
    DURUM_TAMAMLANDI,
    Randevu,
    StandartRandevu,
    VipRandevu,
)
from operations import (
    gelir_kar_hesapla,
    randevu_ara,
    randevu_ekle,
    randevu_iptal_et,
    randevu_tamamla,
    randevulari_listele,
)
from storage import VARSAYILAN_DOSYA_YOLU, randevulari_kaydet, randevulari_yukle


class TestRandevuTakipSistemi(unittest.TestCase):
    """Tüm temel özellikleri, kalıtımı, JSON kaydını ve analizleri doğrular."""

    def test_ornek_json_verisi_yukleme_ve_kayit_sayisi(self) -> None:
        randevular = randevulari_yukle(VARSAYILAN_DOSYA_YOLU)
        self.assertGreaterEqual(len(randevular), 20)
        self.assertTrue(all(isinstance(r, Randevu) for r in randevular))
        self.assertTrue(any(isinstance(r, VipRandevu) for r in randevular))
        self.assertTrue(any(isinstance(r, StandartRandevu) for r in randevular))

    def test_kalitim_yapisi(self) -> None:
        self.assertTrue(issubclass(StandartRandevu, Randevu))
        self.assertTrue(issubclass(VipRandevu, Randevu))

    def test_randevu_ekle_ve_cakisma_engeli(self) -> None:
        randevular: list[Randevu] = []
        r1 = randevu_ekle(randevular, "Ali Veli", "2026-12-10", "14:00", "1")
        self.assertEqual(r1.durum, DURUM_AKTIF)
        self.assertEqual(r1.ucret, 1200.0)

        # Aynı gün ve aynı saatte ikinci aktif randevu engellenmeli
        with self.assertRaises(ValueError):
            randevu_ekle(randevular, "Veli Ali", "2026-12-10", "14:00", "2")

        # 1 saatlik aralık içinde çakışan saat de engellenmeli
        with self.assertRaises(ValueError):
            randevu_ekle(randevular, "Veli Ali", "2026-12-10", "14:30", "2")

        # İlk randevu iptal edilirse aynı saate yeni randevu eklenebilmeli
        randevu_iptal_et(randevular, r1.randevu_id)
        r2 = randevu_ekle(randevular, "Veli Ali", "2026-12-10", "14:00", "2", vip=True)
        self.assertIsInstance(r2, VipRandevu)
        self.assertEqual(r2.ucret, 1800.0)

    def test_arama_tamamlama_iptal_ve_hata_kontrolu(self) -> None:
        randevular: list[Randevu] = []
        r1 = randevu_ekle(randevular, "Ayşe Yılmaz", "2026-12-11", "10:00", "3")
        r2 = randevu_ekle(randevular, "Mehmet Kaya", "2026-12-11", "11:00", "5")
        r3 = randevu_ekle(randevular, "İrem Karahan", "2026-12-11", "12:00", "1")

        sonuclar = randevu_ara(randevular, "ayşe")
        self.assertEqual(len(sonuclar), 1)
        self.assertEqual(sonuclar[0].randevu_id, r1.randevu_id)

        turkce_sonuc = randevu_ara(randevular, "irem")
        self.assertEqual(len(turkce_sonuc), 1)
        self.assertEqual(turkce_sonuc[0].randevu_id, r3.randevu_id)

        randevu_tamamla(randevular, r1.randevu_id)
        self.assertEqual(r1.durum, DURUM_TAMAMLANDI)

        # Tamamlanmış randevu iptal edilememeli
        with self.assertRaises(ValueError):
            randevu_iptal_et(randevular, r1.randevu_id)

        randevu_iptal_et(randevular, r2.randevu_id)
        self.assertEqual(r2.durum, DURUM_IPTAL)

        # İptal edilmiş randevu tamamlanamamalı
        with self.assertRaises(ValueError):
            randevu_tamamla(randevular, r2.randevu_id)

        # Geçersiz tarih veya saat formatı ValueError vermeli
        with self.assertRaises(ValueError):
            randevu_ekle(randevular, "Test", "10-12-2026", "10:00", "1")
        with self.assertRaises(ValueError):
            randevu_ekle(randevular, "Test", "2026-12-12", "23:30", "1")

    def test_json_kayit_ve_bozuk_dosya_kontrolu(self) -> None:
        randevular: list[Randevu] = []
        randevu_ekle(randevular, "Zeynep Ak", "2026-12-14", "12:00", "4")
        randevu_ekle(randevular, "Can Demir", "2026-12-14", "15:00", "6", vip=True)

        with tempfile.TemporaryDirectory() as gecici_klasor:
            dosya = Path(gecici_klasor) / "test_randevular.json"
            self.assertTrue(randevulari_kaydet(randevular, dosya))
            yuklenen = randevulari_yukle(dosya)
            self.assertEqual(len(yuklenen), 2)
            self.assertIsInstance(yuklenen[0], StandartRandevu)
            self.assertIsInstance(yuklenen[1], VipRandevu)

            bozuk_dosya = Path(gecici_klasor) / "bozuk.json"
            bozuk_dosya.write_text("{gecersiz json", encoding="utf-8")
            self.assertEqual(randevulari_yukle(bozuk_dosya), [])

    def test_gelir_kar_numpy_ve_pandas_raporu(self) -> None:
        randevular: list[Randevu] = []
        r1 = randevu_ekle(randevular, "Müşteri 1", "2026-12-15", "09:00", "1")  # 1200 - 400
        r2 = randevu_ekle(randevular, "Müşteri 2", "2026-12-15", "10:00", "5")  # 1000 - 200
        randevu_ekle(randevular, "Müşteri 3", "2026-12-15", "11:00", "2")  # Aktif (dahil değil)

        randevu_tamamla(randevular, r1.randevu_id)
        randevu_tamamla(randevular, r2.randevu_id)

        rapor = gelir_kar_hesapla(randevular)
        self.assertEqual(rapor["tamamlanan_sayisi"], 2)
        self.assertEqual(rapor["toplam_gelir"], 2200.0)
        self.assertEqual(rapor["toplam_maliyet"], 600.0)
        self.assertEqual(rapor["toplam_kar"], 1600.0)
        self.assertAlmostEqual(rapor["ortalama_ucret"], 1100.0)
        self.assertAlmostEqual(rapor["kar_yuzdesi"], (1600.0 / 2200.0) * 100.0)

        tablo = rapor["hizmet_tablosu"]
        self.assertEqual(len(tablo), 2)
        self.assertEqual(int(tablo["Tamamlanan Adet"].sum()), 2)

        sirali = randevulari_listele(randevular)
        self.assertEqual(len(sirali), 3)


if __name__ == "__main__":
    unittest.main()
