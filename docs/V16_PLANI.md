# V16 Planı: Yeni Oltalamayı Yakalayan Model

**Tarih:** 16 Aralık 2026 · **Sorumlu:** Ömer (model), Mahmut (veri), Öğrenci 3 (servis ve web)
**Hedef süre:** 3–4 hafta

---

## 1. Neden V16?

V15 bilinen türde oltalamayı iyi tanıyor, ama yeni çıkan oltalamada zayıf:

| Test | V15 sonucu | Hedef |
|---|---|---|
| Hyphen 2026 zaman testi, yalnızca "zararlı" kararı | %64,4 yakalama | ≥ %85 |
| Aynı test, şüpheli bandı dahil (16.12'de eklendi) | %81,4 uyarı | — |
| Typosquatting (benzer alan adı) | %57 yakalama | ≥ %80 |
| Cloudflare Workers (`workers.dev`) üzerindeki oltalama | %17 yakalama | ≥ %70 |
| Marka kısa linkleri (Adidas `q.did.as`, DeFacto) | 3/5 yanlış alarm | 0 |

Kök neden: V15 yalnızca URL'nin harflerine bakıyor. `alexrslobal.com` ile gerçek bir site harf düzeyinde benzer.
`q.did.as/7QFYDX…` ise rastgele görünüyor ama Adidas'ın resmi kısa linki. Bunları ayırmak için **alan adının kendisi
hakkında bilgi** gerekiyor.

## 2. Mimari

```
QR metni ──► kanonik URL (V15 ile aynı: şema yok, www yok, utm yok)
              │
              ├─► A. Metin dalı: karakter TF-IDF + LinearSVC (V15 aynen)          → skor_metin
              │
              └─► B. Alan adı dalı: çevrimdışı özellikler                          → özellik vektörü
                     • Tranco sırası (log), ilk 1M içinde mi
                     • Marka benzerliği: bilinen marka alan adlarına en küçük düzenleme mesafesi,
                       marka adı alt alan adında / yolda mı (paypal.giris-xyz.com)
                     • Barındırma platformu: pages.dev, workers.dev, vercel.app, github.io, blogspot…
                     • Alan adı uzantısı risk sınıfı (.top, .xyz, .icu …) — eğitim verisinden öğrenilir
                     • (isteğe bağlı) Alan adı yaşı: RDAP, önbellekli, 2 sn zaman aşımı; yoksa "bilinmiyor"
              │
              ▼
        C. Birleştirici: gradient boosting (XGBoost) [skor_metin + B özellikleri]
              │
              ▼
        Kalibrasyon (izotonik / lojistik) → üç bant: normal / şüpheli / zararlı
```

**Neden bu tasarım:**
- Metin dalı V15'in güçlü olduğu yeri korur (kıyas setinde %96,8).
- Alan adı dalı tamamen çevrimdışı çalışabilir: Tranco listesi ve marka listesi dosya olarak gelir, bağlantı hiç açılmaz.
- RDAP isteğe bağlı: ağ yoksa model yine çalışır, sadece o özellik "bilinmiyor" olur.

**Sızıntı kuralı:** skor_metin, birleştiriciye verilirken eğitim verisinde **katlar dışı** (out-of-fold) üretilir.
Aksi halde birleştirici metin dalının eğitimde ezberlediği skorlara güvenir.

## 3. Veri

| Kaynak | Rol | Not |
|---|---|---|
| PhreshPhish + Phish360 (V15 verisi) | eğitim | Ömer'de var |
| Mahmut'un tam URL'lik normal verisi (M3) | eğitim | Normal sınıfta yollu URL oranını zararlıya yaklaştırır |
| Marka kısa link listesi (Bitly özel alan adları, `q.did.as`, `nike.com/tr` vb.) | eğitim (normal) | Yanlış alarmın ana kaynağı |
| OpenPhish günlük akışı, **V16 kesim tarihinden önce** | eğitim (zararlı) | `pages.dev` / `workers.dev` örneklerini öğretir |
| Trad & Chehab, PhiUSIIL | **yalnızca kıyas testi** | Eğitime alınmaz, literatür karşılaştırması bozulmasın |
| Hyphen 2026 | **yalnızca zaman testi** | Eğitime alınmaz |
| OpenPhish, **kesim tarihinden sonra** | ikinci zaman testi | Kesimden en az 2 hafta sonrası |
| Gerçek QR korpusu (M5) | **yalnızca gerçek QR testi** | ≥ 200 zararsız QR |

Bölme: kayıtlı alan adına göre gruplu (V15 ile aynı) + zamana göre ayrılmış test.

## 4. Değerlendirme ve kabul

Tüm sayılar `backend/scripts/generate_metrics.py` ile sonuç dosyasına otomatik yansır; performans sayfası iç testi ve kıyası gösterir.

| Ölçüt | V15 | V16 kabul hedefi |
|---|---|---|
| Hyphen zaman testi yakalama (zararlı kararı) | %64,4 | ≥ %85 |
| Hyphen normal bağlantılarda yanlış alarm | %4,7 | ≤ %5 |
| Typosquatting yakalama (Hyphen kategorisi) | %57 | ≥ %80 |
| OpenPhish, kesim sonrası yakalama | %65,7 | ≥ %85 |
| Trad & Chehab kıyası (literatür düzeni) | %96,8 | ≥ %96 (gerilememeli) |
| İç test FPR | %1,5 | ≤ %2 |
| Gerçek QR (≥ 200) yanlış alarm | 3/5 | ≤ %5 |
| www / utm değişmezliği | ✓ | ✓ (korunmalı) |

Ablasyon tablosu rapora girecek: yalnız metin / metin + Tranco / + marka benzerliği / + platform / + RDAP.
Böylece her özelliğin katkısı ayrı görülür.

## 5. Görevler

| # | İş | Sorumlu | Süre | Çıktı |
|---|---|---|---|---|
| 1 | V15 eğitim kodu ve eğitim alan adı listesi (`train.py`, `data.py`) | Ömer | 2 gün | Tek komutla V15 yeniden üretiliyor |
| 2 | Tranco anlık görüntüsü + marka listesi (≥ 300 marka, Türk markaları dahil) + platform listesi | Mahmut | 3 gün | `data/alan_adi/*.csv`, kaynak ve tarih notuyla |
| 3 | Marka kısa linkleri ve tam URL'lik normal veri (M3) | Mahmut | 1 hafta | ≥ 2.000 normal satır |
| 4 | Alan adı özellik modülü (çevrimdışı) + birim testleri | Ömer | 4 gün | `ozellikler_alan_adi.py` |
| 5 | Katlar dışı metin skoru + XGBoost birleştirici + kalibrasyon | Ömer | 4 gün | V16 paketi + `lock.json` |
| 6 | Ablasyon ve kabul tablosu | Ömer | 2 gün | §4 tablosu dolu |
| 7 | Backend'e V16 adaptörü (V15 adaptörü şablon); RDAP isteğe bağlı, zaman aşımlı | Öğrenci 3 | 2 gün | Testler geçiyor |
| 8 | Sonuç sayfasında gerekçe: "Bu alan adı Tranco'da yok", "paypal'a benziyor" gibi | Öğrenci 3 | 2 gün | Arayüzde görünür |
| 9 | Gerçek QR korpusu (M5) | Mahmut + herkes | sürekli | ≥ 200 QR |

Sıra: 1 ve 2 paralel → 3 ve 4 → 5 → 6 → 7 ve 8. Madde 9 baştan sona sürer.

## 6. Riskler

| Risk | Önlem |
|---|---|
| Marka benzerliği meşru alt markaları yanlış işaretler (`paypal-community.com`) | Marka listesinde resmi alan adları beyaz listede; benzerlik tek başına karar vermez, birleştiriciye özellik olur |
| Tranco'da olmayan yeni ama meşru siteler (Hyphen'deki teknoloji blogları) | Tranco yokluğu tek başına zararlı demez; FPR ≤ %5 hedefi kabul kapısında |
| RDAP yavaş veya erişilemez | İsteğe bağlı; zaman aşımı 2 sn; "bilinmiyor" değeri eğitimde de bulunur |
| Hyphen'e bakarak ayar yapma (test sızıntısı) | Hyphen ve OpenPhish kesim sonrası kümeleri yalnızca en sonda bir kez okunur; eşikler doğrulama kümesinde seçilir |
| Süre yetmez | En az: madde 1, 2, 4, 5 → "V15 + Tranco + marka benzerliği" bile typosquatting ve kısa link sorunlarına doğrudan dokunur |
