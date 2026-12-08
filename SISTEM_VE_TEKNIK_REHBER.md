# Quishing Tespit Sistemi – Sıfırdan Herkes İçin Teknik Rehber ve Durum Raporu

**Proje Adı:** QR Kod Tabanlı Kimlik Avı (Quishing) Saldırılarının Makine Öğrenmesi ile Tespiti  
**Hazırlanma Amacı:** Teknik terimleri bilmeyen birinin bile sistemin tamamını, kullanılan teknolojileri, yapay zekâ modelinin nasıl eğitildiğini, başarısını ve proje hedeflerine ne kadar ulaşıldığını rahatça anlayabilmesi için hazırlanmış öğretici rehber.

---

## 1. Bu Proje Nedir? (En Basit Haliyle Büyük Resim)

Günlük hayatta kafelerde, otoparklarda, faturalarda veya e-postalarda **QR kod** okutuyoruz. Normal bir QR kodun içinde aslında düz bir yazı — çoğunlukla bir internet adresi (URL) — saklıdır. Telefon kamerası bu adresi okuduğunda genelde sizi doğrudan o siteye yönlendirir; ancak adresi önceden incelemez.

Saldırganlar bundan yararlanarak sahte banka, kargo veya e-Devlet giriş sayfalarına giden QR kodlar üretir. Buna **Quishing (QR Code + Phishing = QR Kod Tabanlı Kimlik Avı)** denir.

**Bu proje ne yapıyor?**  
Kullanıcının elindeki QR kodu **siteye hiç girmeden** güvenli bir şekilde okuyor, içindeki internet adresinin yazılış biçimine (uzunluğu, rakam oranı, şüpheli uzantılar vb.) bakıyor ve eğitilmiş bir **makine öğrenmesi modeline** sorarak şu kararı veriyor:
- **Normal görünüyor** (düşük risk),
- **Zararlı olabilir** (oltalama şüphesi),
- **Belirsiz** (şüphe sınırı arasında kalırsa).

---

## 2. Sistem Nasıl Çalışır? (Adım Adım Yolculuk)

Bir kullanıcı tarayıcıda ekranı açıp bir QR kod yüklediğinde saniyeler içinde arka planda şu adımlar gerçekleşir:

```mermaid
flowchart TD
    A["1. Kullanıcı QR görseli yükler,\nkamerayla tarar veya URL yazar"] --> B["2. Tarayıcı içindeki ZXing (WebAssembly)\nQR görselini okur (görsel sunucuya GİTMEZ)"]
    B --> C{"3. QR içindeki metin\nbir Web Adresi (URL) mi?"}
    C -- "Hayır (Wi-Fi, SMS, IBAN, Metin)" --> D["Modele gönderilmez.\nGenel güvenlik uyarısı gösterilir\n(Wi-Fi parolası gizlenir)"]
    C -- "Evet (http:// veya https://)" --> E["4. URL metni Backend (FastAPI)\nsunucusuna gönderilir"]
    E --> F["5. Sunucu URL'yi parçalar ve\n14 adet sayısal özellik çıkarır\n(Hedef siteye ASLA bağlanmaz)"]
    F --> G["6. Eğitilmiş Random Forest modeli\n0 ile 1 arasında risk olasılığı hesaplar"]
    G --> H["7. Sonuç, risk yüzdesi ve etkili özellikler\nkullanıcı ekranında gösterilir"]
```

### Bu Akışta Neden Güvenlik Açığı Olmaz?
1. **QR görseli bilgisayarınızdan/tarayıcıdan dışarı çıkmaz:** Görseli çözme işi sunucuda değil, doğrudan sizin tarayıcınızın içinde (`zxing-wasm` ile) yapılır.
2. **Zararlı siteye asla tıklanmaz ve bağlanılmaz:** Sistem sadece adresin *metnine* bakar. Örneğin `"https://giris.ornekbank-dogrula.xyz/hesap"` yazısına bakar ama o siteye hiçbir internet isteği göndermez. Bu nedenle virüs bulaşmaz, sahte sayfa açılmaz.
3. **Ekranda tıklanabilir link gösterilmez:** Sonuç ekranında adres sadece okunabilir/kopyalanabilir düz metin olarak gösterilir; yanlışlıkla tıklama riski yoktur.
4. **Sahte dosya koruması vardır:** Bir saldırgan zararlı bir `.exe` dosyasının adını `qr.png` yapıp yüklemeye çalışırsa, sistem dosyanın ilk baytlarına (**magic bytes**) bakarak bunun gerçek bir resim olmadığını yakalar ve reddeder.

---

## 3. Kullanılan Teknolojiler (Sade Anlatımla)

Sistem iki ana parçadan oluşur: Kullanıcının gördüğü ekran (**Frontend / Ön Yüz**) ve asıl hesaplamayı yapan mutfak (**Backend / Arka Uç**). Ek olarak veri hazırlama ve model eğitimi tarafı vardır.

### A. Ön Yüz (Frontend – Kullanıcının Gördüğü Web Sitesi)
Klasör: `frontend/`

| Teknoloji | Ne Demek / Ne İşe Yarar? |
|---|---|
| **React (v19)** | Modern web sitelerinin ekran parçalarını (butonlar, sonuç kartı, tablolar) düzenli ve hızlı şekilde oluşturmaya yarayan arayüz kütüphanesi. |
| **TypeScript** | JavaScript'in "hata yakalayan" gelişmiş hali. Kod yazarken yanlış türde veri kullanılırsa (örneğin sayı beklenen yere yazı gelirse) daha çalıştırmadan uyarır. |
| **Vite** | Yazılan arayüz kodlarını tarayıcının anlayacağı hızlı paketlere dönüştüren geliştirme ve derleme aracı. |
| **Tailwind CSS** | Sayfadaki renkleri, boşlukları, kart kenarlıklarını ve telefon/bilgisayar ekran uyumunu pratik sınıflarla tasarlamayı sağlayan stil aracı. |
| **zxing-wasm (WebAssembly)** | Normalde C++ dilinde yazılmış çok güçlü bir barkod/QR okuyucu olan ZXing motorunun, tarayıcı içinde çok hızlı çalışabilen **WebAssembly** sürümü. İnternet kesik olsa bile tarayıcı içinde QR çözebilir. |
| **tldts** | Bir internet adresinin ana alan adını bulur. Örneğin `giris.ornekbank.com.tr` içindeki asıl kayıtlı alan adının `ornekbank.com.tr` olduğunu anlar ve ekranda altını çizer. |
| **Recharts** | "Model Performansı" sayfasındaki sütun grafiklerini ve ROC eğrilerini çizen grafik kütüphanesi. |
| **Zod** | Sunucudan gelen cevabın sözleşmeye (beklenen JSON yapısına) uyup uymadığını kontrol eden güvenlik süzgeci. Bozuk veya eksik bir veri gelirse ekranda saçma sonuç göstermez. |
| **Vitest & Playwright** | Otomatik test araçları. **Vitest** küçük kod parçalarını saniyeler içinde test eder; **Playwright** ise gerçek bir Chrome tarayıcısını açıp sanki bir insanmış gibi masaüstü ve telefon (Pixel 7) boyutunda dosya yükleyip butonlara basarak sistemi test eder. |

### B. Arka Uç (Backend – Sunucu ve Model Motoru)
Klasör: `backend/`

| Teknoloji | Ne Demek / Ne İşe Yarar? |
|---|---|
| **Python (3.13)** | Veri bilimi ve yapay zekâ dünyasının ana programlama dili. |
| **FastAPI** | Python ile çok hızlı web servisleri (**API**) kurmaya yarayan çerçeve. Ön yüz ile yapay zekâ modeli arasındaki köprüdür. |
| **Uvicorn** | FastAPI sunucusunu ayağa kaldıran ve gelen istekleri karşılayan yüksek hızlı web sunucusu motoru. |
| **Pydantic** | Sunucuya gelen URL'nin ve sunucudan çıkacak cevabın kurallara (örneğin en fazla 2048 karakter, sadece `http`/`https`) uygun olup olmadığını denetleyen kütüphane. |
| **Joblib** | Eğitilmiş yapay zekâ modelini diske tek bir dosya (`model.joblib`) olarak kaydetmeye ve sunucu açılırken belleğe geri yüklemeye yarayan araç. |
| **tldextract** | Çevrimdışı (internete bağlanmadan) URL'deki alt alan adı, alan adı ve `.com.tr` gibi uzantıları doğru şekilde ayıran Python kütüphanesi. |

### C. Veri Hazırlama ve Yapay Zekâ Katmanı
Klasörler: `quishing-projesi/` ve `Ogrenci3_Teslim_V2/`

| Teknoloji | Ne Demek / Ne İşe Yarar? |
|---|---|
| **pandas & numpy** | Yüz binlerce satırlık CSV veri tablolarını Excel gibi ama yüzlerce kat daha hızlı işleyen veri analizi kütüphaneleri. |
| **scikit-learn (1.6.1)** | Makine öğrenmesi modelleri kurmak, veriyi bölmek (`GroupShuffleSplit`) ve başarı ölçmek için kullanılan temel yapay zekâ kütüphanesi. |
| **XGBoost** | Karar ağaçlarını birbirinin hatasını düzeltecek şekilde art arda eğiten, tablo verilerinde çok yüksek başarı veren popüler makine öğrenmesi kütüphanesi. |
| **OpenCV & zxing-cpp** | Python tarafında QR görsellerini okumak, bulanık veya eğik QR'ları gri tona çevirip büyütüp netleştirerek test etmek için kullanılan görüntü işleme araçları. |

---

## 4. Veri Seti: Yapay Zekâ Neyi Görerek Öğrendi?

Bir yapay zekâ modelinin iyi karar verebilmesi için hem çok sayıda **"Normal (Zararsız)"** hem de çok sayıda **"Oltalama (Zararlı)"** örnek görmesi gerekir.

### Kullanılan Kaynaklar
Projede ana eğitim ve test verisi iki kaynaktan birleştirilerek hazırlanmıştır:
1. **LegitPhish (Akademik Veri Seti – 2025):** Orijinalinde 101.219 URL içerir. Tekrarlayan kayıtlar, etiketi eksik olanlar ve bozuk adresler temizlendikten sonra **100.861 kayıt** projeye alınmıştır. *(Not: Orijinal yayında `0=Phishing, 1=Legitimate` iken projede kafa karışıklığını önlemek için `0=Normal, 1=Oltalama` olarak dönüştürülmüştür.)*
2. **OpenPhish (Güncel Tehdit Beslemesi):** Gerçek oltalama bağlantıları yayınlayan bir tehdit istihbaratı kaynağıdır. Buradan **300 adet** oltalama adresi alınmıştır.

**Toplam Ana Veri Seti (`ana_veri_seti.csv`):**
- **Toplam kayıt:** 101.161 URL
- **Normal (0):** 37.380 kayıt (%36,95)
- **Oltalama (1):** 63.781 kayıt (%63,05)

### Neden USOM ve Tranco Eğitim Setine Katılmadı?
Depoda günlük toplanan **477.784 adet USOM** (Ulusal Siber Olaylara Müdahale Merkezi) kaydı ve **10.000 adet Tranco** popüler alan adı da vardır. Ancak:
- USOM listesinde oltalama dışında zararlı yazılım veya farklı engelli adresler de karışık bulunur ve saldırı türü her kayıt için tek tek doğrulanmamıştır.
- Tranco listesi popüler siteleri sıralar ama listedeki her sitenin %100 güvenli olduğu garanti değildir.
Bu yüzden ekip çok doğru bir bilimsel karar vererek bu iki kaynağı **ana eğitime karıştırmamış**, ayrı inceleme ve Türkiye odaklı analiz havuzu olarak tutmuştur.

### "Veri Sızıntısı" Nedir ve Nasıl Önlendi?
Bir öğrencinin sınavda ezber yapmasını istemiyorsak, sınav sorularını çalışma sorularından ayırırız. Yapay zekâda da veri ikiye bölünür: **Eğitim Kümesi** (ders çalışma) ve **Test Kümesi** (sınav).

Ancak URL verisinde gizli bir tuzak vardır: Aynı zararlı web sitesinin iki farklı sayfası (`ornek-banka.xyz/sayfa1` ve `ornek-banka.xyz/sayfa2`) biri eğitimde diğeri testte olursa, model aslında siteyi ezberlediği için sınavda hile yapmış gibi yüksek puan alır. Buna **Veri Sızıntısı (Data Leakage)** denir.

Bunu önlemek için `GroupShuffleSplit` yöntemi kullanılmıştır: Aynı **kayıtlı alan adı** (`kayitli_alan_adi`) tamamen ya eğitim kümesine ya da test kümesine konmuştur.
- **Eğitim Kümesi:** 78.949 URL (50.332 benzersiz alan adı)
- **Test Kümesi:** 22.212 URL (12.583 benzersiz alan adı)
- **İki kümede ortak alan adı sayısı:** **0** (Sıfır veri sızıntısı!)

---

## 5. Model Bir URL'ye Bakınca Neyi Ölçüyor? (14 Özellik)

Bilgisayarlar kelimeleri doğrudan anlamaz; önce her URL adresini **14 adet sayıya** dönüştürmek gerekir. Örneğin `https://giris.ornekbank-dogrula.xyz/hesap?id=8f3a` adresi geldiğinde sistem şu 14 ölçümü yapar:

| # | Özellik Adı | Ekrandaki Türkçe Adı | Basit Anlamı (Neden Önemli?) |
|---|---|---|---|
| 1 | `url_length` | URL uzunluğu | Adresteki toplam karakter sayısı. Oltalama adresleri genelde gizlenmek için çok uzun olur. |
| 2 | `has_ip_address` | IP adresi içeriyor | Alan adı yerine `192.168.1.5` gibi doğrudan IP numarası kullanılmış mı? (1 = Evet, 0 = Hayır). |
| 3 | `dot_count` | Nokta sayısı | Sunucu adında kaç tane `.` var? Çok fazla nokta sahte alt alan adlarına işaret edebilir. |
| 4 | `url_entropy` | URL entropisi | Adresteki harf ve sayıların **rastgelelik / karmaşıklık derecesi**. Rastgele üretilmiş garip URL'lerde entropi yükselir. |
| 5 | `token_count` | Token sayısı | URL noktalama işaretlerinden bölündüğünde ortaya çıkan parça (kelime) sayısı. |
| 6 | `subdomain_count` | Alt alan adı sayısı | Örneğin `giris.guvenli.banka.xyz` adresinde ana alan adından önceki alt alan sayısı. |
| 7 | `query_param_count` | Sorgu parametresi sayısı | `?id=8f3a&token=12` gibi `?` işaretinden sonraki veri parametrelerinin sayısı. |
| 8 | `tld_length` | Uzantı (TLD) uzunluğu | `.com` (3), `.tr` veya `.online` (6) gibi son ekin uzunluğu. |
| 9 | `path_length` | Yol uzunluğu | Alan adından sonraki `/hesap/giris/...` kısmının karakter uzunluğu. |
| 10 | `has_hyphen_in_domain` | Alan adında tire (`-`) | Saldırganlar `garanti-giris.xyz` gibi taklit alan adlarında sıkça tire (`-`) kullanır. |
| 11 | `number_of_digits` | Rakam sayısı | URL içinde toplam kaç tane `0-9` rakamı geçiyor? |
| 12 | `suspicious_file_extension` | Şüpheli dosya uzantısı | Yol `.exe`, `.bat`, `.js`, `.zip` gibi zararlı olabilecek bir dosya uzantısıyla mı bitiyor? |
| 13 | `domain_name_length` | Alan adı uzunluğu | Ana alan adının (`kayitli_alan_adi`) karakter uzunluğu. |
| 14 | `percentage_numeric_chars` | Sayısal karakter oranı (%) | URL'nin yüzde kaçı rakamlardan oluşuyor? |

### Çok Önemli Bir Mühendislik Kararı: `https_flag` Neden Çıkarıldı?
Veri setinde aslında 15. bir özellik daha vardı: `https_flag` (Adres `https://` ile mi başlıyor?). Ancak yapılan Keşifsel Veri Analizinde (EDA) şaşırtıcı bir durum fark edildi:
- Veri setindeki **Normal** sitelerin **%100'ü** HTTPS kullanıyorken,
- **Oltalama** sitelerinin yalnızca **%5,5'i** HTTPS kullanıyordu.

Eğer bu özellik modele verilseydi, model diğer hiçbir şeye bakmadan *"HTTPS yoksa kesin zararlıdır, varsa kesin güvenlidir"* gibi tehlikeli bir kolaycılığa kaçacaktı. Oysa günümüzde saldırganların çoğu da ücretsiz HTTPS sertifikası almaktadır. Bu yüzden `https_flag` bilinçli olarak modelden **çıkarılmış** ve model kalan **14 özellik** ile eğitilmiştir (Deney B).

---

## 6. Kullanılan Algoritmalar Nasıl Çalışır?

Projede üç farklı makine öğrenmesi algoritması karşılaştırılmaktadır. Bunları günlük hayattan benzetmelerle anlayalım:

### 1. Logistic Regression (Lojistik Regresyon) – *"Ağırlıklı Terazi"*
Her özelliğe bir puan ağırlığı verir. Örneğin *"Rakam sayısı çoksa +3 risk puanı, uzun alan adıysa +2 risk puanı"* gibi her özelliği toplar ve sonucu %0 ile %100 arasında bir olasılığa çevirir. Basit, hızlı ve anlaşılırdır; ancak karmaşık kuralları (örneğin *"hem tire var hem de yol uzunsa risk çok artar"* gibi kombinasyonları) yakalamakta zorlanır.

### 2. Random Forest (Rastgele Orman) – *"150 Uzmanlık Jürisi" (Seçilen Ana Model)*
Tek bir karar ağacı yerine birbirinden farklı **150 adet karar ağacı** eğitilir. Her ağaç verinin farklı bir alt kümesine ve farklı özellik kombinasyonlarına bakarak karar verir. Yeni bir URL geldiğinde **150 ağacın hepsi oy kullanır**. Örneğin 122 ağaç "Zararlı", 28 ağaç "Normal" derse, model `122 / 150 = 0,813 (%81,3)` zararlı olasılığı üretir. %50 (`0,5`) eşiğinin üstünde olduğu için sonuç **"Zararlı olabilir"** çıkar.  
- Ezberlemeye (overfitting) karşı dayanıklıdır ve bu projede hem en yüksek F1 skoruna hem de en az kaçırılan saldırıya ulaşan **ana model** olarak seçilip sisteme entegre edilmiştir.

### 3. XGBoost (Extreme Gradient Boosting) – *"Hatasından Ders Alan Takım"*
Burada da yüzlerce karar ağacı vardır ama Random Forest'tan farklı olarak ağaçlar birbirinden bağımsız değil, **sırayla** çalışır. İlk ağaç bir hata yaptığında, ikinci ağaç özellikle o hatayı düzeltmeye odaklanır; üçüncü ağaç ikincinin hatalarını düzeltir. Tablo halindeki verilerde dünyanın en başarılı algoritmalarından biridir.

---

## 7. Başarı Ölçütleri (Metrikler) ve Gerçek Test Sonuçları

Bir modelin sadece **"Doğruluk (%)"** oranına bakmak yanıltıcı olabilir. Örneğin 100 sitenin 99'u zararlıysa, her şeye "zararlı" diyen tembel bir model bile %99 doğru çıkar. Bu yüzden güvenlik projelerinde şu ölçütler birlikte incelenir:

- **Doğruluk (Accuracy):** Tüm tahminlerin yüzde kaçı doğru?
- **Kesinlik (Precision):** Modelin *"Bu zararlı!"* dediklerinin gerçekten yüzde kaçı zararlı? (Yüksek olması yanlış alarmların az olduğunu gösterir.)
- **Duyarlılık (Recall):** Gerçekten zararlı olan saldırıların yüzde kaçını yakalayabildi? (Güvenlikte en kritik ölçütlerden biridir; düşükse saldırı kaçıyor demektir.)
- **F1 Skoru:** Kesinlik ve Duyarlılığın dengeli ortalamasıdır. İkisinin de aynı anda yüksek olmasını ölçer.
- **Yanlış Alarm Oranı (FPR – False Positive Rate):** Normal (temiz) bir siteye yanlışlıkla *"Zararlı"* deme oranı. Çok yüksek olursa kullanıcılar sisteme güvenini kaybeder.
- **ROC-AUC:** Modelin normal ve zararlı adresleri birbirinden ayırt etme gücünü 0 ile 1 arasında özetler (1,00 mükemmel ayırım demektir).

### Karmaşıklık Matrisi (Confusion Matrix) Nedir?
Modelin **22.212 adet test URL'si** üzerinde yaptığı tahminleri 4 kutuya ayıran tablodur:
- **TN (Doğru Normal):** Gerçekte normaldi, model de normal dedi.
- **FP (Yanlış Alarm):** Gerçekte normaldi, ama model yanlışlıkla zararlı dedi.
- **FN (Kaçırılan Saldırı):** Gerçekte zararlıydı, ama model normal sanıp kaçırdı *(En tehlikeli hata!)*.
- **TP (Yakalanan Saldırı):** Gerçekte zararlıydı, model de başarıyla yakaladı.

### Projedeki 3 Modelin Karşılaştırmalı Test Sonuçları (`test_verisi.csv` – 22.212 URL)

*(Random Forest teslim edilen ana `optimize_model.joblib` modelidir; Logistic Regression ve XGBoost aynı 78.949 eğitim / 22.212 test verisi ve aynı 14 özellik üzerinde karşılaştırma amacıyla eğitilip ölçülmüştür.)*

| Model | Doğruluk | Kesinlik | Duyarlılık | F1 Skoru | Yanlış Alarm (FPR) | ROC-AUC | Doğru Normal (TN) | Yanlış Alarm (FP) | Kaçırılan (FN) | Yakalanan (TP) |
|---|---|---|---|---|---|---|---|---|---|---|
| **Logistic Regression** | %98,81 | %99,77 | %98,43 | %99,10 | %0,44 | 0,9991 | 7.402 | 33 | 232 | 14.545 |
| **Random Forest (Ana Model)** | **%99,84** | %99,81 | **%99,95** | **%99,88** | %0,38 | 0,9998 | 7.407 | **28** | **7** | **14.770** |
| **XGBoost** | %99,80 | **%99,82** | %99,89 | %99,85 | **%0,36** | **1,0000** | 7.408 | 27 | 17 | 14.760 |

**Bu tablo ne anlatıyor?**
- **Random Forest** 22.212 test adresinden **22.177 tanesini doğru** bilmiştir. 14.777 gerçek oltalama adresinden yalnızca **7 tanesini kaçırmış**, 7.435 normal adresin ise yalnızca **28 tanesine** yanlış alarm vermiştir.
- **Logistic Regression** doğrusal bir model olduğu için 232 saldırıyı kaçırmış, ağaç tabanlı modeller (Random Forest ve XGBoost) çok daha yüksek başarı göstermiştir.

### Çok Önemli Bilimsel Dürüstlük Notu (Sunumda Bilmeniz Gereken Kısıt!)
> **Neden skorlar %99,84 gibi çok yüksek çıktı? Gerçek hayatta da her zaman %99,84 mü olur?**  
> **Hayır.** Bunun nedeni eğitim ve test verisinin büyük çoğunluğunun (%99,7'sinin) aynı akademik veri setinden (**LegitPhish**) gelmesidir. Keşifsel Veri Analizinde (`EDA_RAPORU.md`) görüldüğü üzere:
> - `LegitPhish` içindeki normal adreslerin çoğu ana sayfa şeklindedir (ör. `https://www.ornek.com`, ortalama yol uzunluğu `0,35` karakter, ortalama rakam sayısı `0,07`).
> - Oltalama adreslerinin ise yolları uzun (`12,7` karakter) ve rakamları boldur (`13,5` rakam).
> - Bu yüzden model, `https://www.google.com` gibi ana sayfa adreslerini %0 riskle **Normal** bulurken; `https://ornek.com.tr/menu` gibi normal ama `www.` içermeyen ve `/menu` yolu bulunan kısa bir adrese `LegitPhish` alışkanlığından dolayı yüksek risk verebilmektedir.
> - Ayrıca test setinde güncel gerçek dünya oltalama örneği (**OpenPhish**) yalnızca **29 kayıt** ile temsil edilmektedir.  
> Bu durumu bilmek ve bitirme raporunda/sunumda **açıkça sınırlılık olarak belirtmek** akademik dürüstlük açısından büyük artı puan kazandırır.

---

## 8. Proje Hedeflerine Ne Kadar Ulaşıldı?

Bitirme projesi planındaki hedeflere göre güncel durum özeti:

| Hedeflenen Çıktı | Durum | Detaylı Açıklama |
|---|---|---|
| **1. QR Çözümleme ve URL Ayrıştırma Hattı** | **Tamamlandı (%100)** | Hem Python tarafında (`zxing-cpp` + OpenCV, 15/15 sentetik dayanıklılık testi) hem tarayıcı tarafında (`zxing-wasm`, dosya imza kontrolü, kamera, pano yapıştırma, çoklu QR ve 11 içerik türü) eksiksiz çalışıyor. |
| **2. Veri Seti Toplama, Temizleme ve EDA** | **Tamamlandı (%100)** | 478K+ ham kayıt, GitHub Actions günlük toplama, 101.161 kayıtlık temizlenmiş ana set, sıfır alan adı sızıntılı eğitim/test bölmesi, EDA, Veri Kartı ve Türkiye/USOM denetimleri hazır. |
| **3. ML Modeli ve Karşılaştırmalı Deneyler** | **Tamamlandı (%95)** | 14 özellikli Random Forest modeli (`optimize_model.joblib`) ve 3 algoritmanın (LR, RF, XGBoost) aynı test kümesindeki gerçek karşılaştırma sonuçları (`experiment_results.json`) üretildi. *(Eksik: Öğrenci 2'nin model seçiminde denediği hiperparametre arama/Optuna geçmişi betikleri depoya eklenmemiş; bağımsız canlı QR veri seti henüz yok.)* |
| **4. Web Arayüzü ve Tam Entegrasyon** | **Tamamlandı (%100)** | React arayüzü, FastAPI sunucusu, gerçek model entegrasyonu ve gerçek deney metrikleri sayfası uçtan uca bağlandı. Backend testleri (**41/41**), Frontend birim testleri (**104/104**), tip kontrolü (**0 hata**), üretim derlemesi ve Playwright tarayıcı testleri (**25/25** aktif test) geçti. |
| **5. Kullanıcı Denemeleri, Final Rapor, Poster, Sunum ve TÜBİTAK 2209-A** | **Kısmen Hazır (%60)** | Literatür incelemesi, veri hazırlama PDF'leri, teknik mimari raporu ([PROJE_RAPORU.md](PROJE_RAPORU.md)) ve 20 maddelik manuel test listesi ([TEST_SENARYOLARI.md](docs/TEST_SENARYOLARI.md)) hazır. **Kalan işler:** Gerçek kişilerle/telefon kamerasıyla 20 manuel testin uygulanıp kaydedilmesi, final bitirme tezi/poster/sunum dosyalarının derlenmesi ve TÜBİTAK 2209-A başvuru formunun doldurulması. |

### Kalan Eksikler Özeti (Teslim Öncesi Yapılacaklar)
1. **Canlı / Bağımsız Doğrulama:** Gerçek QR fotoğrafları ve güncel gerçek dünya URL'leri (ör. doğrulanmış `.tr` örnekleri) ile ek bir küçük bağımsız test yapılıp modelin yanlılık sınırları rapora yazılmalı.
2. **Kullanıcı Denemeleri:** `docs/TEST_SENARYOLARI.md` içindeki M1–M20 manuel testleri gerçek cihazlarla denenip kutucuklar işaretlenmeli (insan katılımlı anket/deney yapılacaksa etik kurul gereksinimi kontrol edilmeli).
3. **Depo Temizliği (İsteğe Bağlı):** `quishing-projesi/quishing-projesi/` içindeki eski yedek dosyalar (`*_yedek.py`, `.zip`) final teslim öncesi arşivlenip sadeleştirilebilir.
4. **Final Sunum & TÜBİTAK 2209-A Metni:** Eldeki teknik belgeler ve `Model Performansı` ekranındaki gerçek grafikler kullanılarak final sunum ve TÜBİTAK formu hazırlanmalı.

---

## 9. Teknik Terimler Sözlüğü (Hızlı Başvuru)

- **API (Application Programming Interface):** İki yazılımın (bu projede web ekranı ile Python sunucusunun) birbiriyle konuşma kuralları.
- **Backend (Arka Uç):** Kullanıcının görmediği, sunucuda çalışan, veriyi işleyen ve yapay zekâ modelini çalıştıran kısım (`backend/`).
- **Frontend (Ön Yüz):** Kullanıcının tarayıcıda gördüğü, tıkladığı, görsel yüklediği ekran kısmı (`frontend/`).
- **JSON:** Yazılımlar arasında veri taşırken kullanılan, süslü parantezli (`{"prediction": "malicious"}`) okunaklı metin formatı.
- **Joblib (`.joblib`):** Python'da eğitilmiş bir yapay zekâ modelini dondurup dosya olarak saklama biçimi.
- **Magic Bytes (Dosya İmzası):** Bir dosyanın uzantısına (`.png`) değil, içindeki ilk gizli ham verilere bakarak gerçekten PNG resmi olup olmadığını anlama yöntemi.
- **Overfitting (Ezberleme):** Modelin eğitim sorularını birebir ezberleyip gerçek hayattaki yeni sorularda başarısız olması durumu.
- **Threshold (Karar Eşiği):** Modelin ürettiği %0–%100 arası risk puanında hangi noktadan sonra "Zararlı" deneceğini belirleyen sınır (bu projede `0,5` yani **%50**).
- **URL Normalizasyonu:** `hxxps://ORNEK[.]com` veya `www.ornek.com` gibi farklı şekillerde yazılmış adresleri standart `http://ornek.com` biçimine çevirme işlemi.
- **Venv (Sanal Ortam):** Projeye özel kütüphanelerin (`fastapi`, `scikit-learn` vb.) bilgisayarın diğer programlarıyla çakışmaması için oluşturulan izole Python klasörü (`backend/.venv`).
- **WebAssembly (`.wasm`):** C/C++ gibi yüksek performanslı dillerle yazılmış programların (bu projede ZXing QR okuyucunun) doğrudan internet tarayıcısı içinde çalışmasını sağlayan teknoloji.
- **XSS (Cross-Site Scripting):** Kötü niyetli bir metnin web sayfasında kod gibi çalışıp zarar vermesi saldırısı. Sistem tüm metinleri düz yazı olarak bastığı için bu açığa karşı korumalıdır.
