"""
Randevu Takip Sistemi - İş Mantığı, NumPy ve Pandas Analiz Fonksiyonları.
Her işlem ayrı ve tekrar kullanılabilir fonksiyonlar olarak tanımlanmıştır.
"""

from typing import Any

import numpy as np
import pandas as pd

from models import (
    DURUM_TAMAMLANDI,
    HIZMET_KATALOGU,
    Randevu,
    StandartRandevu,
    VipRandevu,
)
from storage import (
    cakisma_kontrol_et,
    saat_dogrula,
    tarih_dogrula,
    yeni_id_uret,
)


def hizmetleri_listele() -> None:
    """Mevcut sağlıklı yaşam hizmetlerini ve ücretlerini ekrana yazdırır."""
    print("\n--- HİZMET LİSTESİ (Her Seans 1 Saat) ---")
    print(f"{'No':<4} | {'Hizmet Türü':<25} | {'Ücret (TL)':>10} | {'Açıklama'}")
    print("-" * 85)
    for anahtar, bilgi in HIZMET_KATALOGU.items():
        print(
            f"{anahtar:<4} | {bilgi['ad']:<25} | {bilgi['ucret']:>10.2f} | {bilgi['aciklama']}"
        )
    print(
        f"\nNot: VIP randevu seçeneğinde +{VipRandevu.VIP_EK_UCRET:.2f} TL "
        "(özel oda ve ikram paketi) eklenir."
    )


def randevu_id_ile_bul(randevular: list[Randevu], randevu_id: int) -> Randevu | None:
    """Verilen ID değerine sahip randevuyu döndürür, yoksa None döner."""
    for randevu in randevular:
        if randevu.randevu_id == randevu_id:
            return randevu
    return None


def randevu_ekle(
    randevular: list[Randevu],
    musteri_adi: str,
    tarih: str,
    saat: str,
    hizmet_anahtari: str,
    vip: bool = False,
    ozel_not: str = "",
) -> Randevu:
    """
    Doğrulamaları ve saat çakışması kontrolünü yaparak yeni randevu ekler.
    """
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
            f"({cakisan.musteri_adi} - {cakisan.hizmet_turu}) zaten aktif bir randevu var. "
            "Her randevu 1 saat sürdüğü için aynı zaman dilimine yeni aktif randevu eklenemez."
        )

    hizmet = HIZMET_KATALOGU[anahtar]
    yeni_id = yeni_id_uret(randevular)

    if vip:
        yeni_randevu: Randevu = VipRandevu(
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


def randevulari_listele(
    randevular: list[Randevu],
    durum_filtresi: str | None = None,
) -> list[Randevu]:
    """
    Randevuları tarih ve saate göre sıralı şekilde listeler.
    İsteğe bağlı olarak duruma göre filtreler.
    """
    if durum_filtresi:
        liste = [r for r in randevular if r.durum == durum_filtresi]
    else:
        liste = list(randevular)

    return sorted(liste, key=lambda r: (r.tarih, r.saat, r.randevu_id))


def _turkce_kucuk_harf(metin: str) -> str:
    """Türkçe büyük/küçük harf dönüşümünü (İ/I ayrımıyla) tutarlı hale getirir."""
    return metin.replace("İ", "i").replace("I", "ı").lower()


def randevu_ara(randevular: list[Randevu], musteri_adi: str) -> list[Randevu]:
    """Müşteri adına göre büyük/küçük harf duyarsız arama yapar."""
    aranan = _turkce_kucuk_harf(musteri_adi.strip())
    if not aranan:
        raise ValueError("Aramak için en az bir karakter girmelisiniz.")

    eslesenler = [
        r for r in randevular if aranan in _turkce_kucuk_harf(r.musteri_adi)
    ]
    return sorted(eslesenler, key=lambda r: (r.tarih, r.saat, r.randevu_id))


def randevu_iptal_et(randevular: list[Randevu], randevu_id: int) -> Randevu:
    """ID'si verilen aktif randevuyu iptal eder."""
    randevu = randevu_id_ile_bul(randevular, randevu_id)
    if randevu is None:
        raise ValueError(f"#{randevu_id} numaralı randevu bulunamadı.")
    randevu.iptal_et()
    return randevu


def randevu_tamamla(randevular: list[Randevu], randevu_id: int) -> Randevu:
    """ID'si verilen aktif randevuyu tamamlandı olarak işaretler."""
    randevu = randevu_id_ile_bul(randevular, randevu_id)
    if randevu is None:
        raise ValueError(f"#{randevu_id} numaralı randevu bulunamadı.")
    randevu.tamamla()
    return randevu


def gelir_kar_hesapla(randevular: list[Randevu]) -> dict[str, Any]:
    """
    Tamamlanan randevular üzerinden toplam gelir, maliyet, kâr, kâr yüzdesi,
    NumPy ile ortalama hizmet ücreti ve Pandas ile hizmet bazlı dağılımı hesaplar.
    """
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

    # NumPy ile ücret, maliyet ve ortalama hesaplamaları
    ucretler = np.array([r.ucret for r in tamamlananlar], dtype=float)
    maliyetler = np.array([r.maliyet for r in tamamlananlar], dtype=float)

    toplam_gelir = float(np.sum(ucretler))
    toplam_maliyet = float(np.sum(maliyetler))
    toplam_kar = float(toplam_gelir - toplam_maliyet)
    kar_yuzdesi = float((toplam_kar / toplam_gelir) * 100.0) if toplam_gelir > 0 else 0.0
    ortalama_ucret = float(np.mean(ucretler))

    # Pandas ile hizmet türlerine göre tamamlanan randevu sayısı, gelir ve kâr analizi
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


def randevu_tablosu_yazdir(randevular: list[Randevu], baslik: str = "RANDEVU LİSTESİ") -> None:
    """Randevu listesini terminalde düzenli bir tablo olarak gösterir."""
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


def gelir_raporu_yazdir(rapor: dict[str, Any]) -> None:
    """Gelir, kâr, NumPy ortalaması ve Pandas hizmet özetini ekrana yazdırır."""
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
