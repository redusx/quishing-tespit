# models/

Eğitilmiş model bu klasöre konur. Sunucu açılırken iki dosya arar:

| Dosya | İçerik |
|---|---|
| `model.joblib` | `joblib.dump(model, "model.joblib")` ile kaydedilmiş, `predict_proba()` yöntemi olan model veya sklearn `Pipeline` |
| `model_meta.json` | Modelin adı, sürümü, özellik listesi ve karar eşiği |

`model_meta.json` örneği:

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

- `feature_names`: Modelin eğitimde gördüğü sütunlar, **aynı sırayla**.
- `positive_label`: Zararlı sınıfın etiketi (genellikle `1`).
- `uncertain_band`: İsteğe bağlı. Olasılık bu aralıktaysa sonuç "belirsiz" döner.
- `explanation`: `"shap"` (tahmine özgü, `shap` kurulu olmalı), `"global"` (modelin genel özellik önemi), `"auto"` veya `"none"`.

Dosyalar yoksa sunucu yine çalışır, ancak `/api/analyze` **503** döner ve hiçbir sahte tahmin üretmez.

Model dosyaları büyük olabileceği ve sürekli değişeceği için Git'e eklenmez (`.gitignore`).
