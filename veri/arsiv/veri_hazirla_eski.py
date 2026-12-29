import math
import re
import sys
import ipaddress
from pathlib import Path
from urllib.parse import urlsplit, parse_qsl

import pandas as pd

# Proje klasörünü otomatik bul
PROJE = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJE))

from src.url.url_ayristir import url_ayristir


KAYNAK = PROJE / "data" / "external" / "url_features_extracted1.csv"
CIKTI = PROJE / "data" / "processed" / "legitphish_islenmis.csv"
HATALI = PROJE / "data" / "processed" / "legitphish_hatalı_kayitlar.csv"
EKSIK_ETIKET = PROJE / "data" / "processed" / "legitphish_eksik_etiketler.csv"
GECERSIZ_URL = PROJE / "data" / "processed" / "legitphish_gecersiz_url_kayitlari.csv"


def entropi(metin):
    if not metin:
        return 0.0

    olasiliklar = [
        metin.count(karakter) / len(metin)
        for karakter in set(metin)
    ]

    return -sum(p * math.log2(p) for p in olasiliklar)


def ozellikleri_cikar(url):
    ayrinti = url_ayristir(url)

    norm = ayrinti["normalize_url"]
    parcalar = urlsplit(norm)

    host = parcalar.hostname or ""
    domain = ayrinti["kayitli_alan_adi"]
    yol = ayrinti["yol"]
    sorgu = ayrinti["sorgu"]

    rakam_sayisi = sum(c.isdigit() for c in norm)

    tokens = [
        x for x in re.split(r"[^a-zA-Z0-9]+", norm)
        if x
    ]

    supheli_uzantilar = (
        ".exe", ".scr", ".bat", ".cmd",
        ".js", ".vbs", ".ps1", ".zip"
    )

    return {
        "url": norm,
        "protokol": ayrinti["protokol"],
        "alt_alan": ayrinti["alt_alan"],
        "alan_adi": ayrinti["alan_adi"],
        "uzanti": ayrinti["uzanti"],
        "kayitli_alan_adi": domain,
        "yol": yol,
        "sorgu": sorgu,
        "port": ayrinti["port"],
        "ip_mi": int(ayrinti["ip_mi"]),
        "punycode_mi": int(ayrinti["punycode_mi"]),

        # Sayısal URL özellikleri
        "url_length": len(norm),
        "has_ip_address": int(ayrinti["ip_mi"]),
        "dot_count": host.count("."),
        "https_flag": int(ayrinti["protokol"] == "https"),
        "url_entropy": entropi(norm),
        "token_count": len(tokens),
        "subdomain_count": (
            len(ayrinti["alt_alan"].split("."))
            if ayrinti["alt_alan"] else 0
        ),
        "query_param_count": len(parse_qsl(sorgu)),
        "tld_length": len(ayrinti["uzanti"]),
        "path_length": len(yol),
        "has_hyphen_in_domain": int("-" in host),
        "number_of_digits": rakam_sayisi,
        "suspicious_file_extension": int(
            yol.lower().endswith(supheli_uzantilar)
        ),
        "domain_name_length": len(domain),
        "percentage_numeric_chars": (
            round(100 * rakam_sayisi / len(norm), 2)
            if norm else 0
        ),
    }


def url_gecerli_mi(url):
    """HTTP/HTTPS adreslerini; alan adı veya IP kullanmalarına bakmadan kontrol eder."""

    if not isinstance(url, str) or not url.strip():
        return False

    try:
        ayrinti = url_ayristir(url)
        norm = ayrinti["normalize_url"]
        parcalar = urlsplit(norm)

        if parcalar.scheme not in ("http", "https"):
            return False

        host = parcalar.hostname

        if not host:
            return False

        # IP adresleri geçerli URL hedefleridir.
        try:
            ipaddress.ip_address(host)
            return True
        except ValueError:
            pass

        # Alan adı için temel biçim kontrolü.
        if "." not in host:
            return False

        if host.startswith(".") or host.endswith("."):
            return False

        return True

    except Exception:
        return False


def main():
    if not KAYNAK.exists():
        raise FileNotFoundError(
            f"Kaynak dosya bulunamadı: {KAYNAK}"
        )

    CIKTI.parent.mkdir(parents=True, exist_ok=True)

    veri = pd.read_csv(KAYNAK, low_memory=False)

    gerekli = {"URL", "ClassLabel"}

    if not gerekli.issubset(veri.columns):
        raise ValueError(
            "CSV dosyasında URL veya ClassLabel sütunu eksik."
        )

    baslangic_kayit = len(veri)

    # Eksik etiketleri ayrı dosyaya ayır
    eksik_etiket = veri[
        veri["ClassLabel"].isna()
    ].copy()

    eksik_etiket.to_csv(
        EKSIK_ETIKET,
        index=False,
        encoding="utf-8-sig"
    )

    # URL ve etiketi eksik kayıtları çıkar
    veri = veri.dropna(
        subset=["URL", "ClassLabel"]
    ).copy()

    # Etiketleri sayısal hale getir
    veri["ClassLabel"] = pd.to_numeric(
        veri["ClassLabel"],
        errors="coerce"
    )

    # Yalnızca 0 ve 1 etiketlerini kullan
    veri = veri[
        veri["ClassLabel"].isin([0, 1])
    ].copy()

    # Kaynak veri setinde:
    # 0 = Oltalama, 1 = Normal
    #
    # Projemizde:
    # 0 = Normal, 1 = Oltalama
    veri["etiket"] = veri["ClassLabel"].astype(int).map({
        0: 1,
        1: 0
    })

    # Orijinal URL'yi koru
    veri["URL"] = veri["URL"].astype(str).str.strip()
    veri = veri[veri["URL"] != ""].copy()

    # Tekrarlanan URL kayıtlarını kaldır
    veri = veri.drop_duplicates(
        subset=["URL"],
        keep="first"
    )

    tekrarlar_sonrasi = len(veri)

    # URL olmayan kayıtları ayrı dosyaya ayır
    gecerli_maske = veri["URL"].apply(url_gecerli_mi)

    gecersiz_df = veri[~gecerli_maske].copy()
    gecersiz_df["orijinal_url"] = gecersiz_df["URL"]
    gecersiz_df["kaynak"] = "LegitPhish"
    gecersiz_df["inceleme_nedeni"] = "Gecerli_HTTP_HTTPS_URL_degil"

    gecersiz_df.to_csv(
        GECERSIZ_URL,
        index=False,
        encoding="utf-8-sig"
    )

    veri = veri[gecerli_maske].copy()

    basarili = []
    hatali = []

    for _, satir in veri.iterrows():
        orijinal_url = str(satir["URL"]).strip()

        try:
            sonuc = ozellikleri_cikar(orijinal_url)

            # Kaynaktan gelen özgün URL
            sonuc["orijinal_url"] = orijinal_url

            # Etiket ve kaynak bilgisi
            sonuc["etiket"] = int(satir["etiket"])
            sonuc["kaynak"] = "LegitPhish"

            basarili.append(sonuc)

        except Exception as hata:
            hatali.append({
                "orijinal_url": orijinal_url,
                "etiket": int(satir["etiket"]),
                "kaynak": "LegitPhish",
                "hata": str(hata)
            })

    sonuc_df = pd.DataFrame(basarili)
    hatali_df = pd.DataFrame(hatali)

    # Metin sütunlarındaki eksik değerleri boş metne dönüştür
    metin_sutunlari = [
        "orijinal_url",
        "url",
        "protokol",
        "alt_alan",
        "alan_adi",
        "uzanti",
        "kayitli_alan_adi",
        "yol",
        "sorgu"
    ]

    for sutun in metin_sutunlari:
        if sutun in sonuc_df.columns:
            sonuc_df[sutun] = (
                sonuc_df[sutun]
                .fillna("")
                .astype(str)
            )

    # Sonuçları kaydet
    sonuc_df.to_csv(
        CIKTI,
        index=False,
        encoding="utf-8-sig"
    )

    hatali_df.to_csv(
        HATALI,
        index=False,
        encoding="utf-8-sig"
    )

    # Rapor
    print("\n--- VERİ HAZIRLAMA RAPORU ---")
    print(f"Başlangıç kayıt: {baslangic_kayit}")
    print(f"Tekrarlar sonrası kayıt: {tekrarlar_sonrasi}")
    print(f"Geçerli URL olmayan kayıt: {len(gecersiz_df)}")
    print(f"Başarıyla hazırlanan: {len(sonuc_df)}")
    print(f"Hatalı kayıt: {len(hatali_df)}")
    print(f"Eksik etiket: {len(eksik_etiket)}")

    if not sonuc_df.empty:
        print("\nProje etiket dağılımı:")
        print(
            sonuc_df["etiket"]
            .value_counts()
            .sort_index()
            .to_string()
        )

        print("\nMetin sütunlarında kalan eksik değerler:")
        print(
            sonuc_df[metin_sutunlari]
            .isna()
            .sum()
            .to_string()
        )

        print("\nİlk 5 URL karşılaştırması:")
        print(
            sonuc_df[
                ["orijinal_url", "url"]
            ].head().to_string(index=False)
        )

    print(f"\nHazırlanan veri: {CIKTI}")
    print(f"Hatalı kayıtlar: {HATALI}")
    print(f"Eksik etiketler: {EKSIK_ETIKET}")
    print(f"Geçersiz URL kayıtları: {GECERSIZ_URL}")
    print("\nOrijinal kaynak CSV değiştirilmedi.")


if __name__ == "__main__":
    main()