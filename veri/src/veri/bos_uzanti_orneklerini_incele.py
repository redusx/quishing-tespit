
from pathlib import Path
import pandas as pd

# --------------------------------------------------
# 1. DOSYA YOLLARI
# --------------------------------------------------

PROJE_KOKU = Path(__file__).resolve().parents[2]

DOSYA = PROJE_KOKU / "data" / "processed" / "egitim_verisi.csv"

# --------------------------------------------------
# 2. VERİYİ OKU
# --------------------------------------------------

df = pd.read_csv(DOSYA, low_memory=False)

df["etiket"] = pd.to_numeric(df["etiket"], errors="coerce")

# --------------------------------------------------
# 3. BOŞ UZANTILI OLTALAMA KAYITLARINI BUL
# --------------------------------------------------

maske = (
    (df["etiket"] == 1)
    & (
        df["uzanti"].isna()
        | df["uzanti"].astype("string").str.strip().eq("")
    )
)

bos_uzantili = df.loc[maske].copy()

print("=" * 60)
print("BOŞ UZANTI ANALİZİ")
print("=" * 60)

print("\nBoş uzantılı oltalama kayıtları:", len(bos_uzantili))

# --------------------------------------------------
# 4. IP ADRESİ DAĞILIMI
# --------------------------------------------------

print("\nIP adresi durumuna göre dağılım:")

print(
    bos_uzantili["ip_mi"].value_counts(dropna=False)
)

print("\nIP adresi olma oranı (%):")

print(
    (bos_uzantili["ip_mi"].value_counts(
        normalize=True,
        dropna=False
    ) * 100).round(4)
)

# --------------------------------------------------
# 5. İLK 10 KAYDI GÖSTER
# --------------------------------------------------

print("\nİlk 10 boş uzantılı kayıt:")

sutunlar = [
    s for s in [
        "url",
        "uzanti",
        "ip_mi",
        "has_ip_address",
        "kaynak"
    ]
    if s in bos_uzantili.columns
]

print(
    bos_uzantili[sutunlar]
    .head(10)
    .to_string(index=False)
)

# --------------------------------------------------
# 6. IP OLMAYAN BOŞ UZANTILI KAYITLARI İNCELE
# --------------------------------------------------

digerleri = bos_uzantili[
    bos_uzantili["ip_mi"] == 0
]

print("\n" + "=" * 60)
print("IP OLMADIĞI HALDE UZANTISI BOŞ OLAN KAYITLAR")
print("=" * 60)

print("\nKayıt sayısı:", len(digerleri))

if len(digerleri) > 0:

    kontrol_sutunlari = [
        s for s in [
            "url",
            "uzanti",
            "ip_mi",
            "has_ip_address",
            "kaynak",
            "saldiri_turu"
        ]
        if s in digerleri.columns
    ]

    print(
        digerleri[kontrol_sutunlari]
        .to_string(index=False)
    )

else:
    print("IP olmayan boş uzantılı kayıt bulunamadı.")

# --------------------------------------------------
# 7. GENEL SONUÇ
# --------------------------------------------------

print("\n" + "=" * 60)
print("ANALİZ TAMAMLANDI")
print("=" * 60)

print("Toplam boş uzantılı kayıt:", len(bos_uzantili))
print("IP adresi kullanan:", (bos_uzantili["ip_mi"] == 1).sum())
print("IP adresi kullanmayan:", (bos_uzantili["ip_mi"] == 0).sum())

print("\nVeri setinde herhangi bir değişiklik yapılmadı.")
