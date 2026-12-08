"""ÖRNEK özellik çıkarıcı.

!!! Bu dosya yalnızca entegrasyonu göstermek içindir. !!!

Model hangi özellik çıkarım koduyla eğitildiyse, sunucuda da AYNI kod kullanılmalıdır.
Aksi halde model anlamsız tahminler üretir. Model ekibinin kodu hazır olduğunda
.env dosyasında QUISHING_FEATURE_EXTRACTOR değerini o fonksiyona yönlendirin, örn:

    QUISHING_FEATURE_EXTRACTOR=quishing_core.features:ozellik_cikar

Fonksiyonun sözleşmesi:
    - Girdi: doğrulanmış URL (str)
    - Çıktı: {özellik_adı: sayı veya bool} sözlüğü
    - Ağ isteği YAPMAMALI (hedef siteye bağlanılmaz)

Sunucu, model_meta.json içindeki "feature_names" listesindeki her adın bu sözlükte
bulunduğunu kontrol eder; eksik özellik varsa tahmin yapmadan açık bir hata döner.
"""

from __future__ import annotations

import ipaddress
from urllib.parse import urlsplit


def _is_ip(host: str) -> bool:
    try:
        ipaddress.ip_address(host.strip("[]"))
        return True
    except ValueError:
        return False


def extract_features(url: str) -> dict[str, float | int | bool]:
    parts = urlsplit(url)
    host = (parts.hostname or "").lower()
    path = parts.path or ""
    return {
        "url_length": len(url),
        "domain_length": len(host),
        "has_ip_address": _is_ip(host),
        "has_https": parts.scheme.lower() == "https",
        "special_character_count": sum(1 for ch in url if not ch.isalnum()),
        "subdomain_count": max(0, host.count(".") - 1) if not _is_ip(host) else 0,
        "digit_count": sum(ch.isdigit() for ch in url),
        "path_depth": len([segment for segment in path.split("/") if segment]),
        "query_length": len(parts.query or ""),
    }
