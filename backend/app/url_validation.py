"""Gelen URL'lerin doğrulanması. Ağ isteği yapılmaz; yalnızca metin incelenir."""

from __future__ import annotations

import ipaddress
import re
from urllib.parse import urlsplit

from .config import MAX_URL_LENGTH

# Boşluk, kontrol karakterleri ve sıfır genişlikli karakterler
_FORBIDDEN = re.compile(r"[\s\x00-\x1f\x7f\u200b-\u200f\u2028\u2029\u2060\ufeff]")


def _is_ip(host: str) -> bool:
    try:
        ipaddress.ip_address(host.strip("[]"))
        return True
    except ValueError:
        return False


def validate_url(value: str) -> str:
    """Geçerli bir http(s) adresi döndürür ya da ValueError fırlatır.

    Arayüz adresi zaten normalleştirip gönderir; burada aynı kurallar
    sunucu tarafında tekrar uygulanır (istemciye güvenilmez).
    """
    url = value.strip()
    if not url:
        raise ValueError("Bağlantı boş olamaz.")
    if len(url) > MAX_URL_LENGTH:
        raise ValueError(f"Bağlantı en fazla {MAX_URL_LENGTH} karakter olabilir.")
    if _FORBIDDEN.search(url):
        raise ValueError("Bağlantı boşluk veya görünmez karakter içeremez.")

    try:
        parts = urlsplit(url)
        host = parts.hostname or ""
        _ = parts.port  # geçersiz port numarasında ValueError fırlatır
    except ValueError as exc:
        raise ValueError("Bağlantı ayrıştırılamadı.") from exc

    if parts.scheme.lower() not in {"http", "https"}:
        raise ValueError("Yalnızca http:// veya https:// ile başlayan bağlantılar analiz edilebilir.")
    if not host:
        raise ValueError("Bağlantıda bir alan adı veya IP adresi yok.")
    if not _is_ip(host) and "." not in host:
        raise ValueError("Bağlantıda geçerli bir alan adı yok.")
    return url
