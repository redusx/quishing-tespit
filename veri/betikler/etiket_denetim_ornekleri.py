
from pathlib import Path
import pandas as pd

PROJE = Path(__file__).resolve().parents[1]
VERI_KLASORU = PROJE / "data" / "processed"

GIRDI = VERI_KLASORU / "ana_veri_seti.csv"
CIKTI = VERI_KLASORU / "etiket_denetim_200_v2.csv"


def main():
    print("Ana veri seti okunuyor...")

    df = pd.read_csv(GIRDI, low_memory=False)

    gerekli = {
        "url",
        "kayitli_alan_adi",
        "etiket",
        "kaynak"
    }

    if not gerekli.issubset(df.columns):
        raise ValueError("Gerekli sütunlar veri setinde bulunamadı.")

    df = df.dropna(
        subset=["url", "kayitli_alan_adi", "etiket"]
    ).copy()

    # Birden fazla etikete sahip alan adlarını belirle
    alan_etiket_sayisi = (
        df.groupby("kayitli_alan_adi")["etiket"].nunique()
    )

    uygun_alanlar = alan_etiket_sayisi[
        alan_etiket_sayisi == 1
    ].index

    df = df[
        df["kayitli_alan_adi"].isin(uygun_alanlar)
    ].copy()

    secilenler = []

    # Her sınıftan 100 farklı alan adı seç
    for etiket in [0, 1]:

        sinif = df[df["etiket"] == etiket].copy()

        alanlar = (
            sinif[["kayitli_alan_adi"]]
            .drop_duplicates()
            .sample(n=100, random_state=42)
        )

        secilen = sinif[
            sinif["kayitli_alan_adi"].isin(
                alanlar["kayitli_alan_adi"]
            )
        ]

        # Her alan adından yalnızca bir URL al
        secilen = (
            secilen.sort_values("url")
            .drop_duplicates(
                subset=["kayitli_alan_adi"]
            )
        )

        secilenler.append(secilen)

    ornek = pd.concat(
        secilenler,
        ignore_index=True
    )

    ornek = (
        ornek.sample(frac=1, random_state=42)
        .reset_index(drop=True)
    )

    denetim = pd.DataFrame({
        "ornek_id": range(1, len(ornek) + 1),
        "url": ornek["url"],
        "kayitli_alan_adi": ornek["kayitli_alan_adi"],
        "kaynak": ornek["kaynak"],
        "mevcut_etiket": ornek["etiket"],

        "degerlendirici_1_etiket": "",
        "degerlendirici_1_kanit": "",
        "degerlendirici_1_not": "",

        "degerlendirici_2_etiket": "",
        "degerlendirici_2_kanit": "",
        "degerlendirici_2_not": "",

        "uzlasilan_etiket": "",
        "inceleme_durumu": "İncelenmedi"
    })

    if len(denetim) != 200:
        raise ValueError(
            f"200 örnek oluşturulamadı. Oluşan: {len(denetim)}"
        )

    if denetim["kayitli_alan_adi"].duplicated().any():
        raise ValueError("Tekrarlanan alan adı bulundu!")

    denetim.to_csv(
        CIKTI,
        index=False,
        encoding="utf-8-sig"
    )

    print("\nETİKET DENETİM ÖRNEĞİ HAZIR")
    print("Toplam kayıt:", len(denetim))
    print("Normal örnek:", (denetim["mevcut_etiket"] == 0).sum())
    print("Oltalama örnek:", (denetim["mevcut_etiket"] == 1).sum())
    print("Tekrarlanan alan adı:", denetim["kayitli_alan_adi"].duplicated().sum())
    print("\nDosya:", CIKTI)


if __name__ == "__main__":
    main()
