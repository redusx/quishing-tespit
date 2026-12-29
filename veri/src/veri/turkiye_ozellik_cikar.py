"""
Türkiye USOM alan adı adayları için özellik çıkarma.

Bu betik ana veri setini değiştirmez. Girdi dosyasını okur ve
ayrı denetim çıktıları üretir. Adaylar tam URL değil alan adı
olduğu için HTTPS, yol ve sorgu özellikleri hesaplanmaz.
"""

import math
import re
import sys
import ipaddress
from pathlib import Path
from urllib.parse import urlsplit, parse_qsl

import pandas as pd

# Dosya src/veri altında bulunduğundan proje kökü iki üst dizindir.
PROJE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJE))

from src.url.url_ayristir import url_ayristir

GIRDI = PROJE / "data" / "processed" / "turkiye_test_adaylari_yapisi_duzeltilmis.csv"
CIKTI_KLASORU = PROJE / "data" / "denetim"
CIKTI = CIKTI_KLASORU / "turkiye_ozellikleri.csv"
OZET = CIKTI_KLASORU / "turkiye_ozellik_ozeti.txt"
HATALAR = CIKTI_KLASORU / "turkiye_ozellik_hatalari.csv"


def entropi(metin: str) -> float:
    """Karakter dağılımına göre Shannon entropisi."""
    if not metin:
        return 0.0
    olasiliklar = [metin.count(c) / len(metin) for c in set(metin)]
    return -sum(p * math.log2(p) for p in olasiliklar)


def alan_adi_ozellikleri_cikar(alan_adi: str) -> dict:
    """
    Yalnızca alan adı girdisini işler.
    url_ayristir şema yoksa http eklediğinden, bu yapay şema
    HTTPS veya gerçek URL bilgisi olarak kullanılmaz.
    """
    if not isinstance(alan_adi, str) or not alan_adi.strip():
        raise ValueError("Boş alan adı")

    orijinal = alan_adi.strip().strip("\"'<>")
    ayrinti = url_ayristir(orijinal)
    norm = ayrinti["normalize_url"]
    parcalar = urlsplit(norm)
    host = parcalar.hostname or ""

    if not host:
        raise ValueError(f"Alan adı ayrıştırılamadı: {alan_adi!r}")

    try:
        ipaddress.ip_address(host)
        ip_mi = 1
    except ValueError:
        ip_mi = 0

    domain = ayrinti["kayitli_alan_adi"]
    alt_alan = ayrinti["alt_alan"]
    uzanti = ayrinti["uzanti"]

    rakam_sayisi = sum(c.isdigit() for c in host)
    tokens = [x for x in re.split(r"[^a-zA-Z0-9]+", host) if x]

    return {
        "alan_adi_girdisi": orijinal,
        "normalize_alan_adi": host,
        "protokol": pd.NA,  # Kaynakta şema yok; normalize() tarafından eklenen http kullanılmaz.
        "url_length": pd.NA,  # Tam URL uzunluğu bilinmiyor.
        "domain_length": len(host),
        "has_ip_address": ip_mi,
        "ip_mi": ip_mi,
        "punycode_mi": int("xn--" in host.lower()),
        "dot_count": host.count("."),
        "url_entropy": round(entropi(host), 6),  # Alan adı entropisi.
        "token_count": len(tokens),
        "subdomain_count": len(alt_alan.split(".")) if alt_alan else 0,
        "https_flag": pd.NA,
        "query_param_count": pd.NA,
        "tld_length": len(uzanti),
        "path_length": pd.NA,
        "has_hyphen_in_domain": int("-" in host),
        "number_of_digits": rakam_sayisi,
        "suspicious_file_extension": pd.NA,
        "domain_name_length": len(domain),
        "percentage_numeric_chars": round(100 * rakam_sayisi / len(host), 2) if host else 0,
        "kayitli_alan_adi_hesaplanan": ayrinti["kayitli_alan_adi"],
        "alt_alan_hesaplanan": alt_alan,
        "alan_adi": ayrinti["alan_adi"],
        "uzanti": uzanti,
    }


def main():
    if not GIRDI.exists():
        raise FileNotFoundError(f"Girdi dosyası bulunamadı: {GIRDI}")

    CIKTI_KLASORU.mkdir(parents=True, exist_ok=True)
    veri = pd.read_csv(GIRDI, low_memory=False)

    if "url" not in veri.columns:
        raise ValueError("Girdi dosyasında 'url' sütunu bulunamadı.")

    basarili = []
    hatali = []

    for indeks, satir in veri.iterrows():
        try:
            ozellik = alan_adi_ozellikleri_cikar(str(satir["url"]))
            # Kaynak alanlarını ve doğrulama durumunu aynen koru.
            for sutun in veri.columns:
                ozellik[sutun] = satir[sutun]
            ozellik["islem_durumu"] = "basarili"
            basarili.append(ozellik)
        except Exception as hata:
            hatali.append({
                "satir_indeksi": indeks,
                "url": satir.get("url", ""),
                "hata": str(hata),
            })

    sonuc = pd.DataFrame(basarili)
    hata_df = pd.DataFrame(hatali)

    sonuc.to_csv(CIKTI, index=False, encoding="utf-8-sig")
    hata_df.to_csv(HATALAR, index=False, encoding="utf-8-sig")

    etiket_bos = int(veri["etiket"].isna().sum()) if "etiket" in veri.columns else None
    ozet_satirlari = [
        "TÜRKİYE USOM ALAN ADI ÖZELLİK ÇIKARMA RAPORU",
        "=" * 48,
        f"Başlangıç kayıt sayısı: {len(veri)}",
        f"Başarılı kayıt: {len(sonuc)}",
        f"Hatalı kayıt: {len(hata_df)}",
        f"Benzersiz girdi alan adı: {veri['url'].nunique()}",
        f"Etiketi boş kayıt: {etiket_bos}",
        "",
        "NOTLAR:",
        "- Girdi kayıtları tam URL değil alan adı adayıdır.",
        "- https_flag, path_length ve query_param_count hesaplanmamıştır; boş bırakılmıştır.",
        "- url_entropy alan adı metni üzerinden hesaplanmıştır.",
        "- Etiketler değiştirilmemiştir; USOM kaynağı tek başına doğrulanmış phishing etiketi değildir.",
        "- Orijinal girdi ve ana veri seti değiştirilmemiştir.",
        "",
        f"Özellik çıktısı: {CIKTI}",
        f"Hata çıktısı: {HATALAR}",
    ]
    OZET.write_text("\n".join(ozet_satirlari), encoding="utf-8")

    print("\n".join(ozet_satirlari))


if __name__ == "__main__":
    main()
