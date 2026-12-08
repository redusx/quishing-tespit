"""Günlük tehdit URL listelerini güvenli biçimde toplar.

Önemli:
- Bu betik URL'leri ziyaret ETMEZ; yalnızca yayınlanan liste dosyalarını indirir.
- "ilk_gorulme" yalnızca kaynak açıkça tarih sağlıyorsa doldurulur.
- "toplanma_tarihi", URL'nin bu betik tarafından alındığı gündür.
- URLhaus kayıtları zararlı yazılım barındırma; OpenPhish kayıtları oltalama
  olarak ayrı tutulur. USOM kayıtlarının saldırı türü doğrulanmadığı için
  "usom_karisik" olarak işaretlenir.
"""
from __future__ import annotations

import csv
import io
import os
import re
import sys
import zipfile
from datetime import date
from pathlib import Path
from typing import Iterable
from urllib.parse import urlsplit

import requests

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src" / "url"))
from url_ayristir import url_ayristir  # noqa: E402

RAW = ROOT / "data" / "raw"
MASTER = RAW / "master.csv"
BUGUN = date.today().isoformat()
UA = {"User-Agent": "quishing-bitirme-projesi/1.1 (academic research)"}

# ilk_gorulme kaynak tarafından sağlanan tarihtir; bilinmiyorsa boş bırakılır.
SUTUNLAR = [
    "url",
    "etiket",
    "kaynak",
    "ilk_gorulme",
    "toplanma_tarihi",
    "kayitli_alan_adi",
    "saldiri_turu",
]

TIMEOUT = (15, 60)
MAX_RESPONSE_BYTES = 100 * 1024 * 1024


def _get(url: str, headers: dict | None = None) -> requests.Response:
    """Yalnızca feed/list URL'sini indirir; listedeki URL'lere istek atmaz."""
    response = requests.get(
        url,
        headers={**UA, **(headers or {})},
        timeout=TIMEOUT,
        stream=True,
    )
    response.raise_for_status()

    chunks = []
    total = 0
    for chunk in response.iter_content(chunk_size=1024 * 1024):
        if not chunk:
            continue
        total += len(chunk)
        if total > MAX_RESPONSE_BYTES:
            response.close()
            raise ValueError(f"Kaynak dosyası izin verilen boyutu aştı: {url}")
        chunks.append(chunk)
    response._content = b"".join(chunks)
    response.close()
    return response


def _gecerli_url_veya_host(kayit: str) -> bool:
    """Satırın URL/alan adı biçiminde olduğunu temel düzeyde doğrular."""
    s = kayit.strip().strip('"').strip("'")
    if not s or s.startswith(("#", ";")):
        return False
    if any(ch.isspace() for ch in s):
        return False
    aday = s if "://" in s else "http://" + s
    try:
        p = urlsplit(aday)
        host = p.hostname
        return bool(host and "." in host and not host.startswith("."))
    except ValueError:
        return False


def _normalize_key(url: str) -> str:
    try:
        return url_ayristir(url)["normalize_url"].rstrip("/")
    except Exception:
        return url.strip().lower().rstrip("/")


def _registered_domain(url: str) -> str:
    try:
        return url_ayristir(url)["kayitli_alan_adi"]
    except Exception:
        return ""


def openphish() -> list[dict]:
    """OpenPhish public feed: her satır bir phishing URL'sidir."""
    urls = [
        "https://openphish.com/feed.txt",
        "https://raw.githubusercontent.com/openphish/public_feed/refs/heads/main/feed.txt",
    ]
    errors = []
    for address in urls:
        try:
            lines = _get(address).text.splitlines()
            records = []
            for line in lines:
                value = line.strip()
                if _gecerli_url_veya_host(value):
                    records.append({
                        "url": value,
                        "ilk_gorulme": "",
                        "saldiri_turu": "oltalama",
                    })
            if records:
                return records
            errors.append(f"{address}: geçerli kayıt bulunamadı")
        except Exception as exc:
            errors.append(f"{address}: {exc}")
    raise RuntimeError("OpenPhish kaynakları alınamadı: " + " | ".join(errors))


def usom() -> list[dict]:
    """USOM engelli URL/alan adı listesi.

    Kaynağın satır biçimi değişebildiğinden yalnızca URL/alan adı biçimindeki
    satırlar alınır. Saldırı türü kaynakta doğrulanmadığı için karışık bırakılır.
    """
    urls = [
        "https://www.usom.gov.tr/url-list.txt",
        "https://raw.githubusercontent.com/elliotwutingfeng/USOM-Blocklists/main/urls.txt",
    ]
    errors = []
    for address in urls:
        try:
            lines = _get(address).text.splitlines()
            records = []
            for line in lines:
                value = line.strip().split(",", 1)[0].strip()
                if _gecerli_url_veya_host(value):
                    records.append({
                        "url": value,
                        "ilk_gorulme": "",
                        "saldiri_turu": "usom_karisik",
                    })
            if records:
                return records
            errors.append(f"{address}: geçerli kayıt bulunamadı")
        except Exception as exc:
            errors.append(f"{address}: {exc}")
    raise RuntimeError("USOM kaynakları alınamadı: " + " | ".join(errors))


def urlhaus() -> list[dict]:
    """URLhaus recent CSV: zararlı yazılım barındırma URL'leri."""
    auth_key = os.environ.get("URLHAUS_AUTH_KEY", "").strip()
    headers = {"Auth-Key": auth_key} if auth_key else None
    raw = _get("https://urlhaus.abuse.ch/downloads/csv_recent/", headers).content

    if raw[:2] == b"PK":
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            csv_names = [n for n in archive.namelist() if n.lower().endswith(".csv")]
            if not csv_names:
                raise RuntimeError("URLhaus ZIP içinde CSV bulunamadı")
            raw = archive.read(csv_names[0])

    text = raw.decode("utf-8-sig", errors="replace")
    records = []
    for row in csv.reader(line for line in text.splitlines() if line.strip() and not line.lstrip().startswith("#")):
        # URLhaus CSV alanları: id, dateadded, url, url_status, last_online,
        # threat, tags, urlhaus_link, reporter
        if len(row) < 6:
            continue
        value = row[2].strip()
        if not value.lower().startswith(("http://", "https://")):
            continue
        records.append({
            "url": value,
            "ilk_gorulme": row[1].strip()[:10] if row[1].strip() else "",
            "saldiri_turu": "zararli_yazilim",
        })

    if not records:
        raise RuntimeError("URLhaus kaynağından geçerli URL kaydı alınamadı")
    return records


KAYNAKLAR = {
    "openphish": openphish,
    "usom": usom,
    "urlhaus": urlhaus,
}


def _split_values(value: str) -> set[str]:
    return {part.strip() for part in (value or "").split(";") if part.strip()}


def _merge_values(old: str, new: str) -> str:
    values = _split_values(old) | _split_values(new)
    return ";".join(sorted(values))


def _read_master() -> dict[str, dict]:
    """Eski master dosyasını okur ve eski tarih alanını güvenli biçimde taşır."""
    if not MASTER.exists():
        return {}

    rows: dict[str, dict] = {}
    with MASTER.open("r", newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        for original in reader:
            row = {column: (original.get(column) or "").strip() for column in SUTUNLAR}
            # Önceki sürüm "ilk_gorulme" alanına toplama gününü yazıyordu.
            # Eski kayıtlarda kaynak tarihi doğrulanamadığından bunu ilk_gorulme
            # olarak kullanmıyoruz; varsa toplanma_tarihi'ne taşıyoruz.
            if not row["toplanma_tarihi"] and row["ilk_gorulme"]:
                row["toplanma_tarihi"] = row["ilk_gorulme"]
                row["ilk_gorulme"] = ""
            key = _normalize_key(row["url"])
            if not key:
                continue
            if key in rows:
                existing = rows[key]
                existing["kaynak"] = _merge_values(existing["kaynak"], row["kaynak"])
                existing["saldiri_turu"] = _merge_values(existing["saldiri_turu"], row["saldiri_turu"])
                if not existing["ilk_gorulme"]:
                    existing["ilk_gorulme"] = row["ilk_gorulme"]
            else:
                rows[key] = row
    return rows


def _write_csv(path: Path, rows: Iterable[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=SUTUNLAR)
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    RAW.mkdir(parents=True, exist_ok=True)
    master = _read_master()
    yeni_bugun: dict[str, dict] = {}
    ozet: dict[str, str] = {}

    for source_name, loader in KAYNAKLAR.items():
        try:
            records = loader()
        except Exception as exc:
            ozet[source_name] = f"HATA: {exc}"
            print(f"[{source_name}] kaynak atlandı: {exc}", file=sys.stderr)
            continue

        source_new = 0
        for record in records:
            url = record["url"].strip()
            key = _normalize_key(url)
            if not key:
                continue

            incoming = {
                "url": url,
                "etiket": "1" if source_name == "openphish" else "",  # Bu üç kaynak da tehdit/engelleme listesi sağlar.
                "kaynak": source_name,
                "ilk_gorulme": record.get("ilk_gorulme", ""),
                "toplanma_tarihi": BUGUN,
                "kayitli_alan_adi": _registered_domain(url),
                "saldiri_turu": record["saldiri_turu"],
            }

            if key in master:
                old = master[key]
                old["kaynak"] = _merge_values(old["kaynak"], source_name)
                old["saldiri_turu"] = _merge_values(old["saldiri_turu"], incoming["saldiri_turu"])
                if not old["ilk_gorulme"] and incoming["ilk_gorulme"]:
                    old["ilk_gorulme"] = incoming["ilk_gorulme"]
                # URL zaten biliniyor; her gün master'a tekrar eklenmez.
                continue

            if key in yeni_bugun:
                row = yeni_bugun[key]
                row["kaynak"] = _merge_values(row["kaynak"], source_name)
                row["saldiri_turu"] = _merge_values(row["saldiri_turu"], incoming["saldiri_turu"])
                if not row["ilk_gorulme"] and incoming["ilk_gorulme"]:
                    row["ilk_gorulme"] = incoming["ilk_gorulme"]
            else:
                yeni_bugun[key] = incoming
                source_new += 1

        ozet[source_name] = f"{len(records)} kayıt alındı; {source_new} yeni URL"

    # Günlük dosya yalnızca bugün ilk kez görülen URL'leri içerir.
    _write_csv(RAW / f"{BUGUN}.csv", yeni_bugun.values())

    master.update(yeni_bugun)
    _write_csv(MASTER, master.values())

    print(f"Toplanma tarihi: {BUGUN}")
    print(f"Bugün yeni URL: {len(yeni_bugun)}")
    print(f"Master toplam URL: {len(master)}")
    for name, message in ozet.items():
        print(f"  {name}: {message}")

    if not ozet or all(message.startswith("HATA") for message in ozet.values()):
        print("Hiçbir kaynak başarıyla alınamadı.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
