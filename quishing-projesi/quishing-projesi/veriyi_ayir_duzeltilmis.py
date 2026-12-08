"""master.csv kayıtlarını kaynaklarına göre ayırır; orijinal dosyayı değiştirmez."""
import csv
from pathlib import Path

BASE = Path(__file__).resolve().parent
# Proje ana klasörü, yardımcı dosyanın yanında veya bir alt klasörde olabilir.
candidates = [
    BASE,
    BASE / "quishing-projesi",
    BASE / "quishing-projesi-guncellenmis",
]
# Ayrıca alt klasörlerdeki doğru master.csv konumunu ara.
matches = []
for candidate in candidates:
    path = candidate / "data" / "raw" / "master.csv"
    if path.is_file():
        matches.append(path)

if not matches:
    for path in BASE.glob("**/data/raw/master.csv"):
        # Yedek veya başka kopyalar yerine beklenen aktif master dosyasını seç.
        if "master_yedek" not in path.name:
            matches.append(path)

if not matches:
    raise FileNotFoundError(
        "master.csv bulunamadı. Beklenen konum: "
        "quishing-projesi/data/raw/master.csv. "
        "Bu dosyanın gerçekten mevcut olduğunu kontrol edin."
    )

MASTER = matches[0]
ROOT = MASTER.parents[2]
OUT = ROOT / "data" / "processed"
FIELDS = [
    "url", "etiket", "kaynak", "ilk_gorulme",
    "toplanma_tarihi", "kayitli_alan_adi", "saldiri_turu",
]

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    openphish_rows, usom_rows, other_rows = [], [], []

    with MASTER.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for original in reader:
            row = {field: (original.get(field) or "").strip() for field in FIELDS}
            sources = {s.strip().lower() for s in row["kaynak"].split(";") if s.strip()}

            if "openphish" in sources:
                r = row.copy()
                r["etiket"] = "1"
                r["kaynak"] = "openphish"
                r["saldiri_turu"] = "oltalama"
                openphish_rows.append(r)

            if "usom" in sources:
                r = row.copy()
                r["etiket"] = ""
                r["kaynak"] = "usom"
                r["saldiri_turu"] = "dogrulanmamis_usom"
                usom_rows.append(r)

            if not sources.intersection({"openphish", "usom", "urlhaus"}):
                other_rows.append(row)

    def write(name, rows):
        path = OUT / name
        with path.open("w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(rows)
        return path

    p1 = write("openphish_oltalama.csv", openphish_rows)
    p2 = write("usom_inceleme.csv", usom_rows)
    p3 = write("diger_kayitlar_inceleme.csv", other_rows)

    print(f"Kullanılan veri dosyası: {MASTER}")
    print("Ayırma tamamlandı; master.csv değiştirilmedi.")
    print(f"OpenPhish oltalama: {len(openphish_rows)} -> {p1}")
    print(f"USOM doğrulama bekliyor: {len(usom_rows)} -> {p2}")
    print(f"Diğer kayıtlar: {len(other_rows)} -> {p3}")

if __name__ == "__main__":
    main()
