"""Türkiye aday listesini resmî Siber Güvenlik Başkanlığı API'siyle karşılaştırır.

- Yalnızca type=domain kayıtlarını sorgular.
- API'nin tüm domain sayfalarını saygılı aralıklarla indirir.
- Aday CSV'sini ve ana veri setini değiştirmez.
- Sonuçları data/denetim klasörüne yazar.
"""
from __future__ import annotations

import csv
import sys
import time
from pathlib import Path
from typing import Any

import requests

ROOT = Path(__file__).resolve().parents[2]
API_URL = "https://siberguvenlik.gov.tr/api/address/index"
PER_PAGE = 9999
SAYFA_BEKLEME_SANIYESI = 1.0
TIMEOUT = (15, 90)

# Gerekirse yalnızca bu dosya adını kendi aday CSV dosyanla değiştir.
ADAY_DOSYASI = ROOT / "data" / "processed" / "turkiye_test_adaylari_yapisi_duzeltilmis.csv"
CIKTI_KLASORU = ROOT / "data" / "denetim"

HEADERS = {
    "User-Agent": "quishing-bitirme-projesi/1.1 (academic research; contact: project team)",
    "Accept": "application/json",
}


def normalize_domain(value: Any) -> str:
    if value is None:
        return ""
    text = str(value).strip().lower()
    if not text or text in {"nan", "none"}:
        return ""
    text = text.removeprefix("http://").removeprefix("https://")
    text = text.split("/", 1)[0].split("?", 1)[0].split("#", 1)[0]
    if "@" in text:
        text = text.rsplit("@", 1)[-1]
    if text.count(":") == 1:
        text = text.split(":", 1)[0]
    return text.strip(".").rstrip(".")


def find_candidate_column(fieldnames: list[str]) -> str:
    candidates = [
        "kayitli_alan_adi_norm",
        "kayitli_alan_adi",
        "alan_adi",
        "domain",
        "url",
    ]
    lowered = {name.strip().lower(): name for name in fieldnames}
    for candidate in candidates:
        if candidate in lowered:
            return lowered[candidate]
    raise ValueError(
        "Aday CSV'sinde alan adı sütunu bulunamadı. "
        f"Mevcut sütunlar: {fieldnames}"
    )


def read_candidates(path: Path) -> tuple[list[dict[str, str]], str]:
    if not path.exists():
        raise FileNotFoundError(
            f"Aday dosyası bulunamadı: {path}\n"
            "Dosya adını betiğin başındaki ADAY_DOSYASI değişkeninde düzelt."
        )
    with path.open("r", newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        if not reader.fieldnames:
            raise ValueError("Aday CSV dosyasının başlık satırı okunamadı.")
        column = find_candidate_column(reader.fieldnames)
        rows = list(reader)
    for row in rows:
        row["_domain_key"] = normalize_domain(row.get(column, ""))
    return rows, column


def api_get(session: requests.Session, page: int) -> dict:
    params = {"type": "domain", "page": page, "per-page": PER_PAGE}
    last_error = None
    for attempt in range(5):
        try:
            response = session.get(
                API_URL, params=params, headers=HEADERS, timeout=TIMEOUT
            )
            if response.status_code == 429:
                wait = int(response.headers.get("Retry-After", "10"))
                print(f"API hız sınırı (429). {wait} saniye bekleniyor...")
                time.sleep(wait)
                continue
            response.raise_for_status()
            data = response.json()
            if not isinstance(data.get("models"), list):
                raise ValueError("API yanıtında models listesi bulunamadı.")
            return data
        except (requests.RequestException, ValueError) as exc:
            last_error = exc
            wait = min(5 * (attempt + 1), 30)
            print(f"Sayfa {page} denemesi başarısız: {exc}. {wait} sn sonra tekrar.")
            time.sleep(wait)
    raise RuntimeError(f"API sayfa {page} alınamadı: {last_error}")


def main() -> int:
    print("Aday dosyası okunuyor...")
    candidates, candidate_column = read_candidates(ADAY_DOSYASI)
    candidate_domains = {
        row["_domain_key"] for row in candidates if row["_domain_key"]
    }
    if not candidate_domains:
        raise ValueError("Aday dosyasında karşılaştırılabilir alan adı bulunamadı.")

    print(f"Aday satırı: {len(candidates):,}")
    print(f"Benzersiz aday alan adı: {len(candidate_domains):,}")
    print(f"Alan adı sütunu: {candidate_column}")
    print("Resmî API'den domain kayıtları alınıyor...")

    session = requests.Session()
    first = api_get(session, 1)
    page_count = int(first.get("pageCount", 1))
    total_count = int(first.get("totalCount", len(first["models"])))
    print(f"API toplam kayıt (domain filtresi): {total_count:,}")
    print(f"İndirilecek sayfa: {page_count:,}")

    matched: dict[tuple[str, str], dict] = {}

    def collect(records: list[dict]) -> None:
        for item in records:
            api_domain = normalize_domain(item.get("url", ""))
            if api_domain in candidate_domains:
                key = (str(item.get("id", "")), api_domain)
                matched[key] = {
                    "aday_alan_adi": api_domain,
                    "usom_id": item.get("id", ""),
                    "usom_url": item.get("url", ""),
                    "usom_type": item.get("type", ""),
                    "usom_desc_kodu": item.get("desc", ""),
                    "usom_source_kodu": item.get("source", ""),
                    "usom_date": item.get("date", ""),
                    "usom_criticality_level": item.get("criticality_level", ""),
                    "usom_connectiontype_kodu": item.get("connectiontype", ""),
                }

    collect(first["models"])
    for page in range(2, page_count + 1):
        time.sleep(SAYFA_BEKLEME_SANIYESI)
        data = api_get(session, page)
        collect(data["models"])
        if page == page_count or page % 5 == 0:
            print(f"İlerleme: {page}/{page_count} sayfa; eşleşen USOM kayıt: {len(matched):,}")

    matched_domains = {row["aday_alan_adi"] for row in matched.values()}
    CIKTI_KLASORU.mkdir(parents=True, exist_ok=True)

    match_path = CIKTI_KLASORU / "turkiye_usom_api_eslesmeleri.csv"
    with match_path.open("w", newline="", encoding="utf-8-sig") as file:
        fields = [
            "aday_alan_adi", "usom_id", "usom_url", "usom_type",
            "usom_desc_kodu", "usom_source_kodu", "usom_date",
            "usom_criticality_level", "usom_connectiontype_kodu",
        ]
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(sorted(matched.values(), key=lambda row: row["aday_alan_adi"]))

    status_path = CIKTI_KLASORU / "turkiye_usom_api_eslesme_durumu.csv"
    with status_path.open("w", newline="", encoding="utf-8-sig") as file:
        fields = ["aday_alan_adi", "usom_eslesmesi"]
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        for domain in sorted(candidate_domains):
            writer.writerow({
                "aday_alan_adi": domain,
                "usom_eslesmesi": "API_LISTESINDE_VAR" if domain in matched_domains else "API_LISTESINDE_ESLESME_YOK",
            })

    summary_path = CIKTI_KLASORU / "turkiye_usom_api_ozet.txt"
    summary_path.write_text(
        "RESMİ SİBER GÜVENLİK BAŞKANLIĞI API KARŞILAŞTIRMA ÖZETİ\n"
        f"Aday CSV: {ADAY_DOSYASI}\n"
        f"Aday satırı: {len(candidates)}\n"
        f"Benzersiz aday alan adı: {len(candidate_domains)}\n"
        f"API type=domain toplam kaydı: {total_count}\n"
        f"API taranan sayfa: {page_count}\n"
        f"Eşleşen benzersiz aday alan adı: {len(matched_domains)}\n"
        f"Eşleşen API kayıt satırı: {len(matched)}\n"
        f"Eşleşmeyen benzersiz aday alan adı: {len(candidate_domains - matched_domains)}\n\n"
        "ÖNEMLİ: API eşleşmesi, alan adının resmî zararlı adres listesinde bulunduğunu gösterir.\n"
        "Bu betik model etiketi üretmez ve ana veri setini değiştirmez.\n"
        "desc ve connectiontype kodları ayrı alanlardır; anlamları sözlük uç noktalarından\n"
        "doğrulanmadan bu kodlardan otomatik etiket türetilmemelidir.\n",
        encoding="utf-8",
    )

    print("\nTAMAMLANDI")
    print(f"Eşleşen benzersiz aday alan adı: {len(matched_domains):,}")
    print(f"Eşleşmeyen benzersiz aday alan adı: {len(candidate_domains - matched_domains):,}")
    print("Oluşturulan dosyalar:")
    print(match_path)
    print(status_path)
    print(summary_path)
    print("Ana veri seti ve aday CSV dosyası değiştirilmedi.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"\nHATA: {exc}", file=sys.stderr)
        raise SystemExit(1)
