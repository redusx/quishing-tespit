"""V8 metin modelinin deney sonuçlarını model performansı sayfasının biçimine çevirir.

Girdi:  Ogrenci3_Teslim_V8/sonuclar/v8_harici_test/test_ozeti.csv  (öğrenci 3'ün harici test özeti)
        Ogrenci3_Teslim_V8/sonuclar/v8_hibrit/model_bilgi.json
        backend/models/model.joblib                               (özellik önemi ve gerçek QR testi için)
        backend/metrics/gercek_qr_kabul_testi.csv                 (telefonla okutulmuş gerçek QR bağlantıları)
Çıktı:  backend/metrics/experiment_results.json (GET /api/metrics tarafından sunulur)

V8 üç kademeli karar verir (düşük risk / belirsiz / yüksek risk). İkili metrikler için yalnızca
"yüksek risk" zararlı tahmini sayılır; teslim notundaki "belirsiz sonuçları doğru tespit saymayın"
kuralına uygun olarak belirsiz sonuçlar zararlı tespiti sayılmaz.

V8'in eğitim verisi (v7_gelistirme_verisi.csv) ve test satırları teslim paketinde olmadığından ROC
eğrisi ve ROC-AUC hesaplanamaz; dosyada yer almaz.
"""

from __future__ import annotations

import csv
import json
import sys
from datetime import date
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

BACKEND_DIR = Path(__file__).resolve().parents[1]
V8_DIR = BACKEND_DIR.parent / "Ogrenci3_Teslim_V8" / "sonuclar"
SUMMARY_CSV = V8_DIR / "v8_harici_test" / "test_ozeti.csv"
MODEL_INFO = V8_DIR / "v8_hibrit" / "model_bilgi.json"
OUT_FILE = BACKEND_DIR / "metrics" / "experiment_results.json"
MODEL_FILE = BACKEND_DIR / "models" / "model.joblib"
META_FILE = BACKEND_DIR / "models" / "model_meta.json"
REAL_QR_CSV = BACKEND_DIR / "metrics" / "gercek_qr_kabul_testi.csv"

sys.path.insert(0, str(BACKEND_DIR))
from app.v8_features import FEATURE_NAMES, metin_girdileri  # noqa: E402

COLUMN_TR = {"host": "sunucu", "route": "yol"}


def _top_ngrams(model, limit: int = 10) -> list[dict[str, float | str]]:
    """Logistic Regression katsayısı en büyük karakter parçaları. Yön, adın içinde yazılır."""
    names = model.named_steps["features"].get_feature_names_out()
    coef = model.named_steps["model"].coef_[0]
    result = []
    for i in np.argsort(-np.abs(coef))[:limit]:
        column, _, ngram = names[i].partition("__")
        direction = "zararlı" if coef[i] > 0 else "normal"
        result.append({"name": f'{COLUMN_TR.get(column, column)} "{ngram}" → {direction}', "importance": round(float(abs(coef[i])), 4)})
    return result


def _real_qr_summary(model, high: float) -> str:
    rows = list(csv.DictReader(REAL_QR_CSV.open(encoding="utf-8")))
    x = pd.DataFrame([metin_girdileri(r["url"]) for r in rows], columns=FEATURE_NAMES)
    scores = model.predict_proba(x)[:, list(model.classes_).index(1)]
    wrong = [(r, s) for r, s in zip(rows, scores) if (s >= high) != (r["beklenen"] == "zararlı")]
    detail = "; ".join(f"{r['kaynak']} %{100 * s:.0f}" for r, s in wrong)
    return (
        f"Gerçek QR kabul testi (telefonla okutulmuş {len(rows)} zararsız QR): {len(wrong)}/{len(rows)} hatalı sonuç"
        + (f" ({detail})." if wrong else ".")
    )


def _row(rows: list[dict[str, str]], kaynak: str, grup: str) -> dict[str, int]:
    for r in rows:
        if r["kaynak"] == kaynak and r["grup"] == grup and r["sistem"] == "ml_karar":
            return {k: int(r[k]) for k in ("n", "dusuk", "belirsiz", "yuksek")}
    raise SystemExit(f"{SUMMARY_CSV.name} içinde satır yok: {kaynak} / {grup}")


def main() -> int:
    rows = list(csv.DictReader(SUMMARY_CSV.open(encoding="utf-8")))
    info = json.loads(MODEL_INFO.read_text(encoding="utf-8"))
    model = joblib.load(MODEL_FILE)
    meta = json.loads(META_FILE.read_text(encoding="utf-8"))

    phish = _row(rows, "phreshphish_referans", "oltalama")
    normal = _row(rows, "phreshphish_referans", "normal_tum")
    sitemap = _row(rows, "sitemap_harici_aday", "normal_tum")

    tp, fn = phish["yuksek"], phish["dusuk"] + phish["belirsiz"]
    fp, tn = normal["yuksek"], normal["dusuk"] + normal["belirsiz"]
    total = tp + tn + fp + fn
    precision = tp / (tp + fp)
    recall = tp / (tp + fn)

    report = {
        "schema_version": "1.0",
        "is_demo": False,
        "title": "V8 metin modeli – PhreshPhish harici test kümesi",
        "generated_at": date.today().isoformat(),
        "notes": (
            _real_qr_summary(model, float(meta["threshold"])) + " "
            f"Zararlı tahmini = 'yüksek risk' (skor ≥ {info['high_threshold']}); 'belirsiz' sonuçlar "
            f"({phish['belirsiz']} oltalama, {normal['belirsiz']} normal) tespit sayılmadı. "
            f"Ayrıca yalnız normal bağlantılardan oluşan sitemap aday kümesinde {sitemap['yuksek']}/{sitemap['n']} "
            f"bağlantı (%{100 * sitemap['yuksek'] / sitemap['n']:.1f}) yüksek risk aldı. "
            "Normal etiketler geçicidir, kesin doğrulanmamıştır. Skor kalibre edilmiş bir olasılık değildir; "
            "model teslim notunda 'deployment_ready: false' olarak işaretlidir. ROC eğrisi için gereken satır "
            "düzeyindeki skorlar teslim paketinde olmadığından ROC gösterilmez."
        ),
        "dataset": {
            "description": (
                f"PhreshPhish referans kümesi: {phish['n']} oltalama, {normal['n']} normal bağlantı "
                "(geçersiz URL'ler ayıklandıktan sonra)"
            ),
            "train_size": int(info["records"]),
            "test_size": total,
            "positive_ratio": round((tp + fn) / total, 6),
            "split_strategy": "Eğitimden bağımsız harici test kümesi",
        },
        "models": [
            {
                "id": "v8_metin",
                "name": "V8 Metin Modeli",
                "metrics": {
                    "accuracy": round((tp + tn) / total, 6),
                    "precision": round(precision, 6),
                    "recall": round(recall, 6),
                    "f1": round(2 * precision * recall / (precision + recall), 6),
                    "false_positive_rate": round(fp / (fp + tn), 6),
                },
                "confusion_matrix": {"tn": tn, "fp": fp, "fn": fn, "tp": tp},
                "feature_importance": _top_ngrams(model),
            }
        ],
    }
    OUT_FILE.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    m = report["models"][0]["metrics"]
    print(f"V8: acc={m['accuracy']:.4f} prec={m['precision']:.4f} rec={m['recall']:.4f} f1={m['f1']:.4f} fpr={m['false_positive_rate']:.4f}")
    print(f"(tn={tn}, fp={fp}, fn={fn}, tp={tp}) -> {OUT_FILE}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
