# models/

Sunucunun yüklediği eğitilmiş model bu klasördedir. Şu an çalışan model **V15**'tir ve üç dosyası da depoda gelir;
ayrıca bir şey indirmek gerekmez.

| Dosya | İçerik |
|---|---|
| `model.joblib` | V15 paketi: karakter TF-IDF + doğrusal SVM, lojistik kalibrasyon ve karar eşiği (yaklaşık 2,9 MB) |
| `lock.json` | `model.joblib` dosyasının SHA-256 özeti ve eşik. Biri tutmazsa model yüklenmez |
| `model_meta.json` | Model türü, adı, sürümü ve şüpheli bandının alt sınırı |

`model.joblib` ve `lock.json`, `modeller/v15/` klasöründeki teslim paketinin aynısıdır.

> **Güvenlik:** `joblib` dosyası açılırken kod çalıştırabilir. Yalnızca ekibin teslim ettiği dosyaları kullanın.
> SHA-256 kontrolü bozulmuş ya da karışmış dosyayı yakalar; dosyayı kimin gönderdiğini kanıtlamaz.

## V15 için `model_meta.json`

```json
{
  "model_type": "v15_bundle",
  "model_name": "KareKalkan",
  "model_version": "1.0",
  "positive_label": 1,
  "uncertain_lower": 0.66
}
```

- `model_name`: Arayüzde ve sunumda görünen ad. KareKalkan 1.0, `modeller/v15/` paketidir.
- `model_type`: `"v15_bundle"` ise dosya `app/v15_predictor.py` ile yüklenir. Bu alan yoksa aşağıdaki genel yükleyici kullanılır.
- `uncertain_lower`: Şüpheli bandının alt sınırı. 0 ile eşik arasında olmalıdır; yazılmazsa yalnızca iki karar üretilir.
- Zararlı eşiği (0,9157) burada değil, `model.joblib` ve `lock.json` içindedir.

| Puan | Karar |
|---|---|
| 0,9157 ve üstü | `malicious` (zararlı) |
| 0,66 – 0,9157 | `uncertain` (şüpheli) |
| 0,66'nın altı | `benign` (normal; güvenlik garantisi değildir) |

V15 adresi kendisi sadeleştirip parçalar, bu yüzden `.env` içindeki `QUISHING_FEATURE_EXTRACTOR` ayarını kullanmaz.

## Başka bir model denemek

Sayısal özelliklerle eğitilmiş bir scikit-learn, XGBoost ya da LightGBM modeli de konabilir. `model.joblib`, `predict_proba()`
yöntemi olan bir model veya sklearn `Pipeline` olmalı; `model_meta.json` şu biçimde yazılır:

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

- `feature_names`: Modelin eğitimde gördüğü sütunlar, **aynı sırayla**.
- `positive_label`: Zararlı sınıfın etiketi (genellikle `1`).
- `uncertain_band`: İsteğe bağlı. Olasılık bu aralıktaysa sonuç `uncertain` döner.
- `explanation`: `"shap"` (tahmine özgü, `shap` kurulu olmalı), `"global"` (modelin genel özellik önemi), `"auto"` veya `"none"`.

Özellikleri çıkaran fonksiyon `.env` içindeki `QUISHING_FEATURE_EXTRACTOR` ile gösterilir. Adımların tamamı: ana `README.md`, bölüm 3.

## Dosyalar eksikse

Sunucu yine açılır, ancak `/api/analyze` **503** döner ve sahte tahmin üretilmez. Neden yüklenmediği `/api/health` yanıtındaki
`model_error` alanında yazar.
