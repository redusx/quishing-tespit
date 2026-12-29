# Quishing · V15 teknik raporu ve model kartı

Ömer · Öğrenci 2 · 12 Aralık 2026

**Kabul başarısız.** Çevrimdışı gösterim ve araştırma için kullanılabilir. Kullanıcıya güvenli onayı vermek, bağlantı açmak veya otomatik engellemek için uygun değildir.

## Araştırma sorusu

URL yoluna bağımlılık, yol dağılımlarına göre ağırlıklandırma ya da aynı eğitim adresinin yalnız ana makine adını gösterme yoluyla azaltılabilir mi? Seçim verisinde bu iki yaklaşım da en iyi temel modeli geçemedi. V15 yeni bir deney ve denetim paketidir. Seçilen model V14 ile aynı kararları üretiyor.

## Protokol

Önceki bölümlerin tamamı korundu. PhreshPhish ve Phish360 kaynaklarında 13.901 eğitim, 3.162 kalibrasyon ve 2.348 seçim satırı var. Ayrım yerel PSL ile kayıtlı alan adı düzeyinde. Koruma için ayrılan 24.000 eski LegitPhish kaydı eğitimde kullanılmadı. Model seçimi UCI, QR arşivi ve üç geçmiş test bölümünü okumadan puanlama öncesinde kilitlendi. Bu kümeler geçmiş çalışmalarda görüldüğü için sonuçlar geriye dönüktür.

Eğitimde yolu boş normal satırların oranı Phish360'ta 1.903/3.599, PhreshPhish'te 490/5.336. Oltalamada karşılıkları 215/2.276 ve 1.184/2.690. Kaynak değişince yol sinyalinin yönü de değişiyor.

Doğrusal SVM (C=2, tohum 42), URL metni ve harf/rakam biçim dizileri, TF-IDF 3–7 veya 2–5 karakter. Her temsil dört yöntemle eğitildi. Temel, kaynak × etiket × yol hücre frekansının ters kareköküyle ağırlıklandırma, yarım ağırlıkla 7.884 ek ana makine görünümü ve ikisinin birlikte kullanımı. Ek görünümler gerçek yeni örnek değildir. Aynı ana makinede çelişkili etiket olanlar görünüm üretiminden çıkarıldı. Dört ikili ortalamayla toplam 12 aday. Ayrı kalibrasyon bölümünde lojistik dönüşüm kullanıldı. Her iki seçim kaynağında en çok %2 yanlış alarm altında daha düşük olan kaynak yakalaması en yüksek aday seçildi.

| 3–7 karakter, seçim bölümü | Yakalama | Yanlış alarm |
|---|---:|---:|
| Temel | %74,06 | %1,88 |
| Ağırlıklı | %72,32 | %1,68 |
| Ek görünüm | %64,34 | %1,42 |
| Birlikte | %64,71 | %1,42 |

Seçilen wide_plain için eşik 0,9156577440852013. Tüm adaylar validation.csv içinde. Test sonrasında eşik değiştirilmedi. V14 ile puan farkı her üç tahmin dosyasında da sıfır. Farklı arşivler arasında ortak gruplar bulunduğundan tek genel başarı oranı hesaplanmadı.

## Sabit eşikle sonuçlar

| Kaynak | n | TP / FN / TN / FP | Yakalama | Yanlış alarm | Brier |
|---|---:|---|---:|---:|---:|
| V9 test |3.603|1328 / 568 / 1682 / 25|%70,04|%1,46|0,059|
| Phish360 |2.005|587 / 186 / 1212 / 20|%75,94|%1,62|0,063|
| Harici PhreshPhish |992|325 / 128 / 526 / 13|%71,74|%2,41|0,081|
| UCI |171.903|23646 / 36620 / 109253 / 2384|%39,24|%2,14|0,156|
| Mendeley üretilmiş QR |524|112 / 115 / 294 / 3|%49,34|%1,01|0,140|

Yakalama TP/(TP+FN), yanlış alarm FP/(FP+TN). Brier, skor ile ikili etiket arasındaki ortalama karesel hata. İlk üç kümenin alan adı düzeyinde 2.000 tekrarlı bootstrap belirsizliği uncertainty.csv içinde. PhreshPhish harici kümede %95 yakalamaya karşılık gelen en düşük gözlenen yanlış alarm %21,71. Eşik tek başına hedefleri karşılamıyor.

[UCI PhiUSIIL](https://archive.ics.uci.edu/dataset/967/phiusiil%26) etiketleri ters çevrildi. 235.795 kayıttan 61.790 geçmiş grup kesişimi, 58 çelişkili temsil satırı, 2.044 tekrar ayrıldı. Yolu boş 43.120 oltalamada 10.855 alarm var. Tüm normal örnekler de bu alt grupta. UCI kalibrasyon hatası (10 aralıklı ECE) 0,091. Skor saha olasılığı olarak yorumlanmamalı.

[Mendeley Data, Galadima 2025](https://doi.org/10.17632/cmhh7744sp.1) arşivindeki 1.000 görüntü çözüldü. 452 geçmiş grup çakışması, 22 desteklenmeyen ya da gruplanamayan kayıt ve iki tekrar ayrıldı. Zararlı sınıfı kötü amaçlı yazılımı da içeriyor. Bu oran özgün fiziksel QR oltalama başarısı sayılamaz. UCI ve Mendeley arasında 60 ortak grup ve 50 ortak temsil var. İki kaynak da eğitim gruplarından ayrı değerlendirildi.

## Regresyon, ek kanıt ve sınırlar

6.574 WWW çifti aynı girdiyi verdi. 6.600’er şema, UTM ve basit campaign/ref değişimi skoru değiştirmedi. Yol değişiminde 1.250 ve uzantı değişiminde 1.212 karar değişti. Hedef içerik de değişebileceğinden bu tek başına nedensel kanıt değildir. İki Adidas örneği yine alarm veriyor. Voultage eşik altında. Skechers kaynağı doğrulanmamış, DeFacto sentetik. Marka istisnası yok.

OpenPhish arşivindeki 300 kaydın ham özetini ve sıralanmış kopyasını doğruladık. 6.600 eski test URL’sinde eşleşme yok. Eşlenmiş RDAP yaşı da yok. RDAP katkısı ölçülemedi. Yeni saha aracı görüntü ve URL eşleşmesini, özetleri ve zaman sırasını denetler. Dört karar kuralını aynı kayıtlar üzerinde karşılaştırır. 24 saatlik kanıt penceresi ve 30 günden genç alan adı sinyali araştırma varsayımlarıdır. Yalnız yazılım senaryoları sınandı. Bunlar model paketinin kararını değiştirmez.

Kaynak etiketlerinde bağımsız insan doğrulaması, kampanya ayrımı ve model kilidinden sonra toplanmış gerçek ürün QR örnekleri eksik. Yeni çalışmada kısa bağlantılar ile yolu boş/dolu adreslerin iki sınıfta da temsil edilmesi ve bağımsız etiket kanıtı gerekir. Araştırma çıktıları otomatize edilmiştir. Üretime açma kararı verilmemiştir.
