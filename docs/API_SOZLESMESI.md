# API sözleşmesi

Arayüz (frontend) ile model sunucusu (backend) arasındaki sözleşme. Arayüz her yanıtı bu yapıya göre doğrular;
uymayan yanıtları **göstermez** ve "beklenmeyen yanıt" hatası verir.

**Son güncelleme:** 29 Aralık 2026 · Örnekler çalışan **V15** modelinin gerçek yanıtlarıdır.

- Arayüzdeki karşılığı: `frontend/src/api/schemas.ts`
- Sunucudaki karşılığı: `backend/app/schemas.py`
- Sunucu çalışırken etkileşimli doküman: `http://127.0.0.1:8000/docs`

Bir alanı değiştirirseniz bu üç yeri birlikte güncelleyin.

## Genel kurallar

- Tüm gövdeler JSON, karakter kodlaması UTF-8.
- Olasılıklar ve metrikler 0 ile 1 arasında ondalık sayıdır (yüzde değil).
- Pozitif sınıf **zararlıdır**.
- Sunucu, analiz ettiği URL'ye **hiçbir zaman** bağlanmaz. Tahmin yalnızca URL metninden yapılır.
- Hata gövdesi: `{"detail": {"code": "...", "message": "..."}}`. İstek kurallara uymuyorsa (422) bunun yerine FastAPI'nin standart `detail` listesi döner.

---

## `POST /api/analyze`

Bir URL için model tahmini.

### İstek

```json
{ "url": "https://www.ornek.com.tr/menu?utm_source=afis&masa=12" }
```

| Alan | Tür | Kural |
|---|---|---|
| `url` | string | Zorunlu. En fazla 2048 karakter. `http://` veya `https://` ile başlamalı, bir alan adı ya da IP içermeli, boşluk ve görünmez karakter içermemeli. |

Arayüz kullanıcının girdisini önceden normalleştirir (ör. şemasız `ornek.com` → `https://ornek.com/`). Sunucu aynı kuralları tekrar uygular.

### Başarılı yanıt (200)

```json
{
  "prediction": "benign",
  "malicious_probability": 0.0886,
  "threshold": 0.9157,
  "model_name": "KareKalkan",
  "model_version": "1.0",
  "features": {
    "kanonik_sunucu": "ornek.com.tr",
    "kanonik_yol": "/menu",
    "kanonik_sorgu": "masa=12"
  },
  "top_features": null,
  "explanation_type": null
}
```

(Sayılar burada dört basamağa yuvarlandı.) `www.` ve `utm_source` modele gitmediği için `features` içinde de yoktur.

**Kararın anlamı (V15):**

| `prediction` | Koşul | Arayüzde |
|---|---|---|
| `"malicious"` | puan ≥ 0,9157 | Zararlı olabilir |
| `"uncertain"` | 0,66 ≤ puan < 0,9157 **veya** adreste ters bölü (`\`) var ve puan daha düşük | Şüpheli |
| `"benign"` | puan < 0,66 | Normal görünüyor (güvenlik garantisi değildir) |

Kararı arayüz hesaplamaz, sunucudan geleni gösterir. 0,66 sınırı yanıtta ayrıca dönmez; `backend/models/model_meta.json` içindedir.

| Alan | Tür | Zorunlu | Açıklama |
|---|---|---|---|
| `prediction` | `"malicious"` \| `"benign"` \| `"uncertain"` | Evet | Modelin kararı (yukarıdaki tablo) |
| `malicious_probability` | number (0–1) | Evet | Zararlı sınıf için risk puanı. İç testte kalibredir; yeni kaynaklarda sapar, gerçek hayattaki olasılık gibi okunmamalı. |
| `threshold` | number (0–1) \| null | Hayır | "Zararlı" eşiği. Verilirse arayüzde ölçer üzerinde çizgiyle gösterilir. |
| `model_name` | string | Evet | Arayüzde gösterilen model adı |
| `model_version` | string | Evet | Model sürümü |
| `features` | `{ad: sayı \| bool \| string \| null}` | Hayır (varsayılan `{}`) | Modelin bu URL için gördüğü girdi. V15'te sadeleştirilmiş adresin parçaları (`kanonik_sunucu`, `kanonik_yol`, `kanonik_sorgu`) ve varsa `uyari` metni; sayısal özellikli modellerde özellik değerleri |
| `top_features` | `[{name, importance}]` \| null | Hayır | Açıklama. V15 döndürmez (`null`). Verilmezse arayüz "Model bu tahmin için bir açıklama döndürmedi" yazar; açıklama uydurmaz. |
| `explanation_type` | `"local"` \| `"global"` \| null | Hayır | `local`: bu tahmine özgü (ör. SHAP; işaretli olabilir, + zararlıya iter). `global`: modelin genel özellik önemi; arayüz bunun bu bağlantıya özgü olmadığını belirtir. |

Özellik adlarının Türkçe karşılıkları `frontend/src/lib/featureLabels.ts` dosyasındadır. Listede olmayan adlar olduğu gibi gösterilir.

### Hatalar

| Durum | `detail.code` | Ne zaman | Arayüzün gösterdiği |
|---|---|---|---|
| 422 | — | URL genel kurallara uymuyor | "Sunucu bu bağlantıyı kabul etmedi" |
| 422 | `invalid_url` | URL genel kurallardan geçti ama V15'in ayrıştırıcısı kabul etmedi | "Sunucu bu bağlantıyı kabul etmedi" |
| 503 | `model_not_available` | `models/` klasöründe model yok, SHA-256 özeti tutmuyor veya dosya açılamadı | "Model henüz yüklenmedi" + nedeni |
| 500 | `feature_mismatch` | Özellik çıkarıcı, modelin beklediği özellikleri üretmedi (V15'te oluşmaz) | "Sunucuda bir hata oluştu" + eksik özellikler |
| 500 | `prediction_failed` | Model tahmin sırasında hata verdi | "Sunucuda bir hata oluştu" |

Arayüz ayrıca şunları ayrı ayrı ele alır: sunucuya hiç bağlanılamaması, zaman aşımı (`VITE_API_TIMEOUT_MS`), JSON olmayan yanıt ve sözleşmeye uymayan yanıt.

---

## `GET /api/health`

```json
{
  "status": "ok",
  "model_loaded": true,
  "model_name": "KareKalkan",
  "model_version": "1.0",
  "model_error": null,
  "metrics_available": true
}
```

Arayüz bu yanıtı üst çubuktaki durum etiketinde kullanır ("KareKalkan v1.0 hazır", "API bağlı, model yüklenmedi", "Model API'sine ulaşılamıyor"). Model yüklenemediyse
`model_loaded` `false` olur, `model_name` ve `model_version` `null` döner, nedeni `model_error` içinde yazar.

---

## `GET /api/metrics`

Deney sonuçları. Sunucu `backend/metrics/experiment_results.json` dosyasını döndürür; dosya yoksa **404** (`metrics_not_available`), bozuksa **500** (`metrics_invalid`).

Aynı biçimdeki bir dosya, arayüzdeki "Sonuç dosyası yükle (JSON)" düğmesiyle de açılabilir (demo modunda veya sunucudan sonuç gelmediğinde). Dosya elle yazılmaz:
`backend/scripts/generate_metrics.py` teslim paketindeki sonuçlardan ve çalışan modelden üretir.

Kısaltılmış örnek (listelerde yalnızca ilk kayıt):

```json
{
  "schema_version": "1.1",
  "is_demo": false,
  "title": "KareKalkan: iç test, literatür kıyası, değerlendirme kümeleri ve gerçek QR testi",
  "generated_at": "2026-12-29",
  "notes": "Kabul durumu: 12 hedeften 4 tanesi karşılandı. ...",
  "dataset": {
    "description": "PhreshPhish + Phish360; ...",
    "train_size": 13901,
    "test_size": 3603,
    "positive_ratio": 0.526228,
    "split_strategy": "Kayıtlı alan adı düzeyinde gruplu bölme (yerel PSL)"
  },
  "models": [
    {
      "id": "karekalkan",
      "name": "KareKalkan",
      "metrics": {
        "accuracy": 0.835415,
        "precision": 0.981523,
        "recall": 0.700422,
        "f1": 0.817482,
        "false_positive_rate": 0.014646,
        "roc_auc": 0.973896
      },
      "confusion_matrix": { "tn": 1682, "fp": 25, "fn": 568, "tp": 1328 },
      "feature_importance": [{ "name": "\"^aa-aa-\" → zararlı", "importance": 1.6468 }]
    }
  ],
  "evaluations": [
    {
      "id": "temporal_2026", "name": "Zaman testi: Hyphen 2026", "n": 995,
      "tp": 545, "fn": 301, "tn": 142, "fp": 7,
      "recall": 0.644208, "false_positive_rate": 0.04698, "roc_auc": 0.950688, "brier": 0.08423, "ece": 0.110912
    }
  ],
  "real_qr_tests": [
    {
      "source": "Voultage garanti belgesi", "url": "https://garanti.voultage.com",
      "expected": "normal", "score": 0.867943, "prediction": "uncertain", "correct": true
    }
  ],
  "goals": [
    { "name": "İç test yanlış alarm (FPR)", "target": "≤ %2,0", "actual": "%1,5", "met": true }
  ],
  "benchmarks": [
    {
      "id": "trad_chehab", "name": "Trad & Chehab quishing veri seti, 9.987 QR kod", "protocol": "Makalelerle aynı: ...",
      "rows": [
        {
          "model": "LightGBM (QR pikselleri)", "source": "Trad & Chehab 2025", "ours": false, "group": "literature",
          "accuracy": 0.8293, "f1": 0.8214, "roc_auc": 0.9106, "link": "https://arxiv.org/abs/2505.03451"
        }
      ]
    }
  ]
}
```

`benchmarks[].rows[].group` satırın sayfadaki yerini belirler: `ours` (KareKalkan), `ml_baseline` (diğer makine öğrenmesi
modelleri), `literature` (yayımlanmış sonuçlar). `null` olan satırlar yalnızca dosyada durur. Sayfa ilk kıyas kümesini,
`models[0]` kaydını ve `dataset.test_size` değerini kullanır.

| Alan | Zorunlu | Açıklama |
|---|---|---|
| `is_demo` | Evet | `true` ise arayüz sayfanın üstünde "Sentetik demo verisi" uyarısı gösterir. Gerçek sonuçlarda `false` olmalı. |
| `models[].metrics.*` | Evet (`roc_auc` hariç) | 0–1 arası. `false_positive_rate = fp / (fp + tn)` |
| `models[].confusion_matrix` | Hayır | `tn`, `fp`, `fn`, `tp` tam sayıları. Satır/sütun karışıklığını önlemek için bilinçli olarak dizi değil nesne. |
| `models[].roc_curve` | Hayır | `fpr` artan sırada noktalar; `sklearn.metrics.roc_curve` çıktısından üretilebilir. Sayfada gösterilmez. |
| `models[].feature_importance` | Hayır | En önemli özellikler; KareKalkan'da en ağır karakter parçaları. Sayfada gösterilmez. |
| `evaluations` | Hayır | Çalışan modelin farklı test kümelerindeki sonucu. `roc_auc`, `brier`, `ece` boş olabilir. |
| `real_qr_tests` | Hayır | Telefonla okutulmuş QR'ların sonucu. `expected`: `"normal"` veya `"zararlı"`. Zararsız bir QR'a "şüpheli" denmesi `correct: true` sayılır; yanlış alarm yalnızca "zararlı" kararıdır. |
| `goals` | Hayır | Kabul ölçütleri. `met`: `true`, `false` veya ölçülemediyse `null`. Tanımları: `docs/BITIRME_YOL_HARITASI.md` §8. |
| `benchmarks` | Hayır | Literatürle aynı veri setinde kıyas. `ours: false` satırları yayımlanmış çalışmalardan alınmıştır, `accuracy_std` ve `note` isteğe bağlıdır. |

Model sırası grafik renklerini belirler (1. model mavi, 2. turuncu, 3. yeşil, sonrakiler gri tonları). Modellerin sırasını deneyler arasında sabit tutun.

### Başka bir model için `models[]` kaydı üretmek

```python
import json
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, roc_curve, confusion_matrix

def model_report(model_id, name, y_true, y_prob, threshold=0.5, importances=None):
    y_pred = (y_prob >= threshold).astype(int)
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()
    fpr, tpr, _ = roc_curve(y_true, y_prob)
    step = max(1, len(fpr) // 60)  # grafiği hafif tutmak için seyrelt
    return {
        "id": model_id,
        "name": name,
        "metrics": {
            "accuracy": accuracy_score(y_true, y_pred),
            "precision": precision_score(y_true, y_pred, zero_division=0),
            "recall": recall_score(y_true, y_pred),
            "f1": f1_score(y_true, y_pred),
            "false_positive_rate": fp / (fp + tn),
            "roc_auc": roc_auc_score(y_true, y_prob),
        },
        "confusion_matrix": {"tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp)},
        "roc_curve": [{"fpr": float(f), "tpr": float(t)} for f, t in list(zip(fpr, tpr))[::step]] + [{"fpr": 1.0, "tpr": 1.0}],
        "feature_importance": importances,
    }
```

---

## Model ekibinin teslim edeceği dosyalar

`backend/models/` klasörüne:

| Dosya | Açıklama |
|---|---|
| `model.joblib` | V15 türünde paket; ya da `predict_proba()` olan model veya sklearn `Pipeline` |
| `lock.json` | `model.joblib` SHA-256 özeti ve eşik (V15 türü paketlerde zorunlu) |
| `model_meta.json` | Ad, sürüm ve karar sınırları; genel modellerde ayrıca özellik listesi (ayrıntılar `backend/models/README.md`) |

V15 kendi URL işleme adımlarını taşıdığı için başka ayar istemez. Sayısal özellik kullanan **başka bir** model konursa `.env`
içinde özellik çıkarım fonksiyonunun yolu da verilir:

```
QUISHING_FEATURE_EXTRACTOR=quishing_core.features:ozellik_cikar
```

Bu fonksiyon `str -> dict` olmalı, **ağ isteği yapmamalı** ve modeli eğitirken kullanılan fonksiyonla aynı olmalıdır.
(`quishing_core` örnek bir addır; depoda böyle bir paket yoktur.)
