# Quishing Projesi - Veri Kartı

**Hazırlanma tarihi:** 2026-11-04

## 1. Proje

QR Kod Tabanlı Kimlik Avı (Quishing) Saldırılarının
Makine Öğrenmesi ile Tespiti.

Bu veri seti, URL tabanlı güvenlik analizi ve
makine öğrenmesi çalışmalarında kullanılmak üzere hazırlanmıştır.

## 2. Veri setinin kapsamı

- Toplam kayıt: 101161
- Normal etiketi (0): 37380
- Oltalama etiketi (1): 63781

### Veri kaynakları

- LegitPhish: 100861 kayıt
- OpenPhish: 300 kayıt

Ana veri seti LegitPhish ve OpenPhish kayıtlarından oluşturulmuştur.

USOM kayıtları doğrulanmamış oldukları için ana veri setine
dahil edilmemiştir. Tranco kayıtları da doğrulanmış normal
kayıtlar olmadıkları için ana veri setine eklenmemiştir.

## 3. Etiket açıklamaları

- 0: Normal
- 1: Oltalama

LegitPhish kaynak etiketleri proje etiketlerine dönüştürülmüştür.
OpenPhish kayıtları oltalama etiketiyle eklenmiştir.

Kaynak etiketlerinin kullanılması, her URL'nin bağımsız olarak
manuel doğrulandığı anlamına gelmez. Kaynakların etiketleme
yöntemleri ve kapsamları dikkate alınmalıdır.

## 4. Eğitim ve test bölmesi

- Eğitim kayıt sayısı: 78949
- Test kayıt sayısı: 22212
- Eğitim alan adı sayısı: 50332
- Test alan adı sayısı: 12583
- İki kümede ortak alan adı: 0

Veri, kayıtlı alan adına göre gruplandırılarak ayrılmıştır.
Aynı kayıtlı alan adının eğitim ve test kümelerinde bulunması
engellenmiştir.

Bölme yöntemi GroupShuffleSplit, rastgelelik değeri 42,
hedef test oranı %20'dir. Grup bazlı bölme nedeniyle gerçek
oran tam olarak %80/%20 olmayabilir.

## 5. Veri özellikleri

Veri setinde bulunan başlıca özellikler:

- URL
- Protokol
- Alt alan adı
- Alan adı ve uzantı
- Kayıtlı alan adı
- URL yolu ve sorgu parametreleri
- Port
- IP adresi kullanımı
- Punycode bilgisi
- URL uzunluğu
- Nokta sayısı
- HTTPS bilgisi
- URL entropisi
- Token sayısı
- Alt alan adı sayısı
- Sorgu parametresi sayısı
- Şüpheli dosya uzantısı
- Sayısal karakter oranı

## 6. QR çözümleme ve dayanıklılık testi

Üç örnek QR görseli kullanılmıştır:

- Normal URL
- Wi-Fi bilgisi
- Normal metin

Beş görüntü koşulu denenmiştir:

- Orijinal
- Bulanık
- Düşük çözünürlük
- Eğik
- Perspektif

Toplam test: 15
Başarılı test: 15
Örnek testlerde başarı oranı: 100.00%

Bu sonuç yalnızca kullanılan üç örnek görsel ve sentetik
bozulmalar için geçerlidir. Gerçek kamera koşullarındaki
genel performansı temsil etmez.

## 7. Sınırlılıklar

- Kaynak veri setlerinin etiketleme yöntemleri farklı olabilir.
- Etiketler bağımsız manuel doğrulama ile bütünüyle teyit edilmemiştir.
- OpenPhish kayıt sayısı diğer kaynağa göre düşüktür.
- Tranco adayları doğrulanmış normal veri olarak kullanılmamıştır.
- USOM kayıtları ayrı inceleme havuzunda tutulmaktadır.
- Sentetik QR testleri gerçek kamera performansını kanıtlamaz.
- Veri setindeki dağılım, gerçek dünyadaki saldırı dağılımını
  doğrudan temsil etmeyebilir.

## 8. Kullanım amacı

Bu veri seti akademik proje kapsamında URL özelliklerinin
incelenmesi, veri hazırlama ve makine öğrenmesi çalışmalarına
altyapı sağlamak amacıyla hazırlanmıştır.

## 9. İlgili dosyalar

- ana_veri_seti.csv
- egitim_verisi.csv
- test_verisi.csv
- alan_adi_cakisma_raporu.csv
- etiket_denetim_200.csv
- turkiye_test_adaylari.csv
- qr_dayaniklilik_sonuclari.csv
