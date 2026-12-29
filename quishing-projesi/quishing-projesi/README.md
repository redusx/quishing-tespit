# Quishing Tespiti: Öğrenci 1 teslimleri

## Klasör yapısı
```
data/raw/        günlük toplanan zararlı URL'ler (master.csv + YYYY-MM-DD.csv)
data/external/   hazır veri setleri (PhiUSIIL, Mendeley...) - elle indirilir
src/qr/          qr_coz(), icerik_turu()
src/url/         url_ayristir()
src/veri/        toplama.py
rapor/           literatur_tablosu.csv
tests/           pytest testleri
.github/workflows/gunluk_toplama.yml   her gün 08:00 (TR) toplama; yalnızca bu klasör ayrı bir deponun köküyse çalışır
```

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
```
pip install -r requirements.txt
python -m pytest -q tests
python src/veri/toplama.py
```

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
