"""V8 metin modeli için girdi hazırlama.

Ogrenci3_Teslim_V8/v8_hibrit_duzeltilmis.py içindeki parse() ve text_inputs() ile birebir aynıdır.
Model (TF-IDF karakter n-gramları + Logistic Regression) iki metin sütunu bekler:

    host_text   sunucu adı, küçük harfle
    route_text  yol ve varsa "?sorgu"; boşsa "/" (en fazla 4096 karakter)

URL'ye hiçbir zaman bağlanılmaz; yalnızca metin ayrıştırılır.
"""

from __future__ import annotations

from typing import Any
from urllib.parse import urlsplit

FEATURE_NAMES = ("host_text", "route_text")


def _parse(url: str):
    if not isinstance(url, str) or not url or len(url) > 16384 or any(c.isspace() or ord(c) < 32 for c in url):
        raise ValueError("Geçersiz URL")
    parts = urlsplit(url)
    if parts.scheme.lower() not in ("http", "https") or not parts.hostname or "\\" in url:
        raise ValueError("HTTP(S) URL gerekli")
    _ = parts.port  # geçersiz port numarasında ValueError verir
    return parts


def metin_girdileri(url: str) -> dict[str, Any]:
    parts = _parse(url)
    route = (parts.path + "?" + parts.query if parts.query else parts.path)[:4096] or "/"
    return {"host_text": (parts.hostname or "").lower(), "route_text": route}
