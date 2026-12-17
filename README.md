# Quishing Tespit – Web Prototipi

**QR Kod Tabanlı Kimlik Avı (Quishing) Saldırılarının Makine Öğrenmesi ile Tespiti** bitirme projesinin web prototipi.

Kullanıcı bir QR kod görseli yükler, kamerayla tarar veya bağlantıyı elle girer. QR kod tarayıcıda çözülür, içindeki bağlantı
model sunucusuna gönderilir ve modelin zararlı olma olasılığı, kararı ve gerekçeleri gösterilir. Ayrı bir sayfada
Logistic Regression, Random Forest ve XGBoost modellerinin deney sonuçları tablo ve grafiklerle karşılaştırılır.

> **Durum (16 Aralık 2026):** Şu an V15 modeli bağlı (karakter TF-IDF + LinearSVC, kalibre).
> - Literatürle aynı veri ve düzende karşılaştırma (Trad & Chehab: %96,8 doğruluk, literatür %82,9) ve toparlama planı:
>   [docs/LITERATUR_KARSILASTIRMA.md](docs/LITERATUR_KARSILASTIRMA.md)
> - Hedef–durum karşılaştırması, gerçek dünyaya hazır model mimarisi ve görev dağılımı:
>   [docs/BITIRME_YOL_HARITASI.md](docs/BITIRME_YOL_HARITASI.md)

```
quishing-prototype/
├── frontend/   React + TypeScript + Vite + Tailwind CSS arayüzü
├── backend/    FastAPI model sunucusu (entegrasyon iskeleti)
└── docs/       API sözleşmesi ve test senaryoları
```

## İçindekiler

1. [Hızlı başlangıç (demo modu)](#1-hızlı-başlangıç-demo-modu)
2. [Gerçek modelle çalıştırma (API modu)](#2-gerçek-modelle-çalıştırma-api-modu)
3. [Gerçek makine öğrenmesi modelini bağlama](#3-gerçek-makine-öğrenmesi-modelini-bağlama)
4. [Gerçek deney sonuçlarını gösterme](#4-gerçek-deney-sonuçlarını-gösterme)
5. [Testler](#5-testler)
6. [Mimari](#6-mimari)
7. [Güvenlik ve doğruluk ilkeleri](#7-güvenlik-ve-doğruluk-ilkeleri)
8. [Henüz tamamlanmamış bölümler](#8-henüz-tamamlanmamış-bölümler)

## Gereksinimler

- Node.js 20 veya üstü (22 önerilir)
- Python 3.10 veya üstü (yalnızca backend için)

---

## 1. Hızlı başlangıç (demo modu)

Backend gerekmez. Arayüzün tüm ekranlarını denemek için:

```bash
cd frontend
npm install
cp .env.example .env      # Windows: copy .env.example .env
npm run dev
```

Tarayıcıda `http://localhost:5173` adresini açın.

### Demo modu nedir?

`.env` içinde `VITE_API_MODE=demo` olduğunda sonuçlar **bir makine öğrenmesi modelinden gelmez**. `src/api/demoAnalyzer.ts`
içindeki birkaç sabit kural, arayüzün her durumunu denemeye yetecek sahte yanıtlar üretir:

| Bağlantı | Demo sonucu |
|---|---|
| IP adresli (`http://192.168.1.10/...`) | Zararlı |
| `giris`, `login`, `dogrula`, `verify`, `hesap`, `sifre`, `odeme`, `guncelle` gibi kelimeler içeren | Zararlı |
| `.xyz`, `.top`, `.click`, `.zip`, `.icu` uzantılı | Zararlı |
| `bit.ly`, `t.co`, `tinyurl.com` gibi kısaltıcılar | Belirsiz |
| Diğerleri | Normal |

Demo sonuçlarının gerçek tahminle karışmaması için:

- Her sayfanın üstünde kapatılamayan, taramalı bir **"Demo modu"** şeridi vardır.
- Her sonuç panelinde **"Demo sonucu: model tarafından üretilmedi"** etiketi ve farklı bir açıklama metni bulunur.
- Model adı "Demo kuralları (model değil)" olarak görünür.
- Geçmişteki demo kayıtları "Demo" etiketiyle işaretlenir.
- Sonucun kaynağı (`demo`/`api`) yanıttan değil, onu üreten servisten alınır; demo yanıtı hiçbir koşulda gerçek sonuç olarak işaretlenemez.

Model performansı sayfasındaki örnek veriler de **sentetiktir** ve sayfada "Sentetik demo verisi" uyarısıyla gösterilir.

---

## 2. Gerçek modelle çalıştırma (API modu)

İki terminal açın.

**Terminal 1, backend:**

```bash
cd backend
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8000
```

`http://127.0.0.1:8000/docs` adresinde API dokümanı açılır. Model henüz eklenmediyse `/api/analyze` **503** döner;
bu beklenen davranıştır (sunucu sahte tahmin üretmez).

**Terminal 2, frontend:**

```bash
cd frontend
# .env dosyasında:  VITE_API_MODE=api
npm run dev
```

Geliştirme sunucusu `/api` isteklerini `BACKEND_PROXY_TARGET` adresine (varsayılan `http://127.0.0.1:8000`) yönlendirir,
bu yüzden CORS ayarı gerekmez. Üst çubuktaki etiket bağlantı durumunu gösterir:

| Etiket | Anlamı |
|---|---|
| Random Forest v1.0 hazır | Backend çalışıyor, model yüklü |
| API bağlı, model yüklenmedi | Backend çalışıyor, `models/` klasörü boş veya model açılamadı (fareyle üzerine gelince neden görünür) |
| Model API'sine ulaşılamıyor | Backend kapalı veya adres yanlış |

Arayüzü ayrı bir sunucuda yayınlarken `VITE_API_BASE_URL` değerine backend'in tam adresini yazın ve backend `.env`
dosyasındaki `QUISHING_CORS_ORIGINS` listesine arayüzün adresini ekleyin.

---

## 3. Gerçek makine öğrenmesi modelini bağlama

Bu prototip modeli **eğitmez** ve kendi başına tahmin üretmez. Model ekibinin üç şey teslim etmesi yeterlidir:

### 3.1 `backend/models/model.joblib`

```python
import joblib
joblib.dump(model, "backend/models/model.joblib")   # predict_proba() olan model veya sklearn Pipeline
```

Modelin kütüphanesini (scikit-learn, xgboost, lightgbm) eğitimde kullanılan **aynı sürümle** `backend/requirements.txt`
dosyasına ekleyin. Aksi halde model açılamaz.

### 3.2 `backend/models/model_meta.json`

```json
{
  "model_name": "Random Forest",
  "model_version": "1.0",
  "feature_names": ["url_length", "domain_length", "has_ip_address", "has_https", "special_character_count"],
  "threshold": 0.5,
  "positive_label": 1,
  "uncertain_band": [0.4, 0.6],
  "explanation": "auto"
}
```

`feature_names` modelin eğitimde gördüğü sütunlarla aynı sırada olmalı. Diğer alanlar: `backend/models/README.md`.

### 3.3 Özellik çıkarım fonksiyonu

Model hangi kodla eğitildiyse sunucu da URL'den özellikleri **aynı kodla** çıkarmalıdır. `backend/app/features_example.py`
yalnızca bir örnektir. Model ekibinin fonksiyonunu `backend/.env` içinde gösterin:

```
QUISHING_FEATURE_EXTRACTOR=quishing_core.features:ozellik_cikar
```

Fonksiyon bir URL alır, `{özellik_adı: değer}` sözlüğü döndürür ve **ağ isteği yapmaz**. Modelin beklediği bir özellik
eksikse sunucu tahmin yapmaz, eksik özelliklerin adlarıyla hata döner.

### 3.4 Açıklamalar (neden riskli?)

`model_meta.json` içindeki `explanation` alanı:

| Değer | Arayüzde |
|---|---|
| `"shap"` | "Bu karara en çok etki eden özellikler" (tahmine özgü; `shap` paketi kurulu olmalı) |
| `"global"` / `"auto"` | "Modelin genel olarak en çok kullandığı özellikler" ve bunun bu bağlantıya özgü olmadığı notu |
| `"none"` | "Model bu tahmin için bir açıklama döndürmedi" |

Arayüz, modelin döndürmediği bir açıklamayı hiçbir zaman göstermez.

### Kontrol listesi

- [ ] `model.joblib` ve `model_meta.json` → `backend/models/`
- [ ] Model kütüphanesi ve sürümü → `backend/requirements.txt`
- [ ] Özellik çıkarıcı → `backend/.env` içinde `QUISHING_FEATURE_EXTRACTOR`
- [ ] Yeni özellik adları için Türkçe etiketler → `frontend/src/lib/featureLabels.ts` (isteğe bağlı)
- [ ] `frontend/.env` içinde `VITE_API_MODE=api`
- [ ] Üst çubukta "… hazır" yazısı görünüyor

Yanıt yapısı değişirse yalnızca `backend/app/schemas.py`, `frontend/src/api/schemas.ts` ve gerekirse
`frontend/src/api/analyzer.ts` içindeki `toAnalysisResult` fonksiyonu güncellenir. Sözleşme: `docs/API_SOZLESMESI.md`.

---

## 4. Gerçek deney sonuçlarını gösterme

Model performansı sayfası üç kaynaktan veri alabilir:

1. **Demo modunda:** uygulamayla gelen sentetik örnek (`frontend/src/demo/demoMetrics.json`, `"is_demo": true`).
2. **API modunda:** `GET /api/metrics`, yani `backend/metrics/experiment_results.json` dosyası.
3. **Her iki modda:** sayfadaki "Sonuç dosyası yükle (JSON)" düğmesi.

Biçim ve sklearn ile dosyayı üreten örnek kod: `docs/API_SOZLESMESI.md`. Gerçek sonuçlarda `"is_demo": false` yazın.
Sayfa, raporlanan metrikleri karmaşıklık matrisinden yeniden hesaplar ve tutarsızlık varsa uyarı gösterir.

---

## 5. Testler

```bash
# Frontend birim ve bileşen testleri
cd frontend && npm test

# Uçtan uca testler (ilk seferde tarayıcıyı indirin)
npx playwright install chromium
npm run test:e2e

# Backend testleri
cd backend && pytest
```

İstenen 10 test senaryosunun hangi dosyada olduğu ve 20 maddelik manuel test listesi: `docs/TEST_SENARYOLARI.md`.

---

## 6. Mimari

```
Tarayıcı                                                    Sunucu (FastAPI)
┌──────────────────────────────────────────────┐            ┌──────────────────────────────┐
│ Görsel / kamera / elle URL                    │            │ POST /api/analyze             │
│        │                                      │            │   URL doğrulama               │
│        ▼                                      │            │   özellik çıkarımı (ağsız)    │
│ QR çözme (zxing-wasm, tarayıcıda)             │            │   model.predict_proba         │
│        │                                      │  yalnızca  │   açıklama (SHAP / önem)      │
│        ▼                                      │  URL metni │                               │
│ İçerik türü (URL? Wi-Fi? SMS?)  ──URL──►  Analyzer ───────►│ GET /api/metrics              │
│        │ URL değilse: genel uyarı             │            │ GET /api/health               │
│        ▼                                      │            └──────────────────────────────┘
│ Sonuç paneli, geçmiş (localStorage)           │
└──────────────────────────────────────────────┘
```

| Klasör / dosya | Görevi |
|---|---|
| `frontend/src/qr/` | QR çözme (`decoder.ts`), dosya doğrulama, kamera taraması |
| `frontend/src/lib/` | URL doğrulama ve ayrıştırma, QR içerik türü, biçimlendirme, hata mesajları |
| `frontend/src/api/schemas.ts` | API sözleşmesi ve yanıt doğrulama (zod) |
| `frontend/src/api/analyzer.ts` | `Analyzer` arayüzü ve modlar arası seçim |
| `frontend/src/api/apiAnalyzer.ts` | Gerçek backend istemcisi |
| `frontend/src/api/demoAnalyzer.ts` | Demo modu (model değildir) |
| `frontend/src/pages/` | Analiz, Model performansı, Geçmiş sayfaları |
| `frontend/src/charts/` | Recharts grafikleri, karmaşıklık matrisi, metrik tablosu |
| `frontend/src/metrics/` | Deney sonuçlarının yüklenmesi ve tutarlılık kontrolü |
| `backend/app/main.py` | Uç noktalar |
| `backend/app/predictor.py` | Model yükleme, tahmin, açıklama |
| `backend/app/schemas.py` | Sunucu tarafı sözleşme (pydantic) |
| `backend/app/features_example.py` | Örnek özellik çıkarıcı (değiştirilecek) |

Kullanılan başlıca kütüphaneler: React 19, Vite, Tailwind CSS 4, Recharts, zxing-wasm (ZXing-C++), zod, tldts,
FastAPI, pydantic, joblib. Testler: Vitest, Testing Library, Playwright, pytest.

---

## 7. Güvenlik ve doğruluk ilkeleri

- **Bağlantılar açılmaz.** Çözülen URL hiçbir yerde tıklanabilir bağlantı olarak gösterilmez; yalnızca kopyalanabilir. Ne
  tarayıcı ne sunucu hedef siteye istek gönderir (backend testlerinde ağ çağrıları engellenerek doğrulanır).
- **Görsel sunucuya gönderilmez.** QR çözme tarayıcıda WebAssembly ile yapılır; `.wasm` dosyası uygulamayla birlikte
  paketlenir, harici CDN kullanılmaz.
- **Girdi doğrulama iki tarafta.** Yalnızca `http`/`https`, en fazla 2048 karakter, boşluk ve görünmez karakter yok.
  `javascript:`, `data:` gibi şemalar reddedilir. Dosyalarda tür, uzantı, boyut ve dosya imzası kontrol edilir.
- **XSS.** Tüm metinler React tarafından kaçışlanarak düz metin olarak basılır; `dangerouslySetInnerHTML` kullanılmaz.
- **Yanıt doğrulama.** Sözleşmeye uymayan backend yanıtları gösterilmez.
- **Kesin hüküm yok.** Her sonuçta tahminin güvenlik garantisi olmadığı yazar.
- **Gizlilik.** Geçmiş yalnızca tarayıcının `localStorage` alanında tutulur. İsteklere çerez ve referrer eklenmez.
  Wi-Fi QR'larındaki parolalar ekranda maskelenir.

---

## 8. Henüz tamamlanmamış bölümler

| Bölüm | Durum | Ne bekleniyor |
|---|---|---|
| Gerçek model | Yok | Model ekibinden `model.joblib`, `model_meta.json`, özellik çıkarıcı (bölüm 3) |
| Deney sonuçları | Sentetik örnek | Gerçek değerlendirmeden üretilmiş `experiment_results.json` (bölüm 4) |
| Özellik çıkarıcı | Örnek | `backend/app/features_example.py` yerine model ekibinin kodu |
| Türkçe özellik adları | Yaygın adlar hazır | Modelin gerçek özellik adlarına göre `featureLabels.ts` güncellenmeli |
| Yayınlama | Yok | Sunum için yerel çalıştırma yeterli; istenirse Docker ve bir barındırma servisi eklenebilir |
| Kullanıcı denemeleri | Manuel test listesi hazır | Katılımcılarla yapılacak denemeler için etik kurul onayı gerekebilir |
