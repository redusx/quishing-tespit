"""URL ayrıştırma (Öğrenci 1). Öğrenci 2 bu çıktıdan sayısal özellik üretir."""
import ipaddress
import re
from urllib.parse import urlsplit

import tldextract

# Çevrimdışı çalışır: paketle gelen son ek (public suffix) listesini kullanır.
_EXT = tldextract.TLDExtract(suffix_list_urls=())
_SCHEME_RE = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.\-]*://")


def normalize(url: str) -> str:
    """Boşlukları temizler, hxxp/[.] etkisizleştirmesini geri alır, şema yoksa http:// ekler,
    alan adını küçük harfe çevirir."""
    u = url.strip().strip("\"'<>")
    u = re.sub(r"^hxxp", "http", u, flags=re.I).replace("[.]", ".").replace("(.)", ".")
    if not _SCHEME_RE.match(u):
        u = "http://" + u
    parts = urlsplit(u)
    netloc = parts.netloc.lower()
    return parts._replace(scheme=parts.scheme.lower(), netloc=netloc).geturl()


def url_ayristir(url: str) -> dict:
    """URL'yi parçalara ayırır.

    Dönen sözlük:
      protokol, alt_alan, alan_adi, uzanti, kayitli_alan_adi, yol, sorgu,
      port, ip_mi, punycode_mi, alan_adi_unicode, normalize_url
    """
    if not url or not url.strip():
        raise ValueError("Boş URL")
    norm = normalize(url)
    parts = urlsplit(norm)
    host = parts.hostname or ""
    if not host:
        raise ValueError(f"Alan adı bulunamadı: {url!r}")

    try:
        ipaddress.ip_address(host)
        ip_mi = True
    except ValueError:
        ip_mi = False

    if ip_mi:
        alt, alan, uzanti, kayitli = "", host, "", host
    else:
        e = _EXT(host)
        alt, alan, uzanti = e.subdomain, e.domain, e.suffix
        kayitli = f"{e.domain}.{e.suffix}" if e.suffix else e.domain

    try:
        unicode_host = host.encode("ascii").decode("idna")
    except (UnicodeError, ValueError):
        unicode_host = host

    try:
        port = parts.port
    except ValueError:
        port = None

    return {
        "protokol": parts.scheme,
        "alt_alan": alt,
        "alan_adi": alan,
        "uzanti": uzanti,
        "kayitli_alan_adi": kayitli,
        "yol": parts.path,
        "sorgu": parts.query,
        "port": port,
        "ip_mi": ip_mi,
        "punycode_mi": "xn--" in host,
        "alan_adi_unicode": unicode_host,
        "normalize_url": norm,
    }
