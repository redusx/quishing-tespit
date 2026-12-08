from pathlib import Path
import pandas as pd

PROJE = Path(__file__).resolve().parents[2]
DENETIM = PROJE / "data" / "denetim"

OZELLIK_DOSYASI = DENETIM / "turkiye_ozellikleri.csv"
USOM_DOSYASI = DENETIM / "turkiye_usom_api_eslesmeleri.csv"

CIKTI = DENETIM / "turkiye_usom_iki_seviyeli_eslesme_raporu.xlsx"
OZET = DENETIM / "turkiye_usom_iki_seviyeli_eslesme_ozeti.txt"


def normalize(seri):
    return seri.astype("string").str.strip().str.lower().str.rstrip(".")


def kodlari_birlestir(seri):
    degerler = sorted({str(x).strip() for x in seri.dropna() if str(x).strip()})
    return ", ".join(degerler)


def main():
    print("USOM iki seviyeli eşleşme analizi başlıyor...")

    for dosya in [OZELLIK_DOSYASI, USOM_DOSYASI]:
        if not dosya.exists():
            raise FileNotFoundError(f"Dosya bulunamadı: {dosya}")

    ozellik = pd.read_csv(OZELLIK_DOSYASI, low_memory=False)
    api = pd.read_csv(USOM_DOSYASI, low_memory=False)

    gerekli_ozellik = {"url_norm", "kayitli_alan_adi_norm"}
    gerekli_api = {"aday_alan_adi", "usom_id", "usom_desc_kodu",
                   "usom_source_kodu", "usom_connectiontype_kodu",
                   "usom_criticality_level", "usom_date"}
    eksik_o = gerekli_ozellik - set(ozellik.columns)
    eksik_a = gerekli_api - set(api.columns)
    if eksik_o:
        raise ValueError(f"Özellik dosyasında eksik sütunlar: {sorted(eksik_o)}")
    if eksik_a:
        raise ValueError(f"USOM API dosyasında eksik sütunlar: {sorted(eksik_a)}")

    # İki ayrı anahtar:
    # 1) Tam alan adı: url_norm <-> aday_alan_adi
    # 2) Kayıtlı alan adı: kayitli_alan_adi_norm <-> aday_alan_adi
    ozellik = ozellik.copy()
    api = api.copy()
    ozellik["_tam_anahtar"] = normalize(ozellik["url_norm"])
    ozellik["_kayitli_anahtar"] = normalize(ozellik["kayitli_alan_adi_norm"])
    api["_api_anahtar"] = normalize(api["aday_alan_adi"])
    api = api.dropna(subset=["_api_anahtar"])

    api_tam_anahtarlar = set(api["_api_anahtar"])
    ozellik["tam_eslesme"] = ozellik["_tam_anahtar"].isin(api_tam_anahtarlar)

    # API'de aday_alan_adi kayıtlı alan adı düzeyinde sunulduğu için
    # bu anahtar kümesi kayıtlı alan adı kontrolünde kullanılır.
    api_kayitli_anahtarlar = set(api["_api_anahtar"])
    ozellik["kayitli_alan_adi_eslesmesi"] = ozellik["_kayitli_anahtar"].isin(api_kayitli_anahtarlar)

    def siniflandir(row):
        if row["tam_eslesme"]:
            return "1 - Tam alan adı eşleşmesi"
        if row["kayitli_alan_adi_eslesmesi"]:
            return "2 - Yalnızca kayıtlı alan adı eşleşmesi"
        return "3 - Kayıtlı alan adı eşleşmesi yok"

    ozellik["eslesme_sinifi"] = ozellik.apply(siniflandir, axis=1)

    # API kayıtlarını aday alan adı anahtarında özetle.
    api_ozet = api.groupby("_api_anahtar").agg(
        usom_api_kayit_sayisi=("usom_id", "nunique"),
        usom_id_listesi=("usom_id", kodlari_birlestir),
        usom_kategori_kodlari=("usom_desc_kodu", kodlari_birlestir),
        usom_kaynak_kodlari=("usom_source_kodu", kodlari_birlestir),
        usom_baglanti_turu_kodlari=("usom_connectiontype_kodu", kodlari_birlestir),
        usom_kritiklik_seviyeleri=("usom_criticality_level", kodlari_birlestir),
        usom_tarihleri=("usom_date", kodlari_birlestir),
    ).reset_index()

    # Adayın tam alan adı anahtarı API'de yoksa, kayıtlı alan adı anahtarıyla
    # API bilgilerini iliştir. Bu işlem etiket üretmez.
    api_lookup = api_ozet.set_index("_api_anahtar")
    for col in api_ozet.columns:
        if col == "_api_anahtar":
            continue
        ozellik[col] = ozellik["_tam_anahtar"].map(api_lookup[col])
        kayitli_deger = ozellik["_kayitli_anahtar"].map(api_lookup[col])
        ozellik[col] = ozellik[col].fillna(kayitli_deger)

    sinif_sirasi = [
        "1 - Tam alan adı eşleşmesi",
        "2 - Yalnızca kayıtlı alan adı eşleşmesi",
        "3 - Kayıtlı alan adı eşleşmesi yok",
    ]
    grup_sayilari = (
        ozellik["eslesme_sinifi"].value_counts()
        .reindex(sinif_sirasi, fill_value=0)
        .rename_axis("eslesme_sinifi")
        .reset_index(name="aday_satiri")
    )
    grup_sayilari["yuzde"] = (grup_sayilari["aday_satiri"] / len(ozellik) * 100).round(2)

    ozet = pd.DataFrame([
        ["Özellik dosyasındaki aday satırı", len(ozellik)],
        ["Benzersiz tam alan adı", ozellik["_tam_anahtar"].nunique()],
        ["USOM API kayıt satırı", len(api)],
        ["USOM API benzersiz aday alan adı", api["_api_anahtar"].nunique()],
        ["Tam alan adı eşleşen aday satırı", int(ozellik["tam_eslesme"].sum())],
        ["Yalnızca kayıtlı alan adı eşleşen aday satırı",
         int((ozellik["eslesme_sinifi"] == sinif_sirasi[1]).sum())],
        ["Kayıtlı alan adı düzeyinde eşleşmeyen aday satırı",
         int((ozellik["eslesme_sinifi"] == sinif_sirasi[2]).sum())],
        ["Kayıtlı alan adı düzeyinde eşleşen toplam aday satırı",
         int(ozellik["kayitli_alan_adi_eslesmesi"].sum())],
        ["Etiketi boş aday satırı",
         int(ozellik["etiket"].isna().sum()) if "etiket" in ozellik.columns else "etiket sütunu yok"],
    ], columns=["metrik", "deger"])

    # Özellik karşılaştırması: her aday satırı yalnızca bir grupta bulunur.
    sayisal = [
        "domain_length", "domain_name_length", "subdomain_count", "dot_count",
        "url_entropy", "token_count", "tld_length", "has_hyphen_in_domain",
        "number_of_digits", "percentage_numeric_chars", "punycode_mi",
        "ip_mi", "has_ip_address"
    ]
    sayisal = [c for c in sayisal if c in ozellik.columns]
    istatistik = []
    for sutun in sayisal:
        for grup in sinif_sirasi:
            alt = ozellik.loc[ozellik["eslesme_sinifi"] == grup, sutun]
            deger = pd.to_numeric(alt, errors="coerce").dropna()
            istatistik.append({
                "ozellik": sutun,
                "eslesme_sinifi": grup,
                "aday_satiri": len(alt),
                "gecerli_deger": len(deger),
                "eksik_deger": int(alt.isna().sum()),
                "ortalama": deger.mean() if len(deger) else None,
                "medyan": deger.median() if len(deger) else None,
                "standart_sapma": deger.std() if len(deger) > 1 else None,
                "minimum": deger.min() if len(deger) else None,
                "maksimum": deger.max() if len(deger) else None,
            })
    istatistik_df = pd.DataFrame(istatistik)

    # API kategori/kaynak/bağlantı dağılımları API kayıt adedidir; aday adedi değildir.
    api_dagilimlari = {}
    for sutun, sayfa in [
        ("usom_desc_kodu", "USOM_Kategori_Kodlari"),
        ("usom_source_kodu", "USOM_Kaynak_Kodlari"),
        ("usom_connectiontype_kodu", "USOM_Baglanti_Kodlari"),
    ]:
        api_dagilimlari[sayfa] = (
            api[sutun].fillna("Bilinmiyor").value_counts()
            .rename_axis("kod").reset_index(name="api_kayit_sayisi")
        )

    metodoloji = pd.DataFrame({"aciklama": [
        "Tam eşleşme: özellik dosyasındaki url_norm ile API dosyasındaki aday_alan_adi karşılaştırılmıştır.",
        "Kayıtlı alan adı eşleşmesi: kayitli_alan_adi_norm ile API aday_alan_adi karşılaştırılmıştır.",
        "Gruplar birbirini dışlar: tam eşleşenler ikinci gruba tekrar yazılmaz.",
        "Yalnızca kayıtlı alan adı eşleşmesi, tam alt alan adının API'de ayrı kayıtlı olduğu anlamına gelmez.",
        "Eşleşme bulunmaması alan adının zararsız olduğunu göstermez.",
        "USOM eşleşmesi tek başına doğrulanmış oltalama etiketi değildir. Hiçbir etiket değiştirilmemiştir.",
        "Bu betik ana veri setini değiştirmez; yalnızca denetim raporu üretir.",
        "USOM kategori/kaynak/bağlantı dağılımları API kayıt satırları üzerinden sayılır.",
    ]})

    # Yardımcı anahtar sütunlarını rapor görünümünden çıkar.
    aday_raporu = ozellik.drop(columns=["_tam_anahtar", "_kayitli_anahtar"], errors="ignore")
    tam = aday_raporu[aday_raporu["eslesme_sinifi"] == sinif_sirasi[0]]
    kayitli = aday_raporu[aday_raporu["eslesme_sinifi"] == sinif_sirasi[1]]
    eslesmeyen = aday_raporu[aday_raporu["eslesme_sinifi"] == sinif_sirasi[2]]

    DENETIM.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(CIKTI, engine="openpyxl") as writer:
        ozet.to_excel(writer, sheet_name="Genel_Ozet", index=False)
        grup_sayilari.to_excel(writer, sheet_name="Eslesme_Gruplari", index=False)
        istatistik_df.to_excel(writer, sheet_name="Ozellik_Istatistikleri", index=False)
        tam.to_excel(writer, sheet_name="Tam_Eslesenler", index=False)
        kayitli.to_excel(writer, sheet_name="Yalniz_Kayitli_Eslesen", index=False)
        eslesmeyen.to_excel(writer, sheet_name="Eslesmeyenler", index=False)
        api_dagilimlari["USOM_Kategori_Kodlari"].to_excel(writer, sheet_name="USOM_Kategorileri", index=False)
        api_dagilimlari["USOM_Kaynak_Kodlari"].to_excel(writer, sheet_name="USOM_Kaynaklari", index=False)
        api_dagilimlari["USOM_Baglanti_Kodlari"].to_excel(writer, sheet_name="USOM_Baglanti_Turleri", index=False)
        metodoloji.to_excel(writer, sheet_name="Metodoloji", index=False)

        for ws in writer.book.worksheets:
            ws.freeze_panes = "A2"
            ws.auto_filter.ref = ws.dimensions
            for cells in ws.columns:
                max_len = max((len(str(c.value)) if c.value is not None else 0)
                              for c in cells[:300])
                ws.column_dimensions[cells[0].column_letter].width = min(max(max_len + 2, 12), 48)

    with open(OZET, "w", encoding="utf-8") as f:
        f.write("TÜRKİYE USOM İKİ SEVİYELİ EŞLEŞME RAPORU\n")
        f.write("=" * 48 + "\n\n")
        f.write(ozet.to_string(index=False))
        f.write("\n\nGRUP DAĞILIMI\n")
        f.write(grup_sayilari.to_string(index=False))
        f.write("\n\nMETODOLOJİ\n")
        for satir in metodoloji["aciklama"]:
            f.write(f"- {satir}\n")

    print("\nAnaliz tamamlandı.")
    print(grup_sayilari.to_string(index=False))
    print("\nExcel raporu:", CIKTI)
    print("Metin özeti:", OZET)


if __name__ == "__main__":
    main()
