# Quishing Tespit – Web Prototipi

**QR Kod Tabanlı Kimlik Avı (Quishing) Saldırılarının Makine Öğrenmesi ile Tespiti** bitirme projesinin web prototipi.

Kullanıcı bir QR kod görseli yükler, kamerayla tarar veya bağlantıyı elle girer. QR kod tarayıcıda çözülür, içindeki bağlantı
model sunucusuna gönderilir ve modelin risk puanı ile kararı (normal, şüpheli, zararlı) gösterilir. Bağlantı hiçbir
zaman açılmaz. Ayrı bir sayfada modelin test sonucu, diğer modellerle ve literatürle karşılaştırması vardır.

> **Durum (29 Aralık 2026):** Çalışan model **KareKalkan** (teknik sürüm adı V15; karakter TF-IDF + doğrusal SVM, kalibre). Araştırma prototipidir;
> 12 hedefin 4'ü karşılandı ve model paketi gerçek kullanıma hazır değil olarak işaretli.
>
> | Test (çalışan V15, eşik 0,916) | Yakalama | Yanlış alarm |
> |---|---:|---:|
> | İç test, hiç görülmemiş siteler (3.603 URL) | %70,0 | %1,5 |
> | Hyphen 2026, yeni çıkan oltalama (995 URL) | %64,4 (şüpheli dahil %81,4) | %4,7 (şüpheli dahil %8,1) |
> | Kendi çektiğimiz zararsız QR'lar (5 adet) | – | 3/5 |
>
> Yayımlanmış quishing veri setinde (Trad & Chehab) aynı yöntem o setin eğitim kısmıyla eğitilince **%96,8** doğruluk
> alıyor (makaledeki en iyi: %82,9). Çalışan model o veriyi hiç görmeden %85,0 alıyor.

![Analiz sayfası: uydurma bir banka adresi için "Zararlı olabilir" sonucu](docs/gorseller/analiz.png)

## Klasörler

| Klasör | İçerik | Sorumlu |
|---|---|---|
| [`frontend/`](frontend) | Web arayüzü: QR okuma, sonuç ekranı, performans sayfası | Öğrenci 3 |
| [`backend/`](backend) | Model sunucusu, sunucunun yüklediği model (`models/`), ölçüm betikleri ve sonuçlar (`metrics/`) | Öğrenci 3 |
| [`modeller/`](modeller) | Modelin teslim paketleri: `v15/` (çalışan model ve raporu), `v8_eski/` (bırakılan model) | Öğrenci 2 |
| [`veri/`](veri) | Veri toplama, temizleme, veri setleri, veri raporları | Öğrenci 1 |
| [`docs/`](docs) | Bütün belgeler | Ortak |

## Belgeler

| Ne arıyorsunuz? | Belge |
|---|---|
| Projeyi sıfırdan, teknik terim bilmeden anlamak | [Teknik rehber](docs/SISTEM_VE_TEKNIK_REHBER.md) |
| Kapsam, mimari, bulgular, sınırlılıklar | [Proje raporu](docs/PROJE_RAPORU.md) |
| Benzer çalışmalarla karşılaştırma | [Literatür karşılaştırması](docs/LITERATUR_KARSILASTIRMA.md) |
| Hedefler, hangisi karşılandı, kim ne yaptı | [Yol haritası](docs/BITIRME_YOL_HARITASI.md) |
| Çalışan modelin raporu | [V15 raporu](modeller/v15/RAPOR.md) |
| Sıradaki model | [V16 planı](docs/V16_PLANI.md) |
| Arayüz ile sunucu arasındaki JSON biçimi | [API sözleşmesi](docs/API_SOZLESMESI.md) |
| Otomatik ve elle testler | [Test senaryoları](docs/TEST_SENARYOLARI.md) |

## İçindekiler

1. [Hızlı başlangıç (demo modu)](#1-hızlı-başlangıç-demo-modu)
2. [Gerçek modelle çalıştırma (API modu)](#2-gerçek-modelle-çalıştırma-api-modu)
3. [Çalışan model ve model değiştirme](#3-çalışan-model-ve-model-değiştirme)
4. [Deney sonuçları](#4-deney-sonuçları)
5. [Testler](#5-testler)
6. [Mimari](#6-mimari)
7. [Güvenlik ve doğruluk ilkeleri](#7-güvenlik-ve-doğruluk-ilkeleri)
8. [Henüz tamamlanmamış bölümler](#8-henüz-tamamlanmamış-bölümler)
9. [Veri kaynakları ve uyarı](#9-veri-kaynakları-ve-uyarı)

## Gereksinimler

- Node.js 20 veya üstü (22 önerilir)
- Python 3.10 – 3.13 (yalnızca backend için; model scikit-learn 1.6.1 ile kaydedildi. Denenen sürüm: 3.13)

```bash
git clone https://github.com/redusx/quishing-tespit.git
cd quishing-tespit
```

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

`.env` içinde `VITE_API_MODE=demo` olduğunda sonuçlar **bir makine öğrenmesi modelinden gelmez**. `frontend/src/api/demoAnalyzer.ts`
içindeki birkaç sabit kural, arayüzün her durumunu denemeye yetecek sahte yanıtlar üretir:

| Bağlantı | Demo sonucu |
|---|---|
| IP adresli (`http://192.168.1.10/...`) | Zararlı |
| `giris`, `login`, `dogrula`, `verify`, `hesap`, `sifre`, `odeme`, `guncelle` gibi kelimeler içeren | Zararlı |
| `.xyz`, `.top`, `.click`, `.zip`, `.icu` uzantılı | Zararlı |
| `bit.ly`, `t.co`, `tinyurl.com` gibi kısaltıcılar | Şüpheli |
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
python3 -m venv .venv              # Windows: python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8000
```

`http://127.0.0.1:8000/docs` adresinde API dokümanı açılır. V15 modeli depoda, `backend/models/` içindedir; ayrıca bir
şey indirmek gerekmez. Model dosyası eksik ya da bozuksa `/api/analyze` **503** döner (sunucu sahte tahmin üretmez).

**Terminal 2, frontend:** (bölüm 1'deki `npm install` ve `.env` adımlarını yaptıysanız doğrudan `.env` ayarına geçin)

```bash
cd frontend
npm install
cp .env.example .env
# .env dosyasında VITE_API_MODE=demo satırını VITE_API_MODE=api yapın
npm run dev
```

Çalıştığını görmek için `http://localhost:5173` sayfasında şu adresleri deneyin (bağlantılar açılmaz):

| Adres | Beklenen sonuç |
|---|---|
| `https://www.turkiye.gov.tr/` | Normal görünüyor |
| `https://tr.wikipedia.org/wiki/QR_kod` | Normal görünüyor |
| `https://tr.wikipedia.org\wiki\QR_kod` | Şüpheli: aynı adres ters bölüyle yazılmış, gizleme sayılır |
| `https://giris.ornekbank-dogrula.xyz/hesap` (uydurma) | Zararlı olabilir |

Geliştirme sunucusu `/api` isteklerini `BACKEND_PROXY_TARGET` adresine (varsayılan `http://127.0.0.1:8000`) yönlendirir,
bu yüzden CORS ayarı gerekmez. Üst çubuktaki etiket bağlantı durumunu gösterir:

| Etiket | Anlamı |
|---|---|
| KareKalkan v1.0 hazır | Backend çalışıyor, model yüklü |
| API bağlı, model yüklenmedi | Backend çalışıyor, `models/` klasörü boş, dosya bozuk veya model açılamadı (fareyle üzerine gelince neden görünür) |
| Model API'sine ulaşılamıyor | Backend kapalı veya adres yanlış |

**Telefonla deneme:** Backend açıkken `frontend/` içinde `npm run dev:telefon` çalıştırın ve aynı Wi-Fi'daki telefonda
terminalde `Network:` satırında yazan `https://…:5173` adresini açın. Tarayıcılar canlı kamerayı yalnızca `https` veya
`localhost` adresinde açtığı için bu komut kendinden imzalı bir sertifika kullanır; telefon ilk açılışta güvenlik uyarısı
gösterir, kendi bilgisayarınızın adresi olduğunu kontrol edip devam edin. Yalnızca güvendiğiniz bir ağda kullanın.

Arayüzü ayrı bir sunucuda yayınlarken `VITE_API_BASE_URL` değerine backend'in tam adresini yazın ve backend `.env`
dosyasındaki `QUISHING_CORS_ORIGINS` listesine arayüzün adresini ekleyin.

---

## 3. Çalışan model ve model değiştirme

### 3.0 Bağlı olan model: KareKalkan (V15)

| Dosya | Görevi |
|---|---|
| `backend/models/model.joblib` | Eğitilmiş V15 paketi (yaklaşık 2,9 MB) |
| `backend/models/lock.json` | Dosyanın SHA-256 özeti ve eşik; tutmazsa model yüklenmez |
| `backend/models/model_meta.json` | `"model_type": "v15_bundle"`, ad, sürüm, şüpheli bandının alt sınırı (0,66) |
| `backend/app/v15_risk.py` | Kanonikleştirme, karakter dizileri ve puanlama (teslim paketindeki `risk.py` ile aynı) |
| `backend/app/v15_predictor.py` | Üç bantlı karar ve ters bölü kuralı |

Karar: puan ≥ 0,9157 → **zararlı**, 0,66 – 0,9157 → **şüpheli**, altı → **normal**. "Normal" güvenlik garantisi değildir.
Modelin raporu ve teslim paketi `modeller/v15/` klasöründedir; eğitim kodu (`train.py`, `data.py`) ve eğitim verisi henüz depoda yoktur.

`joblib` dosyaları açılırken kod çalıştırabilir. Yalnızca ekibin teslim ettiği, özeti doğrulanmış dosyaları kullanın.

V15 kendi işlem hattını taşıdığı için `QUISHING_FEATURE_EXTRACTOR` ayarını kullanmaz. Aşağıdaki 3.1 – 3.4 adımları,
sayısal özellik kullanan **başka bir** scikit-learn/XGBoost modeli denemek isteyenler içindir.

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
  "model_name": "Örnek model",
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

### Kontrol listesi (model değiştirirken)

- [ ] `model.joblib` ve `model_meta.json` → `backend/models/`
- [ ] Model kütüphanesi ve sürümü → `backend/requirements.txt`
- [ ] Özellik çıkarıcı → `backend/.env` içinde `QUISHING_FEATURE_EXTRACTOR` (V15 türü paketlerde gerekmez)
- [ ] `backend/scripts/generate_metrics.py` yeniden çalıştırıldı, performans sayfası yeni modeli gösteriyor
- [ ] Yeni özellik adları için Türkçe etiketler → `frontend/src/lib/featureLabels.ts` (isteğe bağlı)
- [ ] `frontend/.env` içinde `VITE_API_MODE=api`
- [ ] Üst çubukta "… hazır" yazısı görünüyor

Yanıt yapısı değişirse yalnızca `backend/app/schemas.py`, `frontend/src/api/schemas.ts` ve gerekirse
`frontend/src/api/analyzer.ts` içindeki `toAnalysisResult` fonksiyonu güncellenir. Sözleşme: [docs/API_SOZLESMESI.md](docs/API_SOZLESMESI.md).

---

## 4. Deney sonuçları

API modunda performans sayfası KareKalkan'ın iç test sonucunu, aynı veride diğer makine öğrenmesi modelleri
ve literatürle doğruluk karşılaştırmasını ve karmaşıklık matrisini gösterir. Diğer test kümeleri, gerçek QR denemesi ve 12
hedefin durumu sayfada gösterilmez; sonuç dosyasında ve [proje raporunda](docs/PROJE_RAPORU.md) durur. Kaynağı
`modeller/v15/` içindeki sonuç tabloları ve çalışan modeldir. Dosyayı yeniden üretmek için:

```bash
cd backend
.venv/bin/python scripts/generate_metrics.py
```

Literatür kıyasının deneyleri ayrıdır: `backend/scripts/benchmark/trad_chehab_benchmark.py`.

Model performansı sayfası üç kaynaktan veri alabilir:

1. **Demo modunda:** uygulamayla gelen sentetik örnek (`frontend/src/demo/demoMetrics.json`, `"is_demo": true`).
2. **API modunda:** `GET /api/metrics`, yani `backend/metrics/experiment_results.json` dosyası.
3. **Demo modunda veya sunucudan sonuç gelmediğinde:** sayfadaki "Sonuç dosyası yükle (JSON)" düğmesi.

Dosya biçimi: [docs/API_SOZLESMESI.md](docs/API_SOZLESMESI.md). Gerçek sonuçlarda `"is_demo": false` yazar.
Sayfa, raporlanan metrikleri karmaşıklık matrisinden yeniden hesaplar ve tutarsızlık varsa uyarı gösterir.

---

## 5. Testler

```bash
# Frontend birim ve bileşen testleri
cd frontend && npm test

# Uçtan uca testler (ilk seferde tarayıcıyı indirin)
npx playwright install chromium
npm run test:e2e

# Backend testleri (sanal ortam etkinken)
cd backend && pytest
```

29 Aralık 2026 sonucu: backend 47, arayüz 109, uçtan uca 25 test geçti (1 test masaüstünde bilerek atlanır).

İstenen 10 test senaryosunun hangi dosyada olduğu ve 20 maddelik manuel test listesi: [docs/TEST_SENARYOLARI.md](docs/TEST_SENARYOLARI.md).

---

## 6. Mimari

```
Tarayıcı                                                    Sunucu (FastAPI)
┌──────────────────────────────────────────────┐            ┌──────────────────────────────┐
│ Görsel / kamera / elle URL                    │            │ POST /api/analyze             │
│        │                                      │            │   URL doğrulama (ağsız)       │
│        ▼                                      │            │   kanonikleştirme             │
│ QR çözme (zxing-wasm, tarayıcıda)             │            │   TF-IDF + SVM + kalibrasyon  │
│        │                                      │  yalnızca  │   üç bant: normal/şüpheli/    │
│        ▼                                      │  URL metni │   zararlı                     │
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
| `frontend/src/charts/` | Model özeti, doğruluk karşılaştırması, karmaşıklık matrisi |
| `frontend/src/metrics/` | Deney sonuçlarının yüklenmesi ve tutarlılık kontrolü |
| `backend/app/main.py` | Uç noktalar |
| `backend/app/v15_risk.py`, `v15_predictor.py` | Çalışan model: puanlama ve üç bantlı karar |
| `backend/app/predictor.py` | Model türünü seçme; özellik tablosu kullanan diğer modeller için yükleyici |
| `backend/app/schemas.py` | Sunucu tarafı sözleşme (pydantic) |
| `backend/app/features_example.py` | Başka bir model denemek için örnek özellik çıkarıcı (V15 kullanmaz) |
| `backend/scripts/generate_metrics.py` | Performans sayfasının verisini üretir |
| `backend/scripts/kisayol_denetimi.py` | Veri setinde kısayol (www, yol, https) denetimi |
| `backend/scripts/benchmark/` | Literatür veri setleriyle kıyas deneyleri |

Kullanılan başlıca kütüphaneler: React 19, Vite, Tailwind CSS 4, zxing-wasm (ZXing-C++), zod, tldts,
FastAPI, pydantic, scikit-learn 1.6.1, joblib. Testler: Vitest, Testing Library, Playwright, pytest.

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
| Yeni çıkan oltalama | Yakalama %64,4 (hedef %85) | V16: alan adı popülerliği, marka benzerliği, platform bilgisi ([docs/V16_PLANI.md](docs/V16_PLANI.md)) |
| Marka kısa linkleri | 5 zararsız QR'ın 3'üne "zararlı" | V16 ve marka kısa link verisi |
| Gerçek QR testi | 5 örnek | En az 200 zararsız gerçek QR |
| Yeniden üretilebilirlik | Eğitim kodu ve verisi depoda yok | Öğrenci 2'den `train.py`, `data.py` ve veri tarifi |
| Algoritma karşılaştırması | Yalnızca literatür veri setlerinde yapıldı | Kendi eğitim verimizde LR / RF / XGBoost, çapraz doğrulama, istatistiksel test |
| Karar açıklaması | V15 tahmin başına açıklama döndürmüyor | Etkili karakter parçalarının API'ye eklenmesi |
| Yayınlama | Yok | Sunum için yerel çalıştırma yeterli; istenirse Docker ve bir barındırma servisi eklenebilir |
| Kullanıcı denemeleri | Manuel test listesi hazır, uygulanmadı | Katılımcılarla yapılacak denemeler için etik kurul onayı gerekebilir |

---

## 9. Veri kaynakları ve uyarı

> **Uyarı:** `veri/` ve `backend/metrics/dis_kumeler/` içindeki CSV dosyalarında gerçek oltalama bağlantıları vardır.
> Hiçbirini açmayın; yalnızca metin olarak kullanın.

| Kaynak | Nerede kullanıldı |
|---|---|
| PhreshPhish, Phish360 | V15'in eğitimi ve iç testi (dosyaları depoda yok) |
| Trad & Chehab 2025 (CC BY 4.0), PhiUSIIL / UCI #967 (CC BY 4.0) | Literatür kıyası |
| Hyphen-14 Mobile QR Scanner Quishing Dataset 2026 (CC0) | Zaman testi |
| Galadima 2025, Mendeley Data | QR görseli testi |
| LegitPhish, OpenPhish, USOM, Tranco | İlk veri seti ve denetimler (`veri/`) |

Bağlantılar ve lisans ayrıntıları: [`backend/metrics/dis_kumeler/KAYNAK.md`](backend/metrics/dis_kumeler/KAYNAK.md),
[`veri/teslim/VERI_KAYNAKLARI_VE_ETIKETLEME.md`](veri/teslim/VERI_KAYNAKLARI_VE_ETIKETLEME.md).
