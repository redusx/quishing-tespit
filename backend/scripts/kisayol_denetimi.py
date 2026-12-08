"""Veri setinde "kısayol" (shortcut) denetimi.

Soru: Etiketi, URL'nin içeriğine hiç bakmadan yalnızca yapısından (www var mı, yol var mı,
sorgu var mı, uzunluk...) tahmin edebiliyor muyuz? Edebiliyorsak model gerçek oltalama
işaretlerini değil, veri kaynaklarının toplanma biçimini öğrenecektir. V2 modeli "yol varsa
zararlı", V8 modeli "www yoksa zararlı" kısayolunu bu yüzden öğrendi.

Kullanım (backend klasöründe):
    .venv/bin/python scripts/kisayol_denetimi.py VERI.csv [--url-sutunu url] [--etiket-sutunu etiket]

Çıktı: her yapısal özelliğin sınıflara göre oranı ve yalnızca bu yapısal özelliklerle eğitilmiş
basit bir modelin ROC-AUC değeri. Kural: AUC > 0,70 ise veri setinde ciddi bir kısayol vardır;
iki sınıfın yapısı dengelenmeden model eğitilmemelidir.
"""

from __future__ import annotations

import argparse
from urllib.parse import urlsplit

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score
from sklearn.tree import DecisionTreeClassifier

ESIK_AUC = 0.70


def yapisal_ozellikler(url: str) -> dict[str, float] | None:
    metin = str(url).strip()
    if "://" not in metin:
        metin = "http://" + metin
    try:
        p = urlsplit(metin)
        _ = p.port
    except ValueError:
        return None
    if not p.hostname:
        return None
    yol = p.path.strip("/")
    return {
        "www_ile_basliyor": float(p.hostname.lower().startswith("www.")),
        "yol_var": float(bool(yol)),
        "yol_derinligi": float(len([x for x in yol.split("/") if x])),
        "sorgu_var": float(bool(p.query)),
        "https": float(p.scheme.lower() == "https"),
        "sunucu_etiket_sayisi": float(p.hostname.count(".") + 1),
        "url_uzunlugu": float(len(str(url))),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("csv")
    ap.add_argument("--url-sutunu", default="url")
    ap.add_argument("--etiket-sutunu", default="etiket")
    a = ap.parse_args()

    df = pd.read_csv(a.csv, usecols=[a.url_sutunu, a.etiket_sutunu], low_memory=False).dropna()
    rows, y = [], []
    for url, etiket in zip(df[a.url_sutunu], df[a.etiket_sutunu]):
        f = yapisal_ozellikler(url)
        if f is not None:
            rows.append(f)
            y.append(int(etiket))
    X = pd.DataFrame(rows)
    y = np.array(y)

    print(f"Kayıt: {len(y)}  (normal {int((y == 0).sum())}, zararlı {int((y == 1).sum())})\n")
    print("Yapısal özelliklerin sınıflara göre ortalaması:")
    tablo = X.groupby(y).mean().T
    tablo.columns = ["normal", "zararlı"]
    print(tablo.round(3).to_string(), "\n")

    print("Yalnızca yapısal özelliklerle etiket tahmini (5 katlı çapraz doğrulama, ROC-AUC):")
    sonuc = {}
    for ad, model in [
        ("yalnız www", (LogisticRegression(), ["www_ile_basliyor"])),
        ("yalnız yol", (LogisticRegression(), ["yol_var"])),
        ("tüm yapısal özellikler", (DecisionTreeClassifier(max_depth=4, random_state=0), list(X.columns))),
    ]:
        est, cols = model
        auc = cross_val_score(est, X[cols], y, cv=5, scoring="roc_auc").mean()
        sonuc[ad] = auc
        print(f"  {ad:24s} AUC = {auc:.3f}")

    en_kotu = max(sonuc.values())
    print()
    if en_kotu > ESIK_AUC:
        print(f"SONUÇ: KISAYOL VAR (AUC {en_kotu:.3f} > {ESIK_AUC}). Sınıfların URL yapısı dengelenmeden model eğitmeyin.")
        return 1
    print(f"SONUÇ: belirgin yapısal kısayol yok (AUC ≤ {ESIK_AUC}).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
