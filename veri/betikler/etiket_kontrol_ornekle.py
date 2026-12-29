
from pathlib import Path
import pandas as pd

proje = Path(__file__).resolve().parents[1]
kaynak = proje / "data" / "processed" / "ana_veri_seti.csv"
cikti = proje / "data" / "processed" / "etiket_kontrol_200.csv"

df = pd.read_csv(kaynak, low_memory=False)

# Her sınıftan rastgele 100 kayıt seç
ornek = (
    df.groupby("etiket", group_keys=False)
    .sample(n=100, random_state=42)
    .sample(frac=1, random_state=42)
)

kontrol = ornek[["url", "kaynak", "etiket"]].copy()

# İki kişinin bağımsız değerlendirmesi için sütunlar
kontrol["kontrol_1"] = ""
kontrol["kontrol_2"] = ""
kontrol["notlar"] = ""

kontrol.to_csv(cikti, index=False, encoding="utf-8-sig")

print("200 kayıtlık kontrol dosyası oluşturuldu:")
print(cikti)
print(kontrol["etiket"].value_counts().sort_index())
