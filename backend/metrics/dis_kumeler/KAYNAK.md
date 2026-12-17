# Dış test kümeleri

## hyphen_quishing_2026.csv

- Kaynak: https://github.com/Hyphen-14/quishing-scanner-empirical-study-dataset (Haziran 2026)
- Lisans: CC0-1.0
- İçerik: mobil QR tarayıcı çalışması için toplanmış 1.000 URL (5 CSV parçası birleştirildi, 6 tekrar çıkarıldı → 995).
  846 oltalama, 149 zararsız. Oltalama URL'leri toplandıkları anda genel kara listelerde yoktu.
- V15'in eğitim verisi (PhreshPhish + Phish360) bu tarihten önce toplandığı için küme **zaman testi** olarak kullanılır.
  Eğitim alan adı listesi pakette olmadığından alan adı çakışması ayrıca denetlenemedi.
- Sınırlama: zararsız sınıf yalnızca teknoloji haberi bağlantılarından oluşuyor; ürün etiketi, menü gibi
  QR'a özgü zararsız bağlantıları temsil etmez.
- **Uyarı:** dosyada gerçek oltalama bağlantıları var. Açmayın; yalnızca metin olarak modele verin.

## trad_chehab_2025_cozulmus.csv

- Kaynak: Trad & Chehab, "Detecting Quishing Attacks with Machine Learning Techniques Through QR Code Analysis"
  (arXiv 2505.03451), veri: https://github.com/fouadtrad/Detecting-Quishing-Attacks-with-Machine-Learning-Techniques-Through-QR-Code-Analysis
- Lisans: CC-BY-4.0 (atıf zorunlu)
- İçerik: PhishStorm (2014) URL'lerinden üretilmiş 9.987 QR (69×69). Bu dosya QR'ların **çözülmüş içeriği**:
  `url,label` (1 = oltalama; 4.982 oltalama, 5.005 normal). URL'lerde şema yok.
- Üretim: pickle dosyaları kod çalıştırabileceği için `scripts/benchmark/pickle_globals.py` ile denetlendi,
  `scripts/benchmark/safe_load_np_pickle.py` (yalnızca numpy sınıflarına izin veren okuyucu) ile yüklendi,
  `scripts/benchmark/decode_raw_qr.mjs` ile 9.987 QR'ın tamamı çözüldü.
- Kullanım: literatürle aynı veri ve aynı bölme düzeninde karşılaştırma (`scripts/benchmark/trad_chehab_benchmark.py`).

## phiusiil_mdpi_ornek.csv

- Kaynak: PhiUSIIL Phishing URL Dataset (UCI #967, Prasad & Chandra 2023), https://archive.ics.uci.edu/dataset/967
- Lisans: CC BY 4.0
- İçerik: MDPI Electronics 15(23):5487'deki örneklemin tekrarı: sınıf başına 5.000 URL (tohum 42), 150 karakterden
  uzunlar atıldı, sınıflar eşitlendi → 9.794 URL (makalede 9.784). `label` 1 = oltalama (orijinalde 0 = oltalama).
- Uyarı: bu kümede normal URL'lerin %100'ü `https://www.` ile başlıyor; şema ve `www` tek başına güçlü bir kısayol.

Bu iki dosyada da gerçek (eski) oltalama bağlantıları var. Açmayın; yalnızca metin olarak modele verin.
