# Veri Kaynakları ve Etiketleme Yöntemi

## 1. Genel Bakış

Bu projede QR kodlardan elde edilen URL adreslerinin oltalama (phishing) açısından makine öğrenmesiyle sınıflandırılmasına uygun bir veri seti hazırlanmıştır.

Ana veri seti iki kaynaktan oluşturulmuştur:
- LegitPhish
- OpenPhish

## 2. LegitPhish Veri Kaynağı

LegitPhish, URL tabanlı oltalama tespiti için hazırlanmış akademik bir veri setidir.

Akademik kaynak:
Potpelwar, R. S. ve diğerleri (2025).
LegitPhish: A large-scale annotated dataset for URL-based phishing detection.
Data in Brief, 63, 111972.
DOI: https://doi.org/10.1016/j.dib.2025.111972

Orijinal veri seti 101.219 kayıt içermektedir.

Proje kapsamında:
- Tekrarlanan URL kayıtları temizlenmiştir.
- Eksik etiketli kayıtlar ayrılmıştır.
- Geçerli URL biçiminde olmayan kayıtlar ayrılmıştır.
- URL özellikleri proje tarafından yeniden çıkarılmıştır.

İşleme sonucunda 100.861 kayıt ana veri setine dahil edilmiştir.

### Kaynak etiketlerinin dönüştürülmesi

LegitPhish kaynak etiketleri proje etiket sistemine şu şekilde dönüştürülmüştür:

| Kaynak ClassLabel | Anlamı | Proje etiketi |
|---|---|---|
| 0 | Oltalama (Phishing) | 1 |
| 1 | Normal (Legitimate) | 0 |

İşlenmiş LegitPhish verisinin dağılımı:
- Normal URL: 37.380
- Oltalama URL: 63.481
- Toplam: 100.861

## 3. OpenPhish Veri Kaynağı

OpenPhish, oltalama bağlantılarını belirlemeye yönelik bir tehdit istihbaratı kaynağıdır.

Proje kapsamında kaynağın sağladığı URL kayıtlarından 300 adet kayıt alınmıştır.

İşlenen kayıtların dağılımı:
- Oltalama etiketi (1): 300
- Normal etiketi (0): 0
- Eksik URL: 0

OpenPhish kayıtları proje etiket sisteminde 1 (oltalama) olarak işaretlenmiştir.

Bu etiketleme, kayıtların OpenPhish kaynağından alınmasına dayanmaktadır. Ekip tarafından her URL için ayrıca bağımsız doğrulama yapıldığı anlamına gelmez.

## 4. Birleşik Veri Seti

İki kaynağın birleştirilmesiyle oluşturulan ana veri setinin dağılımı:

| Etiket | Açıklama | Kayıt |
|---|---|---:|
| 0 | Normal URL | 37.380 |
| 1 | Oltalama URL | 63.781 |
| Toplam | | 101.161 |

## 5. Eğitim ve Test Verisinin Hazırlanması

Ana veri seti, kayıtlı alan adı (kayitli_alan_adi) esas alınarak eğitim ve test kümelerine ayrılmıştır.

- Eğitim verisi: 78.949 kayıt
- Test verisi: 22.212 kayıt
- Ortak kayıtlı alan adı: 0

Bu yöntem, aynı kayıtlı alan adının hem eğitim hem test kümesinde bulunmasını önlemek amacıyla uygulanmıştır.

## 6. Etiketleme ve Veri Kalitesi Sınırlılıkları

- Kaynak veri setlerinin etiketleri bütün kayıtlar için ekip tarafından bağımsız biçimde yeniden doğrulanmamıştır.
- OpenPhish kayıtlarının 300'ü de oltalama etiketiyle alınmıştır; bu kayıtların her biri ayrıca manuel olarak incelenmemiştir.
- LegitPhish kaynak etiketleri proje etiket sistemine dönüştürülmüştür.
- Zararlı URL kayıtlarının tamamının yalnızca oltalama saldırısı olduğu varsayılmamalıdır. Bazı kayıtlar zararlı yazılım dağıtımı gibi farklı tehdit türlerini içerebilir.
- Sözdizimsel URL kontrolü, adresin erişilebilir veya güvenli olduğunu kanıtlamaz.
- Hazırlanan 200 örneklik etiket denetim dosyası henüz bağımsız manuel doğrulamadan geçirilmemiştir.

## 7. Kullanım Önerisi

Makine öğrenmesi çalışmasında:
- `egitim_verisi.csv` model eğitimi için kullanılmalıdır.
- `test_verisi.csv` model değerlendirmesi için kullanılmalıdır.
- `etiket` hedef değişkendir.
- 0 normal URL, 1 oltalama URL anlamına gelir.

Test verisi model eğitimi ve hiperparametre ayarlama sürecinde kullanılmamalıdır.

Bu doküman, veri kaynaklarını, etiket dönüşümünü ve veri hazırlama sürecinin sınırlılıklarını açıklamak amacıyla hazırlanmıştır.
