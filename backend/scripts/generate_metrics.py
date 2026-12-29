"""Çalışan V15 modelinin deney sonuçlarını model performansı sayfasının biçimine çevirir.

Girdi:  modeller/v15/comparison.csv    V11–V15 sürümlerinin aynı bölmelerdeki sonuçları (Ömer · Öğrenci 2)
        modeller/v15/gate.txt          paketin kendi kabul kapısı (PASS / FAIL)
        backend/models/                çalışan model (özellik ağırlıkları ve gerçek QR testi bu modelle hesaplanır)
        backend/metrics/gercek_qr_kabul_testi.csv   telefonla okutulmuş gerçek QR bağlantıları
        backend/metrics/dis_kumeler/hyphen_quishing_2026.csv  eğitimden sonra toplanmış dış küme (canlı skorlanır)
Çıktı:  backend/metrics/experiment_results.json (GET /api/metrics tarafından sunulur)

Sayfadaki "Hedefler" tablosu docs/BITIRME_YOL_HARITASI.md §8'deki önerilen kabul ölçütlerini kullanır.
"""

from __future__ import annotations

import csv
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np

BACKEND_DIR = Path(__file__).resolve().parents[1]
V15_DIR = BACKEND_DIR.parent / "modeller" / "v15"
COMPARISON_CSV = V15_DIR / "comparison.csv"
GATE_TXT = V15_DIR / "gate.txt"
REAL_QR_CSV = BACKEND_DIR / "metrics" / "gercek_qr_kabul_testi.csv"
TEMPORAL_CSV = BACKEND_DIR / "metrics" / "dis_kumeler" / "hyphen_quishing_2026.csv"
BENCH_DIR = BACKEND_DIR / "metrics" / "benchmark"

# Yayımlanmış sonuçlar (docs/LITERATUR_KARSILASTIRMA.md, rapor/literatur_tablosu.csv)
TRAD = "https://arxiv.org/abs/2505.03451"
MDPI = "https://www.mdpi.com/2079-9292/15/23/5487"
LITERATURE = {
    "trad_chehab": [
        dict(model="LightGBM (QR pikselleri)", source="Trad & Chehab 2025", accuracy=0.8293, f1=0.8214, roc_auc=0.9106,
             note="Makaledeki en iyi model", link=TRAD),
        dict(model="XGBoost (QR pikselleri)", source="Trad & Chehab 2025", accuracy=0.8258, f1=0.8184, roc_auc=0.9083, link=TRAD),
        dict(model="CNN (QR pikselleri)", source="MDPI Electronics 2026", accuracy=0.8111, roc_auc=0.8951, link=MDPI),
    ],
    "phiusiil": [
        dict(model="XGBoost (QR pikselleri)", source="MDPI Electronics 2026", accuracy=0.9944, link=MDPI),
        dict(model="CNN (QR pikselleri)", source="MDPI Electronics 2026", accuracy=0.9918, roc_auc=0.9968,
             note="Test alan adlarının %22,7'si eğitimde de var", link=MDPI),
    ],
}
BENCH_INFO = {
    "trad_chehab": ("Trad & Chehab quishing veri seti",
                    "9.987 QR (PhishStorm URL'lerinden üretilmiş, CC-BY-4.0); herkese açık bir quishing kıyas seti. "
                    "Bizim satırlarımızda QR'lar çözülüp URL'ye bakıldı."),
    "phiusiil": ("PhiUSIIL (MDPI örneklemi)",
                 "9.794 URL. Bu kümede normal URL'lerin %100'ü https://www. ile başlıyor; şemayı gören model bu kısayolu öğrenir."),
}
OUR_ROWS = [  # (protokol, sonuç anahtarı, gösterilecek ad, not)
    ("random", "V15 mimarisi (karakter TF-IDF + LinearSVC)", "V15 mimarisi (çözülmüş URL)", None),
    ("random", "Ham URL (şema + www dahil) + LinearSVC", "Ham URL + LinearSVC", "Şema ve www dahil: kısayolu da öğrenir; çalışan modelde kullanılmıyor"),
    ("random", "Lojistik regresyon (karakter TF-IDF)", "Lojistik regresyon", None),
    ("random", "XGBoost (52 sözcüksel özellik)", "XGBoost (52 sözcüksel özellik)", None),
    ("random", "Random Forest (52 sözcüksel özellik)", "Random Forest (52 sözcüksel özellik)", None),
    ("grouped", "V15 mimarisi (karakter TF-IDF + LinearSVC)", "V15 mimarisi, alan adına göre gruplu bölme", "Daha zor: testteki siteler eğitimde hiç yok"),
    ("zeroshot", "V15 (çalışan model, yeniden eğitim yok)", "Çalışan V15, bu veriyle hiç eğitilmeden", "Eşik 0,916"),
]
MODEL_DIR = BACKEND_DIR / "models"
OUT_FILE = BACKEND_DIR / "metrics" / "experiment_results.json"

sys.path.insert(0, str(BACKEND_DIR))
from app.v15_predictor import V15Predictor  # noqa: E402

# modeller/v15/RAPOR.md "Protokol" bölümünden
TRAIN_SIZE = 13_901
FOLD_NAMES = {
    "test": ("İç test (V9)", "Kayıtlı alan adına göre ayrılmış test bölümü; sürüm karşılaştırmasının ortak kümesi"),
    "diagnostic": ("Phish360", "Model seçiminde kullanılan tanılama kümesi"),
    "external": ("PhreshPhish harici", "Eğitimden ayrı tutulan harici küme"),
    "uci": ("UCI PhiUSIIL", "Bağımsız akademik veri seti (171.903 URL, geçmiş gruplarla kesişenler ayıklanmış)"),
    "images": ("Mendeley QR görüntüleri", "1.000 QR görüntüsünden çözülen 524 URL; zararlı sınıf kötü amaçlı yazılımı da içerir"),
}


def _rows() -> list[dict[str, str]]:
    return list(csv.DictReader(COMPARISON_CSV.open(encoding="utf-8")))


def _cm(r: dict[str, str]) -> tuple[int, int, int, int]:
    return int(r["tp"]), int(r["fn"]), int(r["tn"]), int(r["fp"])


def _binary_metrics(tp: int, fn: int, tn: int, fp: int, auc: float | None) -> dict[str, float | None]:
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {
        "accuracy": round((tp + tn) / (tp + tn + fp + fn), 6),
        "precision": round(precision, 6),
        "recall": round(recall, 6),
        "f1": round(f1, 6),
        "false_positive_rate": round(fp / (fp + tn), 6),
        "roc_auc": round(auc, 6) if auc is not None else None,
    }


def _top_ngrams(predictor: V15Predictor, limit: int = 10) -> list[dict[str, float | str]]:
    pipe = next(iter(predictor.bundle["models"].values()))
    vocab = pipe.named_steps["tfidfvectorizer"].get_feature_names_out()
    coef = np.asarray(pipe.named_steps["linearsvc"].coef_).ravel()
    out = []
    for i in np.argsort(-np.abs(coef))[:limit]:
        direction = "zararlı" if coef[i] > 0 else "normal"
        out.append({"name": f'"{vocab[i]}" → {direction}', "importance": round(float(abs(coef[i])), 4)})
    return out


def _real_qr(predictor: V15Predictor) -> list[dict]:
    tests = []
    for r in csv.DictReader(REAL_QR_CSV.open(encoding="utf-8")):
        pred = predictor.predict(r["url"])
        flagged = pred.prediction == "malicious"
        tests.append(
            {
                "source": r["kaynak"],
                "url": r["url"],
                "expected": r["beklenen"],
                "score": round(pred.malicious_probability, 6),
                "prediction": pred.prediction,
                "correct": flagged == (r["beklenen"] == "zararlı"),
            }
        )
    return tests


def _ece(y: np.ndarray, p: np.ndarray, bins: int = 10) -> float:
    idx = np.minimum((p * bins).astype(int), bins - 1)
    return float(sum(abs(y[idx == b].mean() - p[idx == b].mean()) * (idx == b).sum() for b in range(bins) if (idx == b).any()) / len(y))


def _temporal(predictor: V15Predictor) -> dict | None:
    """Eğitimden sonra toplanmış dış kümeyi çalışan modelle puanlar (bağlantılar açılmaz)."""
    if not TEMPORAL_CSV.exists():
        return None
    from sklearn.metrics import roc_auc_score

    rows = list(csv.DictReader(TEMPORAL_CSV.open(encoding="utf-8")))
    y = np.array([1 if r["label"] == "phishing" else 0 for r in rows])
    p = np.array([predictor.score(r["url"]) for r in rows])
    pred = p >= predictor.threshold
    lower = predictor.uncertain_lower
    warn = p >= (lower if lower is not None else predictor.threshold)
    tp, fn = int((pred & (y == 1)).sum()), int((~pred & (y == 1)).sum())
    tn, fp = int((~pred & (y == 0)).sum()), int((pred & (y == 0)).sum())
    return {
        "id": "temporal_2026", "name": "Zaman testi: Hyphen 2026",
        "description": "Haziran 2026'da toplanmış, kara listelerde olmayan oltalama + teknoloji haberi bağlantıları; "
                       "eğitimden sonraki dönem (CC0). Zararsız sınıf QR'a özgü değil.",
        "n": len(rows), "tp": tp, "fn": fn, "tn": tn, "fp": fp,
        "recall": round(tp / (tp + fn), 6), "false_positive_rate": round(fp / (fp + tn), 6),
        "roc_auc": round(float(roc_auc_score(y, p)), 6), "brier": round(float(((p - y) ** 2).mean()), 6),
        "ece": round(_ece(y, p), 6),
        "warn_recall": round(float(warn[y == 1].mean()), 6),
        "warn_fpr": round(float(warn[y == 0].mean()), 6),
    }


def _benchmarks() -> list[dict]:
    out = []
    for bid, lit in LITERATURE.items():
        path = BENCH_DIR / f"{bid}_sonuc.json"
        if not path.exists():
            continue
        res = json.loads(path.read_text(encoding="utf-8"))["protocols"]
        rows = [dict(ours=False, **r) for r in lit]
        for proto, key, label, note in OUR_ROWS:
            m = res.get(proto, {}).get("models", {}).get(key)
            if not m:
                continue
            rows.append(dict(model=label, source="Bu proje", ours=True, accuracy=round(m["accuracy"][0], 4),
                             accuracy_std=round(m["accuracy"][1], 4) or None, f1=round(m["f1"][0], 4),
                             roc_auc=round(m["roc_auc"][0], 4), note=note))
        name, desc = BENCH_INFO[bid]
        out.append(dict(id=bid, name=name, description=desc,
                        protocol="Makalelerle aynı: katmanlı rastgele %80/%20. Bizim satırlarımız 5 tohumun ortalaması.",
                        rows=rows))
    return out


def _www_invariant(predictor: V15Predictor, urls: list[str]) -> bool:
    """Gerçek QR bağlantılarında www. eklemek / çıkarmak skoru değiştiriyor mu?"""
    for url in urls:
        scheme, _, rest = url.partition("://")
        other = f"{scheme}://{rest[4:]}" if rest.startswith("www.") else f"{scheme}://www.{rest}"
        if abs(predictor.score(url) - predictor.score(other)) > 1e-9:
            return False
    return True


def _pct(x: float) -> str:
    return f"%{100 * x:.1f}".replace(".", ",")


def main() -> int:
    predictor = V15Predictor.load(MODEL_DIR, json.loads((MODEL_DIR / "model_meta.json").read_text(encoding="utf-8")))
    rows = _rows()
    gate = dict(line.split() for line in GATE_TXT.read_text(encoding="utf-8").split("\n") if line.strip())

    # 1. Sürüm karşılaştırması: aynı iç test kümesinde V11–V15
    models = []
    for r in [r for r in rows if r["fold"] == "test"]:
        tp, fn, tn, fp = _cm(r)
        model = {
            "id": r["version"].lower(),
            "name": r["version"] + (" (çalışan model)" if r["version"] == "V15" else ""),
            "metrics": _binary_metrics(tp, fn, tn, fp, float(r["auc"])),
            "confusion_matrix": {"tn": tn, "fp": fp, "fn": fn, "tp": tp},
        }
        if r["version"] == "V15":
            model["feature_importance"] = _top_ngrams(predictor)
        models.append(model)
    models.sort(key=lambda m: m["id"] != "v15")  # çalışan model önce

    # 2. V15'in tüm değerlendirme kümeleri
    v15 = {r["fold"]: r for r in rows if r["version"] == "V15"}
    evaluations = []
    for fold, (name, desc) in FOLD_NAMES.items():
        r = v15[fold]
        tp, fn, tn, fp = _cm(r)
        evaluations.append(
            {
                "id": fold, "name": name, "description": desc, "n": int(r["n"]),
                "tp": tp, "fn": fn, "tn": tn, "fp": fp,
                "recall": round(float(r["recall"]), 6), "false_positive_rate": round(float(r["fpr"]), 6),
                "roc_auc": round(float(r["auc"]), 6), "brier": round(float(r["brier"]), 6), "ece": round(float(r["ece"]), 6),
            }
        )

    temporal = _temporal(predictor)
    if temporal:
        evaluations.append({k: v for k, v in temporal.items() if not k.startswith("warn_")})

    # 3. Gerçek QR kabul testi (canlı skor)
    real = _real_qr(predictor)
    normal = [t for t in real if t["expected"] == "normal"]
    false_alarms = [t for t in normal if t["prediction"] == "malicious"]

    # 4. Hedefler (docs/BITIRME_YOL_HARITASI.md §8)
    test, ext, img = v15["test"], v15["external"], v15["images"]
    t_tp, t_fn, t_tn, t_fp = _cm(test)
    test_m = _binary_metrics(t_tp, t_fn, t_tn, t_fp, None)
    www_ok = gate.get("www") == "PASS" and _www_invariant(predictor, [t["url"] for t in real])
    goals = [
        {"name": "www. eklemek / çıkarmak kararı değiştirmez", "target": "fark yok",
         "actual": "fark yok (6.574 çift + gerçek QR'lar)" if www_ok else "fark var", "met": www_ok},
        {"name": "utm_* / kampanya parametresi kararı değiştirmez", "target": "fark yok",
         "actual": "fark yok (6.600 değişim)" if gate.get("utm") == "PASS" else "fark var", "met": gate.get("utm") == "PASS"},
        {"name": "İç test yanlış alarm (FPR)", "target": "≤ %2,0", "actual": _pct(float(test["fpr"])), "met": float(test["fpr"]) <= 0.02},
        {"name": "İç test F1", "target": "≥ 0,90", "actual": f"{test_m['f1']:.3f}".replace(".", ","), "met": test_m["f1"] >= 0.90},
        {"name": "Harici test yakalama (FPR ≤ %5 iken)", "target": "≥ %85",
         "actual": f"{_pct(float(ext['recall']))} (FPR {_pct(float(ext['fpr']))})", "met": float(ext["recall"]) >= 0.85 and float(ext["fpr"]) <= 0.05},
        *([{"name": "Zaman testi: eğitimden sonra çıkan oltalama", "target": "yakalama ≥ %85, FPR ≤ %5",
             "actual": f"{_pct(temporal['recall'])} (FPR {_pct(temporal['false_positive_rate'])}, {temporal['tp'] + temporal['fn']} oltalama)",
             "met": temporal["recall"] >= 0.85 and temporal["false_positive_rate"] <= 0.05,
             "note": (f"Hyphen 2026 kümesi; en çok kaçan tür typosquatting. Şüpheli bandı dahil (skor ≥ {f'{predictor.uncertain_lower:.2f}'.replace('.', ',')}) "
                      f"uyarı oranı {_pct(temporal['warn_recall'])}, normal bağlantılarda uyarı {_pct(temporal['warn_fpr'])}"
                      ) if predictor.uncertain_lower else "Hyphen 2026 kümesi; en çok kaçan tür typosquatting"}] if temporal else []),
        {"name": "Gerçek QR: normal QR'da yanlış alarm", "target": "≤ %5 (≥ 200 QR)",
         "actual": f"{len(false_alarms)}/{len(normal)} = {_pct(len(false_alarms) / len(normal))}",
         "met": len(false_alarms) / len(normal) <= 0.05 if len(normal) >= 200 else False,
         "note": None if len(normal) >= 200 else f"Kümede yalnızca {len(normal)} QR var; ölçüt için en az 200 gerekli."},
        {"name": "QR görüntülerinde zararlı yakalama", "target": "≥ %80",
         "actual": f"{_pct(float(img['recall']))} (Mendeley, 227 zararlı)", "met": float(img["recall"]) >= 0.80},
        {"name": "Kalibrasyon (iç test ECE)", "target": "≤ 0,05", "actual": f"{float(test['ece']):.3f}".replace(".", ","),
         "met": float(test["ece"]) <= 0.05, "note": f"UCI kümesinde ECE {float(v15['uci']['ece']):.3f}".replace(".", ",")},
        {"name": "LR / RF / XGBoost karşılaştırması", "target": "aynı veri, CV, istatistiksel test",
         "actual": "literatür veri setlerinde yapıldı; kendi eğitim verimizde yok", "met": False,
         "note": "Kıyas sonuçları \"Literatürle karşılaştırma\" bölümünde"},
        {"name": "Yeniden üretilebilirlik", "target": "tek komutla aynı model",
         "actual": "eğitim kodu (train.py, data.py) ve veri pakette yok; yalnızca SHA-256 kilidi var", "met": False},
        {"name": "Kısayol denetimi (eğitim verisi)", "target": "yapısal AUC ≤ 0,70",
         "actual": "ölçülemedi: eğitim verisi pakette yok", "met": None},
    ]

    met = sum(1 for g in goals if g["met"] is True)
    report = {
        "schema_version": "1.1",
        "is_demo": False,
        "title": "V15 modeli: sürüm karşılaştırması, değerlendirme kümeleri ve gerçek QR testi",
        "generated_at": date.today().isoformat(),
        "notes": (
            f"Kabul durumu: {len(goals)} hedeften {met} tanesi karşılandı. Ömer'in V15 raporu da modeli 'Kabul başarısız' "
            "olarak işaretliyor (deployment_ready: false). Özet tablo V11–V15 sürümlerini aynı iç test kümesinde "
            f"karşılaştırır; V14 ve V15 aynı kararları üretir. V15 eşiği {predictor.threshold:.4f} (sabit, test sonrası "
            "değiştirilmedi). Skor kalibre edilmiştir ama saha olasılığı olarak yorumlanmamalıdır."
        ),
        "dataset": {
            "description": "PhreshPhish + Phish360; eğitimde 13.901, kalibrasyonda 3.162, seçimde 2.348 satır.",
            "train_size": TRAIN_SIZE,
            "test_size": int(test["n"]),
            "positive_ratio": round((t_tp + t_fn) / int(test["n"]), 6),
            "split_strategy": "Kayıtlı alan adı düzeyinde gruplu bölme (yerel PSL)",
        },
        "models": models,
        "evaluations": evaluations,
        "real_qr_tests": real,
        "goals": goals,
        "benchmarks": _benchmarks(),
    }
    OUT_FILE.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Hedefler: {met}/{len(goals)} karşılandı. Gerçek QR yanlış alarm: {len(false_alarms)}/{len(normal)}")
    for t in real:
        print(f"  {'✓' if t['correct'] else '✗'} {t['score']:.3f} {t['prediction']:9s} {t['source']}")
    print(f"-> {OUT_FILE}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
