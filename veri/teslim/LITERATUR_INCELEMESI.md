# QR Kod Tabanlı Kimlik Avı (Quishing) Saldırılarının Makine Öğrenmesi ile Tespiti
## Literatür İncelemesi

### 1. QR Kod Güvenliği ve Quishing

**Krombholz, K., Frühwirt, P., Rieder, T., Kapsalis, I., Ullrich, J. ve Weippl, E. (2015).**
QR Code Security – How Secure and Usable Apps Can Protect Users Against Malicious QR Codes.
10th International Conference on Availability, Reliability and Security (ARES 2015), 230–237.
DOI: https://doi.org/10.1109/ARES.2015.84

Bu çalışmada QR kodların kötü amaçlı bağlantıları gizlemek ve kullanıcıları oltalama sayfalarına yönlendirmek için kullanılabileceği incelenmiştir. Araştırmacılar QR okuyucu uygulamalarının güvenlik ve gizlilik yönlerini değerlendirmiş, güvenli ve kullanılabilir QR okuyucu tasarımına yönelik öneriler geliştirmiştir.

**Projeyle ilişkisi:** QR kodun yalnızca okunmasının yeterli olmadığı, çözümlenen içeriğin güvenlik açısından da değerlendirilmesi gerektiği yaklaşımını desteklemektedir. Projemizde QR içeriğinin çözülmesi ve URL içeriklerinin ayrıca analiz edilmesi bu yaklaşımla ilişkilidir.

### 2. URL Tabanlı Oltalama Tespiti ve Makine Öğrenmesi

**Şahingöz, Ö. K., Buber, E., Demir, Ö. ve Diri, B. (2019).**
Machine learning based phishing detection from URLs.
Expert Systems with Applications, 117, 345–357.
DOI: https://doi.org/10.1016/j.eswa.2018.09.029

Araştırmada URL tabanlı oltalama tespiti için yedi farklı sınıflandırma algoritması ve doğal dil işleme temelli özellikler değerlendirilmiştir. Çalışmada 36.400 normal ve 37.175 oltalama URL'sinden oluşan bir veri seti kullanılmıştır. Yazarlar Random Forest algoritmasının belirli özelliklerle %97,98 doğruluk elde ettiğini bildirmiştir.

**Projeyle ilişkisi:** URL uzunluğu, metinsel yapı ve URL'den çıkarılan özelliklerin makine öğrenmesiyle sınıflandırmada kullanılabileceğini göstermektedir. Projemizde URL uzunluğu, nokta sayısı, alt alan adı sayısı ve entropi gibi özelliklerin çıkarılması bu araştırma alanıyla ilişkilidir.

### 3. LegitPhish Veri Seti

**Potpelwar, R. S., Kulkarni, U. V. ve Waghmare, J. M. (2025).**
LegitPhish: A large-scale annotated dataset for URL-based phishing detection.
Data in Brief, 63, 111972.
DOI: https://doi.org/10.1016/j.dib.2025.111972

Çalışmada 101.219 etiketli URL içeren LegitPhish veri seti tanıtılmıştır. Yayında 63.678 oltalama ve 37.540 normal URL bulunduğu belirtilmektedir. Veri setinde URL uzunluğu, token sayısı, entropi, alt alan adı kullanımı ve üst seviye alan adı özellikleri gibi yapısal ve sözcüksel özellikler yer almaktadır.

**Projeyle ilişkisi:** Projemizin ana veri kaynaklarından biri LegitPhish veri setidir. Orijinal veri üzerinde tekrarlar, eksik etiketler ve URL biçimleri kontrol edilmiş; proje için URL özellikleri yeniden çıkarılmıştır. Bu işlemler sonucunda 100.861 kayıt işlenmiş veri setinde tutulmuştur. Dolayısıyla orijinal yayındaki kayıt sayısı ile projemizdeki işlenmiş kayıt sayısı aynı değildir.

**Önemli not:** Yayında kaynak etiketlerinin anlamı phishing = 0 ve legitimate = 1 olarak verilmiştir. Projemizde etiketler dönüştürülerek 0 = normal ve 1 = oltalama biçiminde kullanılmıştır.

### 4. URL Özellik Mühendisliğinin Önemi

**Kustiawan, Y. A. ve Ghauth, K. I. (2025).**
Evaluating the Impact of Feature Engineering in Phishing URL Detection: A Comparative Study of URL, HTML, and Derived Features.
IEEE Access, 13, 126756–126768.
DOI: https://doi.org/10.1109/ACCESS.2025.3579223

Bu çalışmada oltalama tespitinde URL tabanlı, HTML tabanlı ve türetilmiş özellik gruplarının makine öğrenmesi modelleri üzerindeki etkileri karşılaştırılmıştır.

**Projeyle ilişkisi:** URL'den çıkarılan özelliklerin seçilmesi ve düzenlenmesi aşamasını desteklemektedir. Projemizde ilk aşamada URL yapısına dayalı özellikler çıkarılmıştır. HTML içeriği ve web sayfası davranışı bu veri hazırlama aşamasının kapsamına dahil edilmemiştir.

### 5. Güvenli QR Tarayıcı Tasarımı

**Mossano, M., Veit, M. F., Länge, T., Berens, B. M., Sharevski, F. ve Volkamer, M. (2026).**
Development, Evaluation, and Implementation of SEQR – a Usable Secure QR Code Scanner.
Proceedings of the 2026 CHI Conference on Human Factors in Computing Systems.
DOI: https://doi.org/10.1145/3772318.3793213

Araştırmada SEQR isimli güvenli QR kod tarayıcısı geliştirilmiştir. Çalışma, 2015–2025 dönemindeki QR oltalama literatüründen 96 yayını incelemiş ve 556 katılımcıyla kullanıcı çalışması gerçekleştirmiştir. Araştırmada SEQR kullanan grubun doğru yanıt oranı %93,35 olarak raporlanmıştır.

**Projeyle ilişkisi:** QR kod çözümleme sonrasında güvenlik değerlendirmesi yapılmasının ve kullanıcıya güvenli karar desteği sunulmasının önemini göstermektedir. Projemizde QR kodun çözümlenmesi ve URL analizine yönlendirilmesi bu genel yaklaşımla ilişkilidir.

### 6. Quishing Üzerine Sosyoteknik Literatür İncelemesi

**Filio-Aguilar, P.-D., Mil-Martínez, R. ve López-García, L. (2026).**
Journal of Cybersecurity and Privacy, 6(4), 134.
https://doi.org/10.3390/jcp6040134

Bu araştırmada QR kod tabanlı oltalama saldırıları teknik ve kullanıcı davranışı boyutlarıyla ele alınmıştır. Çalışmada 71 kayıttan seçilen 27 araştırma incelenmiştir. QR kodun hedef adresi tarama öncesinde gizlemesi, fiziksel veya dijital bağlama duyulan güvenin kötüye kullanılması ve kullanıcının başka bir cihaza yönlendirilmesi gibi riskler açıklanmıştır.

**Projeyle ilişkisi:** Quishing saldırılarının klasik URL oltalamasından farklı olarak QR kod üzerinden başladığını ve QR çözümleme aşamasının güvenlik zincirindeki önemini açıklamaktadır.

---

## 7. Genel Değerlendirme

İncelenen çalışmalar, QR kodların kötü amaçlı bağlantıları gizlemek için kullanılabildiğini ve URL yapısına dayalı özelliklerin makine öğrenmesiyle oltalama tespitinde değerlendirilebildiğini göstermektedir.

Bu proje, iki aşamayı bir araya getirmektedir:

1. QR kod görselinden kodlanmış içeriğin çözümlenmesi ve içeriğin türünün belirlenmesi.
2. İçerik bir URL ise URL'nin yapısal özelliklerinin çıkarılması ve makine öğrenmesiyle sınıflandırılmasına uygun veri hazırlanması.

Projenin veri hazırlama aşamasında LegitPhish ve OpenPhish kaynakları kullanılmıştır. URL kayıtları birleştirilmiş, temizlenmiş ve kayıtlı alan adına göre eğitim ve test kümelerine ayrılmıştır.

### Çalışmanın kapsamı ve sınırlılıkları

- QR dayanıklılık testleri üç sentetik örnek üzerinde gerçekleştirilmiştir; bu sonuçlar tüm gerçek dünya QR koşullarını temsil etmez.
- Ana veri setindeki kaynak etiketleri ekip tarafından bütün kayıtlar için bağımsız biçimde yeniden doğrulanmamıştır.
- URL tabanlı sınıflandırma, web sayfasının dinamik davranışını veya kullanıcı etkileşiminden sonra ortaya çıkan saldırıları tek başına değerlendirmez.
- Veri setindeki zararlı URL kayıtlarının tamamı yalnızca oltalama saldırısı olarak yorumlanmamalıdır.
- Model başarımı, kullanılacak algoritma ve değerlendirme sonuçlarıyla ayrıca raporlanmalıdır.

## Kaynakça

1. Krombholz, K. ve diğerleri (2015). https://doi.org/10.1109/ARES.2015.84
2. Şahingöz, Ö. K. ve diğerleri (2019). https://doi.org/10.1016/j.eswa.2018.09.029
3. Potpelwar, R. S. ve diğerleri (2025). https://doi.org/10.1016/j.dib.2025.111972
4. Kustiawan, Y. A. ve Ghauth, K. I. (2025). https://doi.org/10.1109/ACCESS.2025.3579223
5. Mossano, M. ve diğerleri (2026). https://doi.org/10.1145/3772318.3793213
6. Filio-Aguilar, P.-D., Mil-Martínez, R. ve López-García, L. (2026). https://doi.org/10.3390/jcp6040134


