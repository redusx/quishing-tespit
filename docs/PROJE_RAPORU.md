# Quishing Tespit Bitirme Projesi – Kapsam, Mimari ve Durum Raporu

**Proje Başlığı:** QR Kod Tabanlı Kimlik Avı (Quishing) Saldırılarının Makine Öğrenmesi ile Tespiti  
**Rapor Tarihi:** 28 Aralık 2026 (önceki sürüm: 3 Aralık 2026)  
**Çalışan Model:** V15 (karakter TF-IDF + doğrusal SVM, lojistik kalibrasyon)

> 3 Aralık sürümü V2 modelini (Random Forest, 14 özellik, %99,84) ana model olarak anlatıyordu. V2 ve ardından V8 gerçek
> QR'larda başarısız olduğu için bırakıldı; nedenleri §4'te. Eski metin Git geçmişindedir:
> `git show 60eec26:PROJE_RAPORU.md`

---

## 1. Yönetici Özeti

Projenin hedeflenen kapsamı (3 öğrenci, 10 haftalık plan) dört çıktıdan oluşur. Bugünkü durum:

| # | Hedeflenen çıktı | Durum | Eksik |
|---|---|---|---|
| 1 | Normal ve zararlı QR kodları ayıran çalışan prototip | **Çalışıyor** | Yeni oltalamada ve marka kısa linklerinde model zayıf |
| 2 | Lojistik regresyon, Random Forest ve XGBoost'un karşılaştırmalı deneyleri | **Kısmen** | Literatür veri setlerinde yapıldı; kendi eğitim verimizde yapılmadı |
| 3 | Modelin entegre edildiği web arayüzü ve test senaryoları | **Tamam** | Elle test listesi (M1–M20) ve kullanıcı denemesi uygulanmadı |
| 4 | Bitirme raporu, sunum/poster, TÜBİTAK 2209-A | **Kısmen** | Final rapor, sunum, poster ve başvuru metni |

**Ana bulgular**
- Sistem uçtan uca çalışıyor: QR tarayıcıda çözülüyor, adres hiç açılmadan V15 modeliyle puanlanıyor ve üç banttan
  birine konuyor (normal, şüpheli, zararlı).
- Yayımlanmış quishing veri setinde (Trad & Chehab, 9.987 QR) aynı bölme yöntemiyle, yöntemimiz **%96,8** doğruluk alıyor;
  makaledeki en iyi sonuç **%82,9**. Çalışan model o veriyi hiç görmeden **%85,0** alıyor.
- Yeni çıkan oltalamada yakalama **%64,4** (şüpheli uyarıları dahil %81,4). Hedef %85.
- Yüksek doğruluk sayılarının veri kısayolundan gelebildiği kendi modellerimizde ve PhiUSIIL veri setinde gösterildi.
- Tanımlanan 12 hedefin **4'ü** karşılandı. Model paketi gerçek kullanıma hazır değil olarak işaretli
  (`deployment_ready: false`).

---

## 2. Depo Envanteri

```text
quishing-tespit/
├── README.md                      # Kurulum, çalıştırma, klasör haritası
├── frontend/                      # Web arayüzü: React 19 + TypeScript + Vite 7 + Tailwind CSS 4
│   ├── src/                       # api, qr, lib, pages, components, charts, metrics, history, routing, demo
│   └── e2e/                       # Playwright testleri (masaüstü ve Pixel 7)
├── backend/                       # FastAPI model sunucusu
│   ├── app/
│   │   ├── main.py                # /api/health, /api/analyze, /api/metrics
│   │   ├── v15_risk.py            # V15 puanlama (teslim paketindeki risk.py ile aynı)
│   │   ├── v15_predictor.py       # Üç bantlı karar, ters bölü kuralı, bütünlük kontrolü
│   │   ├── predictor.py           # Model türü seçimi; özellik tablosu kullanan modeller için yükleyici
│   │   ├── url_validation.py      # Ağsız URL doğrulama
│   │   └── schemas.py, metrics_store.py, config.py, features_example.py, v8_features.py
│   ├── models/                    # Sunucunun yüklediği model: model.joblib (V15), lock.json, model_meta.json
│   ├── metrics/                   # experiment_results.json, gerçek QR testi, dış kümeler, kıyas sonuçları
│   ├── scripts/                   # generate_metrics.py, kisayol_denetimi.py, benchmark/
│   └── tests/                     # pytest
├── modeller/                      # Model ekibinin teslim paketleri
│   ├── v15/                       # Çalışan modelin paketi: RAPOR.md, test sonuçları, SHA256SUMS
│   └── v8_eski/                   # Önceki model, yalnızca kayıt için
├── veri/                          # Veri toplama, temizleme, veri setleri, EDA
│   ├── data/                      # raw, external, processed, denetim
│   ├── src/, betikler/, tests/    # Modüller, tek seferlik betikler, testler
│   ├── teslim/, rapor/            # Model ekibine verilen set ve raporlar; analiz tabloları
│   └── arsiv/                     # Eski kopyalar
└── docs/
    ├── PROJE_RAPORU.md            # Bu rapor
    ├── SISTEM_VE_TEKNIK_REHBER.md # Teknik bilgisi olmayanlar için anlatım
    ├── LITERATUR_KARSILASTIRMA.md # Literatür ve aynı veride kıyas
    ├── BITIRME_YOL_HARITASI.md    # Kabul ölçütleri, hedef–durum karşılaştırması, görev durumu
    ├── V16_PLANI.md               # Sonraki model
    ├── API_SOZLESMESI.md          # Arayüz–sunucu JSON sözleşmesi
    └── TEST_SENARYOLARI.md        # 10 otomatik senaryo, 20 maddelik elle test listesi
```

V2 paketi depoda yer almamaktadır.

---

## 3. Sistem Mimarisi ve Veri Akışı

### 3.1 Genel Mimari

```mermaid
flowchart LR
    subgraph Tarayici["Tarayıcı (React + Vite)"]
        UI["Görsel / kamera / elle URL"] --> WASM["zxing-wasm\nQR çözme"]
        WASM --> CT["İçerik türü ayrımı\n(URL, Wi-Fi, SMS, metin...)"]
        CT -- "URL değil" --> GEN["Genel güvenlik uyarısı"]
    end
    subgraph Sunucu["Sunucu (FastAPI)"]
        VAL["URL doğrulama\n(ağ isteği yok)"] --> KAN["Kanonikleştirme\n(https, www, utm atılır)"]
        KAN --> VEC["Karakter TF-IDF\n(3–7 n-gram, 200.000 özellik)"]
        VEC --> SVM["Doğrusal SVM\n+ lojistik kalibrasyon"]
        SVM --> BANT["Üç bant\n0,66 ve 0,916"]
    end
    CT -- "yalnızca URL metni" --> VAL
    BANT -- "risk puanı ve karar" --> SONUC["Sonuç kartı ve yerel geçmiş"]
    HEDEF["QR'daki site"]
    SVM -. "hiçbir zaman bağlanılmaz" .- HEDEF
```

### 3.2 Katman Katman Teknik İnceleme

#### A. Veri Toplama ve Hazırlama Hattı (`veri/`)
- **Tehdit Listesi Toplama:** `src/veri/toplama.py` OpenPhish, USOM ve URLhaus listelerini **listelenen URL'lere asla istek atmadan** indirir ve `data/raw/master.csv` dosyasında toplar. Depodaki dosya tek bir günün (4 Kasım 2026) görüntüsüdür: 478.084 kayıt (477.784 USOM, 300 OpenPhish).
- **Günlük otomasyon henüz çalışmıyor:** `gunluk_toplama.yml` iş akışı her gün 08:00 için yazıldı, ancak alt klasörde durduğu için GitHub onu çalıştırmaz. Çalışması için depo kökündeki `.github/workflows/` altına taşınıp yolları güncellenmelidir.
- **İlk Ana Veri Seti (V2 dönemi; V15'in eğitiminde kullanılmadı, bkz. §4.2):**
  - Kaynak 1: **LegitPhish** (Potpelwar ve diğerleri, 2025; orijinal 101.219 kayıt) → tekrar, eksik etiket ve geçersiz URL temizliği sonrası **100.861 kayıt** (37.380 Normal, 63.481 Oltalama; kaynak etiketleri `0=Phishing, 1=Legitimate` iken projede `0=Normal, 1=Oltalama` olarak çevrilmiştir).
  - Kaynak 2: **OpenPhish** → **300 oltalama kaydı** (etiket = 1).
  - Birleşim (`ana_veri_seti.csv`): **101.161 kayıt** (37.380 Normal [%36,95], 63.781 Oltalama [%63,05]), 32 sütun, 0 eksik etiket, 0 tekrarlı URL.
- **Veri Sızıntısız Bölme (`betikler/veriyi_bol.py` / `veri_bolme_raporu.txt`):**
  - `GroupShuffleSplit(test_size=0.20, random_state=42)` ile `kayitli_alan_adi` sütununa göre gruplanmıştır.
  - **Eğitim:** 78.949 kayıt (50.332 alan adı; 29.945 Normal, 49.004 Oltalama).
  - **Test:** 22.212 kayıt (12.583 alan adı; 7.435 Normal, 14.777 Oltalama).
  - İki küme arasında ortak kayıtlı alan adı sayısı **0**'dır.
- **Yan Denetim Havuzları:**
  - **USOM (`usom_inceleme.csv`):** 477.784 kayıt; saldırı türü doğrulanmadığı için ana eğitim/test setine alınmamıştır. `.tr` uzantılı **13.645** aday (`turkiye_test_adaylari_yapisi_duzeltilmis.csv`) çıkarılmış ve USOM resmî API (`480.373` alan adı kaydı) ile iki seviyeli eşleştirme yapılmıştır (12.102 tam eşleşme [%88,69], 967 yalnızca kayıtlı alan adı eşleşmesi [%7,09], 576 eşleşmeyen [%4,22]).
  - **Tranco (`tranco_normal_adaylari.csv`):** 10.000 alan adı adayı indirilmiş (`tranco_manifest.json`), doğrulanmış normal etiket taşımadığı için eğitim/teste eklenmemiştir.

#### B. QR Çözümleme ve İçerik Sınıflandırma
1. **Python Araştırma Modülü (`src/qr/qr_coz.py`):**
   - Üç kademeli çözücü zinciri (`zxing-cpp` → `opencv.QRCodeDetector` → `opencv.wechat_qrcode_WeChatQRCode`) ve ön işleme (gri tonlama, 2x kübik büyütme, Gauss adaptif eşikleme).
   - `icerik_turu()`: `url`, `wifi`, `sms`, `telefon`, `eposta`, `vcard`, `kripto`, `odeme`, `metin` türlerini ayırır.
   - `betikler/qr_dayaniklilik_testi.py`: 3 sentetik QR görseli (`normal_url.png`, `wifi.png`, `normal_metin.png`) × 5 görüntü koşulu (Orijinal, Bulanık, Düşük çözünürlük, Eğik, Perspektif) = **15/15 (%100)** çözümleme başarısı (sentetik test).
2. **Web İstemci Modülü (`frontend/src/qr/` ve `frontend/src/lib/`):**
   - `decoder.ts`: `zxing-wasm` (ZXing-C++ WebAssembly) ile **tamamen tarayıcıda** çalışır; `.wasm` dosyası uygulamayla paketlenir (harici CDN yok, görsel sunucuya gönderilmez). Tek görselde en fazla 8 QR kod çözebilir (`maxNumberOfSymbols: 8`).
   - `fileValidation.ts`: PNG/JPEG/WebP boyut (varsayılan 5 MB), uzantı ve dosya başlığı **magic-byte imzası** kontrolü yapar (uzantısı değiştirilmiş sahte görselleri reddeder).
   - `useCameraScanner.ts`: Canlı kamera taraması destekler.
   - `contentType.ts`: 11 QR içerik türünü tanır (`url`, `wifi`, `sms`, `phone`, `email`, `contact`, `geo`, `calendar`, `crypto`, `other-scheme`, `text`). Wi-Fi QR'larındaki parolayı (`P:`) maskeler; yalnızca `url` türünü model analizine yönlendirir.

#### C. Çalışan Model: V15 (`backend/app/v15_risk.py`, `backend/models/`)
- **Eğitim verisi:** PhreshPhish + Phish360. 13.901 eğitim, 3.162 kalibrasyon, 2.348 seçim, 3.603 iç test satırı; ayrım
  kayıtlı alan adı düzeyinde.
- **Kanonikleştirme:** Şema (`http/https`), baştaki `www.` ve `utm_*` parametreleri atılır; basit `campaign`/`ref`
  etiketleri de puanlamaya girmez.
- **Temsil:** Adresin kendisi, harf/rakam biçimi (`Menu12` → `Aaaa00`) ve biçimin sıkıştırılmış hali yan yana yazılır;
  3–7 karakterlik n-gram'lar TF-IDF ile ağırlıklandırılır (200.000 özellik).
- **Sınıflandırıcı:** Doğrusal SVM (`C=2`), ardından ayrı kalibrasyon verisinde lojistik dönüşüm.
- **Model seçimi:** 12 aday arasından, her iki seçim kaynağında en çok %2 yanlış alarm şartını sağlayıp zayıf kaynaktaki
  yakalaması en yüksek olan seçildi. Eşik 0,9157; test sonrasında değiştirilmedi.
- **Üç bant:** 0,9157 ve üstü zararlı; 0,66–0,9157 şüpheli; altı normal. 0,66 sınırı, Trad & Chehab ile PhiUSIIL'in
  normal adreslerinin en çok %10'una uyarı verecek şekilde seçildi; Hyphen zaman testine bakılmadı.
- **Ters bölü kuralı:** `\` içeren adres `/` ile düzeltilip puanlanır ve en az "şüpheli" sayılır.
- **Bütünlük:** `model.joblib` SHA-256 özeti `lock.json` ile tutmazsa yüklenmez. Dosya yaklaşık 2,9 MB, tahmin 1 ms'den kısa.
- **Açıklama:** V15 tahmin başına açıklama döndürmez; arayüz bunu açıkça belirtir.

#### D. Sunucu (`backend/app/`)
- `GET /api/health` model durumunu, `POST /api/analyze` tahmini, `GET /api/metrics` deney sonuçlarını döndürür.
- Model yoksa ya da bozuksa sahte tahmin üretilmez, **503** döner. Modelin ayrıştıramadığı adreste **422** döner.
- Girdi: yalnızca `http`/`https`, en çok 2048 karakter, boşluk ve görünmez karakter yok. Hedef adrese bağlanılmaz;
  testler ağ çağrılarını engelleyerek bunu doğrular.

#### E. Arayüz (`frontend/src/`)
- **Analiz:** sürükle-bırak, dosya seçme, yapıştırma, canlı kamera, elle giriş, çoklu QR seçimi; alan adı vurgulu ve
  tıklanamayan adres gösterimi. Canlı kamera yalnızca `https` veya `localhost` adresinde açılır.
- **Model performansı:** KareKalkan'ın (V15) iç test sonucu, diğer makine öğrenmesi modelleri ve literatürle doğruluk
  karşılaştırması, karmaşıklık matrisi. Raporlanan metrikler karmaşıklık matrisinden yeniden hesaplanıp denetlenir.
- **Geçmiş:** son 50 analiz, yalnızca tarayıcının `localStorage` alanında.
- **Demo modu** gerçek sonuçla karışmayacak şekilde her ekranda işaretlidir.

---

## 4. Model Geliştirme Süreci ve Bulgular

### 4.1 Sürümler

| Sürüm | Yöntem | Sonuç |
|---|---|---|
| V2 (3 Aralık) | Random Forest, 14 sayısal özellik | Kendi testinde %99,84 (22.212 URL). `path_length > 0` kısayolu: yolu olan normal sitelere zararlı dedi |
| V8 | TF-IDF + lojistik regresyon | `www` kısayolu: 5 gerçek zararsız QR'ın 4'ünde yanlış alarm |
| V11 – V14 | Ara sürümler | Aynı iç testte yakalama %41,7 → %70,0 |
| **V15 (12 Aralık)** | Karakter TF-IDF + doğrusal SVM + kalibrasyon | **Çalışan model.** V14 ile aynı kararlar; geniş denetim paketi |

### 4.2 Kök neden: kısayol öğrenme

İlk eğitim verisinde (78.949 URL) etiket, içeriğe bakmadan yalnızca adresin yapısından tahmin edilebiliyordu:

| Yapısal özellik | Normal | Zararlı |
|---|---:|---:|
| `www` ile başlıyor | %99,1 | %1,1 |
| Alan adından sonra yol var | %1,2 | %99,0 |
| `https` kullanıyor | %100 | %6,6 |

Yalnızca "www var mı" bilgisi AUC 0,990 veriyor. Eğitim ve test aynı kaynaklardan geldiği için bu durum %99,84 doğruluk
olarak görünüyordu. Bu nedenle V2 dönemindeki üçlü algoritma karşılaştırması (F1 0,99+) geçerli sayılmamaktadır. Denetim
betiği: `backend/scripts/kisayol_denetimi.py`.

### 4.3 Çalışan V15'in sonuçları (eşik 0,9157)

| Küme | n | Yakalama | Yanlış alarm | AUC | Kalibrasyon hatası (ECE) |
|---|---:|---:|---:|---:|---:|
| İç test | 3.603 | %70,0 | %1,5 | 0,974 | 0,023 |
| Phish360 (tanılama) | 2.005 | %75,9 | %1,6 | 0,973 | 0,035 |
| PhreshPhish harici | 992 | %71,7 | %2,4 | 0,960 | 0,043 |
| **Hyphen 2026 (zaman testi)** | 995 | **%64,4** | %4,7 | 0,951 | 0,111 |
| Mendeley QR görselleri | 524 | %49,3 | %1,0 | 0,857 | 0,095 |
| UCI PhiUSIIL | 171.903 | %39,2 | %2,1 | 0,832 | 0,091 |

İç testte doğruluk %83,5, kesinlik %98,2, F1 0,817 (TP 1.328, FN 568, FP 25, TN 1.682). Hyphen testinde şüpheli bandı dahil
uyarı oranı oltalamada %81,4, normal adreslerde %8,1.

**Gerçek QR denemesi (5 zararsız QR):** Adidas ×2 ve DeFacto zararlı, Voultage ve Puma şüpheli çıktı. Yanlış alarm 3/5;
örnek sayısı oran vermek için yetersizdir.

### 4.4 Literatürle kıyas

| Trad & Chehab veri setinde yöntem | Doğruluk | AUC |
|---|---:|---:|
| V15 mimarisi, aynı rastgele bölme, yeniden eğitilmiş | **%96,8** | 0,989 |
| V15 mimarisi, alan adına göre gruplu bölme | %95,2 | 0,983 |
| Lojistik regresyon (aynı karakter özellikleri) | %96,4 | 0,988 |
| XGBoost (52 sözcüksel özellik) | %90,0 | 0,962 |
| Random Forest (52 sözcüksel özellik) | %89,6 | 0,957 |
| Çalışan V15, yeniden eğitilmeden | %85,0 | 0,942 |
| LightGBM, QR pikselleri (Trad & Chehab 2025) | %82,9 | 0,911 |
| CNN, QR pikselleri (MDPI Electronics 2026) | %81,1 | 0,895 |

Makaleler QR'ın piksellerine, bu proje çözülmüş adrese bakar. Veri 2014 tarihli adreslerden üretilmiştir. Ayrıştırılamayan
392 adres zararlı sayılmıştır (368'i gerçekten oltalama).

PhiUSIIL veri setinde %99 bildiren sonuçlar büyük ölçüde kısayoldan gelir: normal adreslerin tamamı `https://www.` ile
başlar. Şema ve `www` verildiğinde yöntemimiz de %99,5, verilmediğinde %87,0 alır. Ayrıntı ve kaynaklar:
[LITERATUR_KARSILASTIRMA.md](LITERATUR_KARSILASTIRMA.md).

---

## 5. Görev Dağılımı ve Durum

| Sorumlu | Tamamlanan | Kalan |
|---|---|---|
| **Öğrenci 1 – veri** | Tehdit listesi toplama betiği ve 4 Kasım görüntüsü, 101.161 kayıtlık temiz set, sızıntısız bölme, EDA, veri kartı, QR/URL ayrıştırma, USOM ve Türkiye denetimleri | En az 200 zararsız gerçek QR; marka, kısa link ve platform listeleri; tam sayfa adresli normal veri; günlük toplamanın devreye alınması |
| **Öğrenci 2 – model** | V15 modeli ve önceki sürümler, eşik ve kalibrasyon, V15 model raporu | Eğitim kodunun ve veri tarifinin depoya konması; kendi verimizde LR / RF / XGBoost kıyası; hata analizi; V16 |
| **Öğrenci 3 – web ve entegrasyon** | Arayüz, sunucu, V15 entegrasyonu, üç bantlı karar, performans sayfası, otomatik testler, literatür kıyas deneyleri | Otomatik kabul kapısı; elle test listesi; kullanıcı denemesi; karar açıklaması; V16 entegrasyonu |
| **Ortak** | Literatür incelemesi, teknik belgeler | Final rapor, sunum, poster, TÜBİTAK 2209-A metni |

---

## 6. Doğrulama

28 Aralık 2026'da çalıştırıldı: backend 47, arayüz 109 ve uçtan uca 25 test geçti (1 test masaüstünde bilerek atlanıyor), tip kontrolü hatasız.

| Komut | Sonuç |
|---|---|
| `cd backend && pytest` | 47 geçti |
| `cd frontend && npm test` | 109 geçti |
| `cd frontend && npm run typecheck` | Hata yok |
| `cd frontend && npm run test:e2e` | 25 geçti, 1 atlandı (demo modunda, sistemdeki Chrome ile) |

Uçtan uca testler demo modunda çalışır; gerçek modelin sunucu üzerinden davranışı backend testlerinde sınanır.

---

## 7. Sınırlılıklar ve Riskler

1. **Yalnızca adres metni:** Sayfa içeriği, yönlendirme hedefi ve alan adı sahibi bilinmez. Ele geçirilmiş gerçek siteler ve
   kısaltılmış linklerin hedefi tespit edilemez.
2. **Yeni oltalama:** Hyphen testinde gerçeğe benzeyen alan adlarının yalnızca %57'si yakalanıyor.
3. **Marka kısa linkleri:** Rastgele görünen ürün kodları yanlış alarm üretiyor.
4. **Kalibrasyon:** Puan iç testte kalibre, yeni ve farklı kaynaklarda sapıyor; saha olasılığı olarak okunmamalı.
5. **Yeniden üretilebilirlik:** V15'in eğitim kodu ve verisi depoda yok; kısayol denetimi bu yüzden V15 verisinde yapılamadı.
6. **Gerçek QR kanıtı:** 5 örnekle sınırlı.
7. **Karşılaştırma:** Hyphen testinin zararsız sınıfı yalnızca teknoloji haberi bağlantılarından oluşuyor; QR'a özgü değil.

---

## 8. Sıradaki Adımlar

1. **V16:** V15'in metin puanı, alan adı özellikleriyle (Tranco sırası, marka benzerliği, barındırma platformu, isteğe bağlı
   RDAP yaşı) XGBoost'ta birleştirilir. Kabul: Hyphen testinde yakalama en az %85, yanlış alarm en çok %5; Trad kıyasında
   doğruluk en az %95. Plan: [V16_PLANI.md](V16_PLANI.md).
2. **Gerçek QR kabul kümesi:** en az 200 zararsız QR, yanlış alarm hedefi en çok %5.
3. **Yeniden üretilebilir eğitim** ve kendi verimizde algoritma karşılaştırması.
4. **Elle test (M1–M20) ve kullanıcı denemesi;** katılımcılı deneme için etik kurul gereği danışmana sorulmalı.
5. **Final rapor, sunum, poster ve TÜBİTAK 2209-A metni.**
