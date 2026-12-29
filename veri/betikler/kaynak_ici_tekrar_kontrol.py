
from pathlib import Path
import sys
import pandas as pd

PROJE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJE))

from src.url.url_ayristir import url_ayristir

LEGITPHISH = PROJE / "data" / "external" / "url_features_extracted1.csv"
OPENPHISH = PROJE / "data" / "processed" / "openphish_oltalama.csv"


def normalize_url(url):
    try:
        if pd.isna(url):
            return None
        return url_ayristir(str(url))["normalize_url"]
    except Exception:
        return None


def raporla(ad, veri, url_sutunu):
    veri = veri.copy()
    veri["normalize_url"] = veri[url_sutunu].apply(normalize_url)

    toplam = len(veri)
    gecersiz = veri["normalize_url"].isna().sum()
    gecerli = veri.dropna(subset=["normalize_url"]).copy()

    tekrar_gruplari = (
        gecerli.groupby("normalize_url")
        .size()
    )
    tekrar_gruplari = tekrar_gruplari[tekrar_gruplari > 1]

    print(f"\n--- {ad} ---")
    print("Toplam kayıt:", toplam)
    print("Ayrıştırılamayan URL:", gecersiz)
    print("Geçerli URL kaydı:", len(gecerli))
    print("Tekrarlı farklı URL grubu:", len(tekrar_gruplari))
    print(
        "Tekrar nedeniyle fazladan kayıt:",
        int((tekrar_gruplari - 1).sum())
    )

    return gecerli


def main():
    if not LEGITPHISH.exists() or not OPENPHISH.exists():
        print("HATA: Kaynak dosyalardan biri bulunamadı.")
        return

    legit = pd.read_csv(LEGITPHISH, low_memory=False)
    openp = pd.read_csv(OPENPHISH, low_memory=False)

    if not {"URL", "ClassLabel"}.issubset(legit.columns):
        print("HATA: LegitPhish sütunları eksik.")
        return

    if "url" not in openp.columns:
        print("HATA: OpenPhish URL sütunu eksik.")
        return

    legit = raporla("LEGITPHISH", legit, "URL")
    openp = raporla("OPENPHISH", openp, "url")

    # LegitPhish kaynak etiketlerini proje etiketlerine dönüştür.
    legit["proje_etiketi"] = pd.to_numeric(
        legit["ClassLabel"], errors="coerce"
    ).map({0: 1, 1: 0})

    # Aynı normalize URL'ye farklı etiket verilmiş mi?
    etiket_sayilari = (
        legit.groupby("normalize_url")["proje_etiketi"]
        .nunique()
    )

    celiskili_url = etiket_sayilari[etiket_sayilari > 1]

    print("\n--- LEGITPHISH ETİKET TUTARLILIĞI ---")
    print("Farklı etiket taşıyan URL sayısı:", len(celiskili_url))

    if len(celiskili_url) > 0:
        detay = legit[
            legit["normalize_url"].isin(celiskili_url.index)
        ][["URL", "ClassLabel", "proje_etiketi", "normalize_url"]]

        cikti = PROJE / "data" / "denetim" / "etiket_celiskileri.csv"
        cikti.parent.mkdir(parents=True, exist_ok=True)
        detay.to_csv(cikti, index=False, encoding="utf-8-sig")

        print("Çelişkili kayıtlar kaydedildi:", cikti)
    else:
        print("Etiket çelişkisi bulunmadı.")

    print("\nKontrol tamamlandı.")
    print("Orijinal kaynak dosyalar değiştirilmedi.")


if __name__ == "__main__":
    main()
