"""Trad & Chehab (2025) quishing veri setinde literatürle aynı düzende karşılaştırma.

Girdi: DECODED.csv (sütunlar: url,label; 1 = oltalama) — veri setindeki 9.987 QR'ın çözülmüş içeriği.
       Üretmek için bkz. backend/metrics/dis_kumeler/KAYNAK.md.
Çıktı: OUT.json ve ekrana özet tablo.

Düzenler
  random   : makalelerdeki gibi katmanlı rastgele %80/%20 bölme (5 tohum)
  grouped  : kayıtlı alan adına göre gruplu %80/%20 bölme (5 tohum) — aynı site hem eğitimde hem testte olamaz
  zeroshot : çalışan V15 modeli hiç yeniden eğitilmeden tüm kümede

Makaleler 9.987 QR'ın hepsini kullanır. V15'in ayrıştıramadığı URL'ler (çoğu ters bölü içerir; %94'ü oltalama)
"geçersiz URL = şüpheli" kuralıyla zararlı sayılır ve metrikler tüm test bölümü üzerinden hesaplanır.
Modeller yalnızca ayrıştırılabilen eğitim satırlarıyla eğitilir.

Modeller (aynı bölmelerde)
  V15 mimarisi : V15 kodlaması + karakter TF-IDF (3–7) + LinearSVC C=2 (backend/models'taki ile aynı ayarlar)
  LR           : aynı TF-IDF özellikleri + lojistik regresyon
  RF / XGBoost : V15'in 52 sözcüksel sayısal özelliği
  Ham URL      : kanonikleştirme yok (şema ve www dahil) + karakter TF-IDF + LinearSVC — literatürdeki girdiye
                 en yakın hali; kısayolların etkisini göstermek için

Kullanım (backend/ içinden):
  .venv/bin/python scripts/benchmark/trad_chehab_benchmark.py DECODED.csv OUT.json
"""
from __future__ import annotations

import csv
import json
import sys
import warnings
from pathlib import Path

import numpy as np
import tldextract
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import GroupShuffleSplit, StratifiedShuffleSplit
from sklearn.svm import LinearSVC
from xgboost import XGBClassifier

warnings.filterwarnings("ignore")
BACKEND = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BACKEND))
from app import v15_risk  # noqa: E402

SEEDS = [0, 1, 2, 3, 4]
EXTRACT = tldextract.TLDExtract(suffix_list_urls=())  # paketle gelen PSL; ağ yok


def normalize(u: str) -> str:
    u = u.strip().strip("'\"")
    return u if "://" in u else "http://" + u


EMPTY = ("invalid", "", "", "", "", "0")


def load(path: str):
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    y, parts, valid, groups, raws = [], [], [], [], []
    for r in rows:
        u = normalize(r["url"])
        raws.append(r["url"].strip())
        try:
            p = v15_risk.parts(u); ok = True
            g = EXTRACT(p[0]).top_domain_under_public_suffix or p[0]
        except (ValueError, UnicodeError):
            p, ok = EMPTY, False
            g = u.split("://", 1)[1].split("/", 1)[0].split("\\", 1)[0].lower()
        y.append(int(r["label"])); parts.append(p); valid.append(ok); groups.append(g)
    return np.array(y), parts, np.array(valid), np.array(groups), raws


def metrics(y, pred, score):
    tn = int(((pred == 0) & (y == 0)).sum()); fp = int(((pred == 1) & (y == 0)).sum())
    return {"accuracy": accuracy_score(y, pred), "precision": precision_score(y, pred, zero_division=0),
            "recall": recall_score(y, pred), "f1": f1_score(y, pred), "roc_auc": roc_auc_score(y, score),
            "fpr": fp / (fp + tn)}


def run_models(X_num, texts, raws, y, valid, tr_all, te, seed):
    out = {}
    tr = tr_all[valid[tr_all]]
    inv = ~valid[te]

    def full(score, thr):
        score = np.where(inv, np.inf, score)
        return metrics(y[te], (score >= thr).astype(int), np.where(np.isinf(score), 1e9, score))

    vec = TfidfVectorizer(analyzer="char", ngram_range=(3, 7), min_df=2, max_features=200_000, sublinear_tf=True)
    Xt_tr = vec.fit_transform([texts[i] for i in tr]); Xt_te = vec.transform([texts[i] for i in te])
    svm = LinearSVC(C=2, dual=True, max_iter=5000, random_state=42).fit(Xt_tr, y[tr])
    s = svm.decision_function(Xt_te); out["V15 mimarisi (karakter TF-IDF + LinearSVC)"] = full(s, 0)
    vec_raw = TfidfVectorizer(analyzer="char", ngram_range=(3, 7), min_df=2, max_features=200_000, sublinear_tf=True)
    raw_svm = LinearSVC(C=2, dual=True, max_iter=5000, random_state=42).fit(
        vec_raw.fit_transform([raws[i] for i in tr_all]), y[tr_all])
    s = raw_svm.decision_function(vec_raw.transform([raws[i] for i in te]))
    out["Ham URL (şema + www dahil) + LinearSVC"] = metrics(y[te], (s >= 0).astype(int), s)
    lr = LogisticRegression(C=10, max_iter=2000).fit(Xt_tr, y[tr])
    s = lr.predict_proba(Xt_te)[:, 1]; out["Lojistik regresyon (karakter TF-IDF)"] = full(s, 0.5)
    rf = RandomForestClassifier(n_estimators=300, n_jobs=-1, random_state=seed).fit(X_num[tr], y[tr])
    s = rf.predict_proba(X_num[te])[:, 1]; out["Random Forest (52 sözcüksel özellik)"] = full(s, 0.5)
    xgb = XGBClassifier(n_estimators=400, max_depth=6, learning_rate=0.1, subsample=0.9, colsample_bytree=0.9,
                        eval_metric="logloss", random_state=seed, n_jobs=-1).fit(X_num[tr], y[tr])
    s = xgb.predict_proba(X_num[te])[:, 1]; out["XGBoost (52 sözcüksel özellik)"] = full(s, 0.5)
    return out


def summarize(runs):
    keys = runs[0].keys()
    return {m: {k: [float(np.mean([r[m][k] for r in runs])), float(np.std([r[m][k] for r in runs]))]
                for k in runs[0][m]} for m in keys}


def main() -> int:
    y, parts, valid, groups, raws = load(sys.argv[1])
    X_num, texts = v15_risk.matrix(parts)
    X_num = np.asarray(X_num, dtype=float)
    bad = int((~valid).sum())
    print(f"satır {len(y)} (oltalama {int(y.sum())}, normal {int((y == 0).sum())}); ayrıştırılamayan {bad} "
          f"(bunların {int(y[~valid].sum())} tanesi oltalama) -> 'geçersiz = şüpheli'")
    report = {"n_total": int(len(y)), "n_unparseable": bad, "n_unparseable_phish": int(y[~valid].sum()),
              "n_phish": int(y.sum()), "protocols": {}}

    for name, splitter in [("random", lambda s: StratifiedShuffleSplit(1, test_size=0.2, random_state=s).split(texts, y)),
                           ("grouped", lambda s: GroupShuffleSplit(1, test_size=0.2, random_state=s).split(texts, y, groups))]:
        runs, overlaps = [], []
        for seed in SEEDS:
            tr, te = next(splitter(seed))
            overlaps.append(float(np.isin(groups[te], groups[tr]).mean()))
            runs.append(run_models(X_num, texts, raws, y, valid, tr, te, seed))
        report["protocols"][name] = {"test_domain_overlap": float(np.mean(overlaps)), "models": summarize(runs)}

    bundle = v15_risk.verified_model(BACKEND / "models")
    s = np.ones(len(y))
    s[valid] = v15_risk.score(bundle, [p for p, ok in zip(parts, valid) if ok])
    zs = {}
    for label, thr in [("V15 (çalışan model, yeniden eğitim yok)", float(bundle["threshold"])), ("V15 (eşik 0,5)", 0.5)]:
        zs[label] = {k: [v, 0.0] for k, v in metrics(y, (s >= thr).astype(int), s).items()}
    report["protocols"]["zeroshot"] = {"threshold": float(bundle["threshold"]), "models": zs}

    Path(sys.argv[2]).write_text(json.dumps(report, ensure_ascii=False, indent=1))
    for pname, p in report["protocols"].items():
        extra = f" (testte eğitimle aynı alan adını paylaşan oran %{100 * p['test_domain_overlap']:.1f})" if "test_domain_overlap" in p else ""
        print(f"\n== {pname}{extra}")
        print(f"{'model':48} {'Acc':>13} {'F1':>13} {'AUC':>13} {'Recall':>8} {'FPR':>7}")
        for m, v in p["models"].items():
            print(f"{m:48} {v['accuracy'][0]:.4f}±{v['accuracy'][1]:.4f} {v['f1'][0]:.4f}±{v['f1'][1]:.4f} "
                  f"{v['roc_auc'][0]:.4f}±{v['roc_auc'][1]:.4f} {v['recall'][0]:8.4f} {v['fpr'][0]:7.4f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
