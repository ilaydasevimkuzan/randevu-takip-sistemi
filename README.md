# Sağlıklı Yaşam Kompleksi - Python ile Randevu Takip Sistemi

Bu proje, **İleri Yazılım Teknikleri** dersi ödevi kapsamında bir sağlıklı yaşam kompleksi için geliştirilmiş terminal tabanlı randevu ve gelir/kâr takip sistemidir.

## Özellikler

1. **Randevu Ekle:** Müşteri adı, tarih (`YYYY-AA-GG`), saat (`SS:DD`), hizmet türü ve Standart/VIP seçeneği ile yeni randevu oluşturur. Her randevu 1 saat sürer; aynı gün ve saat aralığında iki aktif randevu oluşturulmasına izin verilmez.
2. **Randevuları Listele:** Tüm randevuları veya duruma göre filtrelenmiş (`Aktif`, `Tamamlandı`, `İptal Edildi`) kayıtları tarih/saat sırasıyla tablo halinde gösterir.
3. **Randevu Ara:** Müşteri adına göre büyük/küçük harf duyarsız arama yapar.
4. **Randevu İptal Et:** Seçilen aktif randevuyu iptal eder.
5. **Randevu Tamamla:** Gerçekleşen hizmeti tamamlandı olarak işaretler.
6. **Gelir / Kâr Hesapla:**
   - Tamamlanan hizmetlerden elde edilen toplam gelir, maliyet, net kâr ve kâr yüzdesini hesaplar.
   - **NumPy** kullanarak tamamlanan hizmetlerin ortalama ücretini hesaplar.
   - **Pandas** kullanarak hizmet türlerine göre tamamlanan randevu sayısını, toplam geliri ve kârı tablo halinde raporlar.

## Kullanılan Python Konuları ve Dosya Yapısı

- `models.py`: Nesne Yönelimli Programlama (OOP) ve kalıtım (`Randevu` taban sınıfı, `StandartRandevu` ve `VipRandevu` alt sınıfları).
- `storage.py`: JSON dosyasına kalıcı kaydetme/yükleme (`randevular.json`), tarih/saat doğrulama ve 1 saatlik çakışma kontrolü.
- `operations.py`: Her işlem için ayrı fonksiyonlar, NumPy ve Pandas analizleri.
- `main.py`: Hata kontrollü terminal menüsü ve kullanıcı etkileşimi.
- `randevular.json`: Sistemdeki 24 adet örnek randevu kaydı.
- `tests/test_randevu.py`: Tüm özellikleri doğrulayan birim testleri.
- `RandevuTakipSistemi.sln` & `RandevuTakipSistemi.pyproj`: Visual Studio çözümü ve proje dosyası.

## Kurulum ve Çalıştırma

### Seçenek 1: Visual Studio Code (VS Code - Mavi Simgeli) Üzerinden Çalıştırma
1. **Visual Studio Code** programını açın ve **File > Open Folder...** menüsünden bu proje klasörünü (`keen-davinci`) seçin.
2. Proje `.venv` sanal ortamına ve `main.py` çalıştırma ayarına hazır olarak gelecektir.
3. Sağ üstteki **Run Python File** (▶) butonuna basarak veya **F5** tuşuyla `main.py` dosyasını çalıştırabilirsiniz.

### Seçenek 2: Visual Studio IDE (Mor Simgeli) Üzerinden Çalıştırma
1. `RandevuTakipSistemi.sln` dosyasını **Visual Studio** ile açın.
2. Python ortamı olarak proje içindeki `.venv` ortamını seçin (veya terminalden `pip install -r requirements.txt` komutunu çalıştırın).
3. `main.py` başlangıç dosyası olarak ayarlıdır; **F5** veya **Start Without Debugging (Ctrl+F5)** ile programı çalıştırabilirsiniz.

### Seçenek 3: Terminal Üzerinden Çalıştırma
```bash
# Sanal ortamı oluşturup bağımlılıkları yüklemek için (ilk seferde)
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt

# Programı çalıştırmak için
python main.py
```

### Testleri Çalıştırma
```bash
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```
