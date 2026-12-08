# Quishing Tespit Bitirme Projesi – Kapsam, Mimari ve Durum Raporu

**Proje Başlığı:** QR Kod Tabanlı Kimlik Avı (Quishing) Saldırılarının Makine Öğrenmesi ile Tespiti  
**Çalışma Alanı:** `/Users/donme/quishing-prototype`  
**Rapor Tarihi:** 2026-12-03  

---

## 1. Yönetici Özeti ve Bitirme Projesi Bağlamı

Bu rapor, `quishing-prototype` klasöründeki tüm dosya, betik, veri seti, model, doküman ve testlerin taranmasıyla oluşturulmuş teknik durum ve mimari analizidir.

Bitirme projesinin hedeflenen kapsamı (3 öğrenci, 10 haftalık plan) dört temel çıktıya dayanmaktadır:
1. QR kodların yönlendirdiği bağlantılardan URL ve alan adı özelliklerini çıkaran, normal ve zararlı QR kodları ayırt eden **çalışan bir prototip / analiz hattı**,
2. Farklı makine öğrenmesi algoritmalarının (Logistic Regression, Random Forest, XGBoost) doğruluk, F1 ve yanlış alarm oranı (FPR) bakımından **karşılaştırmalı deney sonuçları**,
3. En başarılı modelin entegre edildiği **kullanılabilir bir web arayüzü** ve test senaryoları,
4. **Bitirme projesi raporu**, sunum/poster ve **TÜBİTAK 2209-A** başvurusunda kullanılabilecek yöntem-bulgu altyapısı.

### Genel Mevcut Durum Özeti

Depo incelendiğinde projenin tüm ana katmanlarının ayrı teslim paketleri halinde geliştirildiği görülmektedir:
- **Veri toplama, QR çözümleme, URL ayrıştırma ve veri hazırlama katmanı** ([`quishing-projesi/quishing-projesi/`](quishing-projesi/quishing-projesi/README.md)) büyük ölçüde tamamlanmıştır (101.161 kayıtlık ana veri seti, 478.084 kayıtlık ham tehdit havuzu, EDA, veri kartı, literatür ve Türkiye/USOM denetimleri).
- **Eğitilmiş ML modeli teslim paketi** ([`Ogrenci3_Teslim_V2/`](Ogrenci3_Teslim_V2/README.md)) içinde 14 özellikli, 150 ağaçlı bir **Random Forest** modeli (`optimize_model.joblib`) ve bağımsız doğrulama/çıkarım betikleri bulunmaktadır.
- **Web arayüzü ve FastAPI sunucu iskeleti** ([`frontend/`](frontend/package.json), [`backend/`](backend/app/main.py), [`docs/`](docs/API_SOZLESMESI.md)) tam sözleşmeli, güvenlik odaklı ve test senaryolu olarak hazırlanmıştır.

**Güncel Entegrasyon Durumu (Tamamlandı):**
- `Ogrenci3_Teslim_V2/optimize_model.joblib` → `backend/models/model.joblib` olarak entegre edildi ve `backend/models/model_meta.json` oluşturuldu (`Random Forest 1.0`, 14 özellik, eşik `0.5`).
- `backend/app/quishing_features.py` oluşturularak `backend/.env` içinde `QUISHING_FEATURE_EXTRACTOR=app.quishing_features:ozellikleri_cikar` bağlandı (`test_verisi.csv` üzerindeki 22.212 kayıtta 0 özellik farkı ve 0 skor farkı doğrulandı).
- `backend/.venv` sanal ortamı kuruldu ve tüm backend bağımlılıkları (`fastapi`, `uvicorn`, `scikit-learn==1.6.1`, `tldextract==5.3.0`, `xgboost`) yüklendi.
- `backend/scripts/generate_metrics.py` çalıştırılarak gerçek `egitim_verisi.csv` / `test_verisi.csv` üzerinde Logistic Regression, Random Forest (`model.joblib`) ve XGBoost karşılaştırmalı `backend/metrics/experiment_results.json` (`"is_demo": false`) üretildi.
- `frontend/.env` `VITE_API_MODE=api` moduna geçirildi, `frontend/src/lib/featureLabels.ts` içine modelin 14 özelliğinin Türkçe karşılıkları eklendi ve test/tip kontrolü hataları giderildi.

---

## 2. Depo Envanteri (Klasör ve Dosya Yapısı)

```text
quishing-prototype/
├── README.md                          # Web prototipi ana kılavuzu (kurulum, mimari, güvenlik, eksikler)
├── .gitignore
├── docs/                              # Sistem entegrasyon sözleşmeleri
│   ├── API_SOZLESMESI.md              # Frontend–Backend JSON sözleşmesi ve sklearn metrik üretici örneği
│   └── TEST_SENARYOLARI.md            # 10 otomatik test + 20 manuel test kontrol listesi
├── backend/                           # FastAPI model sunucusu (entegrasyon katmanı)
│   ├── .env.example                   # Ortam değişkeni şablonu (QUISHING_FEATURE_EXTRACTOR vb.)
│   ├── requirements.txt               # Çalışma bağımlılıkları
│   ├── requirements-dev.txt           # Test bağımlılıkları (pytest, httpx, scikit-learn)
│   ├── app/
│   │   ├── main.py                    # FastAPI uç noktaları: /api/health, /api/analyze, /api/metrics
│   │   ├── config.py                  # Settings ve .env yükleyici (MAX_URL_LENGTH = 2048)
│   │   ├── schemas.py                 # Pydantic v2 istek/yanıt ve metrik şemaları
│   │   ├── url_validation.py          # Sunucu tarafı ağsız URL doğrulama
│   │   ├── predictor.py               # JoblibPredictor, ModelMeta, SHAP/global önem, 503/500 yönetimi
│   │   ├── metrics_store.py           # experiment_results.json okuyucu ve şema doğrulayıcı
│   │   └── features_example.py        # ÖRNEK özellik çıkarıcı (gerçek modelinkiyle değiştirilmeli)
│   ├── models/
│   │   └── README.md                  # model.joblib + model_meta.json bekleniyor (şu an boş)
│   ├── metrics/
│   │   ├── README.md                  # experiment_results.json bekleniyor
│   │   └── experiment_results.example.json  # Sentetik demo deney sonuçları (is_demo: true)
│   └── tests/                         # conftest.py, test_api.py, test_metrics_store.py, test_predictor.py, test_url_validation.py
├── frontend/                          # React 19 + TypeScript + Vite 7 + Tailwind CSS 4 web prototipi
│   ├── .env / .env.example            # VITE_API_MODE=demo, VITE_MAX_UPLOAD_MB=5, proxy hedefi 127.0.0.1:8000
│   ├── package.json / vite.config.ts / playwright.config.ts / tsconfig*.json
│   ├── e2e/                           # Playwright masaüstü ve mobil (Pixel 7) E2E testleri
│   └── src/
│       ├── App.tsx / config.ts / main.tsx / index.css
│       ├── api/                       # analyzer.ts, apiAnalyzer.ts, demoAnalyzer.ts, client.ts, schemas.ts, types.ts, useBackendHealth.ts
│       ├── qr/                        # decoder.ts (zxing-wasm), fileValidation.ts, useCameraScanner.ts
│       ├── lib/                       # contentType.ts, urlInput.ts, featureLabels.ts, format.ts, errors.ts
│       ├── pages/                     # AnalyzePage.tsx, MetricsPage.tsx, HistoryPage.tsx
│       ├── components/                # AppHeader, AppFooter, DemoBanner, QrDropzone, CameraPanel, UrlForm, FinderFrame, result/*
│       ├── charts/                    # MetricsTable, MetricsCharts (Recharts), ConfusionMatrix, ChartParts, chartTheme
│       ├── metrics/                   # metricsSource.ts, consistency.ts
│       ├── history/                   # historyStore.ts, useHistory.ts (tarayıcı localStorage, son 50 kayıt)
│       ├── routing/                   # useHashRoute.ts
│       └── demo/                      # demoMetrics.json (sentetik demo verisi)
├── Ogrenci3_Teslim_V2/                # Eğitilmiş Random Forest model teslim paketi (7.6 MB model)
│   ├── README.md                      # Model özellikleri, kısıtları ve V2 kontrol notları
│   ├── optimize_model.joblib          # Eğitilmiş RandomForestClassifier (150 ağaç, 14 özellik)
│   ├── optimize_model_bilgi.json      # Model hiperparametreleri, 14 özellik listesi, eşik=0.5, CV skorları
│   ├── url_ayristir.py                # Öğrenci 1 URL ayrıştırıcısının birebir kopyası
│   ├── ozellikler.py                  # URL'den özellik çıkarma (V2 query_param_count düzeltmeli)
│   ├── tahmin.py                      # CLI ve Python tahmin modülü (tahmin_et)
│   ├── entegrasyon_kontrol.py         # Eğitim CSV özellikleri ile kod çıktısı uyum kontrolü
│   ├── son_kontrol.py                 # Eğitim/test CSV tam uyum + girdi testleri + özellik önem grafiği
│   └── requirements.txt               # Sabitlenmiş sürümler (scikit-learn==1.6.1, pandas==2.3.3, tldextract==5.3.0...)
└── quishing-projesi/
    └── quishing-projesi/              # Öğrenci 1 & Öğrenci 2 veri, QR/URL, EDA ve denetim deposu
        ├── README.md
        ├── requirements.txt
        ├── .github/workflows/gunluk_toplama.yml  # Günlük 08:00 TR otomatik tehdit URL toplama aksiyonu
        ├── src/
        │   ├── qr/qr_coz.py           # zxing-cpp + OpenCV + WeChat QR çözücü ve içerik türü belirleyici
        │   ├── url/url_ayristir.py    # Çevrimdışı tldextract tabanlı URL normalizasyon ve ayrıştırma
        │   └── veri/                  # toplama.py + USOM API, sözlük ve Türkiye özellik karşılaştırma betikleri (12 betik)
        ├── veri_hazirla.py / ana_veri_seti_olustur.py / veriyi_bol.py / veriyi_ayir_duzeltilmis.py / ...
        ├── qr_dayaniklilik_testi.py / qr_goruntu_test.py / qr_test_gorselleri.py / qr_url_entegrasyon_test.py
        ├── eda_raporu_olustur.py / veri_karti_olustur.py / tranco_indir.py / tranco_karsilastir.py / turkiye_test_adaylari.py
        ├── tests/                     # test_ayristirma.py + qr_ornekleri/ (normal_url.png, wifi.png, normal_metin.png)
        ├── data/
        │   ├── raw/                   # master.csv (478.084 kayıt, 34 MB), 2026-11-04.csv, master_yedek.csv
        │   ├── external/              # url_features_extracted1.csv (LegitPhish), tranco_normal_adaylari.csv (10.000), tranco_manifest.json
        │   ├── processed/             # ana_veri_seti.csv (101.161), egitim_verisi.csv (78.949), test_verisi.csv (22.212), usom_inceleme.csv (477.784), turkiye_test_adaylari*.csv vb.
        │   └── denetim/               # 2 seviyeli USOM eşleşme, Türkiye özellik analizleri, PNG grafikleri, 200 kayıtlık denetim
        ├── ogrenci2_teslim/           # Model aşamasına teslim edilen paket (egitim/test CSV, veri_karti.md, EDA_RAPORU.md, LITERATUR_INCELEMESI.md, 2 PDF, TESLIM_NOTU.md)
        ├── ogrenci2_teslim_guncel.zip.zip
        └── rapor/                     # 12 adet Excel/CSV denetim raporu ve boş literatur_tablosu.csv şablonu
```

---

## 3. Sistem Mimarisi ve Veri Akışı

### 3.1 Genel Mimari Diyagramı

```mermaid
flowchart LR
    subgraph VeriKatmani["1. Veri ve Hazırlama (quishing-projesi)"]
        LP["LegitPhish\n(100.861 işlenmiş)"] --> ANA["ana_veri_seti.csv\n(101.161 kayıt)"]
        OP["OpenPhish\n(300 oltalama)"] --> ANA
        ANA --> SPLIT["GroupShuffleSplit\n(kayitli_alan_adi bazlı)"]
        SPLIT --> TR["egitim_verisi.csv (78.949)"]
        SPLIT --> TE["test_verisi.csv (22.212)"]
        RAW["Günlük Toplama\n(OpenPhish + USOM + URLhaus)"] --> USOM["Yan Havuzlar:\nUSOM (477.784) & Tranco (10.000)\n(Eğitime dahil edilmedi)"]
    end

    subgraph ModelKatmani["2. ML Modeli (Ogrenci3_Teslim_V2)"]
        TR --> RF["Random Forest\n(150 ağaç, 14 özellik)"]
        RF --> JOB["optimize_model.joblib\n+ optimize_model_bilgi.json"]
        OZ["ozellikler.py\n+ url_ayristir.py"] --> RF
    end

    subgraph WebKatmani["3. Web Prototipi (frontend + backend)"]
        UI["Tarayıcı (React + Vite)\nGörsel / Kamera / Manuel URL"] --> WASM["zxing-wasm\n(Tarayıcı içi QR çözme)"]
        WASM --> CT["İçerik Türü Ayrımı\n(URL / Wi-Fi / SMS / Metin...)"]
        CT -- "Yalnızca HTTP/HTTPS URL" --> API["FastAPI Backend\nPOST /api/analyze"]
        API --> VAL["url_validation.py\n(Ağ isteği yapmaz)"]
        VAL --> PRED["predictor.py\n(Şu an models/ BOŞ -> 503)"]
        DEMO["demoAnalyzer.ts\n(Aktif: VITE_API_MODE=demo)"] -. "Demo Modu" .-> CT
    end

    JOB -. "Henüz bağlanmadı" .-> PRED
```

### 3.2 Katman Katman Teknik İnceleme

#### A. Veri Toplama ve Hazırlama Hattı (`quishing-projesi/quishing-projesi`)
- **Günlük Otomatik Toplama:** `.github/workflows/gunluk_toplama.yml` her gün Türkiye saatiyle 08:00'de (`0 5 * * *` UTC) `src/veri/toplama.py` betiğini çalıştıracak şekilde yapılandırılmıştır. OpenPhish, USOM ve URLhaus listelerini **listelenen URL'lere asla istek atmadan** indirir ve `data/raw/master.csv` (478.084 kayıt) dosyasında toplar.
- **Ana Eğitim/Test Veri Seti:**
  - Kaynak 1: **LegitPhish** (Potpelwar ve diğerleri, 2025; orijinal 101.219 kayıt) → tekrar, eksik etiket ve geçersiz URL temizliği sonrası **100.861 kayıt** (37.380 Normal, 63.481 Oltalama; kaynak etiketleri `0=Phishing, 1=Legitimate` iken projede `0=Normal, 1=Oltalama` olarak çevrilmiştir).
  - Kaynak 2: **OpenPhish** → **300 oltalama kaydı** (etiket = 1).
  - Birleşim (`ana_veri_seti.csv`): **101.161 kayıt** (37.380 Normal [%36,95], 63.781 Oltalama [%63,05]), 32 sütun, 0 eksik etiket, 0 tekrarlı URL.
- **Veri Sızıntısız Bölme (`veriyi_bol.py` / `veri_bolme_raporu.txt`):**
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
   - `qr_dayaniklilik_testi.py`: 3 sentetik QR görseli (`normal_url.png`, `wifi.png`, `normal_metin.png`) × 5 görüntü koşulu (Orijinal, Bulanık, Düşük çözünürlük, Eğik, Perspektif) = **15/15 (%100)** çözümleme başarısı (sentetik test).
2. **Web İstemci Modülü (`frontend/src/qr/` ve `frontend/src/lib/`):**
   - `decoder.ts`: `zxing-wasm` (ZXing-C++ WebAssembly) ile **tamamen tarayıcıda** çalışır; `.wasm` dosyası uygulamayla paketlenir (harici CDN yok, görsel sunucuya gönderilmez). Tek görselde en fazla 8 QR kod çözebilir (`maxNumberOfSymbols: 8`).
   - `fileValidation.ts`: PNG/JPEG/WebP boyut (varsayılan 5 MB), uzantı ve dosya başlığı **magic-byte imzası** kontrolü yapar (uzantısı değiştirilmiş sahte görselleri reddeder).
   - `useCameraScanner.ts`: Canlı kamera taraması destekler.
   - `contentType.ts`: 11 QR içerik türünü tanır (`url`, `wifi`, `sms`, `phone`, `email`, `contact`, `geo`, `calendar`, `crypto`, `other-scheme`, `text`). Wi-Fi QR'larındaki parolayı (`P:`) maskeler; yalnızca `url` türünü model analizine yönlendirir.

#### C. URL Ayrıştırma ve Özellik Mühendisliği
- `url_ayristir.py` (hem `quishing-projesi` hem `Ogrenci3_Teslim_V2` içinde **birebir aynı kod**):
  - `hxxp`/`[.]` etkisizleştirmesini geri alır, şema yoksa `http://` ekler, `tldextract.TLDExtract(suffix_list_urls=())` ile çevrimdışı ayrıştırır, `ipaddress` ve `idna`/Punycode (`xn--`) tespiti yapar.
- `ozellikler.py` (Modelin kullandığı **14 sayısal özellik** — `optimize_model_bilgi.json` `deney: "B"`):
  1. `url_length`
  2. `has_ip_address`
  3. `dot_count`
  4. `url_entropy`
  5. `token_count`
  6. `subdomain_count`
  7. `query_param_count`
  8. `tld_length`
  9. `path_length`
  10. `has_hyphen_in_domain`
  11. `number_of_digits`
  12. `suspicious_file_extension` (`.exe`, `.scr`, `.bat`, `.cmd`, `.js`, `.vbs`, `.ps1`, `.zip`)
  13. `domain_name_length`
  14. `percentage_numeric_chars`
- **Önemli Metodolojik Karar:** Veri setindeki 15 sayısal özellikten `https_flag`, model eğitiminde **bilinçli olarak çıkarılmıştır**. EDA raporuna göre Normal (0) kayıtların %100'ü HTTPS iken Oltalama (1) kayıtlarının yalnızca %5,5'i HTTPS olduğu için bu özellik yapay bir veri sızıntısı/kolay kestirim riski taşımaktadır.
- **V2 Düzeltmesi:** `veri_hazirla.py` içinde `len(parse_qsl(sorgu))` kullanılırken `Ogrenci3_Teslim_V2/ozellikler.py` içinde `sum("=" in alan and bool(alan.split("=", 1)[1]) for alan in sorgu.split("&"))` kullanılmıştır (sorgu parametreleri yalnızca `&` ile ayrılır ve boş değerler sayılmaz).

#### D. Eğitilmiş Makine Öğrenmesi Modeli (`Ogrenci3_Teslim_V2/`)
- **Algoritma:** `RandomForestClassifier(n_estimators=150)` (`scikit-learn==1.6.1`, Python 3.9'da eğitilmiş).
- **Karar Eşiği:** `0.5` (`1` = oltalama şüphesi, `0` = düşük model riski).
- **Kayıtlı CV Performansı (`optimize_model_bilgi.json`):** `selection_metric = pooled_oof_f1`, `cv_f1 = 0.99586`, `cv_recall = 0.99914`.
- **Kayıtlı Test Kümesi Performansı (`Ogrenci3_Teslim_V2/README.md`):** 22.212 test kaydında 22.177 doğru, 28 yanlış alarm (FP), 7 kaçırılan pozitif (FN).
- **Kısıt Notu (README'den):** Aynı veri kaynaklarına ait tutulan test setidir; bağımsız gerçek dünya doğrulaması değildir ve OpenPhish testte yalnızca 29 kayıt içermektedir.

#### E. Backend API (`backend/app/`)
- **Framework:** FastAPI + Pydantic v2 + Joblib.
- **Uç Noktalar:**
  - `GET /api/health` — Sunucu, model yüklenme durumu (`model_loaded`, `model_error`) ve metrik mevcudiyeti.
  - `POST /api/analyze` — URL doğrulama → özellik çıkarımı (ağ isteği olmadan) → `predict_proba` → karar (`malicious`, `benign`, `uncertain`) + `top_features` (`shap`, `global`, `auto`, `none`). Model yoksa **sahte tahmin üretmez**, HTTP **503** (`model_not_available`) döner. Eksik özellikte HTTP **500** (`feature_mismatch`) döner.
  - `GET /api/metrics` — `backend/metrics/experiment_results.json` dosyasını her istekte okur; yoksa HTTP **404** döner.
- **Güvenlik:** Hedef URL'ye kesinlikle bağlanmaz; `url_validation.py` ile en fazla 2048 karakter, yalnızca `http`/`https`, boşluk/görünmez karakter engeli ve geçerli alan adı/IP zorunluluğu (`localhost` reddedilir) uygular.

#### F. Frontend Web Prototipi (`frontend/src/`)
- **Yığın:** React 19, TypeScript 5.9, Vite 7, Tailwind CSS 4, Recharts 3, Zod 4, `tldts` 7, `zxing-wasm` 2.2.
- **Sayfalar (Hash Routing):**
  1. **Analiz (`AnalyzePage.tsx`):** QR görseli sürükle-bırak/seçim, panodan yapıştırma (`Ctrl+V` / `Cmd+V`), canlı kamera taraması, elle URL girişi, çoklu QR seçimi, URL dışı içerik uyarısı, `ProbabilityMeter`, `UrlAnatomy` (kayıtlı alan adı vurgulu; **tıklanabilir bağlantı yok**, yalnızca kopyala düğmesi), `TopFeatures` ve `FeatureTable`.
  2. **Model Performansı (`MetricsPage.tsx`):** Özet metrik tablosu, Recharts grup ve tekil bar grafikleri (F1, Yanlış Alarm Oranı), ROC eğrisi, model bazlı karmaşıklık matrisi ve özellik önemi grafiği. JSON yükleme düğmesi içerir ve `consistency.ts` ile raporlanan metriklerin karmaşıklık matrisiyle tutarlılığını otomatik denetler.
  3. **Analiz Geçmişi (`HistoryPage.tsx`):** Son 50 analizi yalnızca tarayıcı `localStorage`'da tutar; iki aşamalı temizleme onayı içerir.
- **Demo/API İzolasyonu:** `Analyzer` soyutlaması sayesinde sonuç kaynağı (`demo` / `api`) API yanıtından değil servisten atanır. Demo modunda üstte taramalı banner, sonuç kartında "Demo sonucu" etiketi ve metrik sayfasında "Sentetik demo verisi" uyarısı gösterilir.

---

## 4. Bitirme Projesi Planı ile Mevcut Durum Eşleştirmesi

Fotoğrafta verilen 3 öğrencili, 10 haftalık çalışma planına göre mevcut depo durumu:

| Sorumluluk / Aşama | Planlanan İşler | Depodaki Mevcut Durum | Eksik / Kalan İşler |
|---|---|---|---|
| **Öğrenci 1** | Literatür, veri toplama, QR/URL ayrıştırma, veri setinin hazırlanması | `qr_coz.py`, `url_ayristir.py`, `toplama.py`, GitHub Actions günlük toplama, `master.csv` (478K+), LegitPhish+OpenPhish birleştirme, `GroupShuffleSplit` bölme, QR dayanıklılık testi (15/15) ve USOM/Tranco/Türkiye analizleri tamamlanmış. | `rapor/literatur_tablosu.csv` boş şablon kalmış (asıl literatür incelemesi `ogrenci2_teslim/LITERATUR_INCELEMESI.md` ve PDF'inde bulunuyor). |
| **Öğrenci 2** | Özellik mühendisliği, modelleme, çapraz doğrulama, performans analizi | `egitim_verisi.csv`, `test_verisi.csv`, `EDA_RAPORU.md`, `veri_karti.md`, `VERI_KAYNAKLARI_VE_ETIKETLEME.md`, `Akademik_Rapor_Veri_Hazirlama_Son_Duzenleme.pdf` ve Random Forest `optimize_model.joblib` çıktısı mevcut. | **Logistic Regression, Random Forest ve XGBoost** karşılaştırmalı model eğitim/hiperparametre/CV/hata analizi betikleri ve bunlardan üretilmiş gerçek `experiment_results.json` dosyası depoda yok. |
| **Öğrenci 3** | Web arayüzü, model entegrasyonu, test senaryoları, sonuç görselleştirme | Web arayüzü (`frontend/`), FastAPI iskeleti (`backend/`), `API_SOZLESMESI.md`, `TEST_SENARYOLARI.md`, `Ogrenci3_Teslim_V2/` aday tahmin paketi hazır. | Model (`optimize_model.joblib`) ve özellik çıkarıcı (`ozellikler.py`) henüz `backend/models/` ve `backend/.env` ile web arayüzüne bağlanmamış; `frontend/.env` halen `demo` modunda. |
| **Ortak** | Araştırma sorusu, rapor yazımı, TÜBİTAK 2209-A formu ve sunum | Literatür ve veri hazırlama PDF/Markdown raporları mevcut; arayüz deney sonuçlarını doğrudan okuyacak altyapıya sahip. | Gerçek 3 model karşılaştırma tabloları/grafikleri, manuel kullanıcı denemeleri (M1–M20), final bitirme projesi raporu, poster/sunum ve TÜBİTAK 2209-A başvuru metni. |

---

## 5. Tespit Edilen Boşluklar, Uyumsuzluklar ve Riskler

### 5.1 Kritik Entegrasyon Boşlukları

1. **`backend/models/` boşluğu:** `backend/app/predictor.py` dosyası `backend/models/model.joblib` ve `backend/models/model_meta.json` beklemektedir. Eğitilmiş model ise farklı adlarla [`Ogrenci3_Teslim_V2/optimize_model.joblib`](Ogrenci3_Teslim_V2/optimize_model.joblib) ve [`Ogrenci3_Teslim_V2/optimize_model_bilgi.json`](Ogrenci3_Teslim_V2/optimize_model_bilgi.json) dosyalarında durmaktadır. Meta şema alanları (`model_name`, `model_version`, `feature_names`, `threshold`, `positive_label`, `explanation`) henüz `model_meta.json` formatına dönüştürülmemiştir.
2. **Özellik çıkarıcı bağlantısı yok:** `backend/.env` henüz oluşturulmamıştır (`.env.example` içinde varsayılan `app.features_example:extract_features` tanımlıdır). Ayrıca [`Ogrenci3_Teslim_V2/ozellikler.py`](Ogrenci3_Teslim_V2/ozellikler.py) içinde `from url_ayristir import url_ayristir` düz (flat) import kullanıldığı için backend paketinden doğrudan `importlib.import_module` ile yüklenirken `PYTHONPATH` veya paket yolu uyarlaması gerekecektir.
3. **Backend bağımlılıkları eksik:** [`backend/requirements.txt`](backend/requirements.txt) içinde `scikit-learn==1.6.1` ve `tldextract==5.3.0` halen yorum satırıdır; mevcut ortamda `fastapi`, `uvicorn`, `httpx` paketleri kurulu değildir.
4. **Frontend Demo modunda:** [`frontend/.env`](frontend/.env) içinde `VITE_API_MODE=demo` ayarlıdır.
5. **Gerçek deney sonuçları yok:** `backend/metrics/experiment_results.json` dosyası mevcut değildir; arayüzdeki performans sayfası yalnızca sentetik `demoMetrics.json` veya `experiment_results.example.json` verisini gösterebilmektedir.
6. **Türkçe özellik etiketi uyumsuzluğu:** [`frontend/src/lib/featureLabels.ts`](frontend/src/lib/featureLabels.ts) içindeki örnek etiket adlarının bir kısmı (`digit_count`, `digit_ratio`, `domain_length`, `entropy`) modelin gerçek 14 özellik adıyla (`number_of_digits`, `percentage_numeric_chars`, `domain_name_length`, `url_entropy`, `dot_count`, `token_count`, `query_param_count`, `tld_length`, `has_hyphen_in_domain`, `suspicious_file_extension`) eşleşmemektedir. Bu özellikler arayüzde hata vermez ancak Türkçe etiket yerine ham İngilizce anahtar adıyla görünür.

### 5.2 Doğrulama ve Test Bulguları (Bu Taramada Gözlemlenen)

Bu tarama sırasında çalıştırılan komutlardan elde edilen gerçek sonuçlar aşağıdadır:

- **Backend pytest (`cd backend && python3 -m pytest -v`):** **31 passed, 1 skipped** (`test_metrics_store.py`, `test_predictor.py`, `test_url_validation.py` geçti; `test_api.py` sistemde `fastapi` kurulu olmadığı için atlandı).
- **Veri/QR/URL pytest (`cd quishing-projesi/quishing-projesi && python3 -m pytest -v`):** **15 passed, 1 skipped** (`test_ayristirma.py` URL ve QR boş görsel testleri geçti; `test_qr_gidis_donus` sistemde `qrcode` paketi kurulu olmadığı için atlandı).
- **Frontend birim testleri (`cd frontend && npm test` — Vitest 3.2.7, Node v25.2.1):** **10 test dosyası / 104 test başarısız**. Başlıca nedenler:
  - Ortamdaki `Node v25.2.1` sürümünün yerleşik `--localstorage-file` davranışı nedeniyle `src/test/setup.ts` içindeki `window.localStorage?.clear()` çağrısının `TypeError: window.localStorage?.clear is not a function` hatası vermesi (`README.md` Node 20 veya 22 önermektedir),
  - `src/qr/decoder.test.ts` dosyasının `node` ortamında çalışırken `setup.ts` içindeki `window` referansına takılması,
  - `src/qr/fileValidation.test.ts` içinde `file.slice(...).arrayBuffer is not a function` jsdom hatası.
- **Frontend tip kontrolü (`cd frontend && npm run typecheck`):** `e2e/helpers.ts:12` içinde `document` tipi tanınmadığı için **2 TypeScript hatası (`TS2584`)** verdi; `src/` uygulama kodunda tip hatası raporlanmadı.
- **E2E (`npm run test:e2e`):** Bu taramada çalıştırılmadı.

### 5.3 Metodolojik ve Veri Hijyeni Notları

- **Veri ve model sınırlılıkları:** Ana eğitim/test setindeki zararlı URL'lerin ezici çoğunluğu LegitPhish kaynaklıdır (63.481/63.781); OpenPhish test setinde yalnızca 29 kayıtla temsil edilmektedir. Gerçek QR fotoğrafları ve canlı kullanıcı denemeleri henüz yapılmamıştır.
- **Depo hijyeni:** `quishing-projesi/quishing-projesi/` şeklinde iç içe klasör yapısı, yedek betikler (`veri_hazirla_yedek.py`, `veri_bol.yedek.py`, `turkiye_ayni_yontem_ozellik_karsilastirmasi_eski.py`), sıkıştırılmış arşiv (`ogrenci2_teslim_guncel.zip.zip`) ve bazı betik/raporlarda geliştiriciye özel mutlak yol referansları (`C:\Users\Mahmut\...`, `~/Desktop/Quishing_Ogrenci2`) bulunmaktadır.

---

## 6. Tam Entegrasyon ve Teslim İçin Önerilen Adımlar

1. **Modeli Backend'e Bağlama:**
   - `Ogrenci3_Teslim_V2/optimize_model.joblib` dosyasını `backend/models/model.joblib` olarak kopyalayın.
   - `optimize_model_bilgi.json` verilerinden `backend/models/model_meta.json` dosyasını oluşturun (`model_name: "Random Forest"`, `model_version: "1.0"`, `feature_names`: 14 özellik, `threshold: 0.5`, `positive_label: 1`, `explanation: "auto"`).
   - `Ogrenci3_Teslim_V2/ozellikler.py` ve `url_ayristir.py` dosyalarını backend içinden içe aktarılabilir temiz bir modüle (ör. `backend/app/quishing_features.py`) taşıyın ve `backend/.env` içinde `QUISHING_FEATURE_EXTRACTOR` olarak tanımlayın.
   - `backend/requirements.txt` içine `scikit-learn==1.6.1` ve `tldextract==5.3.0` ekleyip sanal ortam (`.venv`) kurun.
2. **Gerçek Deney Sonuçlarını Üretme ve Depoya Ekleme:**
   - Logistic Regression, Random Forest ve XGBoost modellerinin aynı `egitim_verisi.csv` / `test_verisi.csv` üzerinde çalıştırıldığı eğitim ve değerlendirme betiğini depoya ekleyin.
   - `docs/API_SOZLESMESI.md` şemasına uygun gerçek `backend/metrics/experiment_results.json` (`"is_demo": false`) dosyasını üretin.
3. **Arayüz Tamamlama ve Doğrulama:**
   - `frontend/src/lib/featureLabels.ts` sözlüğüne modelin 14 özelliğinin Türkçe karşılıklarını ekleyin.
   - `frontend/.env` içinde `VITE_API_MODE=api` yaparak gerçek backend ile uçtan uca doğrulayın.
   - Node 22 (LTS) ortamında `npm test`, `npm run typecheck` (`tsconfig.node.json` / `e2e` için `DOM` lib kontrolüyle) ve `npm run test:e2e` testlerini, Python `.venv` ortamında `backend/tests/test_api.py` dahil tüm `pytest` testlerini geçirin.
4. **Bitirme Teslimi ve TÜBİTAK 2209-A:**
   - `TEST_SENARYOLARI.md` içindeki 20 maddelik manuel test listesini ve gerçek kamera QR tarama denemelerini tamamlayıp sonuçları final rapora ekleyin.
   - Yedek dosyaları ve iç içe kopya klasörleri temizleyerek teslim öncesi depo düzenini sadeleştirin.
