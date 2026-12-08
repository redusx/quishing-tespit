# Öğrenci 2 – Veri Seti Teslim Notu

## 1. Teslimin amacı
Bu klasör, QR kod tabanlı kimlik avı (Quishing) tespiti projesinin makine öğrenmesi aşamasında kullanılmak üzere hazırlanmıştır.

## 2. Teslim edilen dosyalar

- `egitim_verisi.csv`: Model eğitimi için ayrılmış veri.
- `test_verisi.csv`: Eğitilmiş modelin değerlendirilmesi için ayrılmış veri.
- `veri_karti.md`: Veri setinin kapsamı, kaynakları ve sınırlılıkları.
- `veri_bolme_raporu.txt`: Eğitim ve test verilerinin bölünme raporu.
- `alan_adi_cakisma_raporu.csv`: Eğitim ve test verilerindeki kayıtlı alan adı çakışmalarına ilişkin rapor.

## 3. Etiketlerin anlamı

- `0`: Normal URL
- `1`: Oltalama (phishing) URL

Etiketler kaynak veri setlerinin etiketlerinden dönüştürülerek oluşturulmuştur. Her kayıt ekip tarafından bağımsız olarak yeniden doğrulanmış değildir. Model sonuçları değerlendirilirken bu durum dikkate alınmalıdır.

## 4. Veri seti büyüklüğü

- Eğitim verisi: 78.949 kayıt
- Test verisi: 22.212 kayıt
- Toplam: 101.161 kayıt

Eğitim ve test verileri kayıtlı alan adına göre gruplandırılarak ayrılmıştır. İki küme arasında ortak kayıtlı alan adı bulunmamaktadır.

## 5. Veri kaynakları

Ana veri seti iki kaynaktan oluşturulmuştur:

- LegitPhish
- OpenPhish

USOM kayıtları ve Tranco normal adayları doğrulanmış etiketlere sahip olmadıkları için ana eğitim/test veri setine dahil edilmemiştir.

## 6. Kullanım notları

- Model eğitiminde `egitim_verisi.csv` kullanılmalıdır.
- Model başarımını ölçmek için `test_verisi.csv` kullanılmalıdır.
- Test verisi model eğitimi veya hiperparametre ayarlama sırasında kullanılmamalıdır.
- Hedef değişken `etiket` sütunudur.
- URL metni ve özellik sütunları model girdisi olarak değerlendirilebilir.
- `etiket`, `kaynak` ve hedefle doğrudan ilişkili diğer bilgi sütunları özellik olarak kullanılırken veri sızıntısı riski değerlendirilmelidir.
- Ham URL'ler şüpheli veya zararlı olabilir. Tarayıcıda açılmamalıdır.

## 7. Sınırlılıklar

- Kaynak veri setlerinin etiketleri bütünüyle ekip tarafından bağımsız olarak doğrulanmamıştır.
- LegitPhish kaynağındaki bazı zararlı URL'ler oltalama dışında zararlı yazılım dağıtımı gibi tehditleri de içerebilir.
- OpenPhish kaynağındaki kayıt sayısı sınırlıdır.
- Veri setindeki kayıtlar tüm güncel oltalama saldırılarını temsil etmeyebilir.
- Sözdizimsel URL kontrolü, URL'nin erişilebilir veya güvenli olduğunu kanıtlamaz.

## 8. Teslim

Bu dosyalar, Student 2'nin makine öğrenmesi çalışmalarına başlangıç veri seti olarak sunulmuştur. Model sonuçları raporlanırken veri kaynakları, etiketleme yöntemi ve sınırlılıklar belirtilmelidir.

## 9. Makine öğrenmesi için sütun kullanımı

### Hedef değişken
- etiket: 0 = Normal URL, 1 = Oltalama URL

### İlk model için önerilen sayısal özellikler
- url_length
- has_ip_address
- dot_count
- https_flag
- url_entropy
- token_count
- subdomain_count
- query_param_count
- tld_length
- path_length
- has_hyphen_in_domain
- number_of_digits
- suspicious_file_extension
- domain_name_length
- percentage_numeric_chars

### İsteğe bağlı kategorik özellikler
- protokol
- alt_alan
- alan_adi
- uzanti
- yol
- sorgu
- port
- ip_mi
- punycode_mi

Kategorik özellikler modele verilmeden önce uygun kodlama yöntemleriyle dönüştürülmelidir.

### İlk modelde doğrudan girdi olarak kullanılmaması önerilen sütunlar
- url
- orijinal_url
- kayitli_alan_adi
- kaynak
- ilk_gorulme
- toplanma_tarihi
- saldiri_turu

İlk aşamada yalnızca sayısal özelliklerle temel bir model kurulması, daha sonra kategorik özelliklerin kontrollü biçimde eklenerek karşılaştırılması önerilir.

## 10. Keşifsel Veri Analizi (EDA)

`EDA_RAPORU.md` dosyasında ana veri setinin sınıf dağılımı, veri kaynakları, eksik değerler, tekrarlı URL kayıtları ve sayısal özellik istatistikleri incelenmiştir.

Ana veri seti 101.161 kayıttan oluşmaktadır. Tekrarlanan URL ve eksik etiket tespit edilmemiştir.

Bu analiz betimleyicidir; model başarımını veya etiketlerin bağımsız doğruluğunu kanıtlamaz.
