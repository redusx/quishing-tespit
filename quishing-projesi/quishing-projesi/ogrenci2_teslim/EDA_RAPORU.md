# Keşifsel Veri Analizi (EDA) Raporu

## 1. Veri setinin genel yapısı

- Ana veri seti: 101,161 kayıt
- Eğitim verisi: 78,949 kayıt
- Test verisi: 22,212 kayıt
- Özellik/sütun sayısı: 32

## 2. Etiket dağılımı

| Etiket | Anlamı | Kayıt | Oran |
|---|---|---:|---:|
| 0 | Normal | 37,380 | %36.95 |
| 1 | Oltalama | 63,781 | %63.05 |

## 3. Veri kaynaklarının dağılımı

| Kaynak | Kayıt |
|---|---:|
| LegitPhish | 100,861 |
| OpenPhish | 300 |

## 4. Eksik veri kontrolü

| Sütun | Eksik kayıt |
|---|---:|
| protokol | 300 |
| alt_alan | 52,224 |
| alan_adi | 300 |
| uzanti | 49,196 |
| yol | 37,250 |
| sorgu | 100,374 |
| port | 60,236 |
| ip_mi | 300 |
| punycode_mi | 300 |
| url_length | 300 |
| has_ip_address | 300 |
| dot_count | 300 |
| https_flag | 300 |
| url_entropy | 300 |
| token_count | 300 |
| subdomain_count | 300 |
| query_param_count | 300 |
| tld_length | 300 |
| path_length | 300 |
| has_hyphen_in_domain | 300 |
| number_of_digits | 300 |
| suspicious_file_extension | 300 |
| domain_name_length | 300 |
| percentage_numeric_chars | 300 |
| orijinal_url | 300 |
| ilk_gorulme | 101,161 |
| toplanma_tarihi | 100,861 |
| saldiri_turu | 100,861 |

## 5. Tekrarlı kayıt kontrolü

- Tekrarlanan URL sayısı: 0
- Eksik etiket sayısı: 0

## 6. Sayısal özelliklerin istatistikleri

| Özellik | Ortalama | Standart sapma | Minimum | Medyan | Maksimum |
|---|---:|---:|---:|---:|---:|
| url_length | 35.118 | 17.048 | 15.000 | 31.000 | 481.000 |
| dot_count | 2.548 | 0.646 | 1.000 | 3.000 | 19.000 |
| https_flag | 0.405 | 0.491 | 0.000 | 0.000 | 1.000 |
| url_entropy | 3.977 | 0.308 | 2.611 | 3.938 | 5.870 |
| token_count | 6.536 | 2.224 | 3.000 | 7.000 | 90.000 |
| subdomain_count | 0.513 | 0.633 | 0.000 | 0.000 | 18.000 |
| query_param_count | 0.015 | 0.216 | 0.000 | 0.000 | 12.000 |
| tld_length | 1.653 | 1.808 | 0.000 | 2.000 | 22.000 |
| path_length | 8.127 | 13.039 | 0.000 | 2.000 | 258.000 |
| number_of_digits | 8.509 | 8.546 | 0.000 | 10.000 | 164.000 |
| domain_name_length | 14.226 | 3.615 | 2.000 | 14.000 | 40.000 |
| percentage_numeric_chars | 24.121 | 22.488 | 0.000 | 19.640 | 65.960 |

## 7. Etikete göre sayısal özellik ortalamaları

| Özellik | Normal (0) | Oltalama (1) |
|---|---:|---:|
| url_length | 27.553 | 39.573 |
| dot_count | 2.156 | 2.779 |
| https_flag | 1.000 | 0.055 |
| url_entropy | 3.858 | 4.047 |
| token_count | 4.295 | 7.855 |
| subdomain_count | 1.026 | 0.210 |
| query_param_count | 0.001 | 0.024 |
| tld_length | 3.198 | 0.744 |
| path_length | 0.352 | 12.705 |
| number_of_digits | 0.072 | 13.477 |
| domain_name_length | 14.997 | 13.772 |
| percentage_numeric_chars | 0.235 | 38.186 |

## 8. Değerlendirme ve sınırlılıklar

- Veri setinde normal ve oltalama sınıflarının sayıları eşit değildir.
- Sayısal özellik ortalamaları tek başına sınıflandırma başarısını kanıtlamaz.
- Kaynak etiketleri tüm kayıtlar için ekip tarafından bağımsız doğrulanmamıştır.
- Eğitim ve test kümeleri kayıtlı alan adına göre ayrılmıştır.
- Bu analiz betimleyicidir; model performansını ölçmez.

## 9. Eğitim ve test kümeleri

- Eğitim: 78,949 kayıt
- Test: 22,212 kayıt
- Eğitim-test toplamı: 101,161 kayıt
- Önceki alan adı kontrolünde ortak kayıtlı alan adı sayısı: 0.
