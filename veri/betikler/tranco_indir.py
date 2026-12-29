"""Tranco listesinden normal URL adayı alan adlarını indirir.

ÖNEMLİ: Tranco'da yer almak bir alan adının kesinlikle güvenli olduğunu
kanıtlamaz. Bu dosya yalnızca "normal aday" havuzudur; eğitimde 0 etiketi
verilmeden önce ayrıca doğrulanmalıdır.
"""
from __future__ import annotations

import csv
import hashlib
import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "data" / "external"
PREFIX = 10_000  # İlk aşamada yönetilebilir aday havuzu


def fetch(url: str) -> bytes:
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "quishing-bitirme-projesi/1.0 (academic research)"},
    )
    with urllib.request.urlopen(request, timeout=120) as response:
        return response.read()


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    list_id = fetch("https://tranco-list.eu/top-1m-id").decode("utf-8").strip()
    if not list_id:
        raise RuntimeError("Tranco liste kimliği boş döndü.")

    download_url = f"https://tranco-list.eu/download/{list_id}/{PREFIX}"
    raw = fetch(download_url)
    digest = hashlib.sha256(raw).hexdigest()

    rows = []
    text = raw.decode("utf-8-sig")
    for line_number, line in enumerate(text.splitlines(), start=1):
        parts = line.split(",", 1)
        if len(parts) != 2:
            continue
        try:
            rank = int(parts[0].strip())
        except ValueError:
            continue
        domain = parts[1].strip().lower().rstrip(".")
        if domain and "." in domain and " " not in domain:
            rows.append((rank, domain))

    if not rows:
        raise RuntimeError("Tranco indirmesinde geçerli alan adı bulunamadı.")

    csv_path = OUT_DIR / "tranco_normal_adaylari.csv"
    with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            "sira",
            "alan_adi",
            "url_adayi",
            "etiket",
            "etiket_durumu",
            "kaynak",
            "tranco_liste_id",
            "toplanma_tarihi",
        ])
        today = datetime.now(timezone.utc).date().isoformat()
        for rank, domain in rows:
            writer.writerow([
                rank,
                domain,
                f"https://{domain}/",
                "",
                "guvenli_oldugu_dogrulanmadi",
                "tranco",
                list_id,
                today,
            ])

    manifest = {
        "kaynak": "Tranco",
        "liste_id": list_id,
        "kalici_liste_baglantisi": f"https://tranco-list.eu/list/{list_id}",
        "indirme_baglantisi": download_url,
        "istenen_kayit": PREFIX,
        "indirilen_kayit": len(rows),
        "sha256": digest,
        "indirme_zamani_utc": datetime.now(timezone.utc).isoformat(),
        "etiket_notu": (
            "Tranco sıralamasında bulunmak güvenli olduğunu kanıtlamaz. "
            "Bu kayıtlar yalnızca normal URL adayıdır; etiket alanı bilerek boş bırakılmıştır."
        ),
    }
    manifest_path = OUT_DIR / "tranco_manifest.json"
    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print("Tranco listesi indirildi.")
    print(f"Liste kimliği: {list_id}")
    print(f"İndirilen alan adı: {len(rows)}")
    print(f"CSV: {csv_path}")
    print(f"Kaynak manifesti: {manifest_path}")
    print("DİKKAT: Etiketler boş bırakıldı; henüz normal/güvenli olarak doğrulanmadı.")


if __name__ == "__main__":
    main()
