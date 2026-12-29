import pandas as pd
from pathlib import Path

PROJE_KLASORU = Path(__file__).resolve().parents[1]

tranco_yolu = PROJE_KLASORU / "data" / "external" / "tranco_normal_adaylari.csv"
phishing_yolu = PROJE_KLASORU / "data" / "processed" / "openphish_oltalama.csv"
cikti_klasoru = PROJE_KLASORU / "data" / "processed"

cikti_klasoru.mkdir(parents=True, exist_ok=True)

tranco = pd.read_csv(tranco_yolu)
phishing = pd.read_csv(phishing_yolu)

tranco["alan_adi"] = tranco["alan_adi"].astype(str).str.lower().str.strip()
phishing["kayitli_alan_adi"] = (
    phishing["kayitli_alan_adi"].astype(str).str.lower().str.strip()
)

phishing_alan_adlari = set(phishing["kayitli_alan_adi"])

tranco["phishing_cakismasi"] = tranco["alan_adi"].isin(
    phishing_alan_adlari
)

cakisanlar = tranco[tranco["phishing_cakismasi"]].copy()
digerleri = tranco[~tranco["phishing_cakismasi"]].copy()

cakisanlar.to_csv(
    cikti_klasoru / "tranco_cakisanlar_inceleme.csv",
    index=False,
    encoding="utf-8-sig"
)

digerleri.to_csv(
    cikti_klasoru / "tranco_cakismayan_adaylar.csv",
    index=False,
    encoding="utf-8-sig"
)

print("Karşılaştırma tamamlandı.")
print(f"Tranco toplam kayıt: {len(tranco)}")
print(f"OpenPhish ile çakışan alan adı: {len(cakisanlar)}")
print(f"Çakışmayan aday alan adı: {len(digerleri)}")
print("Etiketler değiştirilmedi.")