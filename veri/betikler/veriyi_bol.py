
from pathlib import Path
import pandas as pd
from sklearn.model_selection import GroupShuffleSplit

PROJE = Path(__file__).resolve().parents[1]
VERI_KLASORU = PROJE / "data" / "processed"

GIRDI = VERI_KLASORU / "ana_veri_seti.csv"
EGITIM_CIKTI = VERI_KLASORU / "egitim_verisi.csv"
TEST_CIKTI = VERI_KLASORU / "test_verisi.csv"
RAPOR_CIKTI = VERI_KLASORU / "veri_bolme_raporu.txt"


def main():
    print("Ana veri seti okunuyor...")

    df = pd.read_csv(GIRDI, low_memory=False)

    gerekli = ["url", "etiket", "kayitli_alan_adi"]

    for sutun in gerekli:
        if sutun not in df.columns:
            raise ValueError(f"Eksik sütun: {sutun}")

    # Etiket kontrolü
    if df["etiket"].isna().any():
        raise ValueError("Etiket sütununda eksik değer var!")

    if not set(df["etiket"].unique()).issubset({0, 1}):
        raise ValueError("Etiket sütununda 0 ve 1 dışında değer var!")

    # Alan adı eksik kayıtları ayır
    eksik_alan = (
        df["kayitli_alan_adi"].isna()
        | (df["kayitli_alan_adi"].astype(str).str.strip() == "")
    )

    disarida = df[eksik_alan].copy()
    df = df[~eksik_alan].copy()

    if df.empty:
        raise ValueError("Bölünecek geçerli kayıt bulunamadı!")

    # Aynı alan adını tek grupta tutarak bölme
    bolucu = GroupShuffleSplit(
        n_splits=1,
        test_size=0.20,
        random_state=42
    )

    egitim_indeks, test_indeks = next(
        bolucu.split(
            df,
            groups=df["kayitli_alan_adi"]
        )
    )

    egitim = df.iloc[egitim_indeks].copy()
    test = df.iloc[test_indeks].copy()

    # Alan adı sızıntısı kontrolü
    egitim_alanlari = set(egitim["kayitli_alan_adi"])
    test_alanlari = set(test["kayitli_alan_adi"])
    ortak_alanlar = egitim_alanlari & test_alanlari

    if ortak_alanlar:
        raise RuntimeError("Veri sızıntısı tespit edildi!")

    # Her iki kümede de iki sınıfın bulunduğunu kontrol et
    if set(egitim["etiket"].unique()) != {0, 1}:
        raise RuntimeError("Eğitim verisinde iki sınıf da bulunmuyor!")

    if set(test["etiket"].unique()) != {0, 1}:
        raise RuntimeError("Test verisinde iki sınıf da bulunmuyor!")

    # Dosyaları kaydet
    egitim.to_csv(EGITIM_CIKTI, index=False, encoding="utf-8-sig")
    test.to_csv(TEST_CIKTI, index=False, encoding="utf-8-sig")

    # Rapor oluştur
    rapor = [
        "VERI BOLME RAPORU",
        "================",
        f"Toplam kaynak kayıt: {len(df) + len(disarida)}",
        f"Alan adı eksik olduğu için ayrılan: {len(disarida)}",
        f"Bölmeye dahil edilen: {len(df)}",
        "",
        f"Eğitim kayıt sayısı: {len(egitim)}",
        f"Test kayıt sayısı: {len(test)}",
        "",
        f"Eğitim alan adı sayısı: {len(egitim_alanlari)}",
        f"Test alan adı sayısı: {len(test_alanlari)}",
        f"Ortak alan adı sayısı: {len(ortak_alanlar)}",
        "",
        "Eğitim etiket dağılımı:",
        str(egitim["etiket"].value_counts().sort_index().to_dict()),
        "",
        "Test etiket dağılımı:",
        str(test["etiket"].value_counts().sort_index().to_dict()),
        "",
        "Eğitim etiket oranları:",
        str((egitim["etiket"].value_counts(normalize=True) * 100).round(2).to_dict()),
        "",
        "Test etiket oranları:",
        str((test["etiket"].value_counts(normalize=True) * 100).round(2).to_dict()),
        "",
        "Veri sızıntısı kontrolü: BAŞARILI",
        "Not: Grup bazlı bölme nedeniyle oranlar tam %80/%20 olmayabilir.",
        "Not: GroupShuffleSplit sınıf dağılımını stratifiye etmez."
    ]

    RAPOR_CIKTI.write_text("\n".join(rapor), encoding="utf-8")

    print("\nBÖLME TAMAMLANDI")
    print("Toplam:", len(df) + len(disarida))
    print("Eğitim:", len(egitim))
    print("Test:", len(test))
    print("Alan adı eksik:", len(disarida))
    print("Ortak alan adı:", len(ortak_alanlar))
    print("Eğitim etiketleri:", egitim["etiket"].value_counts().to_dict())
    print("Test etiketleri:", test["etiket"].value_counts().to_dict())
    print("Veri sızıntısı: Yok")

    print("\nOluşturulan dosyalar:")
    print(EGITIM_CIKTI)
    print(TEST_CIKTI)
    print(RAPOR_CIKTI)


if __name__ == "__main__":
    main()
