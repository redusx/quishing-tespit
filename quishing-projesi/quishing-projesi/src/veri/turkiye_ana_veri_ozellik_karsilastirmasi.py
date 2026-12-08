# -*- coding: utf-8 -*-
"""
Ana eğitim verisi ile Türkiye USOM adaylarının özellik karşılaştırması.

Girdi:
  data/processed/egitim_verisi.csv
  data/denetim/turkiye_ozellikleri.csv

Çıktı:
  data/denetim/turkiye_ana_veri_ozellik_karsilastirmasi.xlsx
  data/denetim/grafikler/*.png

ÖNEMLİ:
- Ana veri seti değiştirilmez.
- Test verisi bu analizde kullanılmaz.
- Türkiye adaylarına etiket atanmaz.
- URL yapısına bağlı olup Türkiye adaylarında bulunmayan özellikler dışarıda bırakılır.
"""

from pathlib import Path
import re
import sys
import warnings

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

warnings.filterwarnings("ignore", category=RuntimeWarning)

# Proje kökü: .../quishing-projesi
PROJE_KOKU = Path(__file__).resolve().parents[2]

EGITIM_DOSYASI = PROJE_KOKU / "data" / "processed" / "egitim_verisi.csv"
TURKIYE_DOSYASI = PROJE_KOKU / "data" / "denetim" / "turkiye_ozellikleri.csv"
CIKTI_KLASORU = PROJE_KOKU / "data" / "denetim"
GRAFIK_KLASORU = CIKTI_KLASORU / "grafikler"
EXCEL_CIKTISI = CIKTI_KLASORU / "turkiye_ana_veri_ozellik_karsilastirmasi.xlsx"

# Bu sütunlar Türkiye adaylarında gerçek URL bilgisi olmadığı için karşılaştırmaya uygun değil.
URL_BAGIMLI_DISLA = {
    "url_length",
    "https_flag",
    "query_param_count",
    "path_length",
    "suspicious_file_extension",
    "protokol",
    "protocol",
}

ETIKET_ADAYLARI = [
    "etiket", "ClassLabel", "classlabel", "label", "Label",
    "sinif", "sınıf", "hedef", "target"
]

# Ana veri setindeki kaynak bilgisinin modele/özellik karşılaştırmasına karışmasını önle.
METADATA_DISLA = {
    "kaynak", "source", "saldiri_turu", "toplanma_tarihi",
    "ilk_gorulme", "url", "normalized_url", "normalleştirilmiş_url",
    "domain", "hostname", "host", "kayitli_alan_adi",
    "kayitli_alan_adi_hesaplanan", "alt_alan", "alt_alan_hesaplanan",
    "kategori", "desc", "connectiontype", "criticality",
}

# Birbirinin aynısı olan IP göstergelerinden tekini tut.
TERCIH_EDILEN_IP_SUTUNU = "ip_mi"
IP_ALTERNATIFLERI = {"has_ip_address"}


def csv_oku(dosya: Path) -> pd.DataFrame:
    """Türkçe karakterli CSV dosyalarını farklı yaygın kodlamalarla okur."""
    if not dosya.exists():
        raise FileNotFoundError(f"Dosya bulunamadı: {dosya}")

    son_hata = None
    for kodlama in ("utf-8-sig", "utf-8", "cp1254", "latin1"):
        try:
            return pd.read_csv(dosya, encoding=kodlama, low_memory=False)
        except Exception as hata:
            son_hata = hata

    raise RuntimeError(f"CSV okunamadı: {dosya}\nSon hata: {son_hata}")


def etiket_sutununu_bul(veri: pd.DataFrame) -> str:
    bulunan = [sutun for sutun in ETIKET_ADAYLARI if sutun in veri.columns]
    # Birden fazla olası sütun varsa en fazla dolu ve 0/1 etiket içereni seç.
    # Böylece boş bir "etiket" sütunu, dolu "ClassLabel" sütununun önüne geçmez.
    adaylar = []
    for sutun in bulunan:
        sayisal = pd.to_numeric(veri[sutun], errors="coerce")
        gecerli = sayisal.dropna()
        if len(gecerli) and set(gecerli.unique()).issubset({0, 1}):
            adaylar.append((len(gecerli), sutun))

    if adaylar:
        adaylar.sort(reverse=True)
        return adaylar[0][1]

    raise ValueError(
        "Eğitim verisinde 0/1 etiket sütunu otomatik bulunamadı.\n"
        f"Kontrol edilen sütunlar: {bulunan}\n"
        f"Mevcut sütunlar: {list(veri.columns)}\n"
        "ETIKET_ADAYLARI listesini dosyanızdaki gerçek etiket sütununa göre düzenleyin."
    )


def etiketleri_duzenle(veri: pd.DataFrame, etiket_sutunu: str) -> pd.Series:
    ham = veri[etiket_sutunu]
    sayisal = pd.to_numeric(ham, errors="coerce")

    # Sayısal 0/1 etiketleri
    benzersiz = set(sayisal.dropna().unique().tolist())
    if benzersiz.issubset({0, 1}) and len(benzersiz) > 0:
        return sayisal

    # Metinsel etiketler için yaygın karşılıklar
    metin = ham.astype(str).str.strip().str.lower()
    normal_degerler = {"0", "normal", "benign", "legitimate", "legit", "zararsiz", "zararsız"}
    oltalama_degerler = {"1", "phishing", "malicious", "phish", "oltalama", "zararli", "zararlı"}

    sonuc = pd.Series(np.nan, index=veri.index, dtype="float64")
    sonuc[metin.isin(normal_degerler)] = 0
    sonuc[metin.isin(oltalama_degerler)] = 1

    if sonuc.notna().sum() == 0:
        raise ValueError(
            f"'{etiket_sutunu}' sütunundaki etiketler tanınmadı. "
            f"Örnek değerler: {ham.dropna().astype(str).unique()[:15].tolist()}"
        )
    return sonuc


def ozellik_sutunlarini_bul(egitim: pd.DataFrame, turkiye: pd.DataFrame,
                             etiket_sutunu: str) -> list:
    ortak = [s for s in egitim.columns if s in turkiye.columns]
    secilen = []

    for sutun in ortak:
        kucuk = str(sutun).strip().lower()
        if kucuk in URL_BAGIMLI_DISLA or kucuk in METADATA_DISLA:
            continue
        if sutun == etiket_sutunu or kucuk in {x.lower() for x in ETIKET_ADAYLARI}:
            continue
        if kucuk in IP_ALTERNATIFLERI and TERCIH_EDILEN_IP_SUTUNU in ortak:
            continue

        egitim_deger = pd.to_numeric(egitim[sutun], errors="coerce")
        turkiye_deger = pd.to_numeric(turkiye[sutun], errors="coerce")

        # Türkiye adaylarında tamamen boş sütunları ve eğitimde sayısal olmayanları alma.
        if egitim_deger.notna().sum() == 0 or turkiye_deger.notna().sum() == 0:
            continue

        secilen.append(sutun)

    return secilen


def grup_istatistikleri(egitim: pd.DataFrame, turkiye: pd.DataFrame,
                        etiketler: pd.Series, ozellikler: list) -> pd.DataFrame:
    gruplar = {
        "Normal (eğitim)": egitim.loc[etiketler == 0],
        "Oltalama (eğitim)": egitim.loc[etiketler == 1],
        "Türkiye adayları (etiketsiz)": turkiye,
    }

    satirlar = []
    for ozellik in ozellikler:
        for grup_adi, grup in gruplar.items():
            deger = pd.to_numeric(grup[ozellik], errors="coerce").replace([np.inf, -np.inf], np.nan).dropna()
            satirlar.append({
                "ozellik": ozellik,
                "grup": grup_adi,
                "ornek_sayisi": int(deger.count()),
                "eksik_sayi": int(grup[ozellik].isna().sum()),
                "ortalama": deger.mean() if len(deger) else np.nan,
                "medyan": deger.median() if len(deger) else np.nan,
                "standart_sapma": deger.std() if len(deger) > 1 else np.nan,
                "minimum": deger.min() if len(deger) else np.nan,
                "maksimum": deger.max() if len(deger) else np.nan,
            })

    return pd.DataFrame(satirlar)


def grafik_uret(egitim: pd.DataFrame, turkiye: pd.DataFrame,
                etiketler: pd.Series, ozellikler: list) -> None:
    GRAFIK_KLASORU.mkdir(parents=True, exist_ok=True)

    # Çok fazla grafik oluşmasını önlemek için en fazla ilk 12 ortak özellik.
    for ozellik in ozellikler[:12]:
        normal = pd.to_numeric(egitim.loc[etiketler == 0, ozellik], errors="coerce").dropna()
        oltalama = pd.to_numeric(egitim.loc[etiketler == 1, ozellik], errors="coerce").dropna()
        aday = pd.to_numeric(turkiye[ozellik], errors="coerce").dropna()

        if min(len(normal), len(oltalama), len(aday)) == 0:
            continue

        plt.figure(figsize=(9, 5))
        plt.hist(normal, bins=30, alpha=0.5, density=True, label="Normal (eğitim)")
        plt.hist(oltalama, bins=30, alpha=0.5, density=True, label="Oltalama (eğitim)")
        plt.hist(aday, bins=30, alpha=0.5, density=True, label="Türkiye adayları")
        plt.title(f"{ozellik} dağılım karşılaştırması")
        plt.xlabel(ozellik)
        plt.ylabel("Yoğunluk")
        plt.legend()
        plt.tight_layout()

        guvenli_ad = re.sub(r"[^A-Za-z0-9_-]+", "_", str(ozellik))
        plt.savefig(GRAFIK_KLASORU / f"{guvenli_ad}.png", dpi=150)
        plt.close()


def main():
    print("Türkiye adayları ile ana eğitim verisi özellik karşılaştırması başlıyor...\n")

    egitim = csv_oku(EGITIM_DOSYASI)
    turkiye = csv_oku(TURKIYE_DOSYASI)

    print(f"Eğitim verisi satır sayısı: {len(egitim):,}")
    print(f"Türkiye adayı satır sayısı: {len(turkiye):,}")

    etiket_sutunu = etiket_sutununu_bul(egitim)
    etiketler = etiketleri_duzenle(egitim, etiket_sutunu)

    gecerli = etiketler.notna()
    egitim = egitim.loc[gecerli].copy()
    etiketler = etiketler.loc[gecerli]

    print(f"Etiket sütunu: {etiket_sutunu}")
    print(f"Normal eğitim örneği: {(etiketler == 0).sum():,}")
    print(f"Oltalama eğitim örneği: {(etiketler == 1).sum():,}")

    ozellikler = ozellik_sutunlarini_bul(egitim, turkiye, etiket_sutunu)
    if not ozellikler:
        raise ValueError(
            "Karşılaştırılabilir ortak sayısal özellik bulunamadı. "
            "İki CSV dosyasındaki sütun adlarını kontrol etmeliyiz."
        )

    print(f"\nKarşılaştırmaya alınan ortak sayısal özellik sayısı: {len(ozellikler)}")
    print("Özellikler:", ", ".join(ozellikler))

    istatistik = grup_istatistikleri(egitim, turkiye, etiketler, ozellikler)

    # Özet sayfası
    ozet = pd.DataFrame([
        {"metrik": "Eğitim verisi satırı", "deger": len(egitim)},
        {"metrik": "Normal eğitim örneği", "deger": int((etiketler == 0).sum())},
        {"metrik": "Oltalama eğitim örneği", "deger": int((etiketler == 1).sum())},
        {"metrik": "Türkiye adayı satırı", "deger": len(turkiye)},
        {"metrik": "Karşılaştırılan ortak sayısal özellik", "deger": len(ozellikler)},
        {"metrik": "Kullanılan etiket sütunu", "deger": etiket_sutunu},
        {"metrik": "Test verisi kullanıldı mı?", "deger": "Hayır"},
        {"metrik": "Türkiye adaylarına etiket atandı mı?", "deger": "Hayır"},
    ])

    ozellik_listesi = pd.DataFrame({"kullanilan_ozellikler": ozellikler})

    # Ham değerlerden örneklem değil, tüm satırları koruyan analiz çıktısı.
    with pd.ExcelWriter(EXCEL_CIKTISI, engine="openpyxl") as writer:
        ozet.to_excel(writer, sheet_name="Genel_Ozet", index=False)
        istatistik.to_excel(writer, sheet_name="Ozellik_Istatistikleri", index=False)
        ozellik_listesi.to_excel(writer, sheet_name="Kullanilan_Ozellikler", index=False)

    grafik_uret(egitim, turkiye, etiketler, ozellikler)

    print("\nAnaliz tamamlandı.")
    print(f"Excel raporu: {EXCEL_CIKTISI}")
    print(f"Grafikler: {GRAFIK_KLASORU}")
    print("\nHatırlatma: Türkiye adayları etiketsiz bırakılmıştır; bu rapor yalnızca özellik dağılımlarını karşılaştırır.")


if __name__ == "__main__":
    try:
        main()
    except Exception as hata:
        print("\nHATA:", hata)
        sys.exit(1)
