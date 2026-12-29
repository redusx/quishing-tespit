from pathlib import Path
import pandas as pd

kok = Path(__file__).resolve().parents[1]
veri = kok / "data" / "processed"
teslim = kok / "teslim"
teslim.mkdir(exist_ok=True)

ana = pd.read_csv(veri / "ana_veri_seti.csv", low_memory=False)
egitim = pd.read_csv(veri / "egitim_verisi.csv", low_memory=False)
test = pd.read_csv(veri / "test_verisi.csv", low_memory=False)

sayisal = [
    "url_length", "dot_count", "https_flag", "url_entropy",
    "token_count", "subdomain_count", "query_param_count",
    "tld_length", "path_length", "number_of_digits",
    "domain_name_length", "percentage_numeric_chars"
]
sayisal = [c for c in sayisal if c in ana.columns]

satirlar = [
    "# Keşifsel Veri Analizi (EDA) Raporu",
    "",
    "## 1. Veri setinin genel yapısı",
    "",
    f"- Ana veri seti: {len(ana):,} kayıt",
    f"- Eğitim verisi: {len(egitim):,} kayıt",
    f"- Test verisi: {len(test):,} kayıt",
    f"- Özellik/sütun sayısı: {len(ana.columns)}",
    "",
    "## 2. Etiket dağılımı",
    "",
    "| Etiket | Anlamı | Kayıt | Oran |",
    "|---|---|---:|---:|",
]

etiket_adlari = {0: "Normal", 1: "Oltalama"}
dagilim = ana["etiket"].value_counts(dropna=False).sort_index()

for etiket, adet in dagilim.items():
    oran = adet / len(ana) * 100
    satirlar.append(
        f"| {etiket} | {etiket_adlari.get(etiket, 'Bilinmiyor')} | {adet:,} | %{oran:.2f} |"
    )

satirlar += ["", "## 3. Veri kaynaklarının dağılımı", "",
             "| Kaynak | Kayıt |", "|---|---:|"]

for kaynak, adet in ana["kaynak"].value_counts(dropna=False).items():
    satirlar.append(f"| {kaynak} | {adet:,} |")

satirlar += [
    "", "## 4. Eksik veri kontrolü", "",
    "| Sütun | Eksik kayıt |", "|---|---:|"
]

for sutun, adet in ana.isna().sum().items():
    if adet > 0:
        satirlar.append(f"| {sutun} | {adet:,} |")

if ana.isna().sum().sum() == 0:
    satirlar.append("| Tüm sütunlar | 0 |")

satirlar += [
    "", "## 5. Tekrarlı kayıt kontrolü", "",
    f"- Tekrarlanan URL sayısı: {ana['url'].duplicated().sum():,}",
    f"- Eksik etiket sayısı: {ana['etiket'].isna().sum():,}",
    "", "## 6. Sayısal özelliklerin istatistikleri", ""
]

istatistik = ana[sayisal].describe().round(3)
satirlar.append("| Özellik | Ortalama | Standart sapma | Minimum | Medyan | Maksimum |")
satirlar.append("|---|---:|---:|---:|---:|---:|")

for sutun in sayisal:
    s = istatistik[sutun]
    satirlar.append(
        f"| {sutun} | {s['mean']:.3f} | {s['std']:.3f} | "
        f"{s['min']:.3f} | {s['50%']:.3f} | {s['max']:.3f} |"
    )

satirlar += [
    "", "## 7. Etikete göre sayısal özellik ortalamaları", "",
    "| Özellik | Normal (0) | Oltalama (1) |",
    "|---|---:|---:|"
]

ortalamalar = ana.groupby("etiket")[sayisal].mean().round(3)

for sutun in sayisal:
    normal = ortalamalar.loc[0, sutun] if 0 in ortalamalar.index else float("nan")
    oltalama = ortalamalar.loc[1, sutun] if 1 in ortalamalar.index else float("nan")
    satirlar.append(f"| {sutun} | {normal:.3f} | {oltalama:.3f} |")

satirlar += [
    "", "## 8. Değerlendirme ve sınırlılıklar", "",
    "- Veri setinde normal ve oltalama sınıflarının sayıları eşit değildir.",
    "- Sayısal özellik ortalamaları tek başına sınıflandırma başarısını kanıtlamaz.",
    "- Kaynak etiketleri tüm kayıtlar için ekip tarafından bağımsız doğrulanmamıştır.",
    "- Eğitim ve test kümeleri kayıtlı alan adına göre ayrılmıştır.",
    "- Bu analiz betimleyicidir; model performansını ölçmez.",
    "", "## 9. Eğitim ve test kümeleri", "",
    f"- Eğitim: {len(egitim):,} kayıt",
    f"- Test: {len(test):,} kayıt",
    f"- Eğitim-test toplamı: {len(egitim) + len(test):,} kayıt",
    "- Önceki alan adı kontrolünde ortak kayıtlı alan adı sayısı: 0.",
    ""
]

rapor = teslim / "EDA_RAPORU.md"
rapor.write_text("\n".join(satirlar), encoding="utf-8")

print("EDA RAPORU OLUŞTURULDU")
print("Ana veri:", len(ana))
print("Eğitim:", len(egitim))
print("Test:", len(test))
print("Tekrarlı URL:", ana["url"].duplicated().sum())
print("Eksik etiket:", ana["etiket"].isna().sum())
print("Rapor:", rapor)
