"""
Sağlıklı Yaşam Kompleksi - Terminal Tabanlı Randevu Takip Sistemi
Ana program giriş noktası.
"""

import sys
 
from models import (
    DURUM_AKTIF,
    DURUM_IPTAL,
    DURUM_TAMAMLANDI,
    HIZMET_KATALOGU,
    Randevu,
)
from operations import (
    gelir_kar_hesapla,
    gelir_raporu_yazdir,
    hizmetleri_listele,
    randevu_ara,
    randevu_ekle,
    randevu_iptal_et,
    randevu_tablosu_yazdir,
    randevu_tamamla,
    randevulari_listele,
)
from storage import VARSAYILAN_DOSYA_YOLU, randevulari_kaydet, randevulari_yukle


def konsol_kodlamasini_ayarla() -> None:
    """Windows terminalinde Türkçe karakterlerin düzgün görünmesini sağlar."""
    for akis in (sys.stdout, sys.stderr):
        if hasattr(akis, "reconfigure"):
            try:
                akis.reconfigure(encoding="utf-8")
            except OSError:
                pass


def menu_goster() -> None:
    """Ana menü seçeneklerini ekrana yazdırır."""
    print("\n====================================================")
    print("  SAĞLIKLI YAŞAM KOMPLEKSİ - RANDEVU TAKİP SİSTEMİ")
    print("====================================================")
    print("1. Randevu Ekle")
    print("2. Randevuları Listele")
    print("3. Randevu Ara (Müşteri Adına Göre)")
    print("4. Randevu İptal Et")
    print("5. Randevu Tamamla")
    print("6. Gelir / Kâr Hesapla (NumPy & Pandas Raporu)")
    print("0. Çıkış")
    print("----------------------------------------------------")


def tam_sayi_al(mesaj: str) -> int | None:
    """Kullanıcıdan güvenli şekilde tam sayı alır, hatalı girişte uyarı verir."""
    girdi = input(mesaj).strip()
    try:
        return int(girdi)
    except ValueError:
        print("[Uyarı] Lütfen geçerli bir tam sayı girin.")
        return None


def islem_randevu_ekle(randevular: list[Randevu]) -> None:
    """Kullanıcıdan bilgileri alarak yeni randevu ekler ve JSON'a kaydeder."""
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


def islem_randevulari_listele(randevular: list[Randevu]) -> None:
    """Kullanıcı seçimine göre tüm veya filtrelenmiş randevuları listeler."""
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


def islem_randevu_ara(randevular: list[Randevu]) -> None:
    """Müşteri adına göre randevu arar ve sonuçları gösterir."""
    musteri_adi = input("\nAranacak müşteri adı (veya bir kısmı): ").strip()
    try:
        eslesenler = randevu_ara(randevular, musteri_adi)
        randevu_tablosu_yazdir(
            eslesenler,
            baslik=f"ARAMA SONUÇLARI: '{musteri_adi}'",
        )
    except ValueError as hata:
        print(f"[Uyarı] {hata}")


def islem_randevu_iptal_et(randevular: list[Randevu]) -> None:
    """Aktif randevuları listeler ve seçilen randevuyu iptal eder."""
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


def islem_randevu_tamamla(randevular: list[Randevu]) -> None:
    """Aktif randevuları listeler ve seçilen randevuyu tamamlandı olarak işaretler."""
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


def islem_gelir_kar_hesapla(randevular: list[Randevu]) -> None:
    """Gelir, kâr ve hizmet bazlı istatistikleri hesaplayıp ekrana yazar."""
    rapor = gelir_kar_hesapla(randevular)
    gelir_raporu_yazdir(rapor)


def ana_dongu() -> None:
    """Programın ana menü döngüsünü çalıştırır."""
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
