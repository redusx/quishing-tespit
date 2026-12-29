# veri/: veri toplama, temizleme ve veri setleri (Öğrenci 1)

> **Uyarı:** CSV dosyalarında gerçek zararlı bağlantılar vardır. Hiçbirini tarayıcıda açmayın.

Buradaki ana set (101.161 adres) ilk model V2 için hazırlandı. Çalışan V15 modeli **bu setle eğitilmedi**; içinde adresin
yapısından etiketi ele veren bir kısayol bulundu (bkz. [docs/BITIRME_YOL_HARITASI.md](../docs/BITIRME_YOL_HARITASI.md) §4).

## Klasör yapısı

| Klasör | İçerik |
|---|---|
| `data/raw/` | İndirilen tehdit listeleri: `master.csv` ve günlük dosya (4 Kasım 2026, 478.084 kayıt) |
| `data/external/` | Dışarıdan alınan setler: LegitPhish (`url_features_extracted1.csv`), Tranco |
| `data/processed/` | Temizlenmiş ve bölünmüş veri: `ana_veri_seti.csv`, `egitim_verisi.csv`, `test_verisi.csv`, elenen kayıtlar |
| `data/denetim/` | Türkiye adayları, USOM eşleştirmesi ve etiket denetimi çıktıları, grafikler |
| `src/` | Tekrar kullanılan modüller: `qr/qr_coz.py`, `url/url_ayristir.py`, `veri/toplama.py` ve denetim betikleri |
| `betikler/` | Sırayla ya da tek seferlik çalıştırılan betikler (aşağıda) |
| `teslim/` | Model ekibine verilen eğitim/test seti, veri kartı, EDA ve literatür raporları |
| `rapor/` | Analiz tabloları (Excel) ve `literatur_tablosu.csv` |
| `tests/` | pytest testleri ve örnek QR görselleri |
| `arsiv/` | Eski sürümler ve kopyalar, kayıt için. Betikler buradan çalışmaz; `veri_hazirla_eski.py`, `legitphish_islenmis.csv` ara dosyasını üreten sürümdür |
| `.github/workflows/` | Günlük toplama görevi. Alt klasörde olduğu için GitHub bunu **çalıştırmaz**; depo köküne taşınması gerekir |

## Betikler

| Sıra | Betik (`betikler/`) | Ne yapar |
|---|---|---|
| 1 | `veriyi_ayir.py` | `master.csv` kayıtlarını kaynağına göre ayırır (OpenPhish, USOM) |
| 2 | `veri_hazirla.py` | LegitPhish ve OpenPhish'i temizler, özellikleri çıkarır, `ana_veri_seti.csv` dosyasını yazar |
| 3 | `ana_veri_seti_olustur.py` | Aynı seti hazır ara dosyadan (`legitphish_islenmis.csv`) kurar ve alan adı çakışma raporunu yazar |
| 4 | `veriyi_bol.py` | Alan adına göre gruplu eğitim/test bölmesi yapar |
| 5 | `veri_karti_olustur.py`, `eda_raporu_olustur.py` | Veri kartını (`data/processed/`) ve EDA raporunu (`teslim/`) yazar |

| Konu | Betikler |
|---|---|
| Tekrar ve çakışma denetimi | `kaynak_ici_tekrar_kontrol.py`, `kaynak_url_cakisma_kontrol.py`, `tekrar_kayit_detay_raporu.py` |
| Etiket denetimi örneklemi | `etiket_denetim_ornekleri.py`, `etiket_kontrol_ornekle.py` |
| Tranco ve Türkiye adayları | `tranco_indir.py` (internete bağlanır), `tranco_karsilastir.py`, `turkiye_test_adaylari.py` |
| QR okuma denemeleri | `qr_test_gorselleri.py`, `qr_goruntu_test.py`, `qr_url_entegrasyon_test.py`, `qr_dayaniklilik_testi.py` |

## Veri formatı (ekiple sabitlenecek)
`url, etiket, kaynak, ilk_gorulme, toplanma_tarihi, kayitli_alan_adi, saldiri_turu`

| Sütun | Anlamı |
|---|---|
| etiket | 1 = zararlı, 0 = normal |
| kaynak | openphish, usom, urlhaus, tranco_ic_sayfa ... |
| ilk_gorulme | Kaynak tarafından sağlanıyorsa YYYY-MM-DD; bilinmiyorsa boş bırakılır |
| toplanma_tarihi | Betiğin URL kaydını aldığı gün (YYYY-MM-DD) |
| kayitli_alan_adi | train/test bölmesi bu sütuna göre yapılır (aynı alan adı iki tarafa düşmemeli) |
| saldiri_turu | oltalama, usom_karisik (elle ayrılacak), zararli_yazilim (ayrı tutulur) |

## Fonksiyon sözleşmeleri
- `qr_coz(goruntu_yolu) -> list[str]` bulunamazsa `[]`
- `icerik_turu(metin) -> "url" | "wifi" | "sms" | "telefon" | "eposta" | "vcard" | "kripto" | "odeme" | "metin"`
- `url_ayristir(url) -> dict` anahtarlar: protokol, alt_alan, alan_adi, uzanti, kayitli_alan_adi, yol, sorgu, port, ip_mi, punycode_mi, alan_adi_unicode, normalize_url

## Kurulum ve çalıştırma
Komutlar bu klasörde (`veri/`) çalıştırılır:
```
pip install -r requirements.txt
python -m pytest -q tests
python betikler/veriyi_bol.py       # örnek: tek bir betik
python src/veri/toplama.py          # tehdit listelerini indirir (internete bağlanır)
```
Betikler çıktılarını `data/` ve `teslim/` altındaki dosyaların **üzerine yazar**; çalıştırmadan önce değişikliklerinizi kaydedin.

## Güvenlik kuralları
- Listedeki zararlı sitelere tarayıcıdan ya da kodla ASLA girme; betik yalnızca listeleri indirir.
- Depoyu PRIVATE yap (ham zararlı URL'ler ve OpenPhish kullanım şartları). Paylaşırken `hxxps://...[.]xyz` biçimine çevir.
- OpenPhish ücretsiz akışı ticari olmayan kullanım içindir (akademik proje uygundur); kullanım şartlarını rapora yaz.

## Hazır veri setleri (data/external/ içine, elle)
- PhiUSIIL Phishing URL (UCI Machine Learning Repository)
- Mendeley Data phishing URL setleri
- Tranco listesi (tranco-list.eu): normal alan adları

## Kaynak notları (doğrulanmadı, ilk çalıştırmada kontrol et)
- OpenPhish: openphish.com/feed.txt, satır başına bir URL, 12 saatte bir güncellenir.
- USOM: usom.gov.tr/url-list.txt. Dosya biçimi doğrulanamadı; ilk çıktıya bak. Tür bilgisi yoksa sonradan usom.gov.tr kayıt sayfalarından ayrılır.
- URLhaus: toplu CSV indirme için abuse.ch Auth-Key gerekebilir (ücretsiz). GitHub Secrets'a `URLHAUS_AUTH_KEY` olarak ekle.
