# Quishing Tespit Sistemi – Sıfırdan Herkes İçin Teknik Rehber ve Durum Raporu

**Proje Adı:** QR Kod Tabanlı Kimlik Avı (Quishing) Saldırılarının Makine Öğrenmesi ile Tespiti  
**Hazırlanma Amacı:** Teknik terimleri bilmeyen birinin bile sistemin tamamını, kullanılan teknolojileri, yapay zekâ modelinin nasıl eğitildiğini, başarısını ve proje hedeflerine ne kadar ulaşıldığını rahatça anlayabilmesi için hazırlanmış öğretici rehber.  
**Son güncelleme:** 28 Aralık 2026 · **Çalışan model:** V15 (karakter TF-IDF + doğrusal SVM, kalibre)

> Bu rehberin önceki sürümü ilk modelimiz V2'yi (Random Forest, %99,84) anlatıyordu. O modelin neden bırakıldığı
> 6. bölümde.

---

## 1. Bu Proje Nedir? (En Basit Haliyle Büyük Resim)

Günlük hayatta kafelerde, otoparklarda, faturalarda veya e-postalarda **QR kod** okutuyoruz. Normal bir QR kodun içinde aslında düz bir yazı — çoğunlukla bir internet adresi (URL) — saklıdır. Telefon kamerası bu adresi okuduğunda genelde sizi doğrudan o siteye yönlendirir; ancak adresi önceden incelemez.

Saldırganlar bundan yararlanarak sahte banka, kargo veya e-Devlet giriş sayfalarına giden QR kodlar üretir. Buna **Quishing (QR Code + Phishing = QR Kod Tabanlı Kimlik Avı)** denir.

**Bu proje ne yapıyor?**  
Kullanıcının elindeki QR kodu **siteye hiç girmeden** güvenli bir şekilde okuyor, içindeki internet adresinin yazılışına (hangi harf parçalarından oluştuğuna ve nasıl göründüğüne) bakıyor ve eğitilmiş bir **makine öğrenmesi modeline** sorarak şu kararı veriyor:
- **Normal görünüyor:** belirgin bir risk bulunmadı ("güvenli" demek değildir),
- **Şüpheli:** risk var ama model emin değil,
- **Zararlı olabilir:** oltalama olasılığı yüksek.

---

## 2. Sistem Nasıl Çalışır? (Adım Adım Yolculuk)

Bir kullanıcı tarayıcıda ekranı açıp bir QR kod yüklediğinde saniyeler içinde arka planda şu adımlar gerçekleşir:

```mermaid
flowchart TD
    A["1. Kullanıcı QR görseli yükler,\nkamerayla tarar veya URL yazar"] --> B["2. Tarayıcı içindeki ZXing (WebAssembly)\nQR görselini okur (görsel sunucuya GİTMEZ)"]
    B --> C{"3. QR içindeki metin\nbir Web Adresi (URL) mi?"}
    C -- "Hayır (Wi-Fi, SMS, IBAN, Metin)" --> D["Modele gönderilmez.\nGenel güvenlik uyarısı gösterilir\n(Wi-Fi parolası gizlenir)"]
    C -- "Evet (http:// veya https://)" --> E["4. URL metni Backend (FastAPI)\nsunucusuna gönderilir"]
    E --> F["5. Sunucu URL'yi sadeleştirir\n(https, www ve reklam etiketleri atılır)\n(Hedef siteye ASLA bağlanmaz)"]
    F --> G["6. V15 modeli harf parçalarını puanlar\n0 ile 1 arasında risk puanı üretir"]
    G --> H["7. Üç banttan biri seçilir:\nnormal, şüpheli ya da zararlı"]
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
| **scikit-learn (1.6.1)** | V15 modelinin motoru: TF-IDF, doğrusal SVM ve kalibrasyon bu kütüphaneyle yapılır. Sürüm sabittir, çünkü model bu sürümle kaydedildi. |
| **SHA-256 kilidi (`lock.json`)** | Model dosyasının parmak izi. Dosya değişmiş ya da bozulmuşsa sunucu modeli yüklemez. |

### C. Veri Hazırlama ve Yapay Zekâ Katmanı
Klasörler: `quishing-projesi/` (veri), `quishingv15/` (çalışan modelin teslim paketi), `backend/scripts/` (ölçüm ve kıyas betikleri)

| Teknoloji | Ne Demek / Ne İşe Yarar? |
|---|---|
| **pandas & numpy** | Yüz binlerce satırlık CSV veri tablolarını Excel gibi ama yüzlerce kat daha hızlı işleyen veri analizi kütüphaneleri. |
| **scikit-learn (1.6.1)** | Model eğitmek, veriyi bölmek ve başarı ölçmek için kullanılan temel yapay zekâ kütüphanesi. |
| **tldextract** | URL'deki alt alan adı, alan adı ve `.com.tr` gibi uzantıları internete bağlanmadan ayırır. Aynı sitenin hem eğitime hem teste düşmemesi için gereklidir. |
| **XGBoost** | Karar ağaçlarını birbirinin hatasını düzeltecek şekilde art arda eğiten, tablo verilerinde güçlü bir kütüphane. Çalışan modelde yok; literatür kıyasında denendi, V16'da birleştirici olarak planlanıyor. |
| **OpenCV & zxing-cpp** | Python tarafında QR görsellerini okumak, bulanık veya eğik QR'ları gri tona çevirip büyütüp netleştirerek test etmek için kullanılan görüntü işleme araçları. |

---

## 4. Veri Seti: Yapay Zekâ Neyi Görerek Öğrendi?

Bir modelin iyi karar verebilmesi için hem çok sayıda **normal** hem de çok sayıda **oltalama** örneği görmesi gerekir.

### Çalışan modelin (V15) verisi
V15 iki açık kaynakla eğitildi: **PhreshPhish** ve **Phish360**. Veri dört parçaya ayrıldı:

| Parça | Adres sayısı | Görevi | Benzetme |
|---|---:|---|---|
| Eğitim | 13.901 | Model ağırlıklarını buradan öğrenir | Ders kitabı |
| Kalibrasyon | 3.162 | Ham puanı 0–1 arası riske çeviren eğri ayarlanır | Not çevirme cetveli |
| Seçim | 2.348 | 12 aday model ve karar eşiği burada kıyaslanır | Deneme sınavı |
| İç test | 3.603 | Sonuç burada ölçülür, eşik buna bakılarak değiştirilmez | Asıl sınav |

*Eksik: V15'in eğitim kodu ve eğitim verisi henüz depoda değil; model tek komutla yeniden üretilemiyor.*

### Projenin ilk veri seti (V2 dönemi)
Öğrenci 1'in hazırladığı ana set iki kaynaktan oluşur:
1. **LegitPhish (akademik veri seti, 2025):** 101.219 adresin temizlikten sonra kalan **100.861** kaydı.
2. **OpenPhish (tehdit beslemesi):** **300** oltalama adresi.

Toplam **101.161** adres: 37.380 normal (%36,95), 63.781 oltalama (%63,05). Bu set V2'nin eğitiminde kullanıldı.
V15'in eğitiminde yoktur, çünkü içinde 6. bölümde anlatılan **kısayol** vardı.

### Neden USOM ve Tranco Eğitim Setine Katılmadı?
Depoda **477.784 USOM** kaydı ve **10.000 Tranco** popüler alan adı da var. Ancak USOM listesinde oltalama dışında zararlı
yazılım adresleri de karışıktır ve saldırı türü tek tek doğrulanmamıştır. Tranco ise popülerliği sıralar, güvenliği
garanti etmez. Bu yüzden ikisi de eğitim etiketi olarak kullanılmadı. Tranco sıralaması V16'da bir ipucu olarak kullanılacak.

### "Veri Sızıntısı" Nedir ve Nasıl Önlendi?
Aynı sitenin iki sayfası (`ornek-banka.xyz/sayfa1` ve `ornek-banka.xyz/sayfa2`) biri eğitimde, diğeri testte olursa model
siteyi ezberlediği için sınavda hile yapmış gibi yüksek puan alır. Buna **veri sızıntısı** denir.

Bunu önlemek için veri **kayıtlı alan adına göre** bölündü: bir sitenin bütün sayfaları ya eğitimdedir ya testte. İlk veri
setinde de aynı kural uygulandı (78.949 eğitim, 22.212 test, ortak alan adı 0).

---

## 5. Model Bir URL'ye Bakınca Ne Görüyor?

V15 uzunluk ya da rakam sayısı gibi ölçümler yapmaz. Adresi **harf parçalarına** böler ve her parçaya öğrendiği puanı verir.

| Adım | Ne yapılır | Örnek |
|---|---|---|
| 1. Sadeleştir | `https://`, `www.` ve `utm_…` reklam etiketleri atılır | `https://www.ornek.com.tr/Menu/?utm_source=afis&masa=12` → `ornek.com.tr /Menu ?masa=12` |
| 2. Şeklini çıkar | Küçük harf `a`, büyük harf `A`, rakam `0` olur | `aaaaa.aaa.aa /Aaaa ?aaaa=00` |
| 3. Parçala | 3 ile 7 karakterlik pencereler kaydırılır (n-gram); en sık 200.000 parça tutulur | `paypa1` → `pay`, `ayp`, `ypa`, `pa1` … |
| 4. Tart | TF-IDF nadir parçayı öne çıkarır, doğrusal SVM her parçayı artı ya da eksi puanlar | `dhl` +1,29 · `.top` +1,10 · `.gov` −1,13 · `.edu` −0,83 |
| 5. Çevir | Toplam puan kalibrasyonla 0–1 arası riske çevrilir | `https://www.turkiye.gov.tr/` → 0,001 |

**Karar bantları**

| Risk puanı | Karar | Neden bu sınır? |
|---|---|---|
| 0,916 ve üstü | Zararlı olabilir | Seçim verisinde, her iki kaynakta da en çok %2 yanlış alarm şartıyla seçildi |
| 0,66 – 0,916 | Şüpheli | Trad & Chehab ile PhiUSIIL'in normal adreslerinde en çok %10 uyarı verecek en düşük değer; Hyphen testine bakılmadı |
| 0,66'nın altı | Normal görünüyor | Belirgin risk bulunmadı; garanti değildir |

**Ters bölü kuralı:** `http://paypal.com\login` gibi adreslerde tarayıcı `\` işaretini `/` gibi açar. Bu bir gizleme
yöntemidir; böyle adresler en az "şüpheli" sayılır.

### Çok Önemli Bir Mühendislik Kararı: `https` ve `www` Neden Atıldı?
İlk veri setinde normal adreslerin %100'ü `https` kullanıyor ve %99'u `www` ile başlıyordu; oltalamada bu oranlar %6,6 ve
%1,1'di. Bu bilgi modele verilirse model oltalamayı değil, bu tesadüfü öğrenir. Gerçekte saldırganlar da ücretsiz `https`
alabilir. Bu yüzden V15 bu bilgileri hiç görmez: `www` eklemek ya da çıkarmak puanı değiştirmez (6.574 çiftle denendi).

---

## 6. Hangi Modeller Denendi, Neden V15?

| Sürüm | Yöntem | Ne oldu? |
|---|---|---|
| **V2** | Random Forest (150 karar ağacı), 14 sayısal özellik | Kendi testinde %99,84. Gerçekte, adresinde `/tr/` gibi yol olan normal sitelere zararlı dedi |
| **V8** | TF-IDF + lojistik regresyon | `www` ile başlamayan adresleri zararlı saydı; 5 gerçek QR'ın 4'ünde yanlış alarm |
| **V11 – V14** | Ara sürümler | Aynı iç testte yakalama %41,7'den %70,0'a çıktı |
| **V15** | Karakter TF-IDF + doğrusal SVM + kalibrasyon | **Çalışan model.** V14 ile aynı kararları verir; üstüne geniş bir denetim eklendi |

### %99,84 neden iyi haber değildi?
İlk veri setinde normal adresler popüler site listesinden (`https://www.marka.com`), zararlılar tehdit listelerinden
(`http://kotu.site/giris/x.php`) gelmişti. Yalnızca "başında `www` var mı?" sorusu iki sınıfı neredeyse kusursuz ayırıyordu
(AUC 0,990). Test verisi de aynı kaynaktan geldiği için sınavda fark edilmedi. Buna **kısayol öğrenme** denir: sınava
çalışmak yerine cevap anahtarının şeklini ezberleyen öğrenci gibi. Denetim betiği: `backend/scripts/kisayol_denetimi.py`.

### Algoritmalar günlük hayattan benzetmelerle
- **Lojistik regresyon, "ağırlıklı terazi":** Her ipucuna bir ağırlık verir, toplar, olasılığa çevirir.
- **Random Forest, "150 kişilik jüri":** Birbirinden farklı karar ağaçları oy kullanır.
- **XGBoost, "hatasından ders alan takım":** Ağaçlar sırayla eğitilir, her biri öncekinin hatasını düzeltir.
- **Doğrusal SVM, "iki mahalle arasına çizilen sınır":** Sınırı, iki tarafa da en geniş boşluk kalacak yerden geçirir.

**Dördü aynı veride karşılaştırıldı mı?** Trad & Chehab veri setinde evet: SVM %96,8, lojistik regresyon %96,4,
XGBoost %90,0, Random Forest %89,6 (son ikisi 52 sayısal özellikle). İlk ikisinin farkı ölçüm oynaklığı kadardır; asıl
farkı harf parçaları yaratır. **Kendi eğitim verimizde bu kıyas henüz yapılmadı.**

---

## 7. Başarı Ölçütleri (Metrikler) ve Gerçek Test Sonuçları

- **Doğruluk (Accuracy):** Tüm tahminlerin yüzde kaçı doğru? Sınıflar dengesizse yanıltır.
- **Yakalama / Duyarlılık (Recall):** Gerçekten zararlı olanların yüzde kaçını bulduk?
- **Kesinlik (Precision):** "Zararlı" dediklerimizin yüzde kaçı gerçekten zararlı?
- **F1:** Kesinlik ile yakalamanın dengeli ortalaması.
- **Yanlış alarm (FPR):** Normal adreslerin yüzde kaçına boşuna "zararlı" dedik?
- **ROC-AUC:** Modelin sıralama gücü. 0,5 yazı tura, 1,0 kusursuz; eşikten bağımsızdır.

### İç test: 3.603 adres, hiçbirinin sitesi eğitimde yok

| | Model "zararlı" dedi | Model "zararlı" demedi |
|---|---:|---:|
| **Gerçekte zararlı** | 1.328 yakalandı (TP) | 568 kaçtı (FN) |
| **Gerçekte normal** | 25 yanlış alarm (FP) | 1.682 doğru geçti (TN) |

Doğruluk %83,5 · kesinlik %98,2 · yakalama %70,0 · F1 0,817 · yanlış alarm %1,5 · AUC 0,974.

### Aynı model, farklı sınavlar

| Test | Adres | Yakalama | Yanlış alarm | Neyi ölçer |
|---|---:|---:|---:|---|
| İç test | 3.603 | %70,0 | %1,5 | Hiç görülmemiş siteler, eğitimle aynı kaynaklar |
| Phish360 | 2.005 | %75,9 | %1,6 | Seçimde de bakılan tanılama kümesi |
| PhreshPhish harici | 992 | %71,7 | %2,4 | Ayrı tutulmuş harici küme |
| **Hyphen 2026** | 995 | **%64,4** | %4,7 | Yeni çıkan, kara listelerde olmayan oltalama |
| Mendeley QR görselleri | 524 | %49,3 | %1,0 | QR resminden çözülen adresler; zararlı yazılım da içerir |
| UCI PhiUSIIL | 171.903 | %39,2 | %2,1 | Bambaşka kaynaktan büyük akademik set |

Hyphen testinde "şüpheli" uyarıları da sayılınca yakalama **%81,4**, uyarı alan normal adres oranı %8,1 olur.

### Literatürle karşılaştırma
Trad & Chehab'ın yayımladığı 9.987 QR'lık veri setinde, onların bölme yöntemiyle:

| Yöntem | Doğruluk |
|---|---:|
| Bizim yöntemimiz, o verinin eğitim kısmıyla yeniden eğitilmiş | **%96,8** |
| Sitede çalışan V15, o veriyi hiç görmeden | %85,0 |
| Makaledeki en iyi model (LightGBM, QR piksellerine bakar) | %82,9 |

Onlar QR'ın piksellerine, biz çözülmüş adrese bakıyoruz. Veri 2014 tarihli ve yapaydır; bu sonuç "gerçek hayatta %96,8"
demek değildir. Ayrıntı: [docs/LITERATUR_KARSILASTIRMA.md](docs/LITERATUR_KARSILASTIRMA.md).

### Bilimsel Dürüstlük Notu (Bilinen Kısıtlar)
> - **Yeni oltalamada zayıf:** her üç adresten birini kaçırıyor. En çok kaçan tür, gerçeğe benzeyen alan adları (%57 yakalama).
> - **Marka kısa linklerinde yanlış alarm:** kendi çektiğimiz 5 zararsız QR'ın 3'üne (Adidas ×2, DeFacto) zararlı, 2'sine
>   (Voultage, Puma) şüpheli dedi. Nedeni, ürün kodlarının rastgele görünen şekli. 5 örnek oran vermek için çok azdır.
> - **Risk puanı olasılık gibi okunmamalı:** iç testte kalibre (hata 0,023), yeni veride sapıyor (Hyphen'de 0,11).
> - **Sayfanın içine bakmaz**, kısaltılmış linkin nereye gittiğini göremez, ele geçirilmiş gerçek bir siteyi tanıyamaz.
> - **Model paketi "gerçek kullanıma hazır değil" olarak işaretli.** 12 hedefin 4'ü karşılandı.

---

## 8. Proje Hedeflerine Ne Kadar Ulaşıldı?

| Hedeflenen Çıktı | Durum | Açıklama |
|---|---|---|
| **1. QR çözümleme ve URL ayrıştırma** | Tamamlandı | Tarayıcıda `zxing-wasm`, dosya imza kontrolü, kamera, yapıştırma, çoklu QR, 11 içerik türü; Python tarafında `zxing-cpp` + OpenCV |
| **2. Veri toplama, temizleme, EDA** | Tamamlandı, eki var | 101.161 kayıtlık set, sızıntısız bölme, EDA, veri kartı hazır. Kalan: 200 gerçek zararsız QR, marka ve platform listeleri |
| **3. Model ve karşılaştırmalı deneyler** | Kısmen | V15 çalışıyor, literatür kıyası yapıldı. Kalan: kendi verimizde LR / RF / XGBoost kıyası, eğitim kodunun depoya eklenmesi, V16 |
| **4. Web arayüzü ve entegrasyon** | Tamamlandı | Arayüz, sunucu, model ve performans sayfası uçtan uca bağlı. 28 Aralık'ta backend 47, arayüz 109 ve uçtan uca 25 test geçti (1 test masaüstünde bilerek atlanıyor), tip kontrolü hatasız |
| **5. Rapor, sunum, poster, TÜBİTAK 2209-A** | Kısmen | Literatür, veri ve teknik raporlar hazır. Kalan: elle test (M1–M20), kullanıcı denemesi, final rapor, sunum, poster, başvuru formu |

### Sıradaki işler
1. **V16:** modele alan adının popülerliği, markaya benzerliği ve barındırma platformu eklenir. Hedef: yeni oltalamada en az
   %85 yakalama, en çok %5 yanlış alarm. Plan: [docs/V16_PLANI.md](docs/V16_PLANI.md).
2. **200 gerçek zararsız QR** ile yanlış alarm ölçümü.
3. **Eğitim kodunun depoya konması** ve kendi verimizde algoritma kıyası.
4. **Elle test listesi ve kullanıcı denemesi** (`docs/TEST_SENARYOLARI.md`; katılımcılı deneme için etik kurul gereği sorulmalı).

---

## 9. Teknik Terimler Sözlüğü (Hızlı Başvuru)

- **API (Application Programming Interface):** İki yazılımın (bu projede web ekranı ile Python sunucusunun) birbiriyle konuşma kuralları.
- **Backend (Arka Uç):** Kullanıcının görmediği, sunucuda çalışan, veriyi işleyen ve yapay zekâ modelini çalıştıran kısım (`backend/`).
- **Frontend (Ön Yüz):** Kullanıcının tarayıcıda gördüğü, tıkladığı, görsel yüklediği ekran kısmı (`frontend/`).
- **JSON:** Yazılımlar arasında veri taşırken kullanılan, süslü parantezli (`{"prediction": "malicious"}`) okunaklı metin formatı.
- **Joblib (`.joblib`):** Python'da eğitilmiş bir yapay zekâ modelini dondurup dosya olarak saklama biçimi.
- **Magic Bytes (Dosya İmzası):** Bir dosyanın uzantısına (`.png`) değil, içindeki ilk gizli ham verilere bakarak gerçekten PNG resmi olup olmadığını anlama yöntemi.
- **Kalibrasyon:** Modelin ham puanını 0 ile 1 arasında, yorumlanabilir bir risk puanına çevirme ayarı.
- **Kısayol öğrenme:** Modelin asıl konu yerine veride tesadüfen işe yarayan bir ipucunu (ör. "www var mı") öğrenmesi.
- **n-gram:** Metinden kesilen n karakterlik parça. V15 3 ile 7 karakterlik parçalar kullanır.
- **Overfitting (Ezberleme):** Modelin eğitim sorularını birebir ezberleyip gerçek hayattaki yeni sorularda başarısız olması durumu.
- **SVM (Destek Vektör Makinesi):** İki sınıfın arasına, iki tarafa da en geniş boşluğu bırakan sınırı çizen model.
- **TF-IDF:** Bir parçaya, az adreste geçiyorsa yüksek, her yerde geçiyorsa düşük önem veren sayma yöntemi.
- **Threshold (Karar Eşiği):** Modelin ürettiği %0–%100 arası risk puanında hangi noktadan sonra "Zararlı" deneceğini belirleyen sınır (bu projede `0,916`; `0,66` üstü "şüpheli").
- **URL Normalizasyonu:** `hxxps://ORNEK[.]com` veya `www.ornek.com` gibi farklı şekillerde yazılmış adresleri standart `http://ornek.com` biçimine çevirme işlemi.
- **Venv (Sanal Ortam):** Projeye özel kütüphanelerin (`fastapi`, `scikit-learn` vb.) bilgisayarın diğer programlarıyla çakışmaması için oluşturulan izole Python klasörü (`backend/.venv`).
- **WebAssembly (`.wasm`):** C/C++ gibi yüksek performanslı dillerle yazılmış programların (bu projede ZXing QR okuyucunun) doğrudan internet tarayıcısı içinde çalışmasını sağlayan teknoloji.
- **XSS (Cross-Site Scripting):** Kötü niyetli bir metnin web sayfasında kod gibi çalışıp zarar vermesi saldırısı. Sistem tüm metinleri düz yazı olarak bastığı için bu açığa karşı korumalıdır.
