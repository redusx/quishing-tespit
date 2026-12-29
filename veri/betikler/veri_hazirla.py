
import math
import re
import sys
import ipaddress
from pathlib import Path
from urllib.parse import urlsplit, parse_qsl

import pandas as pd

# Proje klasörünü otomatik bul
PROJE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJE))

from src.url.url_ayristir import url_ayristir


# --------------------------------------------------
# DOSYA YOLLARI
# --------------------------------------------------

LEGITPHISH_KAYNAK = (
    PROJE / "data" / "external" / "url_features_extracted1.csv"
)

OPENPHISH_KAYNAK = (
    PROJE / "data" / "processed" / "openphish_oltalama.csv"
)

CIKTI = PROJE / "data" / "processed" / "ana_veri_seti.csv"

HATALI = PROJE / "data" / "processed" / "hatalı_kayitlar.csv"

EKSIK_ETIKET = (
    PROJE / "data" / "processed" / "legitphish_eksik_etiketler.csv"
)

GECERSIZ_URL = (
    PROJE / "data" / "processed" / "gecersiz_url_kayitlari.csv"
)


# --------------------------------------------------
# URL ÖZELLİK ÇIKARMA
# --------------------------------------------------

def entropi(metin):
    if not metin:
        return 0.0

    olasiliklar = [
        metin.count(karakter) / len(metin)
        for karakter in set(metin)
    ]

    return -sum(
        p * math.log2(p)
        for p in olasiliklar
    )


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
        )
    }


# --------------------------------------------------
# URL GEÇERLİLİK KONTROLÜ
# --------------------------------------------------

def url_gecerli_mi(url):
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

        try:
            ipaddress.ip_address(host)
            return True
        except ValueError:
            pass

        if "." not in host:
            return False

        if host.startswith(".") or host.endswith("."):
            return False

        return True

    except Exception:
        return False


# --------------------------------------------------
# LEGITPHISH VERİSİNİ HAZIRLA
# --------------------------------------------------

def legitphish_hazirla():

    if not LEGITPHISH_KAYNAK.exists():
        raise FileNotFoundError(
            f"LegitPhish kaynağı bulunamadı: {LEGITPHISH_KAYNAK}"
        )

    veri = pd.read_csv(
        LEGITPHISH_KAYNAK,
        low_memory=False
    )

    gerekli = {"URL", "ClassLabel"}

    if not gerekli.issubset(veri.columns):
        raise ValueError(
            "LegitPhish dosyasında URL veya ClassLabel sütunu eksik."
        )

    baslangic = len(veri)

    eksik_etiket = veri[
        veri["URL"].isna() |
        veri["ClassLabel"].isna()
    ].copy()

    eksik_etiket.to_csv(
        EKSIK_ETIKET,
        index=False,
        encoding="utf-8-sig"
    )

    veri = veri.dropna(
        subset=["URL", "ClassLabel"]
    ).copy()

    veri["ClassLabel"] = pd.to_numeric(
        veri["ClassLabel"],
        errors="coerce"
    )

    veri = veri[
        veri["ClassLabel"].isin([0, 1])
    ].copy()

    # Kaynak: 0 = Oltalama, 1 = Normal
    # Proje: 0 = Normal, 1 = Oltalama

    veri["etiket"] = veri["ClassLabel"].astype(int).map({
        0: 1,
        1: 0
    })

    veri["URL"] = (
        veri["URL"]
        .astype(str)
        .str.strip()
    )

    veri = veri[veri["URL"] != ""].copy()

    veri = veri.drop_duplicates(
        subset=["URL"],
        keep="first"
    )

    gecerli_maske = veri["URL"].apply(url_gecerli_mi)

    gecersiz = veri[~gecerli_maske].copy()

    gecersiz["orijinal_url"] = gecersiz["URL"]
    gecersiz["kaynak"] = "LegitPhish"
    gecersiz["inceleme_nedeni"] = "Gecerli_HTTP_HTTPS_URL_degil"

    veri = veri[gecerli_maske].copy()

    basarili = []
    hatali = []

    for _, satir in veri.iterrows():

        orijinal_url = str(satir["URL"]).strip()

        try:
            sonuc = ozellikleri_cikar(orijinal_url)

            sonuc["orijinal_url"] = orijinal_url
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

    print("\n--- LEGITPHISH RAPORU ---")
    print(f"Başlangıç kayıt: {baslangic}")
    print(f"Başarıyla hazırlanan: {len(basarili)}")
    print(f"Geçersiz URL: {len(gecersiz)}")
    print(f"Hatalı kayıt: {len(hatali)}")
    print(f"Eksik kayıt: {len(eksik_etiket)}")

    return basarili, hatali, gecersiz


# --------------------------------------------------
# OPENPHISH VERİSİNİ HAZIRLA
# --------------------------------------------------

def openphish_hazirla():

    if not OPENPHISH_KAYNAK.exists():
        raise FileNotFoundError(
            f"OpenPhish kaynağı bulunamadı: {OPENPHISH_KAYNAK}"
        )

    veri = pd.read_csv(
        OPENPHISH_KAYNAK,
        low_memory=False
    )

    if "url" not in veri.columns:
        raise ValueError(
            "OpenPhish dosyasında url sütunu bulunamadı."
        )

    basarili = []
    hatali = []
    gecersiz = []

    for _, satir in veri.iterrows():

        orijinal_url = str(satir["url"]).strip()

        if not url_gecerli_mi(orijinal_url):
            gecersiz.append({
                "orijinal_url": orijinal_url,
                "kaynak": "OpenPhish",
                "inceleme_nedeni": "Gecerli_HTTP_HTTPS_URL_degil"
            })
            continue

        try:
            sonuc = ozellikleri_cikar(orijinal_url)

            sonuc["orijinal_url"] = orijinal_url

            # OpenPhish kayıtları oltalama olarak etiketlenmiştir.
            sonuc["etiket"] = 1
            sonuc["kaynak"] = "OpenPhish"

            # Kaynaktaki tarih ve ek bilgileri koru.
            for sutun in [
                "ilk_gorulme",
                "toplanma_tarihi",
                "saldiri_turu"
            ]:
                if sutun in veri.columns:
                    sonuc[sutun] = satir[sutun]

            basarili.append(sonuc)

        except Exception as hata:
            hatali.append({
                "orijinal_url": orijinal_url,
                "etiket": 1,
                "kaynak": "OpenPhish",
                "hata": str(hata)
            })

    print("\n--- OPENPHISH RAPORU ---")
    print(f"Başlangıç kayıt: {len(veri)}")
    print(f"Başarıyla hazırlanan: {len(basarili)}")
    print(f"Geçersiz URL: {len(gecersiz)}")
    print(f"Hatalı kayıt: {len(hatali)}")

    return basarili, hatali, gecersiz


# --------------------------------------------------
# ANA İŞLEM
# --------------------------------------------------

def main():

    CIKTI.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    legit_basarili, legit_hata, legit_gecersiz = (
        legitphish_hazirla()
    )

    open_basarili, open_hata, open_gecersiz = (
        openphish_hazirla()
    )

    tum_basarili = legit_basarili + open_basarili

    sonuc_df = pd.DataFrame(tum_basarili)

    hatali_df = pd.DataFrame(
        legit_hata + open_hata
    )

    gecersiz_df = pd.concat(
    [
        legit_gecersiz,
        pd.DataFrame(open_gecersiz)
    ],
    ignore_index=True,
    sort=False
)
    

    # Aynı URL iki kaynakta varsa tek kayıt bırak.
    sonuc_df = sonuc_df.drop_duplicates(
        subset=["url"],
        keep="first"
    )

    # Tarih ve metin sütunlarını koru.
    metin_sutunlari = [
        "orijinal_url",
        "url",
        "protokol",
        "alt_alan",
        "alan_adi",
        "uzanti",
        "kayitli_alan_adi",
        "yol",
        "sorgu",
        "kaynak",
        "ilk_gorulme",
        "toplanma_tarihi",
        "saldiri_turu"
    ]

    for sutun in metin_sutunlari:
        if sutun in sonuc_df.columns:
            sonuc_df[sutun] = (
                sonuc_df[sutun].fillna("").astype(str)
            )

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

    gecersiz_df.to_csv(
        GECERSIZ_URL,
        index=False,
        encoding="utf-8-sig"
    )

    print("\n===================================")
    print("       ANA VERİ HAZIRLAMA RAPORU")
    print("===================================")

    print(f"LegitPhish başarılı: {len(legit_basarili)}")
    print(f"OpenPhish başarılı: {len(open_basarili)}")
    print(f"Toplam başarılı: {len(sonuc_df)}")
    print(f"Toplam hatalı: {len(hatali_df)}")
    print(f"Toplam geçersiz: {len(gecersiz_df)}")

    print("\nKaynak dağılımı:")
    print(sonuc_df["kaynak"].value_counts().to_string())

    print("\nEtiket dağılımı:")
    print(sonuc_df["etiket"].value_counts().sort_index().to_string())

    sayisal_sutunlar = [
        "url_length",
        "has_ip_address",
        "dot_count",
        "https_flag",
        "url_entropy",
        "token_count",
        "subdomain_count",
        "query_param_count",
        "tld_length",
        "path_length",
        "has_hyphen_in_domain",
        "number_of_digits",
        "suspicious_file_extension",
        "domain_name_length",
        "percentage_numeric_chars"
    ]

    print("\nSayısal özelliklerde eksik değerler:")
    print(
        sonuc_df[sayisal_sutunlar]
        .isna()
        .sum()
        .to_string()
    )

    print(f"\nHazırlanan veri: {CIKTI}")
    print(f"Hatalı kayıtlar: {HATALI}")
    print(f"Geçersiz URL kayıtları: {GECERSIZ_URL}")

    print("\nOrijinal kaynak CSV dosyaları değiştirilmedi.")


if __name__ == "__main__":
    main()
