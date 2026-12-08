from pathlib import Path
import pandas as pd

# Proje kök dizini: quishing-projesi
PROJE = Path(__file__).resolve().parents[2]
VERI_DIZINI = PROJE / "data" / "denetim"

OZELLIK_DOSYASI = VERI_DIZINI / "turkiye_ozellikleri.csv"
USOM_DOSYASI = VERI_DIZINI / "turkiye_usom_api_eslesmeleri.csv"

CIKTI_EXCEL = VERI_DIZINI / "turkiye_usom_eslesen_eslesmeyen_karsilastirma.xlsx"
CIKTI_OZET = VERI_DIZINI / "turkiye_usom_eslesen_eslesmeyen_ozet.txt"


def anahtar_normalize(seri):
    """Alan adlarını eşleştirme için küçük harfe çevirir ve sondaki noktayı temizler."""
    return (
        seri.astype("string")
        .str.strip()
        .str.lower()
        .str.rstrip(".")
    )


def main():
    print("Türkiye USOM eşleşen/eşleşmeyen özellik karşılaştırması başlıyor...")

    if not OZELLIK_DOSYASI.exists():
        raise FileNotFoundError(f"Özellik dosyası bulunamadı: {OZELLIK_DOSYASI}")
    if not USOM_DOSYASI.exists():
        raise FileNotFoundError(f"USOM API eşleşme dosyası bulunamadı: {USOM_DOSYASI}")

    ozellik = pd.read_csv(OZELLIK_DOSYASI, low_memory=False)
    usom = pd.read_csv(USOM_DOSYASI, low_memory=False)

    gerekli_ozellik = {"url_norm", "domain_length", "punycode_mi", "dot_count",
                       "url_entropy", "token_count", "subdomain_count", "tld_length",
                       "has_hyphen_in_domain", "number_of_digits",
                       "domain_name_length", "percentage_numeric_chars"}
    gerekli_usom = {"aday_alan_adi", "usom_id", "usom_desc_kodu",
                    "usom_source_kodu", "usom_connectiontype_kodu"}

    eksik_ozellik = gerekli_ozellik - set(ozellik.columns)
    eksik_usom = gerekli_usom - set(usom.columns)
    if eksik_ozellik:
        raise ValueError(f"Özellik CSV dosyasında eksik sütunlar: {sorted(eksik_ozellik)}")
    if eksik_usom:
        raise ValueError(f"USOM CSV dosyasında eksik sütunlar: {sorted(eksik_usom)}")

    # Eşleştirme yalnızca normalize edilmiş tam alan adı üzerinden yapılır.
    ozellik["_eslesme_anahtari"] = anahtar_normalize(ozellik["url_norm"])
    usom["_eslesme_anahtari"] = anahtar_normalize(usom["aday_alan_adi"])
    usom_anahtarlari = set(usom["_eslesme_anahtari"].dropna())

    ozellik["usom_eslesme_grubu"] = ozellik["_eslesme_anahtari"].isin(usom_anahtarlari)
    ozellik["usom_eslesme_grubu"] = ozellik["usom_eslesme_grubu"].map({
        True: "USOM ile eşleşen", False: "USOM ile eşleşmeyen"
    })

    # Aynı aday alan adına ait birden fazla API kaydı varsa API kayıtları
    # karşılaştırma grubunun sayısını artırmaz; aday başına tek satır esas alınır.
    grup_sayilari = (
        ozellik.groupby("usom_eslesme_grubu", dropna=False)
        .size().rename("aday_sayisi").reset_index()
    )

    sayisal_sutunlar = [
        "domain_length", "punycode_mi", "dot_count", "url_entropy",
        "token_count", "subdomain_count", "tld_length",
        "has_hyphen_in_domain", "number_of_digits",
        "domain_name_length", "percentage_numeric_chars"
    ]
    sayisal_sutunlar = [c for c in sayisal_sutunlar
                        if pd.api.types.is_numeric_dtype(ozellik[c])]

    # Özellik bazında grup istatistikleri. NaN değerler ilgili özellikte dışarıda kalır.
    istatistikler = []
    for sutun in sayisal_sutunlar:
        for grup, alt in ozellik.groupby("usom_eslesme_grubu"):
            deger = pd.to_numeric(alt[sutun], errors="coerce").dropna()
            istatistikler.append({
                "ozellik": sutun,
                "grup": grup,
                "aday_sayisi": len(alt),
                "gecerli_deger_sayisi": len(deger),
                "eksik_deger_sayisi": int(alt[sutun].isna().sum()),
                "ortalama": deger.mean() if len(deger) else None,
                "medyan": deger.median() if len(deger) else None,
                "standart_sapma": deger.std() if len(deger) > 1 else None,
                "minimum": deger.min() if len(deger) else None,
                "maksimum": deger.max() if len(deger) else None,
            })
    istatistik_df = pd.DataFrame(istatistikler)

    # İkili/kategorik özelliklerin grup içi dağılımı.
    kategorik_sutunlar = [
        "punycode_mi", "has_hyphen_in_domain", "ip_mi",
        "has_ip_address", "dot_count", "tld_length"
    ]
    kategorik_sutunlar = [c for c in kategorik_sutunlar if c in ozellik.columns]
    kategorik = []
    for sutun in kategorik_sutunlar:
        dagilim = (
            ozellik.groupby(["usom_eslesme_grubu", sutun], dropna=False)
            .size().rename("adet").reset_index()
        )
        grup_toplam = dagilim.groupby("usom_eslesme_grubu")["adet"].transform("sum")
        dagilim["grup_ici_yuzde"] = (dagilim["adet"] / grup_toplam * 100).round(2)
        dagilim.insert(0, "ozellik", sutun)
        kategorik.append(dagilim)
    kategorik_df = pd.concat(kategorik, ignore_index=True) if kategorik else pd.DataFrame()

    # USOM kayıt sınıfları yalnızca eşleşen adaylar için açıklayıcı dağılım olarak raporlanır.
    api_tekil = usom.drop_duplicates(subset=["_eslesme_anahtari", "usom_id"]).copy()
    api_dagilimlari = {}
    for sutun, ad in [
        ("usom_desc_kodu", "USOM kategori kodu"),
        ("usom_source_kodu", "USOM kaynak kodu"),
        ("usom_connectiontype_kodu", "USOM bağlantı türü kodu"),
    ]:
        api_dagilimlari[ad] = (
            api_tekil[sutun].fillna("Bilinmiyor").value_counts()
            .rename_axis("kod").reset_index(name="api_kayit_sayisi")
        )

    eslesme_ozeti = pd.DataFrame([
        {"metrik": "Özellik dosyasındaki aday satırı", "deger": len(ozellik)},
        {"metrik": "Özellik dosyasındaki benzersiz tam alan adı", "deger": ozellik["_eslesme_anahtari"].nunique()},
        {"metrik": "USOM API kayıt satırı", "deger": len(usom)},
        {"metrik": "USOM API benzersiz tam alan adı", "deger": usom["_eslesme_anahtari"].nunique()},
        {"metrik": "USOM ile eşleşen aday", "deger": int((ozellik["usom_eslesme_grubu"] == "USOM ile eşleşen").sum())},
        {"metrik": "USOM ile eşleşmeyen aday", "deger": int((ozellik["usom_eslesme_grubu"] == "USOM ile eşleşmeyen").sum())},
        {"metrik": "Etiketi boş aday", "deger": int(ozellik["etiket"].isna().sum()) if "etiket" in ozellik.columns else "etiket sütunu yok"},
    ])

    metodoloji = pd.DataFrame({"notlar": [
        "Eşleştirme url_norm ile aday_alan_adi sütunları arasında tam alan adı eşleşmesiyle yapılmıştır.",
        "Eşleşmeyen kayıt, zararsız olduğu anlamına gelmez; yalnızca kullanılan USOM API çıktısında tam eşleşme bulunmadığını gösterir.",
        "USOM ile eşleşen kayıt, tek başına doğrulanmış oltalama etiketi değildir.",
        "Bu analiz hiçbir etiketi değiştirmez ve ana eğitim/test veri setine dokunmaz.",
        "url_length, https_flag, protokol, path_length, query_param_count ve suspicious_file_extension alanları kaynakta boş olduğundan karşılaştırmaya alınmamıştır.",
        "has_ip_address ve ip_mi sütunları bu dosyada sabit değerli olabilir; değişkenlik göstermeyen sütunlardan anlamlı grup farkı çıkarılamaz.",
        "USOM kategori/kaynak/bağlantı türü dağılımları API kayıt satırları üzerinden raporlanır; benzersiz aday sayısı olarak yorumlanmamalıdır."
    ]})

    with pd.ExcelWriter(CIKTI_EXCEL, engine="openpyxl") as writer:
        eslesme_ozeti.to_excel(writer, sheet_name="Genel_Ozet", index=False)
        grup_sayilari.to_excel(writer, sheet_name="Grup_Sayilari", index=False)
        istatistik_df.to_excel(writer, sheet_name="Ozellik_Istatistikleri", index=False)
        kategorik_df.to_excel(writer, sheet_name="Kategorik_Dagilim", index=False)
        api_dagilimlari["USOM kategori kodu"].to_excel(writer, sheet_name="USOM_Kategorileri", index=False)
        api_dagilimlari["USOM kaynak kodu"].to_excel(writer, sheet_name="USOM_Kaynaklari", index=False)
        api_dagilimlari["USOM bağlantı türü kodu"].to_excel(writer, sheet_name="USOM_Baglanti_Turleri", index=False)
        metodoloji.to_excel(writer, sheet_name="Metodoloji", index=False)

        # Aday bazında eşleşme durumunu ayrıca kaydet; gereksiz ara anahtar sütunlarını çıkar.
        aday_cikti = ozellik.drop(columns=["_eslesme_anahtari"])
        aday_cikti.to_excel(writer, sheet_name="Aday_Eslesme_Durumu", index=False)

        # Okunabilirlik için sütun genişliklerini ayarla.
        for ws in writer.book.worksheets:
            ws.freeze_panes = "A2"
            ws.auto_filter.ref = ws.dimensions
            for column_cells in ws.columns:
                max_len = max((len(str(cell.value)) if cell.value is not None else 0)
                              for cell in column_cells[:300])
                ws.column_dimensions[column_cells[0].column_letter].width = min(max(max_len + 2, 12), 45)

    with open(CIKTI_OZET, "w", encoding="utf-8") as f:
        f.write("TÜRKİYE USOM EŞLEŞEN / EŞLEŞMEYEN ADAY KARŞILAŞTIRMASI\n")
        f.write("=" * 58 + "\n\n")
        f.write(eslesme_ozeti.to_string(index=False))
        f.write("\n\nÖNEMLİ YORUM:\n")
        for not_ in metodoloji["notlar"]:
            f.write(f"- {not_}\n")

    print("\nİşlem tamamlandı.")
    print(eslesme_ozeti.to_string(index=False))
    print(f"\nExcel raporu: {CIKTI_EXCEL}")
    print(f"Metin özeti: {CIKTI_OZET}")


if __name__ == "__main__":
    main()
