"""Mevcut master.csv dosyasını kaynaklarına göre güvenli biçimde ayırır.

Orijinal master.csv dosyasına dokunmaz ve hiçbir satırı silmez.
Çıktılar data/processed klasörüne yazılır.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MASTER = ROOT / "data" / "raw" / "master.csv"
OUT = ROOT / "data" / "processed"

FIELDS = [
    "url",
    "etiket",
    "kaynak",
    "ilk_gorulme",
    "toplanma_tarihi",
    "kayitli_alan_adi",
    "saldiri_turu",
]


def main():
    if not MASTER.exists():
        raise FileNotFoundError(f"Master dosyası bulunamadı: {MASTER}")

    OUT.mkdir(parents=True, exist_ok=True)

    openphish_rows = []
    usom_rows = []
    other_rows = []

    with MASTER.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for original in reader:
            row = {field: (original.get(field) or "").strip() for field in FIELDS}
            sources = {
                item.strip().lower()
                for item in row["kaynak"].split(";")
                if item.strip()
            }

            # OpenPhish kaynağından gelen kayıtlar phishing etiketiyle
            # ayrı tutulur. Kaynağın kendi feed'i phishing URL listesidir.
            if "openphish" in sources:
                copy_row = row.copy()
                copy_row["etiket"] = "1"
                copy_row["saldiri_turu"] = "oltalama"
                copy_row["kaynak"] = "openphish"
                openphish_rows.append(copy_row)

            # USOM kayıtları, tür/etiket bilgisi ayrıca doğrulanana kadar
            # eğitim için etiketlenmez; yalnızca inceleme havuzunda tutulur.
            if "usom" in sources:
                copy_row = row.copy()
                copy_row["etiket"] = ""
                copy_row["saldiri_turu"] = "dogrulanmamis_usom"
                copy_row["kaynak"] = "usom"
                usom_rows.append(copy_row)

            if not sources.intersection({"openphish", "usom", "urlhaus"}):
                other_rows.append(row)

    def write_csv(filename, rows):
        path = OUT / filename
        with path.open("w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(rows)
        return path

    p1 = write_csv("openphish_oltalama.csv", openphish_rows)
    p2 = write_csv("usom_inceleme.csv", usom_rows)
    p3 = write_csv("diger_kayitlar_inceleme.csv", other_rows)

    print("Ayırma tamamlandı. Orijinal master.csv değiştirilmedi.")
    print(f"OpenPhish oltalama kaydı: {len(openphish_rows)} -> {p1}")
    print(f"USOM doğrulama bekleyen kayıt: {len(usom_rows)} -> {p2}")
    print(f"Diğer kaynak kaydı: {len(other_rows)} -> {p3}")


if __name__ == "__main__":
    main()
