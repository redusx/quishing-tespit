
from pathlib import Path
import sys
import pandas as pd

PROJE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJE))

from src.url.url_ayristir import url_ayristir

KAYNAK = PROJE / "data" / "external" / "url_features_extracted1.csv"
CIKTI = PROJE / "data" / "denetim" / "legitphish_tekrar_kayit_incelemesi.csv"


def normalize_url(url):
    try:
        if pd.isna(url):
            return None
        return url_ayristir(str(url))["normalize_url"]
    except Exception:
        return None


def main():
    veri = pd.read_csv(KAYNAK, low_memory=False)

    veri["normalize_url"] = veri["URL"].apply(normalize_url)

    # Normalize URL değerlerine göre tekrar sayılarını hesapla.
    veri["tekrar_sayisi"] = (
        veri.groupby("normalize_url")["normalize_url"]
        .transform("size")
    )

    # Yalnızca tekrarlanan URL kayıtlarını al.
    tekrarlar = veri[
        veri["normalize_url"].notna() &
        (veri["tekrar_sayisi"] > 1)
    ].copy()

    # Proje etiketini ekle.
    tekrarlar["proje_etiketi"] = pd.to_numeric(
        tekrarlar["ClassLabel"], errors="coerce"
    ).map({0: 1, 1: 0})

    # Her URL grubunda kaç farklı etiket olduğunu göster.
    etiket_sayisi = (
        tekrarlar.groupby("normalize_url")["proje_etiketi"]
        .transform("nunique")
    )

    tekrarlar["etiket_sayisi"] = etiket_sayisi

    # İnceleme için gerekli sütunlar.
    rapor = tekrarlar[
        [
            "URL",
            "normalize_url",
            "ClassLabel",
            "proje_etiketi",
            "tekrar_sayisi",
            "etiket_sayisi"
        ]
    ].sort_values(
        ["tekrar_sayisi", "normalize_url"],
        ascending=[False, True]
    )

    CIKTI.parent.mkdir(parents=True, exist_ok=True)

    rapor.to_csv(
        CIKTI,
        index=False,
        encoding="utf-8-sig"
    )

    print("Tekrar kayıt raporu oluşturuldu.")
    print("Tekrarlı kayıt sayısı:", len(rapor))
    print("Tekrarlı farklı URL grubu:", rapor["normalize_url"].nunique())
    print("Etiket çelişkisi olan grup:",
          rapor.loc[rapor["etiket_sayisi"] > 1, "normalize_url"].nunique())
    print("Rapor:", CIKTI)


if __name__ == "__main__":
    main()
