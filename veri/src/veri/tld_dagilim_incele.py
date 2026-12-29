
# -*- coding: utf-8 -*-

from pathlib import Path
import pandas as pd

# Proje ana klasörünü belirle
PROJE_KOKU = Path(__file__).resolve().parents[2]

# İncelenecek dosyalar
dosyalar = {
    "Egitim": PROJE_KOKU / "data" / "processed" / "egitim_verisi.csv",
    "Turkiye": PROJE_KOKU / "data" / "denetim" / "turkiye_ozellikleri.csv"
}

# --------------------------------------------------
# 1. EĞİTİM VE TÜRKİYE ADAYLARININ TLD DAĞILIMI
# --------------------------------------------------

for grup, dosya in dosyalar.items():

    print("\n" + "=" * 45)
    print(grup, "TLD DAĞILIMI")
    print("=" * 45)

    df = pd.read_csv(dosya, low_memory=False)

    if "uzanti" not in df.columns:
        print("'uzanti' sütunu bulunamadı.")
        print("Mevcut sütunlar:", df.columns.tolist())
        continue

    print("\nEn sık görülen 20 uzantı:")

    print(
        df["uzanti"]
        .fillna("BOS")
        .value_counts()
        .head(20)
    )

    print("\nBoş uzantı sayısı:")
    print(df["uzanti"].isna().sum())


# --------------------------------------------------
# 2. ETİKETE GÖRE BOŞ UZANTI KONTROLÜ
# --------------------------------------------------

print("\n" + "=" * 45)
print("ETİKETE GÖRE UZANTI KONTROLÜ")
print("=" * 45)

egitim = pd.read_csv(
    dosyalar["Egitim"],
    low_memory=False
)

# Gerekli sütunları kontrol et
gerekli_sutunlar = {"etiket", "uzanti"}
eksik_sutunlar = gerekli_sutunlar - set(egitim.columns)

if eksik_sutunlar:

    print("Gerekli sütunlar bulunamadı:")
    print(eksik_sutunlar)

    print("Mevcut sütunlar:")
    print(egitim.columns.tolist())

else:

    # Etiketleri sayısal hale getir
    egitim["etiket"] = pd.to_numeric(
        egitim["etiket"],
        errors="coerce"
    )

    # Etiket isimlerini belirle
    etiket_adlari = {
        0: "Normal",
        1: "Oltalama"
    }

    egitim["sinif_adi"] = (
        egitim["etiket"]
        .map(etiket_adlari)
        .fillna("Bilinmeyen/eksik etiket")
    )

    # Boş uzantıları belirle
    egitim["uzanti_bos"] = (
        egitim["uzanti"].isna()
        | egitim["uzanti"].astype("string").str.strip().eq("")
    )

    # Sınıflara göre toplam kayıt sayısı
    print("\nEtiketlere göre toplam kayıt:")

    print(
        egitim["sinif_adi"]
        .value_counts(dropna=False)
    )

    # Sınıflara göre boş uzantı sayısı
    print("\nEtiketlere göre boş uzantı sayısı:")

    bos_sayilari = (
        egitim
        .groupby("sinif_adi")["uzanti_bos"]
        .sum()
    )

    print(bos_sayilari)

    # Sınıflara göre boş uzantı oranı
    print("\nEtiketlere göre uzantı boşluk oranı (%):")

    bos_oranlari = (
        egitim
        .groupby("sinif_adi")["uzanti_bos"]
        .mean() * 100
    )

    print(bos_oranlari.round(2))

print("\nAnaliz tamamlandı.")

print(
    "Not: Bu betik yalnızca verileri okur. "
    "Ana veri setini ve etiketleri değiştirmez."
)
