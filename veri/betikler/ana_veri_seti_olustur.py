
from pathlib import Path
import pandas as pd

# Proje ve veri klasörleri
PROJE = Path(__file__).resolve().parents[1]
VERI_KLASORU = PROJE / "data" / "processed"

LEGIT_DOSYA = VERI_KLASORU / "legitphish_islenmis.csv"
OPENPHISH_DOSYA = VERI_KLASORU / "openphish_oltalama.csv"

CIKTI_DOSYA = VERI_KLASORU / "ana_veri_seti.csv"
CAKISMA_DOSYA = VERI_KLASORU / "alan_adi_cakisma_raporu.csv"


def veri_oku(dosya, kaynak_adi):
    if not dosya.exists():
        raise FileNotFoundError(f"Dosya bulunamadı: {dosya}")

    df = pd.read_csv(dosya, low_memory=False)

    gerekli = ["url", "etiket", "kaynak", "kayitli_alan_adi"]
    eksik = [sutun for sutun in gerekli if sutun not in df.columns]

    if eksik:
        raise ValueError(
            f"{dosya.name} dosyasında eksik sütunlar: {eksik}"
        )

    df["etiket"] = pd.to_numeric(df["etiket"], errors="coerce")

    if df["etiket"].isna().any():
        raise ValueError(f"{dosya.name} içinde eksik veya geçersiz etiket var.")

    if not df["etiket"].isin([0, 1]).all():
        raise ValueError(f"{dosya.name} içinde 0 ve 1 dışında etiket var.")

    if df["url"].isna().any():
        raise ValueError(f"{dosya.name} içinde boş URL var.")

    df["etiket"] = df["etiket"].astype(int)
    df["kaynak"] = kaynak_adi

    return df


def main():
    print("Veri setleri okunuyor...")

    legit = veri_oku(LEGIT_DOSYA, "LegitPhish")
    openphish = veri_oku(OPENPHISH_DOSYA, "OpenPhish")

    # İki veri setini ortak sütunlarda birleştir
    ana_veri = pd.concat(
        [legit, openphish],
        ignore_index=True,
        sort=False
    )

    # Aynı kayıtlı alan adının iki kaynakta bulunmasını raporla
    legit_alanlar = set(legit["kayitli_alan_adi"].dropna())
    openphish_alanlar = set(openphish["kayitli_alan_adi"].dropna())

    ortak_alanlar = legit_alanlar & openphish_alanlar

    cakisma = ana_veri[
        ana_veri["kayitli_alan_adi"].isin(ortak_alanlar)
    ]

    if not cakisma.empty:
        cakisma_raporu = (
            cakisma.groupby(
                ["kayitli_alan_adi", "kaynak", "etiket"],
                dropna=False
            )
            .agg(
                kayit_sayisi=("url", "size"),
                ornek_url=("url", "first")
            )
            .reset_index()
        )
    else:
        cakisma_raporu = pd.DataFrame(
            columns=[
                "kayitli_alan_adi",
                "kaynak",
                "etiket",
                "kayit_sayisi",
                "ornek_url"
            ]
        )

    # Sonuçları kaydet
    ana_veri.to_csv(CIKTI_DOSYA, index=False, encoding="utf-8-sig")
    cakisma_raporu.to_csv(
        CAKISMA_DOSYA,
        index=False,
        encoding="utf-8-sig"
    )

    print("\nBİRLEŞTİRME TAMAMLANDI")
    print("Toplam kayıt:", len(ana_veri))
    print("\nEtiket dağılımı:")
    print(ana_veri["etiket"].value_counts().sort_index())
    print("\nKaynak dağılımı:")
    print(ana_veri["kaynak"].value_counts())
    print("\nOrtak alan adı sayısı:", len(ortak_alanlar))
    print("Ortak alan adı raporundaki kayıt:", len(cakisma_raporu))
    print("\nOluşturulan dosyalar:")
    print(CIKTI_DOSYA)
    print(CAKISMA_DOSYA)


if __name__ == "__main__":
    main()
