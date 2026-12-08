# -*- coding: utf-8 -*-
"""
Ana eğitim verisi ve Türkiye USOM adaylarını AYNI host-temelli yöntemle
karşılaştırmak için denetim analizi.

Bu betik:
- Ana eğitim verisindeki URL'lerden host-temelli özellikleri yeniden hesaplar.
- Türkiye adaylarının daha önce üretilmiş host-temelli özellikleriyle karşılaştırır.
- Ana veri setini, eğitim/test ayrımını ve Türkiye adaylarını değiştirmez.
- Türkiye adaylarına etiket atamaz.
- "alan_adi" gibi metin sütunlarını sayısal özellik olarak kullanmaz.

Girdi:
  data/processed/egitim_verisi.csv
  data/denetim/turkiye_ozellikleri.csv

Çıktı:
  data/denetim/turkiye_ayni_yontem_ozellik_karsilastirmasi.xlsx
  data/denetim/turkiye_ayni_yontem_ozellik_karsilastirmasi.csv
  data/denetim/ayni_yontem_grafikler/*.png
"""

from pathlib import Path
from urllib.parse import urlsplit
import math
import re
import sys
import warnings

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

warnings.filterwarnings("ignore", category=RuntimeWarning)

PROJE_KOKU = Path(__file__).resolve().parents[2]

# Betik src/veri alt klasöründen çalıştırılsa da proje kökünü modül arama
# yoluna ekle; böylece "from src.url..." içe aktarımı bulunabilir.
if str(PROJE_KOKU) not in sys.path:
    sys.path.insert(0, str(PROJE_KOKU))
EGITIM_DOSYASI = PROJE_KOKU / "data" / "processed" / "egitim_verisi.csv"
TURKIYE_DOSYASI = PROJE_KOKU / "data" / "denetim" / "turkiye_ozellikleri.csv"
CIKTI_KLASORU = PROJE_KOKU / "data" / "denetim"
GRAFIK_KLASORU = CIKTI_KLASORU / "ayni_yontem_grafikler"

EXCEL_CIKTISI = CIKTI_KLASORU / "turkiye_ayni_yontem_ozellik_karsilastirmasi.xlsx"
CSV_CIKTISI = CIKTI_KLASORU / "turkiye_ayni_yontem_ozellik_karsilastirmasi.csv"

ETIKET_ADAYLARI = ["etiket", "ClassLabel", "classlabel", "label", "Label", "sinif", "sınıf", "target"]

# Ortak ve host-temelli karşılaştırma özellikleri.
# URL'nin tamamını gerektiren url_length/https/path/query özellikleri bilerek yoktur.
OZELLIKLER = [
    "domain_length",
    "domain_name_length",
    "subdomain_count",
    "url_entropy",
    "token_count",
    "dot_count",
    "tld_length",
    "has_hyphen_in_domain",
    "number_of_digits",
    "percentage_numeric_chars",
    "punycode_mi",
    "ip_mi",
]

METIN_SUTUNLARI = {
    "url", "orijinal_url", "alan_adi", "kayitli_alan_adi",
    "kayitli_alan_adi_hesaplanan", "alt_alan", "alt_alan_hesaplanan",
    "protokol", "uzanti", "yol", "sorgu", "kaynak", "saldiri_turu",
    "toplanma_tarihi", "ilk_gorulme",
}


def csv_oku(yol: Path) -> pd.DataFrame:
    if not yol.exists():
        raise FileNotFoundError(f"Dosya bulunamadı: {yol}")
    hata_son = None
    for kodlama in ("utf-8-sig", "utf-8", "cp1254", "latin1"):
        try:
            return pd.read_csv(yol, encoding=kodlama, low_memory=False)
        except Exception as hata:
            hata_son = hata
    raise RuntimeError(f"CSV okunamadı: {yol}\n{hata_son}")


def etiket_sutununu_bul(df: pd.DataFrame) -> str:
    adaylar = []
    for sutun in ETIKET_ADAYLARI:
        if sutun in df.columns:
            seri = pd.to_numeric(df[sutun], errors="coerce")
            gecerli = seri.dropna()
            if len(gecerli) and set(gecerli.unique()).issubset({0, 1}):
                adaylar.append((len(gecerli), sutun))
    if not adaylar:
        raise ValueError(
            "0/1 etiket sütunu bulunamadı. Eğitim CSV sütunları: "
            + ", ".join(map(str, df.columns))
        )
    adaylar.sort(reverse=True)
    return adaylar[0][1]


def entropi(metin: str) -> float:
    if not metin:
        return 0.0
    olasiliklar = [metin.count(ch) / len(metin) for ch in set(metin)]
    return float(-sum(p * math.log2(p) for p in olasiliklar))


def host_ozellikleri(host: str, kayitli_alan_adi: str = "",
                     alt_alan: str = "", uzanti: str = "",
                     ip_mi: int = 0, punycode_mi: int = 0) -> dict:
    """
    Türkiye özellik çıkarım betiğindeki host-temelli tanımları uygular.
    host: normalize URL'den ayrıştırılan hostname.
    """
    host = (host or "").strip().lower()
    kayitli_alan_adi = (kayitli_alan_adi or "").strip().lower()
    alt_alan = (alt_alan or "").strip().lower()
    uzanti = (uzanti or "").strip().lower()

    tokenlar = [x for x in re.split(r"[^a-zA-Z0-9]+", host) if x]
    rakam_sayisi = sum(ch.isdigit() for ch in host)

    return {
        "domain_length": len(host),
        "domain_name_length": len(kayitli_alan_adi),
        "subdomain_count": len(alt_alan.split(".")) if alt_alan else 0,
        "url_entropy": entropi(host),
        "token_count": len(tokenlar),
        "dot_count": host.count("."),
        "tld_length": len(uzanti),
        "has_hyphen_in_domain": int("-" in host),
        "number_of_digits": rakam_sayisi,
        "percentage_numeric_chars": round(100 * rakam_sayisi / len(host), 2) if host else 0,
        "punycode_mi": int(punycode_mi),
        "ip_mi": int(ip_mi),
    }


def egitim_urlinden_host_ozellikleri(url: str) -> dict:
    """
    Ana veri setinde normalize edilmiş URL alanı 'url' kullanılır.
    Ayrıştırma, projedeki mevcut url_ayristir fonksiyonuyla yapılır.
    """
    from src.url.url_ayristir import url_ayristir

    ayrinti = url_ayristir(str(url))
    normalize_url = ayrinti.get("normalize_url", str(url))
    host = urlsplit(normalize_url).hostname or ""

    return host_ozellikleri(
        host=host,
        kayitli_alan_adi=ayrinti.get("kayitli_alan_adi", ""),
        alt_alan=ayrinti.get("alt_alan", ""),
        uzanti=ayrinti.get("uzanti", ""),
        ip_mi=ayrinti.get("ip_mi", 0),
        punycode_mi=ayrinti.get("punycode_mi", 0),
    )


def turkiye_ozelliklerini_sec(df: pd.DataFrame) -> pd.DataFrame:
    eksik = [s for s in OZELLIKLER if s not in df.columns]
    if eksik:
        raise ValueError(
            "Türkiye özellik dosyasında beklenen sütunlar eksik: "
            + ", ".join(eksik)
            + "\nDosyada bulunan sütunlar: "
            + ", ".join(map(str, df.columns))
        )

    sonuc = pd.DataFrame(index=df.index)
    for sutun in OZELLIKLER:
        sonuc[sutun] = pd.to_numeric(df[sutun], errors="coerce")
    return sonuc


def istatistik_uret(gruplar: dict) -> pd.DataFrame:
    satirlar = []
    for ozellik in OZELLIKLER:
        for grup_adi, df in gruplar.items():
            seri = pd.to_numeric(df[ozellik], errors="coerce")
            seri = seri.replace([np.inf, -np.inf], np.nan).dropna()
            satirlar.append({
                "ozellik": ozellik,
                "grup": grup_adi,
                "ornek_sayisi": int(seri.count()),
                "eksik_sayi": int(df[ozellik].isna().sum()),
                "ortalama": seri.mean() if len(seri) else np.nan,
                "medyan": seri.median() if len(seri) else np.nan,
                "standart_sapma": seri.std() if len(seri) > 1 else np.nan,
                "minimum": seri.min() if len(seri) else np.nan,
                "maksimum": seri.max() if len(seri) else np.nan,
                "q1": seri.quantile(0.25) if len(seri) else np.nan,
                "q3": seri.quantile(0.75) if len(seri) else np.nan,
            })
    return pd.DataFrame(satirlar)


def grafikler_uret(gruplar: dict):
    GRAFIK_KLASORU.mkdir(parents=True, exist_ok=True)
    for ozellik in OZELLIKLER:
        plt.figure(figsize=(9, 5))
        cizilecek = False
        for grup_adi, df in gruplar.items():
            seri = pd.to_numeric(df[ozellik], errors="coerce").dropna()
            if len(seri) == 0:
                continue
            plt.hist(seri, bins=30, density=True, alpha=0.42, label=grup_adi)
            cizilecek = True

        if cizilecek:
            plt.title(f"{ozellik} - aynı yöntemle dağılım karşılaştırması")
            plt.xlabel(ozellik)
            plt.ylabel("Yoğunluk")
            plt.legend()
            plt.tight_layout()
            plt.savefig(GRAFIK_KLASORU / f"{ozellik}.png", dpi=150)
        plt.close()


def main():
    print("Aynı yöntemle özellik karşılaştırması başlıyor...\n")
    egitim_ham = csv_oku(EGITIM_DOSYASI)
    turkiye_ham = csv_oku(TURKIYE_DOSYASI)

    etiket_sutunu = etiket_sutununu_bul(egitim_ham)
    etiketler = pd.to_numeric(egitim_ham[etiket_sutunu], errors="coerce")
    maske = etiketler.isin([0, 1])
    egitim_ham = egitim_ham.loc[maske].copy()
    etiketler = etiketler.loc[maske].astype(int)

    if "url" not in egitim_ham.columns:
        raise ValueError(
            "egitim_verisi.csv içinde 'url' sütunu bulunamadı. "
            "Mevcut sütunlar: " + ", ".join(map(str, egitim_ham.columns))
        )

    print(f"Eğitim verisi: {len(egitim_ham):,}")
    print(f"Normal: {(etiketler == 0).sum():,}")
    print(f"Oltalama: {(etiketler == 1).sum():,}")
    print(f"Türkiye adayları: {len(turkiye_ham):,}")
    print(f"Etiket sütunu: {etiket_sutunu}")

    # Ana eğitim verisinin URL'lerinden aynı host-temelli özellikleri yeniden üret.
    egitim_ozellik_satirlari = []
    hatali = []
    for indeks, url in egitim_ham["url"].items():
        try:
            egitim_ozellik_satirlari.append((indeks, egitim_urlinden_host_ozellikleri(url)))
        except Exception as hata:
            hatali.append({"satir_indeksi": indeks, "hata": str(hata)})

    egitim_ozellik = pd.DataFrame(
        [kayit for _, kayit in egitim_ozellik_satirlari],
        index=[indeks for indeks, _ in egitim_ozellik_satirlari],
        columns=OZELLIKLER,
    )

    print(f"Başarıyla yeniden hesaplanan eğitim URL'si: {len(egitim_ozellik):,}")
    print(f"Özellik hesaplama hatası: {len(hatali):,}")
    if hatali:
        print("İlk 3 hesaplama hatası:")
        for kayit in hatali[:3]:
            print(f"  Satır {kayit['satir_indeksi']}: {kayit['hata']}")

    if egitim_ozellik.empty:
        ornek_hatalar = "\\n".join(
            f"Satır {kayit['satir_indeksi']}: {kayit['hata']}"
            for kayit in hatali[:5]
        )
        raise RuntimeError(
            "Ana eğitim verisindeki hiçbir URL'nin özelliği yeniden hesaplanamadı. "
            "İlk hatalar:\\n" + ornek_hatalar
        )

    etiketler = etiketler.loc[egitim_ozellik.index]

    turkiye_ozellik = turkiye_ozelliklerini_sec(turkiye_ham)

    gruplar = {
        "Normal (eğitim, host-temelli)": egitim_ozellik.loc[etiketler == 0],
        "Oltalama (eğitim, host-temelli)": egitim_ozellik.loc[etiketler == 1],
        "Türkiye adayları (etiketsiz)": turkiye_ozellik,
    }

    istatistik = istatistik_uret(gruplar)

    genel_ozet = pd.DataFrame([
        {"metrik": "Eğitim verisi satırı (başlangıç)", "deger": len(egitim_ham)},
        {"metrik": "Özellikleri yeniden hesaplanan eğitim URL'si", "deger": len(egitim_ozellik)},
        {"metrik": "Özellik hesaplama hatası", "deger": len(hatali)},
        {"metrik": "Normal eğitim örneği", "deger": int((etiketler == 0).sum())},
        {"metrik": "Oltalama eğitim örneği", "deger": int((etiketler == 1).sum())},
        {"metrik": "Türkiye aday satırı", "deger": len(turkiye_ozellik)},
        {"metrik": "Ortak host-temelli özellik sayısı", "deger": len(OZELLIKLER)},
        {"metrik": "Test verisi kullanıldı mı?", "deger": "Hayır"},
        {"metrik": "Türkiye adaylarına etiket atandı mı?", "deger": "Hayır"},
        {"metrik": "Ana veri seti değiştirildi mi?", "deger": "Hayır"},
        {"metrik": "Etiket sütunu", "deger": etiket_sutunu},
    ])

    metodoloji = pd.DataFrame([
        {"ozellik": ozellik, "hesaplama_temeli": "hostname / host adı",
         "aciklama": "Ana eğitim URL'lerinden yeniden hesaplandı; Türkiye özellik dosyasındaki aynı isimli host-temelli özellik ile karşılaştırıldı."}
        for ozellik in OZELLIKLER
    ])

    CIKTI_KLASORU.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(EXCEL_CIKTISI, engine="openpyxl") as writer:
        genel_ozet.to_excel(writer, sheet_name="Genel_Ozet", index=False)
        istatistik.to_excel(writer, sheet_name="Ozellik_Istatistikleri", index=False)
        metodoloji.to_excel(writer, sheet_name="Metodoloji", index=False)
        if hatali:
            pd.DataFrame(hatali).to_excel(writer, sheet_name="Hesaplama_Hatalari", index=False)

    istatistik.to_csv(CSV_CIKTISI, index=False, encoding="utf-8-sig")
    grafikler_uret(gruplar)

    print("\nAnaliz tamamlandı.")
    print(f"Yeniden hesaplanan eğitim URL'si: {len(egitim_ozellik):,}")
    print(f"Hesaplama hatası: {len(hatali):,}")
    print(f"Excel: {EXCEL_CIKTISI}")
    print(f"CSV: {CSV_CIKTISI}")
    print(f"Grafikler: {GRAFIK_KLASORU}")
    print("\nNot: Türkiye adayları etiketsizdir. Bu analiz yalnızca özellik dağılımlarını karşılaştırır.")


if __name__ == "__main__":
    try:
        main()
    except Exception as hata:
        print("\nHATA:", hata)
        sys.exit(1)
