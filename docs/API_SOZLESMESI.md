# API sözleşmesi

Arayüz (frontend) ile model sunucusu (backend) arasındaki sözleşme. Arayüz her yanıtı bu yapıya göre doğrular;
uymayan yanıtları **göstermez** ve "beklenmeyen yanıt" hatası verir.

- Arayüzdeki karşılığı: `frontend/src/api/schemas.ts`
- Sunucudaki karşılığı: `backend/app/schemas.py`
- Sunucu çalışırken etkileşimli doküman: `http://127.0.0.1:8000/docs`

Bir alanı değiştirirseniz bu üç yeri birlikte güncelleyin.

## Genel kurallar

- Tüm gövdeler JSON, karakter kodlaması UTF-8.
- Olasılıklar ve metrikler 0 ile 1 arasında ondalık sayıdır (yüzde değil).
- Pozitif sınıf **zararlıdır**.
- Sunucu, analiz ettiği URL'ye **hiçbir zaman** bağlanmaz. Tahmin yalnızca URL metninden yapılır.
- Hata gövdesi: `{"detail": {"code": "...", "message": "..."}}`. Doğrulama hatalarında (422) FastAPI'nin standart `detail` listesi döner.

---

## `POST /api/analyze`

Bir URL için model tahmini.

### İstek

```json
{ "url": "https://giris.ornekbank-dogrula.xyz/hesap?id=8f3a" }
```

| Alan | Tür | Kural |
|---|---|---|
| `url` | string | Zorunlu. En fazla 2048 karakter. `http://` veya `https://` ile başlamalı, bir alan adı ya da IP içermeli, boşluk ve görünmez karakter içermemeli. |

Arayüz kullanıcının girdisini önceden normalleştirir (ör. şemasız `ornek.com` → `https://ornek.com/`). Sunucu aynı kuralları tekrar uygular.

### Başarılı yanıt (200)

```json
{
  "prediction": "malicious",
  "malicious_probability": 0.94,
  "threshold": 0.5,
  "model_name": "Random Forest",
  "model_version": "1.0",
  "features": {
    "url_length": 42,
    "domain_length": 11,
    "has_ip_address": false,
    "has_https": true,
    "special_character_count": 3
  },
  "top_features": [
    { "name": "url_length", "importance": 0.32 },
    { "name": "special_character_count", "importance": 0.21 }
  ],
  "explanation_type": "local"
}
```

| Alan | Tür | Zorunlu | Açıklama |
|---|---|---|---|
| `prediction` | `"malicious"` \| `"benign"` \| `"uncertain"` | Evet | Modelin kararı |
| `malicious_probability` | number (0–1) | Evet | Zararlı sınıf olasılığı |
| `threshold` | number (0–1) \| null | Hayır | Karar eşiği. Verilirse arayüzde ölçer üzerinde çizgiyle gösterilir. |
| `model_name` | string | Evet | Arayüzde gösterilen model adı |
| `model_version` | string | Evet | Model sürümü |
| `features` | `{ad: sayı \| bool \| string \| null}` | Hayır (varsayılan `{}`) | Modelin bu URL için kullandığı özellik değerleri |
| `top_features` | `[{name, importance}]` \| null | Hayır | Açıklama. Verilmezse arayüz "Model bu tahmin için bir açıklama döndürmedi" yazar; açıklama uydurmaz. |
| `explanation_type` | `"local"` \| `"global"` \| null | Hayır | `local`: bu tahmine özgü (ör. SHAP; işaretli olabilir, + zararlıya iter). `global`: modelin genel özellik önemi; arayüz bunun bu bağlantıya özgü olmadığını belirtir. |

Özellik adlarının Türkçe karşılıkları `frontend/src/lib/featureLabels.ts` dosyasındadır. Listede olmayan adlar olduğu gibi gösterilir.

### Hatalar

| Durum | `detail.code` | Ne zaman | Arayüzün gösterdiği |
|---|---|---|---|
| 422 | — | URL geçersiz | "Sunucu bu bağlantıyı kabul etmedi" |
| 503 | `model_not_available` | `models/` klasöründe model yok veya yüklenemedi | "Model henüz yüklenmedi" + nedeni |
| 500 | `feature_mismatch` | Özellik çıkarıcı, modelin beklediği özellikleri üretmedi | "Sunucuda bir hata oluştu" + eksik özellikler |
| 500 | `prediction_failed` | Model tahmin sırasında hata verdi | "Sunucuda bir hata oluştu" |

Arayüz ayrıca şunları ayrı ayrı ele alır: sunucuya hiç bağlanılamaması, zaman aşımı (`VITE_API_TIMEOUT_MS`), JSON olmayan yanıt ve sözleşmeye uymayan yanıt.

---

## `GET /api/health`

```json
{
  "status": "ok",
  "model_loaded": true,
  "model_name": "Random Forest",
  "model_version": "1.0",
  "model_error": null,
  "metrics_available": true
}
```

Arayüz bu yanıtı üst çubuktaki durum etiketinde kullanır ("Random Forest v1.0 hazır", "API bağlı, model yüklenmedi", "Model API'sine ulaşılamıyor").

---

## `GET /api/metrics`

Deney sonuçları. Sunucu `backend/metrics/experiment_results.json` dosyasını döndürür; dosya yoksa **404** (`metrics_not_available`), bozuksa **500** (`metrics_invalid`).

Aynı biçimdeki bir dosya, arayüzdeki "Sonuç dosyası yükle (JSON)" düğmesiyle de açılabilir.

```json
{
  "schema_version": "1.0",
  "is_demo": false,
  "title": "Deney 1: alan adına göre gruplanmış 5 katlı çapraz doğrulama",
  "generated_at": "2026-12-10",
  "notes": "Hiperparametreler Optuna ile 50 denemede seçildi.",
  "dataset": {
    "description": "PhishTank, OpenPhish ve USOM'dan zararlı; Tranco iç sayfalarından normal URL'ler",
    "train_size": 8000,
    "test_size": 2000,
    "positive_ratio": 0.3,
    "split_strategy": "Alan adına göre gruplanmış bölme"
  },
  "models": [
    {
      "id": "random_forest",
      "name": "Random Forest",
      "metrics": {
        "accuracy": 0.966,
        "precision": 0.9508,
        "recall": 0.935,
        "f1": 0.9429,
        "false_positive_rate": 0.0207,
        "roc_auc": 0.9811
      },
      "confusion_matrix": { "tn": 1371, "fp": 29, "fn": 39, "tp": 561 },
      "roc_curve": [{ "fpr": 0.0, "tpr": 0.0 }, { "fpr": 0.05, "tpr": 0.91 }, { "fpr": 1.0, "tpr": 1.0 }],
      "feature_importance": [{ "name": "url_length", "importance": 0.183 }]
    }
  ]
}
```

| Alan | Zorunlu | Açıklama |
|---|---|---|
| `is_demo` | Evet | `true` ise arayüz sayfanın üstünde "Sentetik demo verisi" uyarısı gösterir. Gerçek sonuçlarda `false` olmalı. |
| `models[].metrics.*` | Evet (`roc_auc` hariç) | 0–1 arası. `false_positive_rate = fp / (fp + tn)` |
| `models[].confusion_matrix` | Hayır | `tn`, `fp`, `fn`, `tp` tam sayıları. Satır/sütun karışıklığını önlemek için bilinçli olarak dizi değil nesne. |
| `models[].roc_curve` | Hayır | `fpr` artan sırada noktalar; `sklearn.metrics.roc_curve` çıktısından üretilebilir. |
| `models[].feature_importance` | Hayır | En önemli özellikler; arayüz en fazla 10 tanesini gösterir. |

Model sırası grafik renklerini belirler (1. model mavi, 2. turuncu, 3. yeşil). Modellerin sırasını deneyler arasında sabit tutun.

### Python'dan bu dosyayı üretmek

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
| `model.joblib` | `predict_proba()` olan model veya sklearn `Pipeline` |
| `model_meta.json` | Ad, sürüm, özellik listesi, eşik (ayrıntılar `backend/models/README.md`) |

Ve `.env` içinde özellik çıkarım fonksiyonunun yolu:

```
QUISHING_FEATURE_EXTRACTOR=quishing_core.features:ozellik_cikar
```

Bu fonksiyon `str -> dict` olmalı, **ağ isteği yapmamalı** ve modeli eğitirken kullanılan fonksiyonla aynı olmalıdır.
