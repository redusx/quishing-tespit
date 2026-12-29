# Quishing V8 — Öğrenci 3 deneysel entegrasyon paketi

**Nihai güvenlik ürünü değildir.** Modelin `deployment_ready` ve `score_calibrated` değerleri false. Eğitim gerekmez. Orijinal model ve karar kuralları korunmuştur. Paket yalnızca güvenilen kendi model dosyanızı içerir; başka kaynaklardan gelen joblib dosyalarını yüklemeyin.

## Kurulum
Python 3.9.6 eğitim ortamıdır; aynı sürüm ve scikit-learn 1.6.1 ile izole bir ortam kullanın. Diğer bağımlılıklar önceki ortam bilgilerine göre seçilmiştir; tam kilit dosyası değildir. RDAP ve liste güncellemesi için curl gerekir. Python 3.9 artık destek dışı olduğundan bu ortamı yalnızca yerel akademik test için kullanın.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python birlesik_risk.py --test
python tehdit_guncelle.py
python birlesik_risk.py --ornek --rdap-yok
python birlesik_risk.py --ornek
```
Windows'ta sanal ortamı `.venv\Scripts\activate` ile etkinleştirin; curl erişimini kontrol edin. Canlı liste dosyası lisans ve güncellik nedeniyle pakete eklenmedi. Güncelleme kaynak kullanım koşullarına uygun yapılmalı. Liste yoksa veya eskiyse düşük skor belirsiz olur. Liste yaşının indirme zamanı olduğunu, kaynak verinin yaşını garanti etmediğini unutmayın.

## Backend bağlantısı
```python
from entegrasyon import QuishingAnalyzer
analyzer = QuishingAnalyzer()  # sunucu başlangıcında bir kez
result = analyzer.analyze('https://example.com/', use_rdap=False)
```
QR okuyucu sonucu URL metni olarak backend'e aktarır; URL otomatik açılmaz. RDAP isteğe bağlıdır, yalnız kayıtlı alan adı kayıt hizmetlerine sorgu yapar. Ağ gecikmesi için ayrı iş parçacığı/istek süresi sınırı kullanın. URL sorgu parametrelerinde özel bilgiler bulunabileceğinden ham URL'leri loglamayın. API sunucusu bu pakette yoktur; mevcut backend'e adaptörü bağlayın. `dusuk_risk` güvenli demek değildir; `belirsiz` ve `yuksek_risk` uyarı gösterir; `gecersiz` reddedilir. Skor kalibre edilmiş olasılık değildir. Tehdit eşleşmesi kesin URL metni üzerinden yapılır; eşleşme yokluğu güvenlik kanıtı değildir.

## Doğrulama ve sınırlamalar
- 41.849 eğitim kaydı, 1 elenen kayıt; eğitim CSV hash'i arşivdeki model bilgisiyle eşleşti.
- 10 karar kuralı testi geçti. Model scikit-learn 1.8.0 ortamında yüklenemedi; yeni adaptörle uçtan uca test 1.6.1 ortamında yapılmalı.
- Önceki harici test: PhreshPhish oltalama 418/453 yüksek risk (%92,27), normal 77/540 yüksek risk (%14,26), sitemap adayları 228/2414 yüksek risk (%9,44). Geçici normal etiketler kesin doğrulanmış değildir. Bu test RDAP'lı nihai birleşik performansı ölçmez. Eşik hedefleri sağlanmadı.
- Skechers örneğinde yanlış alarm riski sürüyor. Yeni bağımsız güncel oltalama testi ve fiziksel QR testleri eksik.
- RDAP alan adı yaşını verir; alt hesap yaşını veya güvenliği kanıtlamaz. RDAP yokluğu tek başına risk sayılmaz.
- Liste güncellemesinde iki dosya ayrı ayrı atomik yazılıyor; eşzamanlı güncellemeyi ve okumayı üretim kullanımında ayrıca güvenceye alın. Mevcut okuyucu kayıt sayısını kontrol ediyor fakat içerik hash'ini doğrulamıyor. Liste güncellemesini tek süreçte, trafik dışında gerçekleştirin.

## Fiziksel QR kabul testi
Önceki sorunlu QR'ları yeniden okutun. Gerçek ürün, ülke, kampanya ve sorgulu normal bağlantıları ayrı test edin. Bilinen oltalama URL'lerini yalnız metin olarak, ziyaret etmeden test edin. Her satırda kaynak, beklenen etiket, sonuç, skor, liste/RDAP durumu ve tarih tutun. Belirsiz sonuçları doğru tespit saymayın. Sonuçları test_ozeti.csv ile karıştırmadan ayrı raporlayın. Uygulamayı güvenlik garantisi olarak yayınlamayın.
