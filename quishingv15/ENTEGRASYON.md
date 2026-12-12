# Öğrenci 3 · V15 araştırma paketi

Üretimde kullanmayın. Yalnız güvendiğiniz ZIP’i ayrı klasöre çıkarın. Joblib dosyaları kod çalıştırabilir. SHA-256 kontrolü kazara bozulmayı saptar, göndereni doğrulamaz. Mevcut uygulamanın üzerine kurmayın. macOS Apple Silicon, Python 3.9 ve sistemde kurulu libomp ile sınanır.

```sh
shasum -a 256 -c SHA256SUMS
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip check
python -m unittest -v test_risk
python tahmin.py 'https://example.com/'
```

Python hizmetinde ZIP içindeki tahmin modülünü kullanın. degerlendir işlevi ilk çağrıda modeli yükler. Model değişiminde süreci yeniden başlatın. Ham URL’yi günlüklerde saklamayın. Servis bağlantıyı otomatik açmamalı.

```python
from tahmin import degerlendir
r = degerlendir("https://example.com/")
print(r["durum"], r["sonuc"])
```

| durum | etiket | Komut çıkış kodu | Arayüzde gösterim |
|---|---:|---:|---|
| alert | 1 | 0 | Oltalama şüphesi |
| below_threshold | 0 | 0 | Eşik altında, güvenlik doğrulanmadı |
| invalid | null | 2 | Geçersiz URL |
| unavailable | null | 3 | Analiz yapılamadı |

Önce durum alanını inceleyin. Null etiketi 0’a çevirmeyin. model_skoru ve esik hata durumunda null döner. deployment_ready her zaman false. Eski tahmin_et arayüzü invalid için ValueError, unavailable için RuntimeError yükseltir. Eksik Python bağımlılıkları modülün yüklenmesini önleyebilir. Başlatılamayan hizmet veya okunamayan yanıt da analiz hatası sayılmalıdır. QR çözme, DNS, RDAP ve yönlendirme takibi yoktur. URL ayrıştırma tam tarayıcı eşdeğeri değildir.

## Görüntü girişi

```python
from qr_input import qr_degerlendir
from pathlib import Path

r = qr_degerlendir(Path("ornek.png").read_bytes())
print(r["durum"], r["sonuc"])
```

PNG veya JPEG baytları, en fazla 8 MiB ve 12 milyon piksel kabul edilir. Tek karede tek bir okunabilen QR beklenir. Kod yoksa, birden fazla kod algılanırsa veya görsel işlenemezse durum unreadable, etiket ve skor null döner. Okunabilir ama HTTP(S) URL’si içermeyen kodlar invalid döner. Çözümleme ve analiz yereldir. Fotoğraf çekimi ve canlı uygulama bağlantısı bu pakette sınanmadı.
