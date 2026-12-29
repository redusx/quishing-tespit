# Bitirme Projesi Yol Haritası: Hedef–Durum Karşılaştırması, Model Mimarisi ve Görev Dağılımı

**Proje:** QR Kod Tabanlı Kimlik Avı (Quishing) Saldırılarının Makine Öğrenmesi ile Tespiti
**İlk sürüm:** 8 Aralık 2026 (V8 dönemi) · **Güncelleme:** 29 Aralık 2026 (çalışan model V15)
**Ekip:** Öğrenci 1 – Mahmut (veri) · Öğrenci 2 – Ömer (model) · Öğrenci 3 (web, entegrasyon, test)

> Bu doküman bitirme hedeflerini ölçülen gerçek sonuçlarla karşılaştırır, 8 Aralık'ta çizilen hedef mimarinin ne kadarının
> yapıldığını gösterir ve kalan işi kişilere böler. V8 dönemindeki kök neden analizi (§4) olduğu gibi korundu, çünkü V15'in
> tasarımı ona dayanıyor. Eski metin: `git show 8bb8343:docs/BITIRME_YOL_HARITASI.md`

---

## İçindekiler

1. [Kısa özet](#1-kısa-özet)
2. [Bitirme hedefleri ve mevcut durum](#2-bitirme-hedefleri-ve-mevcut-durum)
3. [Beklenen model ile elimizdeki modelin karşılaştırması](#3-beklenen-model-ile-elimizdeki-modelin-karşılaştırması)
4. [Kök neden: model veriyi değil, verinin toplanma biçimini öğreniyor](#4-kök-neden-model-veriyi-değil-verinin-toplanma-biçimini-öğreniyor)
5. [Gerçek dünyaya hazır model nasıl eğitilir: ilkeler](#5-gerçek-dünyaya-hazır-model-nasıl-eğitilir-ilkeler)
6. [Hedef mimari](#6-hedef-mimari)
7. [Model seçenekleri ve olasılıklar](#7-model-seçenekleri-ve-olasılıklar)
8. [Kabul ölçütleri](#8-kabul-ölçütleri)
9. [Görev dağılımı ve durum](#9-görev-dağılımı-ve-durum)
10. [Takvim](#10-takvim)
11. [Final paket](#11-final-paket)
12. [Riskler ve B planları](#12-riskler-ve-b-planları)

---

## 1. Kısa özet

- **Sistem uçtan uca çalışıyor.** QR tarayıcıda çözülüyor, adres hiç açılmadan V15 modeliyle puanlanıyor ve üç karardan
  biri veriliyor: normal, şüpheli, zararlı. 29 Aralık'ta backend 47, arayüz 109 ve uçtan uca 25 test geçti.
- **Model değişti: V8 → V15.** V8, `www.` ile başlamayan adresleri zararlı sayıyordu. V15 şemayı, `www.` ve `utm_*`
  parametrelerini hiç görmez; `www.` eklemek ya da çıkarmak puanı değiştirmez.
- **Literatür seviyesi yakalandı.** Yayımlanmış Trad & Chehab veri setinde yöntemimiz, aynı bölme düzeninde **%96,8** doğruluk
  alıyor (makaledeki en iyi: %82,9). Çalışan model o veriyi hiç görmeden %85,0 alıyor.
- **12 kabul ölçütünün 4'ü karşılandı** (§8). En önemli açıklar:
  - Yeni çıkan oltalamada yakalama **%64,4** (hedef %85). Şüpheli uyarıları dahil %81,4.
  - Kendi çektiğimiz 5 zararsız QR'ın **3'üne** "zararlı" dendi. 5 örnek oran vermek için çok az, ölçüt 200 QR istiyor.
  - V15'in eğitim kodu ve verisi depoda yok; model tek komutla yeniden üretilemiyor.
- **Sıradaki adım V16:** alan adının popülerliği, markaya benzerliği ve barındırma platformu modele eklenecek
  ([V16_PLANI.md](V16_PLANI.md)).

---

## 2. Bitirme hedefleri ve mevcut durum

`PROJE_RAPORU.md` §1'deki dört temel çıktı:

| # | Hedeflenen çıktı | Elimizde olan | Eksik | Durum |
|---|---|---|---|---|
| 1 | Normal ve zararlı QR kodları ayırt eden **çalışan prototip / analiz hattı** | QR çözme (tarayıcıda), URL doğrulama, model sunucusu, üç bantlı karar | Yeni oltalamada ve marka kısa linklerinde model zayıf | ✅ Çalışıyor |
| 2 | LR, RF ve XGBoost'un doğruluk, F1 ve FPR bakımından **karşılaştırmalı deney sonuçları** | Trad & Chehab ve PhiUSIIL veri setlerinde LR / RF / XGBoost / SVM, rastgele ve alan adına göre gruplu bölmeyle, 5 tohum | Kendi eğitim verimizde aynı kıyas, hiperparametre araması, istatistiksel test, hata analizi | 🟡 Kısmen |
| 3 | En başarılı modelin entegre edildiği **kullanılabilir web arayüzü** ve test senaryoları | Arayüz, sunucu, performans sayfası (sürümler, 6 test kümesi, hedefler, literatür kıyası), otomatik testler | Elle test listesi (M1–M20) ve kullanıcı denemesi uygulanmadı | ✅ Tamam |
| 4 | **Bitirme raporu**, sunum/poster ve **TÜBİTAK 2209-A** altyapısı | Proje raporu, teknik rehber, literatür karşılaştırması, veri hazırlama raporu, EDA, veri kartı, V15 model raporu | Final rapor biçimi, sunum, poster, 2209-A metni | 🟡 Kısmen |

> **Not:** Teslim klasörlerinin adları (`ogrenci2_teslim` = veri hazırlama, `Ogrenci3_Teslim_V8` = model) plandaki
> rollerle birebir örtüşmüyor. Bu doküman plandaki rolleri esas alır: Öğrenci 1 veri, Öğrenci 2 model,
> Öğrenci 3 web ve entegrasyon.

---

## 3. Beklenen model ile elimizdeki modelin karşılaştırması

| Boyut | Bitirme için beklenen | V8 (8 Aralık) | V15 (şu an çalışan) | Durum |
|---|---|---|---|---|
| **Görev** | QR'dan çıkan URL'yi sınıflandırmak | Üç kademe, sınırlar elle seçilmiş | Üç bant: < 0,66 normal, 0,66–0,9157 şüpheli, ≥ 0,9157 zararlı | ✅ |
| **Algoritma karşılaştırması** | LR, RF ve XGBoost aynı veri ve aynı bölmeyle | Kısayollu veride, geçersiz | Literatür veri setlerinde yapıldı; kendi verimizde yok | 🟡 |
| **Eğitim verisi** | Belgelenmiş, iki sınıfın yapısı dengeli | Depoda yok | PhreshPhish + Phish360, 13.901 satır; kaynağı belgeli ama dosyası depoda yok | 🟡 |
| **İç test** | Gruplu bölmede F1 ve FPR | Yok | 3.603 URL: yakalama %70,0, FPR %1,5, F1 0,817 | 🟡 FPR iyi, F1 düşük |
| **Harici test** | Eğitimden bağımsız küme | 993 URL: yakalama %92,3, **FPR %14,3** | 992 URL: yakalama %71,7, **FPR %2,4** | 🟡 |
| **Yeni oltalama** | Eğitimden sonra çıkan saldırılar | Ölçülmedi | Hyphen 2026, 995 URL: yakalama **%64,4**, FPR %4,7 | ❌ |
| **Gerçek QR** | Düşük yanlış alarm | 5 zararsız QR'ın 4'ü zararlı | 5'in 3'ü zararlı, 2'si şüpheli | ❌ |
| **Dayanıklılık** | `www.` kararı değiştirmemeli | `www.` eklenince yakalama %94,5 → %58,8 | Puan aynı (6.574 çift) | ✅ |
| **Kalibrasyon ve eşik** | Puan yorumlanabilir, eşik hedef FPR'ye göre | Kalibre değil, elle seçilmiş | Kalibre (iç test ECE 0,023); eşik seçim kümesinde FPR ≤ %2 ile seçildi. Yeni veride ECE 0,111 | 🟡 |
| **Açıklanabilirlik** | Tahmine özel gerekçe | Genel n-gram ağırlıkları | Genel n-gram ağırlıkları; tahmine özel açıklama yok | 🟡 |
| **Yeniden üretilebilirlik** | Tek komutla aynı model | Yok | SHA-256 kilidi var; eğitim kodu ve verisi depoda yok | ❌ |
| **Güvenlik** | Bağlantı açılmaz | ✅ | ✅ Yalnızca metin işlenir | ✅ |
| **Entegrasyon ve testler** | Web'e bağlı, otomatik + elle testli | Otomatik | Otomatik testler geçiyor; elle test M1–M20 bekliyor | 🟡 |

Harici test iki modelde de PhreshPhish'ten gelir ve 453 oltalama adresi içerir; V15'in kümesinde normal adres sayısı bir
eksiktir (540 yerine 539).

### Gerçek dünyada FPR neden en önemli metrik

Gerçek hayatta okutulan QR kodlarının çok küçük bir kısmı zararlıdır (temel oran). Zararlı oranı %1 kabul edilirse:

| Model | Duyarlılık | FPR | "Zararlı" uyarılarının gerçekten zararlı olma oranı (kesinlik) |
|---|---|---|---|
| V8 (PhreshPhish sonucu) | 0,92 | %14,3 | **%6** |
| V15 (yeni oltalama, Hyphen) | 0,64 | %4,7 | **%12** |
| V15 (iç test) | 0,70 | %1,5 | **%33** |
| Hedef A | 0,90 | %2 | %31 |
| Hedef B | 0,90 | %0,5 | %65 |

Bu yüzden sunumda yalnızca doğruluk veya F1 değil, **FPR ve gerçek QR'lardaki yanlış alarm** da gösterilmelidir.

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

Bu veri V2'nin eğitiminde kullanıldı. V15 bu veriyle eğitilmedi; V15'in kendi eğitim verisi depoda olmadığı için aynı denetim
onun üzerinde henüz yapılamadı.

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

Sonuç: sorun **yeniden eğitimle** çözülür, sunucu tarafında bir kuralla değil.

### 4.4 V15 bunu nasıl çözdü?

V15 şemayı, baştaki `www.` ifadesini ve `utm_*` parametrelerini eğitimde de çalışırken de atar. Model bu bilgileri hiç görmediği
için onlardan kısayol öğrenemez. PhreshPhish ve Phish360 kaynaklarında iki sınıfta da yollu ve yolsuz adresler vardır; yine de
yol dağılımı tam dengeli değildir (V15 raporu, "Protokol").

Aynı kısayol literatürde de var: PhiUSIIL veri setinde normal adreslerin tamamı `https://www.` ile başlar. Ham adresle
eğittiğimiz model orada %99,5, şema ve `www` atılınca %87,0 alıyor
([LITERATUR_KARSILASTIRMA.md](LITERATUR_KARSILASTIRMA.md) §4).

---

## 5. Gerçek dünyaya hazır model nasıl eğitilir: ilkeler

Bu ilkeler 8 Aralık'ta belirlendi ve V16 için de geçerlidir. V15'te 4, 7 ve 8 uygulandı; 5 ve 6 büyük ölçüde,
2 kısmen uygulandı; 1 yalnızca 5 QR ile yapılabildi; 3, 9 ve 10 açık.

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

8 Aralık'ta çizilen hedef aşağıdadır. Bugün hangi parçanın hazır olduğu:

| Parça | Durum |
|---|---|
| Kanonikleştirme (eğitimde ve sunucuda aynı) | ✅ V15'in içinde (`backend/app/v15_risk.py`); ayrı bir `quishing_core` paketi yapılmadı |
| Karakter n-gram modeli, kalibrasyon, eşik seçimi | ✅ V15 |
| Üç bantlı karar, model bütünlük kontrolü (SHA-256) | ✅ |
| Performans sayfası: birden çok test kümesi, hedefler, literatür kıyası | ✅ |
| Zaman testi | ✅ Hyphen 2026 |
| LR / RF / XGBoost karşılaştırması | 🟡 Yalnızca literatür veri setlerinde |
| Kısayol denetimi betiği | 🟡 Betik hazır; V15'in eğitim verisi depoda olmadığı için uygulanamadı |
| Alan adı bilgisi (popülerlik, marka benzerliği, yaş) | ❌ V16 |
| Tehdit listesi eşleşmesi, geri bildirim düğmesi, otomatik kabul kapısı | ❌ |
| 200 QR'lık gerçek QR kümesi | ❌ 5 QR var |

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
| OpenPhish topluluk akışı | Zararlı | Tam URL | Toplama betiği var; depodaki veri tek güne ait (4 Kasım 2026, 300 adres). Kullanım koşulları kontrol edilmeli |
| PhreshPhish | Zararlı + normal | Tam URL | V15 eğitiminde (Phish360 ile birlikte) ve ayrı bölümüyle harici testte kullanıldı; lisans kontrol edilmeli |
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

**Kanonikleştirme kuralları** (hedef: ortak `quishing_core/kanonik.py` paketi). V15 şemayı ve `www.`'yi
atar, IDN adları punycode'a çevirir; farkı, `utm_*` parametrelerini silmesi ve `#parça` ile portu modele vermesidir:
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
| Kaynak-dışı test | Eğitimde hiç kullanılmamış bir kaynak (ör. PhiUSIIL, Trad & Chehab) | Kaynak yanlılığını görmek |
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
| Karakter n-gram | `www.` kaldırılmış adres + harf/rakam biçimi, 3–7 karakter TF-IDF (**V15'te uygulandı**) | Doğrusal modeller için güçlü taban |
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
- V15'te yapıldı: üst eşik 0,9157 `lock.json` içinde, alt sınır 0,66 `model_meta.json` içinde (`uncertain_lower`).

**Açıklanabilirlik.** Ağaç modelleri için SHAP (backend `explanation: "shap"` destekliyor). LR + n-gram için tahmine
katkı yapan ilk n-gramlar. Arayüzde "neden" bölümü bu çıktıyla dolar.

**Model paketi (hedef).** V15 paketinde şu an `model.joblib`, `model_meta.json` ve `lock.json` var; model kartının yerini
`quishingv15/RAPOR.md` tutuyor. Tam paket şöyle olmalı:

```
models/
├── model.joblib              # eğitilmiş Pipeline (kanonikleştirme sonrası girdi)
├── model_meta.json           # ad, sürüm, özellikler, eşikler, kanonikleştirme sürümü,
│                             # eğitim verisi SHA-256, kütüphane sürümleri, tohum
├── model_card.md             # amaç, veri, metrikler, dilim metrikleri, bilinen sınırlılıklar
└── experiment_results.json   # performans sayfasının okuduğu sonuçlar (birden çok değerlendirme kümesi)
```

> **Güvenlik notu:** `joblib` / `pickle` dosyası yüklemek kod çalıştırmak demektir. Yalnızca ekibin kendi ürettiği
> ve SHA-256 değeri `lock.json` ile eşleşen dosyalar yüklenmelidir. Backend V15 için bunu her açılışta denetler.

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

**Performans sayfası** birden çok değerlendirme kümesini, gerçek QR sonuçlarını, hedefleri ve literatür kıyasını gösteriyor.
Dilim metrikleri, V15 için ROC / PR / kalibrasyon eğrileri ve model kartı görünümü henüz yok. Hedeflenen tam liste:
- İç test, zaman testi, kaynak-dışı test, gerçek QR kabul kümesi
- Dilim metrikleri ve karşı-olgusal tutarlılık
- ROC, PR ve kalibrasyon eğrisi
- Model kartı görünümü

**Kabul kapısı (CI, henüz kurulmadı).** GitHub Actions her değişiklikte şunları çalıştırmalı:
- Backend + arayüz birim testleri
- `gercek_qr_kabul_testi.csv` üzerinde yanlış alarm oranı ≤ hedef
- Karşı-olgusal tutarlılık ≤ hedef
- Kısayol denetimi (veri değiştiyse)

Eşiği geçemeyen model `main` dalına giremez.

**Geri bildirim döngüsü (henüz yok).** Sonuç ekranına "Bu sonuç yanlış" düğmesi eklenir. Kayıt yalnızca kullanıcının tarayıcısında
tutulur, CSV olarak dışa aktarılır ve Mahmut'un gerçek QR korpusuna onayla eklenir. Kişisel veri içeren QR'lar
otomatik olarak dışarıda bırakılır.

---

## 7. Model seçenekleri ve olasılıklar

| Seçenek | Artı | Eksi / risk | Öneri |
|---|---|---|---|
| **A. 14+ sözcüksel özellik + RF / XGBoost** (V2'nin devamı) | Açıklanabilir (SHAP), hızlı, bitirme hedefindeki karşılaştırmaya doğrudan uyuyor | Özellikler yapısal kısayola çok açık (`path_length`, `url_length`); veri dengelenmezse aynı hata | Karşılaştırmanın ana kolu, **dengelenmiş veriyle** |
| **B. Karakter n-gram TF-IDF + doğrusal model** (V8'in devamı) | Güçlü taban, az özellik mühendisliği, hızlı | Yalnızca yazılışa bakar; gerçeğe benzeyen yeni alan adlarını kaçırır | ✅ **Seçildi ve çalışıyor: V15** (kanonik girdi, doğrusal SVM) |
| **C. Hibrit / yığınlama** (A + B + itibar) | Genelde en iyi sonuç; hataları birbirini tamamlar | Karmaşıklık, açıklaması zor | **V16'nın yolu:** V15 puanı + alan adı özellikleri, XGBoost'ta birleştirilir |
| **D. Derin model** (karakter CNN, URL için ince ayarlı küçük BERT) | Literatürde yüksek başarım | Çok veri ve GPU ister, aynı kısayolu daha iyi ezberler, açıklaması zor | Kapsam dışı; "gelecek çalışma" |
| **E. Büyük dil modeline sormak** | Sıfır eğitim, gerekçe üretebilir | Maliyet, gizlilik (URL dışarı gider), tekrarlanamaz, bitirme yöntemine uymaz | Önerilmez |
| **F. Sayfa içeriği / ekran görüntüsü analizi** | En güçlü sinyal (marka taklidi) | URL'yi ziyaret etmek gerekir: projenin güvenlik ilkesine aykırı; yalıtılmış ortam gerektirir | Kapsam dışı; gelecek çalışma |
| **G. Kısa link çözme** (`q.did.as` → hedef) | Kısa linklerin gerçek hedefini gösterir | Ağ isteği gerekir (yalnızca yönlendirme başlığı); saldırgan sunucuya istek atma riski | Kapsam dışı; yalıtılmış servis olarak gelecek çalışma |
| **H. Yalnızca liste tabanlı** (izin + engel listesi) | Yanlış alarm çok düşük | Yeni alan adlarını hiç yakalamaz; ücretsiz barındırmada başarısız | ML'nin **yanında** katman olarak |
| **I. Alan adı yaşı (RDAP)** | Yeni açılmış alan adları güçlü sinyal | Ağ gerektirir, bazı TLD'lerde RDAP yok, alt alan adı yaşını vermez | İsteğe bağlı katman |

**İzlenen yol:** B kolu kanonik girdiyle eğitildi ve V15 oldu. A kolu (52 sözcüksel özellikle RF ve XGBoost) literatür veri
setlerinde B ile karşılaştırıldı ve geride kaldı: Trad & Chehab'da SVM %96,8, LR %96,4, XGBoost %90,0, Random Forest %89,6.
Sıradaki adım C'dir (V16). D, F ve G raporda "gelecek çalışma" olarak tartışılır.

**Bilinen riskler ve modelin sınırları** (raporda açıkça yazılmalı):
- **Kavram kayması:** saldırı kalıpları değişir; model periyodik olarak yeniden eğitilmeli ve zaman testiyle
  izlenmelidir.
- **Saldırgan uyumu:** saldırganlar modelin sevdiği kalıpları taklit eder (V8'de `www.` eklemek yetiyordu). Karşı-olgusal testler bunun
  için var.
- **Etiket gürültüsü:** USOM ve Tranco etiketleri doğrulanmamış. Etiket denetimi örneklemi (200 kayıt) sürdürülmeli.
- **Ele geçirilmiş meşru siteler ve ücretsiz barındırma:** URL'si tamamen normal görünen oltalama sayfaları vardır.
  Yalnızca URL'ye bakan bir model bunları yakalayamaz; bu bir sınırlılıktır, başarısızlık değil.
- **URL olmayan QR içerikleri** (Wi-Fi, ödeme karekodu, biniş kartı): model kapsamı dışında; arayüz bunları zaten
  ayırıyor.

---

## 8. Kabul ölçütleri

Performans sayfasındaki "Bitirme hedefleri" tablosu bu listeyi kullanır; "V15" sütunu `backend/scripts/generate_metrics.py`
çıktısından alınmıştır. Hedef değerler ekibin önerisidir, danışman hoca ile netleştirilmelidir.

| # | Ölçüt | Hedef | V8 (8 Aralık) | V15 | Durum |
|---|---|---|---|---|---|
| 1 | `www.` eklemek / çıkarmak kararı değiştirmez | fark yok | zararlıların ≈ %36'sı "normal"e dönüyordu | fark yok (6.574 çift) | ✅ |
| 2 | `utm_*` / kampanya parametresi kararı değiştirmez | fark yok | ölçülmedi | fark yok (6.600 değişim) | ✅ |
| 3 | İç test yanlış alarm (FPR) | ≤ %2 | ölçülmedi | %1,5 | ✅ |
| 4 | İç test F1 (alan adı gruplu) | ≥ 0,90 | ölçülmedi | 0,817 | ❌ |
| 5 | Harici test yakalama (FPR ≤ %5 iken) | ≥ %85 | %92,3, ama FPR %14,3 | %71,7 (FPR %2,4) | ❌ |
| 6 | Zaman testi: eğitimden sonra çıkan oltalama | yakalama ≥ %85, FPR ≤ %5 | ölçülmedi | %64,4 (FPR %4,7); şüpheli dahil %81,4 | ❌ |
| 7 | Gerçek QR: normal QR'da yanlış alarm | ≤ %5 (≥ 200 QR) | 4/5 | 3/5 | ❌ |
| 8 | QR görüntülerinde zararlı yakalama | ≥ %80 | ölçülmedi | %49,3 (Mendeley, 227 zararlı) | ❌ |
| 9 | Kalibrasyon (iç test ECE) | ≤ 0,05 | kalibre değildi | 0,023 | ✅ |
| 10 | LR / RF / XGBoost karşılaştırması | aynı veri, CV, istatistiksel test | yok | literatür veri setlerinde yapıldı; kendi eğitim verimizde yok | ❌ |
| 11 | Yeniden üretilebilirlik | tek komutla aynı model | yok | eğitim kodu ve verisi depoda yok | ❌ |
| 12 | Kısayol denetimi (eğitim verisi, yapısal AUC) | ≤ 0,70 | 0,994 (V2 dönemi ana veri seti) | ölçülemedi: eğitim verisi depoda yok | ? |

**Karşılanan: 4 / 12.** V15 raporu da modeli "Kabul başarısız" ve `deployment_ready: false` olarak işaretler. Araştırma
prototipi olarak gösterilebilir; kullanıcıya güvenlik onayı vermek için kullanılamaz.

---

## 9. Görev dağılımı ve durum

Durum: ✅ yapıldı · 🟡 kısmen · ❌ yapılmadı (29 Aralık 2026).

### Öğrenci 1 – Mahmut: veri, kanonikleştirme, gerçek QR korpusu

| Kod | Görev | Durum | Şu anki hali / kalan |
|---|---|---|---|
| M1 | Kaynak envanteri ve kullanım koşulları | 🟡 | `VERI_KAYNAKLARI_VE_ETIKETLEME.md` ve `backend/metrics/dis_kumeler/KAYNAK.md` var; her kaynağın lisansı tek listede toplanmalı |
| M2 | Ortak kanonikleştirme paketi | 🟡 | Kural V15'in içinde çözüldü; ayrı paket ve birim testleri yok |
| M3 | Normal sınıf için sayfa düzeyinde tam URL (sitemap, kısa linkler, `www`'siz varyantlar) | ❌ | V16'nın veri ihtiyacı (≥ 2.000 satır) |
| M4 | Zararlı toplamanın sürmesi | ❌ | Betik hazır, depodaki veri tek güne ait (4 Kasım 2026). İş akışı dosyası alt klasörde olduğu için GitHub onu çalıştırmıyor; kök dizindeki `.github/workflows/` altına taşınmalı |
| M5 | **Gerçek QR korpusu** (≥ 200 normal QR: ürün, menü, bilet, fatura, afiş, kamu) | ❌ | 5 / 200. Kişisel veri içeren QR alınmaz |
| M6 | Dengeli veri sürümü, bölmeler, kısayol denetimi | 🟡 | V15 gruplu bölmelerle eğitildi; veri dosyaları ve kısayol denetimi depoda yok |
| M7 | Literatür tablosu | ✅ | `rapor/literatur_tablosu.csv`: 10 çalışma (ilk hedef 15–20 idi) |

### Öğrenci 2 – Ömer: özellikler, modeller, deneyler

| Kod | Görev | Durum | Şu anki hali / kalan |
|---|---|---|---|
| O1 | Tek komutla eğitim hattı | ❌ | `train.py` ve `data.py` depoya konmalı; `lock.json` özetlerini içeriyor ama dosyalar yok |
| O2 | Özellik aileleri: sözcüksel, karakter n-gram, itibar | 🟡 | Karakter n-gram V15'te; alan adı özellikleri V16'da |
| O3 | **LR / RF / XGBoost karşılaştırması** | 🟡 | Literatür veri setlerinde yapıldı (`backend/scripts/benchmark/`). Kendi verimizde gruplu 5 katlı CV ve McNemar testi kaldı |
| O4 | Kalibrasyon ve iki sınır | ✅ | Eşik 0,9157 seçim kümesinde FPR ≤ %2 ile; şüpheli alt sınırı 0,66 |
| O5 | Değerlendirme: iç test, zaman, kaynak dışı, dilimler, ablasyon | 🟡 | 6 test kümesi raporlandı; dilim metrikleri ve ablasyon kaldı |
| O6 | Hata analizi (50 yanlış alarm + 50 kaçırılan) | ❌ | Kategori tablosu ve her kategori için öneri |
| O7 | Açıklanabilirlik ve model kartı | 🟡 | Model raporu hazır (`quishingv15/RAPOR.md`); tahmine özel gerekçe yok |

### Öğrenci 3: servis, web, test

| Kod | Görev | Durum | Şu anki hali / kalan |
|---|---|---|---|
| W1 | Aynı kanonikleştirme ve model paketi doğrulaması | ✅ | Sunucu, teslim paketindeki `risk.py` ile aynı kodu kullanır; SHA-256 tutmazsa model yüklenmez |
| W2 | Karar katmanı: tehdit listesi + ML bantları + isteğe bağlı RDAP | 🟡 | Üç bant ve ters bölü kuralı var; liste eşleşmesi ve alan adı yaşı yok |
| W3 | Performans sayfası | ✅ | Sürümler, 6 test kümesi, gerçek QR, 12 hedef, literatür kıyası. ROC / PR / kalibrasyon eğrileri V16 ile |
| W4 | "Sonuç yanlış" geri bildirimi | ❌ | Yerel kayıt ve CSV dışa aktarma |
| W5 | **Kabul kapısı:** GitHub Actions ile testler ve eşikler | ❌ | Testler şu an yalnızca elle çalıştırılıyor |
| W6 | Elle testler (M1–M20) ve kullanıcı denemesi | ❌ | Liste hazır: [TEST_SENARYOLARI.md](TEST_SENARYOLARI.md) |
| W7 | Demo ortamı | 🟡 | Bilgisayarda yerel demo çalışıyor (README §2). Telefonda canlı kamera `https` istediği için fotoğraf yükleme kullanılıyor |

### Çalışma düzeni (V16 için öneri)

- Her görev bir GitHub issue'su, her değişiklik bir pull request olur; haftada bir 30 dakikalık toplantı yapılır.
- Rapor bölümleri: giriş ve literatür (Mahmut), veri (Mahmut), yöntem ve deneyler (Ömer), sistem ve arayüz
  (Öğrenci 3), bulgular, sınırlılıklar ve gelecek çalışma (ortak).

---

## 10. Takvim

### Yapılanlar

| Tarih (2026) | Kilometre taşı |
|---|---|
| 4–5 Kasım | Tehdit listeleri toplandı, 101.161 kayıtlık veri seti ve sızıntısız bölme hazırlandı |
| 3 Aralık | V2 (Random Forest) web prototipine bağlandı; kendi testinde %99,84 |
| 8 Aralık | V8 bağlandı; 5 gerçek QR ile denendi, kısayol sorunu ölçüldü, bu yol haritası yazıldı |
| 12 Aralık | V15 bağlandı; Hyphen 2026 zaman testi eklendi |
| 16–17 Aralık | Literatürle aynı veride kıyas, üç bantlı karar, V16 planı |
| 28–29 Aralık | Belgeler V15'e göre güncellendi, tüm testler yeniden çalıştırıldı |

### Kalanlar

V16 için 3–4 haftalık iş sırası [V16_PLANI.md](V16_PLANI.md) §5'tedir. Önce eğitim kodunun depoya konması (O1) ile Tranco ve marka
listeleri (veri) gelir; model, değerlendirme ve web entegrasyonu bunlara bağlıdır. Gerçek QR toplama (M5) baştan sona sürer.

```mermaid
flowchart LR
    O1["O1 · eğitim kodu"] --> O2["O2 · alan adı özellikleri"]
    L["Tranco, marka ve<br/>platform listeleri"] --> O2
    M3["M3 · tam URL'lik<br/>normal veri"] --> V["V16 eğitimi"]
    O2 --> V --> O5["O5 · değerlendirme,<br/>ablasyon"] --> K["Kabul ölçütleri (§8)"]
    M5["M5 · 200 gerçek QR"] --> K
    K --> W["Web entegrasyonu"]
```

---

## 11. Final paket

- [x] **Çalışan demo:** QR görseli veya bağlantı → karar (bilgisayarda yerel)
- [x] **Performans sayfası:** sürümler, test kümeleri, gerçek QR sonuçları, hedefler, literatür kıyası
- [x] **"Kısayol öğrenme" bulgusu:** V2 ve V8'in neden başarısız olduğu ve V15'te nasıl giderildiği (§4). Raporun en özgün
  katkısı olabilir.
- [x] Veri kartı ve model raporu (`quishingv15/RAPOR.md`)
- [x] Proje raporu, teknik rehber ve literatür karşılaştırması
- [ ] Final bitirme raporu (okulun istediği biçimde)
- [ ] Sunum (15–20 dk) ve poster
- [ ] Elle test listesi (M1–M20) ve kullanıcı denemesi
- [ ] TÜBİTAK 2209-A yöntem ve bulgu altyapısı
- [ ] Tek komutla eğitim (kurulum ve test README'deki adımlarla çalışıyor)

---

## 12. Riskler ve B planları

| Risk | Etki | B planı |
|---|---|---|
| V15'in eğitim kodu veya verisi bulunamaz | V16, V15'in üzerine kurulamaz | Metin dalı, kıyas betiğindeki aynı mimariyle açık veriden yeniden eğitilir |
| Sayfa düzeyinde normal URL toplamak zaman alır | V16 gecikir | Önce marka sitemap'leri ve kısa link listesi; Common Crawl sonra |
| 200 gerçek QR toplanamaz | Yanlış alarm oranı kanıtlanamaz | Ekipteki üç kişi + arkadaşlar; en az 100 ile raporla ve sayıyı açıkça yaz |
| Zararlı QR örneği bulmak zor | Gerçek zararlı QR yok | Güncel oltalama adreslerinden **yerelde** QR üretip yalnızca okuma testinde kullan (yayımlama, açma) |
| Kütüphane sürüm uyumsuzluğu | Model yüklenmez | scikit-learn 1.6.1 sabit; model Python 3.13 ile denendi |
| Hedef eşikler tutturulamaz | Ölçütler sağlanmaz | Üç bantlı karar korunur, sınırlılık raporlanır |

---

## Ek A: Bu dokümandaki sayıları yeniden üretme

```bash
cd backend
.venv/bin/python scripts/kisayol_denetimi.py ../quishing-projesi/quishing-projesi/ogrenci2_teslim/egitim_verisi.csv
.venv/bin/python scripts/generate_metrics.py
.venv/bin/python -m pytest -q
```

- Kısayol denetimi: §4.1
- V15 sonuçları, gerçek QR testi ve hedefler (§3, §8): `metrics/experiment_results.json` ve web'deki performans sayfası
- Gerçek QR bağlantıları: `metrics/gercek_qr_kabul_testi.csv`
- Literatür kıyası: [LITERATUR_KARSILASTIRMA.md](LITERATUR_KARSILASTIRMA.md) §7
- V8 sonuçları: `Ogrenci3_Teslim_V8/sonuclar/` ve `git show a89407d:backend/metrics/experiment_results.json`
