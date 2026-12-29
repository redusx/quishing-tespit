
from pathlib import Path
import sys
import pandas as pd

# Proje klasörü
PROJE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJE))

from src.url.url_ayristir import url_ayristir

# Kaynak dosyaları
LEGITPHISH = PROJE / "data" / "external" / "url_features_extracted1.csv"
OPENPHISH = PROJE / "data" / "processed" / "openphish_oltalama.csv"


def normalize_url(url):
    try:
        if pd.isna(url):
            return None
        return url_ayristir(str(url))["normalize_url"]
    except Exception:
        return None


def main():
    print("Kaynak dosyalar kontrol ediliyor...")

    if not LEGITPHISH.exists():
        print("HATA: LegitPhish dosyası bulunamadı.")
        return

    if not OPENPHISH.exists():
        print("HATA: OpenPhish dosyası bulunamadı.")
        return

    legit = pd.read_csv(LEGITPHISH, low_memory=False)
    openp = pd.read_csv(OPENPHISH, low_memory=False)

    if not {"URL", "ClassLabel"}.issubset(legit.columns):
        print("HATA: LegitPhish sütunları eksik.")
        return

    if "url" not in openp.columns:
        print("HATA: OpenPhish URL sütunu eksik.")
        return

    # URL'leri normalize et
    legit["normalize_url"] = legit["URL"].apply(normalize_url)
    openp["normalize_url"] = openp["url"].apply(normalize_url)

    legit = legit.dropna(subset=["normalize_url"]).copy()
    openp = openp.dropna(subset=["normalize_url"]).copy()

    # LegitPhish etiketlerini proje etiketlerine dönüştür
    legit["proje_etiketi"] = pd.to_numeric(
        legit["ClassLabel"], errors="coerce"
    ).map({0: 1, 1: 0})

    # Ortak URL'leri bul
    ortak = set(legit["normalize_url"]) & set(openp["normalize_url"])

    # Ortak URL kayıtlarını incele
    cakismalar = legit[
        legit["normalize_url"].isin(ortak)
    ].merge(
        openp[["normalize_url"]].drop_duplicates(),
        on="normalize_url",
        how="inner"
    )

    # Etiket çelişkileri:
    # LegitPhish 0 = normal, OpenPhish = oltalama
    celiskili = cakismalar[
        cakismalar["proje_etiketi"] == 0
    ]

    print("\n========== KONTROL RAPORU ==========")
    print("LegitPhish kayıt sayısı:", len(legit))
    print("OpenPhish kayıt sayısı:", len(openp))
    print("Ortak farklı URL sayısı:", len(ortak))
    print("Ortak kayıt sayısı:", len(cakismalar))
    print("Etiket çelişkisi bulunan kayıt:", len(celiskili))

    print("\nİlk 20 ortak URL:")
    for url in list(sorted(ortak))[:20]:
        print(url)

    print("\nİlk 20 etiket çelişkisi:")
    for url in celiskili["normalize_url"].drop_duplicates().head(20):
        print(url)

    print("\nKontrol tamamlandı.")
    print("Hiçbir kaynak dosya değiştirilmedi.")


if __name__ == "__main__":
    main()
