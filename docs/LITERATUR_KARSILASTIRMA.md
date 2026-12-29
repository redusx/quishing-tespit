# Literatürle Karşılaştırma: Aynı İşi Yapan Modeller ve Bizim Durumumuz

**Tarih:** 16 Aralık 2026 · **Çalışan model:** V15 (karakter TF-IDF + LinearSVC, kalibre, eşik 0,9157)

Hocanın kabul ölçütü: *"Bu projeyi yapanlar var, onlara bakın; doğruluk oranlarınız onlara yakınsa proje geçerlidir."*

Bu belge dört soruyu cevaplar:
1. Aynı işi yapan çalışmalar hangi doğruluğu bildiriyor?
2. Aynı veri ve aynı yöntemle ölçüldüğünde biz neredeyiz?
3. Neyimiz tamam, neyimiz eksik?
4. Sunuma kadar ne yapmalıyız?

---

## 1. Kısa cevap

- **Aynı veri setinde, aynı bölme düzeninde literatürü geçiyoruz.** Herkese açık bir quishing kıyas verisinde
  (Trad & Chehab, 9.987 QR) en iyi yayımlanmış sonuç **%82,9 doğruluk / AUC 0,911** (özellik seçimiyle 0,913). Bizim yöntemimiz **%96,8 / 0,989**.
  Aynı site hem eğitimde hem testte olmasın diye veri daha zor bölündüğünde bile %95,2.
- **"%99" bildiren çalışmalara da ulaşabiliyoruz, ama bu bir kısayol.** PhiUSIIL tabanlı kümede MDPI'nin CNN'i %99,18
  bildiriyor. Aynı kümede ham URL ile eğittiğimiz model %99,47 veriyor. Ancak bu kümede normal URL'lerin %100'ü
  `https://www.` ile başlıyor; model oltalamayı değil şemayı öğreniyor. V8'in gerçek QR'larda %80 yanlış alarm vermesinin
  nedeni tam olarak buydu. V15 şemayı ve `www`'yi bilerek atıyor; bu yüzden aynı kümede %87 alıyor.
- **Çalışan modelin kendi iç testi (%83,5 doğruluk) görüntü tabanlı quishing makaleleriyle aynı aralıkta (%81–90,5).**
  URL metni kullanan makalelerin (%95–99) altında; ama o makalelerin çoğu alan adına ya da zamana göre bölme yapmıyor.
  Veri setleri farklı olduğu için bu kıyas kabacadır; asıl kıyas aynı veride yapılan §3'tekidir.
- **Asıl eksiğimiz doğruluk değil, literatürün çoğunun hiç ölçmediği testler:** kara listelerde olmayan yeni oltalama
  bağlantılarında yakalama %64–66; marka kısa linklerinde yanlış alarm.

Hocanın ölçütüne göre proje **literatür seviyesinde** sayılabilir; bunu göstermek için doğru tabloyu sunmamız yeterli
(bkz. §6). Kalan iyileştirmeler projeyi literatürün önüne taşır.

---

## 2. Literatür: kim ne bildiriyor?

Ayrıntılı tablo: `quishing-projesi/quishing-projesi/rapor/literatur_tablosu.csv`.

### 2.1 QR görüntüsünden karar veren çalışmalar (URL çözülmüyor)

| Çalışma | Veri | Bölme | En iyi sonuç |
|---|---|---|---|
| Trad & Chehab 2025 | 9.987 QR (PhishStorm URL'lerinden üretilmiş) | rastgele %80/%20 | LightGBM doğruluk **0,829**, AUC 0,911 |
| MDPI Electronics 2026 | aynı Trad seti | rastgele %80/%20 | CNN doğruluk **0,811**, AUC 0,895 |
| QRïS 2025 | 400.000 sentetik QR, 24 yapısal özellik | — | XGBoost doğruluk **%83,2** ¹ |
| QRNet 2026 | CIC-Trap4Phish ~1 milyon QR | katmanlı rastgele | doğruluk **0,875–0,905**, AUC 0,944–0,968 ² |
| CIC-Trap4Phish 2026 | ~1 milyon QR | belirtilmemiş | CNN F1 **0,883** ² |
| MDPI Electronics 2026 | PhiUSIIL'den üretilmiş 9.784 QR | rastgele %80/%20 | XGBoost doğruluk **0,994**, CNN **0,992** (test alan adlarının %22,7'si eğitimde) |

### 2.2 URL metninden karar veren çalışmalar (bizim yaklaşımımız)

| Çalışma | Veri | Bölme | Sonuç |
|---|---|---|---|
| PhishStorm (Marchal ve ark. 2014) | 96.018 URL | — | doğruluk **%94,9**, FPR %1,44 |
| CIC-Trap4Phish 2026 | QR'lardan çözülen URL'ler | belirtilmemiş | DeBERTa / ModernBERT F1 **0,992–0,993** ² |
| PhreshPhish 2025 | 371.941 sayfa (URL + HTML) | **zamana göre** | Linear AP 0,994; gerçekçi %0,05 taban oranında AP **0,571** |

¹ Makale metni okunamadı; sayı arama özetinden. ² Tablolar makalenin model özetinden okundu; birebir alıntı değil.

### 2.3 Literatürden çıkan üç gözlem

1. **Görüntü tabanlı yöntemler tavanda kalıyor (%81–90).** CIC-Trap4Phish yazarları normal ve zararlı QR'ların görsel
   olarak neredeyse aynı olduğunu (SSIM 0,34–0,35) söylüyor. Aynı makalede URL metnine bakan modeller F1 0,99'a çıkıyor.
   QR'ı çözüp URL'ye bakmak, bizim seçtiğimiz yol, doğru tercih.
2. **Neredeyse hiçbir çalışma alan adına göre ya da zamana göre bölmüyor.** Rastgele bölmede aynı sitenin farklı
   sayfaları hem eğitimde hem testte oluyor. Bizim ölçümümüzde bu oran Trad setinde %45, PhiUSIIL'de %24.
3. **%99 sonuçların arkasında kısayollar var.** PhreshPhish yazarları bunu gerçekçi olmayan taban oranlarına ve
   sızıntıya bağlıyor. Bizim kanıtımız §4'te.

---

## 3. Aynı veri, aynı yöntem: bizim sonuçlarımız

Betik: `backend/scripts/benchmark/trad_chehab_benchmark.py`. 5 tohum, ortalama ± std. Tüm modeller aynı bölmelerde.

### 3.1 Trad & Chehab quishing verisi (9.987 QR, herkese açık quishing kıyas seti)

QR'ların hepsi çözüldü ve URL'ye dönüştürüldü. V15'in ayrıştıramadığı 392 URL'nin 368'i oltalama; bunlar
"geçersiz URL = şüpheli" kuralıyla zararlı sayıldı ve metrikler 9.987 satırın tamamı üzerinden hesaplandı.

**Makalelerin düzeni (katmanlı rastgele %80/%20):**

| Model | Doğruluk | F1 | AUC | Yakalama | FPR |
|---|---|---|---|---|---|
| **V15 mimarisi** (karakter TF-IDF + LinearSVC) | **0,968 ± 0,005** | **0,967** | **0,989** | 0,952 | 0,017 |
| Lojistik regresyon (aynı özellikler) | 0,964 ± 0,005 | 0,963 | 0,988 | 0,946 | 0,019 |
| XGBoost (52 sözcüksel özellik) | 0,900 ± 0,006 | 0,898 | 0,962 | 0,883 | 0,083 |
| Random Forest (52 sözcüksel özellik) | 0,896 ± 0,008 | 0,893 | 0,957 | 0,872 | 0,080 |
| *Trad & Chehab, en iyi (LightGBM, pikseller)* | *0,829* | *0,821* | *0,911* | *0,804* | *—* |
| *MDPI 2026, CNN (pikseller)* | *0,811* | *—* | *0,895* | *—* | *—* |

**Bizim sıkı düzenimiz (alan adına göre gruplu; testteki hiçbir site eğitimde yok):**

| Model | Doğruluk | F1 | AUC | Yakalama | FPR |
|---|---|---|---|---|---|
| V15 mimarisi | 0,952 ± 0,016 | 0,944 | 0,983 | 0,919 | 0,022 |
| Lojistik regresyon | 0,948 ± 0,015 | 0,940 | 0,982 | 0,912 | 0,023 |
| XGBoost | 0,884 ± 0,013 | 0,867 | 0,945 | 0,846 | 0,089 |
| Random Forest | 0,878 ± 0,010 | 0,860 | 0,938 | 0,837 | 0,091 |

**Çalışan V15, hiç yeniden eğitilmeden** (2014 tarihli PhishStorm URL'lerini hiç görmedi): doğruluk 0,850, AUC 0,942,
eşik 0,916'da yakalama 0,750 ve FPR 0,051. Bu haliyle bile piksel tabanlı en iyi modelden (0,829 / 0,911) iyi.

### 3.2 PhiUSIIL (MDPI makalesinin örneklemi, 9.794 URL)

| Model | Doğruluk | AUC | Not |
|---|---|---|---|
| *MDPI 2026, CNN (QR pikselleri)* | *0,992* | *0,997* | ham URL'nin QR'ı, şema dahil |
| **Ham URL + karakter TF-IDF + LinearSVC** | **0,995 ± 0,001** | **0,998** | şema ve `www` dahil: kısayolu öğreniyor |
| V15 mimarisi (kanonik URL) | 0,870 ± 0,005 | 0,929 | şema ve `www` bilerek atılmış |
| V15 mimarisi, gruplu bölme | 0,863 ± 0,013 | 0,919 | |
| LR / XGBoost / RF (kanonik URL) | 0,875 / 0,834 / 0,822 | 0,932 / 0,877 / 0,873 | |
| Çalışan V15, yeniden eğitim yok | 0,768 | 0,893 | eşik 0,916; FPR 0,019 |

---

## 4. %99'lar nereden geliyor? Kanıt

PhiUSIIL örnekleminde:

| | Oltalama | Normal |
|---|---|---|
| `https` ile başlayan | %49,4 | **%100** |
| `www.` içeren | %40,1 | **%100** |

Yalnızca "`https` değilse oltalama" kuralı tek başına %75,3 doğruluk veriyor. Şemayı ve `www`'yi gören model %99,5'e
çıkıyor, görmeyen %87'de kalıyor. Aradaki ~12 puan oltalamayı tanımaktan değil, verinin toplanma biçiminden geliyor.

Gerçek QR'larda bu kısayol ters çalışır. Marka QR'larının çoğu `www`'siz kısa linkler. V8 bu kısayolu öğrendiği için
kendi çektiğimiz 5 gerçek QR'ın 4'ünü zararlı saydı. V15 bunu düzeltti: `google.com` ile `www.google.com` aynı skoru alıyor.

**Sunum cümlesi:** *"Literatürdeki %99 sonuçlarını biz de üretebiliyoruz. Ama bu sonuçlar URL şeması gibi kısayollara
dayanıyor ve gerçek QR'larda yanlış alarma dönüşüyor. Bu yüzden çalışan modelde bu bilgileri bilerek kullanmıyoruz ve
literatürün çoğunun yapmadığı alan adı ile zaman bazlı testleri de raporluyoruz."*

---

## 5. Durum: neyimiz tamam, neyimiz eksik?

| Konu | Durum | Not |
|---|---|---|
| Literatürle aynı veri ve düzende doğruluk | ✅ Tamam | Trad & Chehab'da %96,8 (literatür %82,9) |
| "%99" iddialarına ulaşabilme | ✅ Tamam | PhiUSIIL'de ham URL ile %99,5; kısayol olduğu kanıtlı |
| LR / RF / XGBoost karşılaştırması | 🟡 Kısmen | Kıyas setlerinde yapıldı; kendi eğitim verimizde yok (Ömer'de) |
| Literatür tablosu (M7) | ✅ Tamam | 10 çalışma; rapora girecek |
| İç test doğruluğu (gruplu) | 🟡 Orta | %83,5: görüntü tabanlılarla aynı aralık, URL tabanlıların altında |
| Zaman testi (yeni oltalama) | ❌ Zayıf | Hyphen 2026 %64,4, OpenPhish 12.12 %65,7 yakalama (hedef %85) |
| Typosquatting | ❌ Zayıf | Hyphen'de %57 yakalama |
| Gerçek QR'da yanlış alarm | ❌ Ölçülemedi | 5 QR'dan 3'ü yanlış alarm; ≥ 200 QR gerekli (M5) |
| Yeniden üretilebilirlik | 🟡 Kısmen | Kıyas betikleri tek komut; V15 eğitim kodu pakette yok (O1) |
| Geçersiz URL politikası | ✅ Tamam (16.12) | Ters bölülü bağlantı tarayıcının açacağı haliyle skorlanıyor, en az "şüpheli" |
| Üç bantlı karar | ✅ Tamam (16.12) | Şüpheli bandı 0,66–0,916; Hyphen'de uyarı oranı %64,4 → %81,4, normalde uyarı %8,1 |

---

## 6. Toparlama planı

### 6.1 Hocaya sunulacak ana tablo (hemen)

Hocanın ölçütü "doğruluk oranı benzerlerine yakın mı?" olduğu için sunumun merkezine §3.1'deki tablo konmalı:
aynı açık veri seti, aynı bölme, literatürün sayısıyla yan yana. Yanına §3.2 ve §4 konmalı: "%99'u da yapabiliyoruz,
ama neden yapmıyoruz".

- ✅ Performans sayfasına "Literatürle karşılaştırma" bölümü eklendi (16.12).

### 6.2 Kısa vadeli iyileştirmeler (1–2 hafta)

| # | İş | Sorumlu | Beklenen etki |
|---|---|---|---|
| 1 | ✅ **Geçersiz URL = şüpheli** kuralı (16.12) | Öğrenci 3 (W2) | Trad setinde 368 oltalama doğrudan yakalanıyor |
| 2 | ✅ **Üç bantlı karar** (16.12): alt sınır 0,66, raporlanmayan seçim kümesinde (Trad + PhiUSIIL normalleri, en fazla %10 uyarı) seçildi | Ömer (O4) + Öğrenci 3 | Hyphen: uyarı oranı %64,4 → %81,4; normal bağlantılarda "zararlı" %4,7 (değişmedi), "şüpheli" +%3,4 |
| 3 | Kendi eğitim verimizde **LR / RF / XGBoost** gruplu 5 katlı CV + McNemar | Ömer (O3) | Kıyas betiği şablon olarak kullanılabilir |
| 4 | **V15 eğitim kodu** (`train.py`, `data.py`) ve eğitim alan adı listesi | Ömer (O1) | Yeniden üretilebilirlik; dış kümelerle çakışma denetimi |

### 6.3 Asıl farkı yaratacak iş (2–4 hafta): V16

Ayrıntılı plan: [V16_PLANI.md](V16_PLANI.md).

Zayıf noktalar (yeni oltalama, typosquatting, marka kısa linkleri) URL metninden tek başına çözülemiyor. Alan adı
hakkında dış bilgi gerekiyor:

| Özellik | Kaynak | Hedeflediği zayıflık |
|---|---|---|
| Popülerlik sırası | Tranco listesi (çevrimdışı anlık görüntü) | Marka kısa linkleri (`q.did.as`), yeni ama meşru siteler |
| Marka benzerliği | Bilinen marka alan adlarına düzenleme mesafesi | Typosquatting (`alexrslobal.com`) |
| Alan adı yaşı | RDAP (isteğe bağlı, önbellekli, zaman aşımlı) | Yeni açılmış oltalama alan adları |
| Barındırma platformu | `pages.dev`, `workers.dev`, `vercel.app` vb. listesi | OpenPhish'teki kaçakların çoğu |

Eğitim verisi genişletilmeli: PhreshPhish + Phish360 + Mahmut'un tam URL'lik normal verisi (M3) + gerçek QR korpusu (M5).
Trad & Chehab ve PhiUSIIL eğitime alınacaksa yalnızca eğitim bölümleri alınmalı, kıyas testi bozulmamalı.

**Kabul hedefi:** Hyphen zaman testinde yakalama ≥ %85 ve FPR ≤ %5; Trad kıyasında doğruluk ≥ %95 korunmalı.

### 6.4 Gerçek QR korpusu (paralel, sürekli)

M5 görevi değişmedi: ≥ 200 zararsız QR. Bu, "gerçek dünyada yanlış alarm oranı" iddiası için tek dayanak.
İncelediğimiz çalışmaların hiçbirinde yok; bizde olursa projenin en güçlü katkısı olur.

---

## 7. Yeniden üretme

```bash
cd backend
.venv/bin/python scripts/benchmark/trad_chehab_benchmark.py metrics/dis_kumeler/trad_chehab_2025_cozulmus.csv metrics/benchmark/trad_chehab_sonuc.json
.venv/bin/python scripts/benchmark/trad_chehab_benchmark.py metrics/dis_kumeler/phiusiil_mdpi_ornek.csv metrics/benchmark/phiusiil_sonuc.json
```

Her çalıştırma yaklaşık 1 dakika sürer. Veri kaynakları, lisanslar ve QR'ların nasıl çözüldüğü:
`backend/metrics/dis_kumeler/KAYNAK.md`.

---

## 8. Kaynaklar

- Trad & Chehab, *Detecting Quishing Attacks with Machine Learning Techniques Through QR Code Analysis*, arXiv 2505.03451 — https://arxiv.org/abs/2505.03451 · veri: https://github.com/fouadtrad/Detecting-Quishing-Attacks-with-Machine-Learning-Techniques-Through-QR-Code-Analysis
- *QRïS: A Preemptive Novel Method for Quishing Detection Through Structural Features of QR*, arXiv 2510.17175 — https://arxiv.org/abs/2510.17175
- *QRNet: QR-Specific Representation Learning for Direct Image-Based Quishing Detection*, arXiv 2611.38069 — https://arxiv.org/abs/2611.38069
- *QR Code Phishing Detection Under Adversarial Attacks*, Electronics 15(23):5487 — https://www.mdpi.com/2079-9292/15/23/5487
- *CIC-Trap4Phish: A Unified Multi-Format Dataset for Phishing and Quishing Attachment Detection*, arXiv 2602.09015 — https://arxiv.org/abs/2602.09015
- Marchal ve ark., *PhishStorm: Detecting Phishing With Streaming Analytics*, IEEE TNSM 2014 — https://orbilu.uni.lu/handle/10993/20053
- Dalton ve ark., *PhreshPhish*, arXiv 2507.10854 — https://arxiv.org/abs/2507.10854
- PhiUSIIL Phishing URL Dataset, UCI #967 — https://archive.ics.uci.edu/dataset/967
- Galadima, *Dataset of 1000 Images of Malicious and Benign QR codes 2025*, Mendeley Data — https://data.mendeley.com/datasets/cmhh7744sp/1
- *Efficient Malicious QR Code Detection System Using an Advanced Deep Learning Approach*, CMC 2025 — https://www.sciencedirect.com/org/science/article/pii/S1526149225003753 (erişilemedi; yalnızca özet)
- Hyphen-14, *Mobile QR Scanner Quishing Dataset* (2026) — https://github.com/Hyphen-14/quishing-scanner-empirical-study-dataset
