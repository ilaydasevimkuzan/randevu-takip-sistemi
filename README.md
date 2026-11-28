# Sağlıklı Yaşam Kompleksi - Randevu Takip Sistemi

Terminal üzerinden çalışan, JSON kalıcılığına sahip Python randevu ve gelir/kâr takip uygulaması.

## Özellikler
- Randevu Ekle (aynı gün ve saatte 1 saatlik aralıkta aktif çakışma engeli)
- Randevuları Listele (tümü veya duruma göre filtreli)
- Randevu Ara (müşteri adına göre)
- Randevu İptal Et / Tamamla
- Gelir ve Kâr Hesapla (**NumPy** ile ortalama ücret, **Pandas** ile hizmet bazlı tablo)

## Dosyalar
- `main.py`: Terminal menüsü ve program giriş noktası
- `models.py`: `Randevu`, `StandartRandevu` ve `VipRandevu` sınıfları
- `storage.py`: JSON okuma/yazma ve tarih/saat doğrulama
- `operations.py`: Randevu işlemleri ve NumPy/Pandas analizleri
- `randevular.json`: Örnek randevu kayıtları
- `tests/test_randevu.py`: Birim testleri

## Çalıştırma
```powershell
.\.venv\Scripts\python.exe main.py
```

Testleri çalıştırmak için:
```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```
