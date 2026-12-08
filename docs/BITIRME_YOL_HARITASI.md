# Bitirme Projesi Yol Haritası: Hedef–Durum Karşılaştırması, Model Mimarisi ve Görev Dağılımı

**Proje:** QR Kod Tabanlı Kimlik Avı (Quishing) Saldırılarının Makine Öğrenmesi ile Tespiti
**Tarih:** 8 Aralık 2026
**Ekip:** Öğrenci 1 – Mahmut (veri) · Öğrenci 2 – Ömer (model) · Öğrenci 3 (web, entegrasyon, test)

> Bu doküman, `PROJE_RAPORU.md` içindeki bitirme hedeflerini, 3–8 Aralık arasında yapılan entegrasyon ve testlerde
> ölçülen gerçek sonuçlarla karşılaştırır. Ardından hocaya sunulacak, gerçek QR kodlarında çalışan bir model için
> gereken mimariyi ve kimin ne yapacağını tanımlar. Buradaki sayıların hepsi depodaki dosyalar ve betiklerle yeniden
> üretilebilir (bkz. [Ek A](#ek-a-bu-dokümandaki-sayıları-yeniden-üretme)).

---

## İçindekiler

1. [Kısa özet](#1-kısa-özet)
2. [Bitirme hedefleri ve mevcut durum](#2-bitirme-hedefleri-ve-mevcut-durum)
3. [Beklenen model ile elimizdeki modelin karşılaştırması](#3-beklenen-model-ile-elimizdeki-modelin-karşılaştırması)
4. [Kök neden: model veriyi değil, verinin toplanma biçimini öğreniyor](#4-kök-neden-model-veriyi-değil-verinin-toplanma-biçimini-öğreniyor)
5. [Gerçek dünyaya hazır model nasıl eğitilir: ilkeler](#5-gerçek-dünyaya-hazır-model-nasıl-eğitilir-ilkeler)
6. [Hedef mimari](#6-hedef-mimari)
7. [Model seçenekleri ve olasılıklar](#7-model-seçenekleri-ve-olasılıklar)
8. [Kabul ölçütleri (önerilen)](#8-kabul-ölçütleri-önerilen)
9. [Görev dağılımı: kim ne yapacak](#9-görev-dağılımı-kim-ne-yapacak)
10. [Takvim](#10-takvim)
11. [Hocaya sunulacak final paket](#11-hocaya-sunulacak-final-paket)
12. [Riskler ve B planları](#12-riskler-ve-b-planları)

---

## 1. Kısa özet

- **Yazılım tarafı hazır.** QR okuma, URL doğrulama, FastAPI model sunucusu, web arayüzü, model performansı sayfası ve
  148 otomatik test (backend 44, arayüz 104) çalışıyor. Analiz edilen bağlantılar hiçbir zaman açılmıyor.
- **Model tarafı hazır değil.** Kullanılan iki model de gerçek QR kodlarında başarısız oldu:
  - **V2 (Random Forest, 14 özellik):** alan adından sonra yol (`/tr/`, `/urun/...`) olan her bağlantıyı zararlı saydı.
  - **V8 (TF-IDF + Logistic Regression):** `www.` ile başlamayan bağlantıları zararlı sayıyor. Telefonla okutulan
    5 zararsız QR'ın 4'ünü %73–94 skorla zararlı işaretledi.
- **Kök neden algoritma değil, veri.** Ana eğitim verisinde etiket, URL'nin içeriğine hiç bakmadan yalnızca
  yapısından tahmin edilebiliyor. Yalnızca "www var mı" bilgisi AUC **0,990**, yalnızca "yol var mı" bilgisi AUC
  **0,989** veriyor. Normal URL'lerin %100'ü `https`, zararlıların %6,6'sı. Bu veriyle LR, RF ya da XGBoost, hangi
  model eğitilirse eğitilsin kısayolu öğrenir.
- **Çözüm veri katmanından başlıyor:** iki sınıfın URL yapısının dengelenmesi, ortak bir kanonikleştirme, eğitimden önce
  zorunlu kısayol denetimi, gerçek QR kabul testi ve bunlardan geçemeyen modelin siteye konmaması.

---

## 2. Bitirme hedefleri ve mevcut durum

`PROJE_RAPORU.md` §1'deki dört temel çıktı:

| # | Hedeflenen çıktı | Elimizde olan | Eksik | Durum |
|---|---|---|---|---|
| 1 | Normal ve zararlı QR kodları ayırt eden **çalışan prototip / analiz hattı** | QR çözme (tarayıcıda), URL doğrulama, model sunucusu, 3 kademeli karar (normal / belirsiz / zararlı). | Hat çalışıyor ama karar güvenilir değil: gerçek QR'larda 5'te 4 yanlış alarm. | 🟡 Kısmen |
| 2 | LR, RF ve XGBoost'un doğruluk, F1 ve FPR bakımından **karşılaştırmalı deney sonuçları** | 3 Aralık'ta üç model eski 14 özellikli veride karşılaştırıldı (F1 0,99+). Şu an sayfada yalnızca V8 var. | Karşılaştırma kısayollu veride yapıldı, sonuçlar geçersiz. Gruplu çapraz doğrulama, hiperparametre araması, hata analizi, istatistiksel karşılaştırma yok. | ❌ Yeniden yapılmalı |
| 3 | En başarılı modelin entegre edildiği **kullanılabilir web arayüzü** ve test senaryoları | Arayüz, backend ve otomatik testler tamam. Performans sayfası model ağırlıklarını ve gerçek QR testini gösteriyor. | "En başarılı model" henüz yok. Manuel testler (M1–M20) ve kullanıcı denemeleri yapılmadı. | 🟡 Kısmen |
| 4 | **Bitirme raporu**, sunum/poster ve **TÜBİTAK 2209-A** altyapısı | Literatür incelemesi, veri hazırlama raporu, EDA, veri kartı, teknik raporlar. | Yöntem ve bulgular bölümü (geçerli deneylere bağlı), sunum, poster, 2209-A metni. | ❌ Bekliyor |

> **Not:** Teslim klasörlerinin adları (`ogrenci2_teslim` = veri hazırlama, `Ogrenci3_Teslim_*` = model) plandaki
> rollerle birebir örtüşmüyor. Bu doküman plandaki rolleri esas alır: Öğrenci 1 veri, Öğrenci 2 model,
> Öğrenci 3 web ve entegrasyon.

---

## 3. Beklenen model ile elimizdeki modelin karşılaştırması

| Boyut | Bitirme için beklenen | Elimizdeki (V8, 8 Aralık) | Durum |
|---|---|---|---|
| **Görev** | QR'dan çıkan URL'yi normal / zararlı olarak sınıflandırmak | 3 kademeli skor: <0,20 normal, 0,20–0,35 belirsiz, ≥0,35 zararlı | ✅ |
| **Algoritma karşılaştırması** | LR, RF ve XGBoost aynı veri, aynı özellik ve aynı bölmeyle | Yalnızca TF-IDF + LR. Önceki üçlü karşılaştırma kısayollu veride. | ❌ |
| **Eğitim verisi** | Belgelenmiş, iki sınıfın yapısı dengeli, etiket kaynağı belli | V8'in eğitim verisi (`v7_gelistirme_verisi.csv`) depoda yok. Ana veri setinde kısayol AUC'si 0,994. | ❌ |
| **İç test başarımı** | Gruplu bölmede F1 ve FPR raporlanmış | Yok (V8'in kendi iç testi teslim edilmedi) | ❌ |
| **Harici test** | Eğitimden bağımsız güncel küme | PhreshPhish (993 URL): doğruluk 0,887, F1 0,882, duyarlılık 0,923, **FPR 0,143** | 🟡 FPR çok yüksek |
| **Gerçek QR başarımı** | Telefonla okutulan gerçek QR'larda düşük yanlış alarm | 5 zararsız QR'ın **4'ü zararlı** (Adidas %94 ve %90, DeFacto %92, Voultage %73) | ❌ |
| **Dayanıklılık** | `www.` eklemek veya çıkarmak kararı değiştirmemeli | `www.` eklenince zararlı yakalama %94,5'ten %58,8'e düşüyor: saldırgan skoru tek adımda düşürebilir | ❌ |
| **Kalibrasyon ve eşik** | Skor olasılık gibi yorumlanabilir; eşik hedef FPR'ye göre seçilmiş | Kalibre değil (`score_calibrated: false`); eşikler elle seçilmiş | ❌ |
| **Açıklanabilirlik** | Tahmine özel gerekçe | Yalnızca genel n-gram ağırlıkları; ilk 5'in hepsi `www` parçaları | 🟡 |
| **Yeniden üretilebilirlik** | Tek komutla aynı veriden aynı model | Eğitim verisi yok; Python 3.9 (destek dışı) + scikit-learn 1.6.1 sabitlenmiş | ❌ |
| **Güvenlik** | Bağlantı açılmaz, kişisel veri sızmaz | ✅ URL ziyaret edilmez, yalnızca metin işlenir | ✅ |
| **Entegrasyon ve testler** | Web'e bağlı, otomatik + manuel testli | ✅ Otomatik 148 test. Manuel M1–M20 bekliyor. | 🟡 |

### Gerçek dünyada FPR neden en önemli metrik

Gerçek hayatta okutulan QR kodlarının çok küçük bir kısmı zararlıdır (temel oran). Zararlı oranı %1 kabul edilirse:

| Model | Duyarlılık | FPR | "Zararlı" uyarılarının gerçekten zararlı olma oranı (kesinlik) |
|---|---|---|---|
| V8 (PhreshPhish sonucu) | 0,92 | %14,3 | **%6**: her 100 uyarının 94'ü yanlış alarm |
| Hedef A | 0,90 | %2 | %31 |
| Hedef B | 0,90 | %0,5 | %65 |

Bu yüzden bitirme sunumunda yalnızca doğruluk veya F1 değil, **FPR ve gerçek QR kümesindeki yanlış alarm oranı** da
öne çıkarılmalıdır.

---

## 4. Kök neden: model veriyi değil, verinin toplanma biçimini öğreniyor

### 4.1 Kanıt: kısayol denetimi

`backend/scripts/kisayol_denetimi.py` ile ana eğitim verisinde (`egitim_verisi.csv`, 78.949 kayıt) ölçüldü:

| Yapısal özellik | Normal | Zararlı |
|---|---|---|
| `www.` ile başlıyor | %99,1 | %1,1 |
| Alan adından sonra yol var | %1,2 | %99,0 |
| `https` | %100 | %6,6 |
| Ortalama URL uzunluğu | 27,6 | 38,9 |

| Yalnızca bu bilgiyle etiket tahmini | ROC-AUC |
|---|---|
| Yalnızca "www var mı" | **0,990** |
| Yalnızca "yol var mı" | **0,989** |
| Tüm yapısal özellikler (4 derinlikli karar ağacı) | **0,994** |

Normal sınıf, ana sayfa adreslerinden oluşan listelerden (`https://www.marka.com`), zararlı sınıf ise tehdit
akışlarındaki tam saldırı adreslerinden (`http://saldirgan.site/giris/dogrula.php`) gelmiş. Model "oltalama nasıl
görünür" sorusunu değil, "bu satır hangi listeden geldi" sorusunu öğreniyor.

### 4.2 İki modelin aynı tuzağa düşmesi

| Model | Öğrendiği kısayol | Belirti |
|---|---|---|
| V2 – Random Forest, 14 sayısal özellik | `path_length > 0` → zararlı (yolu olan URL'lerin %99,3'ü zararlı etiketli) | `nike.com/tr/` zararlı |
| V8 – TF-IDF + LR | Sunucu adında `ww` → normal (ağırlık −20,4; en güçlü zararlı işareti `.shop` yalnızca +4,3) | `q.did.as`, `defacto.com/qr` zararlı |

### 4.3 Çalışma anında yama yapılamaz

V8 üzerinde denenen düzeltmeler (22.212 etiketli URL):

| Yöntem | Zararlı yakalama | Yanlış alarm |
|---|---|---|
| Değiştirmeden | %94,5 | %0,6 |
| Her adrese `www.` eklemek | %58,8 | %0,6 |
| `www.`'yi silmek | %95,1 | %76,4 |
| İkisinin ortalaması | %79,8 | %28,1 |

Sonuç: sorun **yeniden eğitimle ve dengelenmiş veriyle** çözülür, sunucu tarafında bir kuralla değil.

---

## 5. Gerçek dünyaya hazır model nasıl eğitilir: ilkeler

1. **Test, kullanım koşullarını taklit etmeli.** Asıl hedef, telefonla okutulan gerçek QR'lardır. Bunlardan oluşan bir
   kabul kümesi eğitimde hiç kullanılmaz ve her model ondan geçmek zorundadır.
2. **İki sınıfın URL yapısı benzer olmalı.** `www`, yol, sorgu, `https`, uzunluk ve alt alan adı dağılımları iki
   sınıfta yakın olmalıdır. Aksi halde model içeriği değil yapıyı öğrenir.
3. **Eğitimden önce kısayol denetimi zorunlu.** Yapısal özelliklerle AUC > 0,70 çıkan veri setiyle model eğitilmez.
4. **Eğitimde ve çalışırken aynı kanonikleştirme.** URL normalleştirme kuralları tek bir ortak pakette yazılır;
   eğitim betiği ve backend aynı fonksiyonu çağırır. Kopyala-yapıştır yasak.
5. **Bölme sızıntısız ve zamana duyarlı olmalı.** Kayıtlı alan adına göre gruplu bölme, ayrıca eğitim tarihinden
   sonra toplanan verilerle zaman bölmesi ve eğitimde görülmemiş bir kaynakla kaynak-dışı test yapılır.
6. **Model, test kümesine bakarak seçilmez.** Hiperparametre ve eşik doğrulama kümesinde seçilir; test kümesi bir
   kez, en sonda kullanılır.
7. **Eşik, hedef FPR'ye göre seçilir.** Skor kalibre edilir; eşik "en yüksek F1" yerine "FPR ≤ hedef iken en yüksek
   duyarlılık" kuralıyla seçilir.
8. **Karşı-olgusal tutarlılık.** `www.` eklemek veya çıkarmak, sondaki `/` işareti, `utm_*` parametresi gibi anlamı
   değiştirmeyen değişiklikler kararı değiştirmemelidir.
9. **Tek katmana güvenilmez.** Tehdit listesi eşleşmesi, ML skoru ve (isteğe bağlı) alan adı yaşı birlikte
   değerlendirilir; her kararın gerekçesi gösterilir.
10. **Her şey yeniden üretilebilir.** Veri sürümü (hash), kod sürümü, kütüphane sürümleri ve rastgelelik tohumu model
    kartına yazılır; tek komut aynı modeli üretir.

---

## 6. Hedef mimari

### 6.1 Genel akış

```mermaid
flowchart TD
    subgraph V["Veri katmanı · Öğrenci 1 (Mahmut)"]
        K1["Zararlı kaynaklar<br/>OpenPhish günlük · PhreshPhish · URLhaus · USOM (yalnız alan adı)"]
        K2["Normal kaynaklar<br/>Tranco alan adları + sayfa düzeyi URL'ler · marka sitemap'leri · kısa linkler"]
        K3["Gerçek QR korpusu<br/>telefonla okutulmuş ürün, menü, bilet, fatura, afiş QR'ları"]
        H["Ham arşiv<br/>tarihli, değiştirilemez anlık görüntüler"]
        KN["Kanonikleştirme<br/>ortak paket: quishing_core"]
        D["Yapısal dengeleme<br/>www · yol · sorgu · https · uzunluk"]
        KD{"Kısayol denetimi<br/>AUC ≤ 0,70 ?"}
        B["Bölmeler<br/>alan adı gruplu · zaman · kaynak dışı"]
        K1 --> H
        K2 --> H
        H --> KN --> D --> KD
        KD -- "hayır: veri düzelt" --> D
        KD -- "evet" --> B
    end

    subgraph M["Model katmanı · Öğrenci 2 (Ömer)"]
        F["Özellik aileleri<br/>sözcüksel · karakter n-gram · itibar"]
        A["LR · RF · XGBoost<br/>gruplu 5 katlı CV + hiperparametre araması"]
        C["Kalibrasyon + eşik seçimi<br/>doğrulama kümesinde, hedef FPR"]
        E["Değerlendirme<br/>iç test · zaman · kaynak dışı · dilimler · karşı-olgusal"]
        P["Model paketi<br/>model.joblib · model_meta.json · model_card.md · experiment_results.json"]
        F --> A --> C --> E --> P
    end

    subgraph W["Servis ve web · Öğrenci 3"]
        Q{"Kabul kapısı (CI)<br/>gerçek QR + karşı-olgusal testler"}
        S["Karar katmanı<br/>tehdit listesi · ML skoru · alan adı yaşı"]
        UI["Web arayüzü<br/>analiz · performans · model kartı"]
        GB["Geri bildirim<br/>'Sonuç yanlış' kayıtları"]
        Q -- "geçti" --> S --> UI --> GB
    end

    B --> F
    K3 --> Q
    P --> Q
    Q -- "kaldı" --> A
    GB -. "yeni gerçek QR örnekleri" .-> K3
```

### 6.2 Veri katmanı (Öğrenci 1 – Mahmut)

**Kaynak envanteri.** Her kaynak için erişim yolu, lisans veya kullanım koşulu, URL biçimi ve etiket güveni yazılır
(`data/KAYNAKLAR.md`).

| Kaynak | Sınıf | URL biçimi | Not |
|---|---|---|---|
| OpenPhish topluluk akışı | Zararlı | Tam URL | Depoda günlük toplama var; kullanım koşulları kontrol edilmeli |
| PhreshPhish | Zararlı + normal | Tam URL | V8 harici testinde kullanıldı; lisans kontrol edilmeli |
| URLhaus (abuse.ch) | Zararlı (zararlı yazılım) | Tam URL | Oltalamadan ayrı etiketlenmeli |
| USOM | Zararlı aday | **Yalnızca alan adı** | Yol bilgisi yok; tam URL modeline doğrudan katılmamalı |
| Tranco | Normal aday | **Yalnızca alan adı** | Sayfa düzeyi URL'lerle zenginleştirilmeli |
| Sayfa düzeyi normal URL'ler (ör. Common Crawl dizini, marka sitemap'leri) | Normal | Tam URL | Tranco'daki alan adları için alan adı başına sınırlı örnek |
| Gerçek QR korpusu | Normal + zararlı | QR'dan çözülen metin | Eğitimde değil, **kabul testinde** kullanılır |

**Normal sınıfta özellikle bulunması gerekenler.** Gerçek QR'lardan öğrendiklerimiz:
- `www.` olmayan sunucular (`defacto.com`, `garanti.voultage.com`)
- Markaların kısa linkleri (`q.did.as/...`)
- QR yönlendirme yolları (`/qr?q=...`)
- Kampanya parametreleri (`?utm_source=qr`)
- Ürün ve ülke sayfaları (`/tr/t/urun-adi/KOD`)
- Şemasız adresler (`www.puma.com?KOD`)

**Kanonikleştirme kuralları** (`quishing_core/kanonik.py`; eğitimde ve backend'de aynı fonksiyon):
1. Şema yoksa `https://` eklenir (arayüz zaten böyle yapıyor). Şema modele girdi olarak verilmez (`https`
   kısayolunu kırmak için).
2. Sunucu adı küçük harfe çevrilir, baştaki `www.` kaldırılır, sondaki nokta ve varsayılan port silinir.
3. IDN alan adları punycode'a çevrilir.
4. Yol ve sorgu korunur; `#parça` atılır. `utm_*` gibi izleme parametreleri silinmez, işaretlenir.
5. Her kurala birim testi yazılır. Kural seti sürümlenir ve `model_meta.json` içine yazılır.

**Yapısal dengeleme.** Dengelenen özellikler: `www`, yol var/yok, yol derinliği, sorgu var/yok, URL uzunluğu dilimi,
alt alan adı sayısı. Seçenekler:
- Normal sınıfa yollu ve sorgulu sayfa URL'leri eklemek (tercih edilen).
- Zararlı sınıftan ana sayfa düzeyindeki URL'leri ayrıca örneklemek.
- Kalan dengesizliği dilim başına yeniden örnekleme veya örnek ağırlığıyla gidermek.

**Kısayol denetimi (kapı).** `backend/scripts/kisayol_denetimi.py VERI.csv` komutu her veri sürümünde çalıştırılır.
Çıktısı veri kartına eklenir. AUC > 0,70 ise veri sürümü yayımlanmaz.

**Bölmeler.**

| Küme | Nasıl | Amaç |
|---|---|---|
| Eğitim / doğrulama / iç test | Kayıtlı alan adına göre gruplu (`GroupShuffleSplit`) | Aynı sitenin iki tarafa düşmesini engellemek |
| Zaman testi | Eğitim kesim tarihinden **sonra** toplanan zararlılar | Yeni saldırılara genelleme |
| Kaynak-dışı test | Eğitimde hiç kullanılmamış bir kaynak (ör. PhreshPhish) | Kaynak yanlılığını görmek |
| Gerçek QR kabul kümesi | Telefonla okutulan QR'lar (≥200 normal) + güncel oltalama URL'leri (yalnızca metin) | Bitirme sunumunun asıl ölçütü |

**Gerçek QR korpusu kuralları.**
- Her kayıtta şunlar tutulur: kaynak türü, tarih, çözülen metin, beklenen etiket, nasıl doğrulandığı.
- Kişisel veri içeren QR'lar (biniş kartı, Wi-Fi, kimlik, fatura numarası) **alınmaz** veya maskelenir; bunlar public
  depoya girmez.
- Oltalama örnekleri yalnızca metin olarak eklenir, hiçbir zaman açılmaz.
- Başlangıç kümesi: `backend/metrics/gercek_qr_kabul_testi.csv` (5 kayıt).

### 6.3 Model katmanı (Öğrenci 2 – Ömer)

**Özellik aileleri.**

| Aile | Örnekler | Not |
|---|---|---|
| Sözcüksel (el yapımı) | Mevcut 14 özellik + marka adı alt alan adında ama kayıtlı alan adı farklı, punycode, kısa link servisi, şüpheli TLD, yolda `login` / `verify` / `update` gibi kelimeler | Ağaç modelleri (RF, XGBoost) için |
| Karakter n-gram | Sunucu adı ve yol için ayrı TF-IDF (V8'deki gibi; ama `www.` kaldırılmış girdiyle) | LR için güçlü taban |
| İtibar | Kayıtlı alan adının Tranco sırası (çevrimdışı, tarihli liste), (isteğe bağlı) alan adı yaşı | Ücretsiz barındırma alanlarına (`*.github.io`, `*.godaddysites.com`, `sites.google.com` vb.) itibar puanı verilmez |

**Deney protokolü (hedef 2'nin karşılığı).**
1. LR, RF ve XGBoost aynı veri sürümü, aynı özellikler ve aynı bölmelerle eğitilir.
2. Hiperparametreler yalnızca eğitim kümesinde, kayıtlı alan adına göre **gruplu 5 katlı çapraz doğrulama** ile
   aranır (`RandomizedSearchCV` veya Optuna). Sonuçlar ortalama ± standart sapma olarak raporlanır.
3. Raporlanan metrikler: doğruluk, kesinlik, duyarlılık, F1, **FPR**, ROC-AUC, PR-AUC, Brier skoru.
4. Modeller arası fark istatistiksel olarak sınanır: McNemar testi veya bootstrap güven aralığı.
5. **Ablasyon:** her özellik ailesi çıkarılarak tekrar eğitilir; hiçbir tekil yapısal özelliğe aşırı bağımlılık
   kalmadığı gösterilir.
6. **Hata analizi:** en az 50 yanlış alarm ve 50 kaçırılan örnek elle incelenir ve kategorilere ayrılır (kısa link,
   ücretsiz barındırma, marka taklidi, kampanya linki...).
7. **Dilim metrikleri:** `www` var/yok, yol var/yok, sorgu var/yok, kısa link, `.tr` alan adları için ayrı FPR ve
   duyarlılık.
8. **Karşı-olgusal tutarlılık:** her test URL'si için `www.` ekle/çıkar, sondaki `/` ekle/çıkar ve `utm_source=qr`
   ekle varyantları üretilir; karar değişim oranı raporlanır.

**Kalibrasyon ve eşik.**
- `CalibratedClassifierCV` (isotonic veya sigmoid) doğrulama kümesinde uygulanır.
- İki eşik seçilir:
  - **Yüksek risk eşiği:** doğrulama FPR'si ≤ %2 olacak şekilde.
  - **Belirsiz bant alt sınırı:** duyarlılık hedefine göre.
- Eşikler `model_meta.json` içine yazılır; backend bu bandı zaten destekliyor (`uncertain_band`).

**Açıklanabilirlik.** Ağaç modelleri için SHAP (backend `explanation: "shap"` destekliyor). LR + n-gram için tahmine
katkı yapan ilk n-gramlar. Arayüzde "neden" bölümü bu çıktıyla dolar.

**Model paketi.** Backend yalnızca şu dosyaların tamamını içeren paketi yükler:

```
models/
├── model.joblib              # eğitilmiş Pipeline (kanonikleştirme sonrası girdi)
├── model_meta.json           # ad, sürüm, özellikler, eşikler, kanonikleştirme sürümü,
│                             # eğitim verisi SHA-256, kütüphane sürümleri, tohum
├── model_card.md             # amaç, veri, metrikler, dilim metrikleri, bilinen sınırlılıklar
└── experiment_results.json   # performans sayfasının okuduğu sonuçlar (birden çok değerlendirme kümesi)
```

> **Güvenlik notu:** `joblib` / `pickle` dosyası yüklemek kod çalıştırmak demektir. Yalnızca ekibin kendi ürettiği
> ve SHA-256 değeri `model_meta.json` ile eşleşen dosyalar yüklenmelidir.

### 6.4 Servis ve web katmanı (Öğrenci 3)

**Karar akışı.**

```mermaid
flowchart LR
    QR["QR görseli / bağlantı"] --> CZ["Tarayıcıda çöz<br/>URL türü değilse dur"]
    CZ --> KN["Kanonikleştir<br/>quishing_core"]
    KN --> TL{"Yerel tehdit listesinde<br/>tam eşleşme?"}
    TL -- evet --> Z["Yüksek risk<br/>gerekçe: listede"]
    TL -- hayır --> ML["ML skoru<br/>kalibre edilmiş"]
    ML --> BA{"Bant"}
    BA -- "≥ yüksek eşik" --> Z2["Yüksek risk"]
    BA -- "belirsiz bant" --> RD["İsteğe bağlı: alan adı yaşı<br/>zaman aşımı + önbellek"]
    RD --> B["Belirsiz<br/>dikkatli ol uyarısı"]
    BA -- "< alt eşik" --> N["Düşük risk<br/>güvenlik garantisi değildir"]
```

İlkeler:
- Analiz edilen URL'ye **hiçbir zaman** bağlanılmaz.
- Alan adı yaşı (RDAP) sorgusu yalnızca kayıt kuruluşuna gider, zaman aşımı ve önbellekle çalışır. Yanıt gelmemesi
  tek başına risk sayılmaz.
- Tehdit listesi çevrimdışı bir anlık görüntüden okunur. Listenin yaşı arayüzde gösterilir.
- Kısa link ve dinamik QR servisleri (`bit.ly`, QR üretici servisleri) izin listesine alınmaz: bunlar meşru ve
  saldırgan kullanımda aynıdır. Hedef bilinmediği için gerekirse "belirsiz" denir.

**Performans sayfası** birden çok değerlendirme kümesini gösterecek şekilde genişletilir:
- İç test, zaman testi, kaynak-dışı test, gerçek QR kabul kümesi
- Dilim metrikleri ve karşı-olgusal tutarlılık
- ROC, PR ve kalibrasyon eğrisi
- Model kartı görünümü

**Kabul kapısı (CI).** GitHub Actions her değişiklikte şunları çalıştırır:
- Backend + arayüz birim testleri
- `gercek_qr_kabul_testi.csv` üzerinde yanlış alarm oranı ≤ hedef
- Karşı-olgusal tutarlılık ≤ hedef
- Kısayol denetimi (veri değiştiyse)

Eşiği geçemeyen model `main` dalına giremez.

**Geri bildirim döngüsü.** Sonuç ekranına "Bu sonuç yanlış" düğmesi eklenir. Kayıt yalnızca kullanıcının tarayıcısında
tutulur, CSV olarak dışa aktarılır ve Mahmut'un gerçek QR korpusuna onayla eklenir. Kişisel veri içeren QR'lar
otomatik olarak dışarıda bırakılır.

---

## 7. Model seçenekleri ve olasılıklar

| Seçenek | Artı | Eksi / risk | Öneri |
|---|---|---|---|
| **A. 14+ sözcüksel özellik + RF / XGBoost** (V2'nin devamı) | Açıklanabilir (SHAP), hızlı, bitirme hedefindeki karşılaştırmaya doğrudan uyuyor | Özellikler yapısal kısayola çok açık (`path_length`, `url_length`); veri dengelenmezse aynı hata | Karşılaştırmanın ana kolu, **dengelenmiş veriyle** |
| **B. Karakter n-gram TF-IDF + LR** (V8'in devamı) | Güçlü taban, az özellik mühendisliği, hızlı | Ezber eğilimi; `www` gibi parçaları yakalıyor | Kanonikleştirilmiş girdiyle LR kolu |
| **C. Hibrit / yığınlama** (A + B + itibar) | Genelde en iyi sonuç; hataları birbirini tamamlar | Karmaşıklık, açıklaması zor | Zaman kalırsa "en iyi model" adayı |
| **D. Derin model** (karakter CNN, URL için ince ayarlı küçük BERT) | Literatürde yüksek başarım | Çok veri ve GPU ister, aynı kısayolu daha iyi ezberler, açıklaması zor | Kapsam dışı; "gelecek çalışma" |
| **E. Büyük dil modeline sormak** | Sıfır eğitim, gerekçe üretebilir | Maliyet, gizlilik (URL dışarı gider), tekrarlanamaz, bitirme yöntemine uymaz | Önerilmez |
| **F. Sayfa içeriği / ekran görüntüsü analizi** | En güçlü sinyal (marka taklidi) | URL'yi ziyaret etmek gerekir: projenin güvenlik ilkesine aykırı; yalıtılmış ortam gerektirir | Kapsam dışı; gelecek çalışma |
| **G. Kısa link çözme** (`q.did.as` → hedef) | Kısa linklerin gerçek hedefini gösterir | Ağ isteği gerekir (yalnızca yönlendirme başlığı); saldırgan sunucuya istek atma riski | Kapsam dışı; yalıtılmış servis olarak gelecek çalışma |
| **H. Yalnızca liste tabanlı** (izin + engel listesi) | Yanlış alarm çok düşük | Yeni alan adlarını hiç yakalamaz; ücretsiz barındırmada başarısız | ML'nin **yanında** katman olarak |
| **I. Alan adı yaşı (RDAP)** | Yeni açılmış alan adları güçlü sinyal | Ağ gerektirir, bazı TLD'lerde RDAP yok, alt alan adı yaşını vermez | İsteğe bağlı katman |

**Önerilen yol:** A ve B dengelenmiş veriyle eğitilir, ikisi de kalibre edilir ve aynı kabul kümesinde karşılaştırılır.
Bitirme hedefindeki LR / RF / XGBoost karşılaştırması tam olarak bu yapılır. Kazanan model H ve (isteğe bağlı) I
katmanlarıyla birlikte servis edilir. C zaman kalırsa denenir; D, F ve G raporda "gelecek çalışma" olarak tartışılır.

**Bilinen riskler ve modelin sınırları** (raporda açıkça yazılmalı):
- **Kavram kayması:** saldırı kalıpları değişir; model periyodik olarak yeniden eğitilmeli ve zaman testiyle
  izlenmelidir.
- **Saldırgan uyumu:** saldırganlar modelin sevdiği kalıpları (ör. `www.`) taklit eder. Karşı-olgusal testler bunun
  için var.
- **Etiket gürültüsü:** USOM ve Tranco etiketleri doğrulanmamış. Etiket denetimi örneklemi (200 kayıt) sürdürülmeli.
- **Ele geçirilmiş meşru siteler ve ücretsiz barındırma:** URL'si tamamen normal görünen oltalama sayfaları vardır.
  Yalnızca URL'ye bakan bir model bunları yakalayamaz; bu bir sınırlılıktır, başarısızlık değil.
- **URL olmayan QR içerikleri** (Wi-Fi, ödeme karekodu, biniş kartı): model kapsamı dışında; arayüz bunları zaten
  ayırıyor.

---

## 8. Kabul ölçütleri (önerilen)

> Danışman hoca ile netleştirilmeli. "Şu an" sütunu 8 Aralık'taki V8 değerleridir.

| Ölçüt | Hedef | Şu an (V8) |
|---|---|---|
| Kısayol denetimi (eğitim verisi, yapısal AUC) | ≤ 0,70 | 0,994 (ana veri seti) |
| İç test (alan adı gruplu) F1 | ≥ 0,90 | ölçülmedi |
| İç test FPR | ≤ %2 | ölçülmedi |
| Harici / zaman testi duyarlılığı (FPR ≤ %5 iken) | ≥ 0,85 | 0,92 (FPR %14,3 iken) |
| Gerçek QR – normal QR'da yanlış alarm (≥ 200 QR) | ≤ %5 | 4/5 = **%80** |
| Gerçek QR – güncel oltalama URL'lerinde yakalama (≥ 100 URL) | ≥ %80 | ölçülmedi |
| Karşı-olgusal karar değişimi (`www`, `/`, `utm`) | ≤ %2 | `www.` eklenince zararlıların ≈ %36'sı "normal"e dönüyor |
| Kalibrasyon (Brier skoru raporlanmış, ECE) | ECE ≤ 0,05 | kalibre değil |
| Yeniden üretilebilirlik | Tek komut, aynı veri hash'i → aynı metrik (± 0,001) | eğitim verisi yok |
| LR / RF / XGBoost karşılaştırması | Aynı veri, CV ortalama ± std, istatistiksel test | yok |

---

## 9. Görev dağılımı: kim ne yapacak

### Öğrenci 1 – Mahmut: veri, kanonikleştirme, gerçek QR korpusu

| Kod | Görev | Çıktı | Bitti sayılması için |
|---|---|---|---|
| M1 | Kaynak envanteri ve kullanım koşulları | `data/KAYNAKLAR.md` | Her kaynak için erişim, lisans, URL biçimi, etiket güveni yazılı |
| M2 | Kanonikleştirme paketi (`url_ayristir` görevinin devamı) | `quishing_core/kanonik.py` + birim testleri | Ömer'in eğitim betiği ve backend aynı fonksiyonu içe aktarıyor |
| M3 | Normal sınıf için sayfa düzeyi tam URL toplama (Tranco alan adları + sitemap'ler + kısa linkler + `www`'siz varyantlar) | `data/raw/normal_tam_url_*.csv` | Normal sınıfta yollu URL oranı zararlıya yakın |
| M4 | Zararlı toplamanın sürmesi ve her kayda `ilk_gorulme` tarihi | Mevcut GitHub Actions toplama | Zaman testi için eğitim kesim tarihinden sonra en az 2 haftalık veri |
| M5 | **Gerçek QR korpusu** (≥ 200 normal QR: ürün, menü, bilet, fatura, afiş, kamu) | `data/gercek_qr/` + CSV | Her kayıtta kaynak türü, tarih, çözülen metin, beklenen etiket; kişisel veri yok |
| M6 | Veri sürümü v9: dengeleme + bölmeler + kısayol denetimi | `egitim_v9.csv`, `dogrulama_v9.csv`, `test_v9.csv`, `zaman_testi_v9.csv` + güncel veri kartı | `kisayol_denetimi.py` AUC ≤ 0,70 |
| M7 | Literatür tablosu (`rapor/literatur_tablosu.csv` şu an boş) | 15–20 çalışma; quishing, URL tabanlı tespit, veri kümesi yanlılığı | Rapordaki literatür bölümüne kaynak |

### Öğrenci 2 – Ömer: özellikler, modeller, deneyler

| Kod | Görev | Çıktı | Bitti sayılması için |
|---|---|---|---|
| O1 | Tek komutla eğitim hattı (yapılandırma dosyasıyla, sabit tohum) | `egitim/train.py`, `egitim/config.yaml` | Aynı veri hash'iyle iki çalıştırma aynı metriği veriyor |
| O2 | Özellik aileleri: sözcüksel (14 + yeni), karakter n-gram, itibar | `egitim/ozellikler.py` | Kanonikleştirilmiş girdiyle çalışıyor; `www` / şema bilgisi girmiyor |
| O3 | **LR / RF / XGBoost karşılaştırması** (gruplu 5 katlı CV + hiperparametre araması) | `experiment_results.json` (çok kümeli) | Ortalama ± std, McNemar veya bootstrap testi |
| O4 | Kalibrasyon ve iki eşik seçimi (doğrulama kümesinde) | `model_meta.json` eşikleri | Doğrulama FPR'si ≤ %2 |
| O5 | Değerlendirme: iç test, zaman, kaynak-dışı, dilimler, karşı-olgusal, ablasyon | `egitim/rapor/degerlendirme.md` | §8'deki tablo dolu |
| O6 | Hata analizi (50 yanlış alarm + 50 kaçırılan) | Kategori tablosu | Her kategori için bir iyileştirme önerisi |
| O7 | Açıklanabilirlik (SHAP / n-gram katkıları) ve model kartı | `model_card.md` | Arayüzde tahmine özel gerekçe görünüyor |

### Öğrenci 3: servis, web, test

| Kod | Görev | Çıktı | Bitti sayılması için |
|---|---|---|---|
| W1 | Backend'in `quishing_core` kanonikleştirmesini kullanması; model paketi doğrulaması (SHA-256, sürümler) | `backend/app/` | Eşleşmeyen paket yüklenmiyor |
| W2 | Karar katmanı: tehdit listesi anlık görüntüsü + ML bantları + isteğe bağlı RDAP (zaman aşımı, önbellek) | `/api/analyze` yanıtında gerekçeler | Bağlantı hiç açılmıyor; testleri var |
| W3 | Performans sayfası: çok kümeli değerlendirme, dilimler, ROC / PR / kalibrasyon eğrisi, model kartı | `frontend/src/pages/MetricsPage.tsx` | Hocaya sunulacak tüm grafikler sayfada |
| W4 | "Sonuç yanlış" geri bildirimi (yerel, dışa aktarılabilir) | Arayüz + CSV dışa aktarma | Kişisel veri içeren QR otomatik dışarıda |
| W5 | **Kabul kapısı:** GitHub Actions ile testler + gerçek QR + karşı-olgusal eşikler | `.github/workflows/` | Eşiği geçemeyen model `main` dalına giremiyor |
| W6 | Manuel testler (M1–M20) ve 5–10 kişilik kullanılabilirlik denemesi | `docs/TEST_SENARYOLARI.md` sonuçları | Sonuçlar rapora eklendi |
| W7 | Demo ortamı: yerel ağ üzerinden telefonla canlı demo (gerekirse bulut) | Demo kılavuzu | Sunum günü provası yapıldı |

### Ortak

- Haftalık 30 dakikalık toplantı. Her görev bir GitHub issue'su, her değişiklik bir pull request'tir; `main` dalına
  doğrudan push yapılmaz.
- Rapor bölümleri: giriş ve literatür (Mahmut), veri (Mahmut), yöntem ve deneyler (Ömer), sistem ve arayüz
  (Öğrenci 3), bulgular ve tartışma (ortak), sınırlılıklar ve gelecek çalışma (ortak).
- Sunum, poster ve TÜBİTAK 2209-A metni ortak; bulgular O5'ten, şekiller performans sayfasından alınır.

### Bağımlılıklar

```mermaid
flowchart LR
    M1 --> M3
    M2 --> O2
    M2 --> W1
    M3 --> M6
    M4 --> M6
    M6 --> O3
    O2 --> O3 --> O4 --> O5 --> O7
    M5 --> W5
    O4 --> W2
    O5 --> W3
    W5 --> F["Final model"]
    O7 --> F
```

---

## 10. Takvim

> Teslim tarihine göre kaydırılmalı. Haftalar göreli verilmiştir.

| Hafta | Mahmut (Öğrenci 1) | Ömer (Öğrenci 2) | Öğrenci 3 | Kilometre taşı |
|---|---|---|---|---|
| 1 | M1, M2, M5'e başla (ilk 50 QR) | O1 iskeleti; V8 ve V2 için §8 tablosunu mevcut veriyle doldur (temel çizgi) | W1, W5 iskeleti (mevcut 5 QR ile) | Kanonikleştirme paketi birleştirildi |
| 2 | M3, M4, M5 (100 QR) | O2; eski veride ablasyonla kısayolu belgele | W2 | — |
| 3 | M6: v9 veri sürümü, kısayol denetimi ≤ 0,70 | O3'e başla (v9 ile) | W3 (çok kümeli şema) | **v9 verisi dondu** |
| 4 | M5 (200+ QR), M7 | O3 bitir, O4 | W4, W2 testleri | LR / RF / XGB sonuçları hazır |
| 5 | Etiket denetimi, rapor veri bölümü | O5, O6, O7 | W5 kabul eşikleri, W6 manuel testler | **Final model kabul kapısından geçti** |
| 6 | Rapor, poster | Rapor yöntem ve bulgular | W7 demo provası, rapor sistem bölümü | Teslim |

---

## 11. Hocaya sunulacak final paket

- [ ] **Çalışan demo:** telefonla gerçek QR okutma → karar ve gerekçe (W7)
- [ ] **Performans sayfası:** LR / RF / XGBoost karşılaştırması, FPR, ROC / PR, dilimler, gerçek QR sonuçları
- [ ] **Bitirme raporu:** problem, literatür, veri (kaynaklar, dengeleme, kısayol denetimi), yöntem, deneyler, bulgular,
  sınırlılıklar, etik ve güvenlik, gelecek çalışma
- [ ] **"Kısayol öğrenme" bulgusu:** V2 ve V8'in neden başarısız olduğu ve bunun nasıl giderildiği. Raporun en
  özgün katkısı olabilir.
- [ ] Model kartı ve veri kartı
- [ ] Sunum (15–20 dk) ve poster
- [ ] TÜBİTAK 2209-A yöntem ve bulgu altyapısı
- [ ] Kod deposu: tek komutla kurulum, eğitim ve test; README güncel

---

## 12. Riskler ve B planları

| Risk | Etki | B planı |
|---|---|---|
| Sayfa düzeyi normal URL toplamak zaman alır | v9 gecikir | Önce PhreshPhish normal sınıfı + marka sitemap'leri; Common Crawl sonra |
| Dengelenmiş veriyle başarım düşer | Daha düşük F1 | Beklenen ve dürüst bir sonuçtur; raporda "kısayolsuz başarım" olarak savunulur |
| 200 gerçek QR toplanamaz | Kabul testi zayıf | Ekipteki üç kişi + arkadaşlar; menü / afiş / ürün fotoğrafları; en az 100 ile raporla |
| Zararlı QR örneği bulmak zor | Gerçek zararlı QR yok | Güncel OpenPhish URL'lerinden **yerelde** QR üretip yalnızca okuma testinde kullan (yayımlama, açma) |
| Kütüphane sürüm uyumsuzluğu (V8: Python 3.9) | Model yüklenmez | Eğitim ve backend aynı Python 3.12+ ve sabit sürümlerle; `requirements.lock` |
| Hedef eşikler tutturulamaz | Ölçütler sağlanmaz | 3 kademeli kararla "belirsiz" bandını genişlet; sınırlılığı raporla |

---

## Ek A: Bu dokümandaki sayıları yeniden üretme

Backend klasöründe:

```bash
cd backend
.venv/bin/python scripts/kisayol_denetimi.py ../quishing-projesi/quishing-projesi/ogrenci2_teslim/egitim_verisi.csv
.venv/bin/python scripts/generate_metrics.py
.venv/bin/python -m pytest -q
```

- Kısayol denetimi: §4.1
- V8 PhreshPhish metrikleri, n-gram ağırlıkları ve gerçek QR kabul testi: `metrics/experiment_results.json` ve web'deki
  performans sayfası
- Gerçek QR bağlantıları: `metrics/gercek_qr_kabul_testi.csv`
