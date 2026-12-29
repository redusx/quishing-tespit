# modeller/

Model ekibinin (Öğrenci 2) teslim ettiği paketler. **Sunucu buradan değil, `backend/models/` klasöründen model yükler;**
bu klasör modelin raporunu, test sonuçlarını ve geçmişini saklar.

| Klasör | Ne | Durum |
|---|---|---|
| `v15/` | Karakter TF-IDF + doğrusal SVM, kalibre | **Çalışan model.** `model.joblib` ve `lock.json`, `backend/models/` ile aynıdır |
| `v8_eski/` | TF-IDF + lojistik regresyon | Bırakıldı: `www` ile başlamayan adresleri zararlı sayıyordu. Kayıt için duruyor |

V2 (Random Forest) paketi depoda yoktur; V11–V14 ara sürümlerinin sonuçları `v15/comparison.csv` içindedir.

## `v15/` içindekiler

| Dosya | Ne işe yarar |
|---|---|
| `RAPOR.md` | Model raporu ve model kartı: yöntem, sonuçlar, sınırlar |
| `ENTEGRASYON.md` | Paketin tek başına nasıl çalıştırılacağı |
| `risk.py`, `tahmin.py`, `qr_input.py` | Puanlama, tek adres tahmini, QR görselinden tahmin |
| `model.joblib`, `lock.json`, `SHA256SUMS` | Model, eşik ve bütünlük özetleri |
| `test.csv`, `uci_results.csv`, `images_results.csv`, `paired.csv` | Test kümelerindeki sonuçların özet tabloları (adres adres tahmin içermez) |
| `comparison.csv`, `gate.txt` | V11–V15 karşılaştırması ve kabul kapısı; performans sayfasının verisi bu ikisinden üretilir (yalnızca V15 satırları) |

Paket dosyalarını değiştirmeyin: `SHA256SUMS` tutmaz. Kontrol: `cd modeller/v15 && shasum -a 256 -c SHA256SUMS`

`joblib` dosyaları açılırken kod çalıştırabilir; yalnızca ekibin teslim ettiği dosyaları kullanın.
