import json
from pathlib import Path
from datetime import datetime
import requests

# Proje kök dizinini otomatik bul
SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent.parent
OUTPUT_DIR = PROJECT_ROOT / "data" / "denetim"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

BASE_URL = "https://siberguvenlik.gov.tr/api"

ENDPOINTS = {
    "kategori_sozlugu": f"{BASE_URL}/address-description/index",
    "baglanti_turu_sozlugu": f"{BASE_URL}/address-connection-type/index",
    "kaynak_sozlugu": f"{BASE_URL}/address-source/index",
}

def main():
    session = requests.Session()
    session.headers.update({
        "User-Agent": "QuishingUniversityResearch/1.0",
        "Accept": "application/json",
    })

    ozet = []
    zaman = datetime.now().isoformat(timespec="seconds")

    print("USOM sözlük verileri indiriliyor...")
    print("Bu işlem ana veri setini ve aday CSV dosyalarını değiştirmez.\n")

    for ad, url in ENDPOINTS.items():
        print(f"[İSTEK] {ad}: {url}")

        try:
            response = session.get(url, timeout=30)
            print(f"[HTTP] {response.status_code}")
            response.raise_for_status()

            try:
                data = response.json()
            except ValueError:
                print("[HATA] Yanıt JSON formatında değil.")
                ozet.append({
                    "endpoint": ad,
                    "durum": "JSON değil",
                    "http_status": response.status_code,
                })
                continue

            output_file = OUTPUT_DIR / f"usom_{ad}.json"
            with output_file.open("w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)

            # API yanıtının yapısını kısa biçimde göster
            if isinstance(data, dict):
                keys = list(data.keys())
                records = data.get("models")
                if records is None:
                    records = data.get("data")
                if isinstance(records, list):
                    record_count = len(records)
                    sample = records[:2]
                else:
                    record_count = None
                    sample = data
            elif isinstance(data, list):
                keys = []
                record_count = len(data)
                sample = data[:2]
            else:
                keys = []
                record_count = None
                sample = data

            print(f"[KAYDEDİLDİ] {output_file}")
            print(f"[ANAHTARLAR] {keys}")
            print(f"[KAYIT SAYISI] {record_count}")
            print(f"[ÖRNEK] {json.dumps(sample, ensure_ascii=False)[:1200]}\n")

            ozet.append({
                "endpoint": ad,
                "durum": "Başarılı",
                "http_status": response.status_code,
                "kayit_sayisi": record_count,
                "dosya": str(output_file),
            })

        except requests.RequestException as exc:
            print(f"[HATA] İstek başarısız: {exc}\n")
            ozet.append({
                "endpoint": ad,
                "durum": "İstek başarısız",
                "hata": str(exc),
            })

    summary_file = OUTPUT_DIR / "usom_sozluk_indirme_ozeti.json"
    with summary_file.open("w", encoding="utf-8") as f:
        json.dump({
            "indirme_zamani": zaman,
            "sonuclar": ozet,
        }, f, ensure_ascii=False, indent=2)

    print("İşlem tamamlandı.")
    print(f"Özet dosyası: {summary_file}")
    print("Oluşan dosyalar data/denetim klasörüne kaydedildi.")

if __name__ == "__main__":
    main()
