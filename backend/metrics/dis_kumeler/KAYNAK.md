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
