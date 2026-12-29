
from pathlib import Path
import pandas as pd

PROJE = Path(__file__).resolve().parents[1]
VERI = PROJE / "data" / "processed"

GIRDI = VERI / "usom_inceleme.csv"
CIKTI = VERI / "turkiye_test_adaylari.csv"

def main():
    df = pd.read_csv(GIRDI, low_memory=False)

    # USOM kayıtlarında kayıtlı alan adını kullan.
    alanlar = df["kayitli_alan_adi"].fillna(
        df["url"]
    ).astype(str).str.lower().str.strip().str.rstrip(".")

    # Yalnızca gerçek .tr son ekiyle bitenleri seç.
    maske = alanlar.str.endswith(".tr")

    adaylar = df[maske].copy()

    # Bunlar henüz doğrulanmış test kayıtları değildir.
    adaylar["turkiye_adayi"] = 1
    adaylar["etiket"] = ""
    adaylar["inceleme_durumu"] = "İncelenmedi"
    adaylar["inceleme_notu"] = ""

    adaylar.to_csv(CIKTI, index=False, encoding="utf-8-sig")

    print("TÜRKİYE TEST ADAYLARI HAZIR")
    print("Toplam USOM kaydı:", len(df))
    print("Türkiye uzantılı aday:", len(adaylar))
    print("Etiket atanmamış kayıt:", adaylar["etiket"].isna().sum()
          + (adaylar["etiket"] == "").sum())
    print("Dosya:", CIKTI)

if __name__ == "__main__":
    main()
