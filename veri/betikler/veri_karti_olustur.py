
from pathlib import Path
from datetime import date
import pandas as pd

PROJE = Path(__file__).resolve().parents[1]
VERI = PROJE / "data" / "processed"

ANA_VERI = VERI / "ana_veri_seti.csv"
EGITIM = VERI / "egitim_verisi.csv"
TEST = VERI / "test_verisi.csv"
QR_TEST = VERI / "qr_dayaniklilik_sonuclari.csv"

CIKTI = VERI / "veri_karti.md"


def csv_oku(dosya):
    if not dosya.exists():
        raise FileNotFoundError(f"Dosya bulunamadı: {dosya}")
    return pd.read_csv(dosya, low_memory=False)


def main():
    ana = csv_oku(ANA_VERI)
    egitim = csv_oku(EGITIM)
    test = csv_oku(TEST)
    qr = csv_oku(QR_TEST)

    egitim_alanlari = set(egitim["kayitli_alan_adi"].dropna())
    test_alanlari = set(test["kayitli_alan_adi"].dropna())
    ortak_alan = egitim_alanlari & test_alanlari

    etiketler = ana["etiket"].value_counts().sort_index()
    kaynaklar = ana["kaynak"].value_counts()

    qr_basarili = int(qr["cozme_basarili"].sum())
    qr_toplam = len(qr)

    metin = f"""# Quishing Projesi - Veri Kartı

**Hazırlanma tarihi:** {date.today().isoformat()}

## 1. Proje

QR Kod Tabanlı Kimlik Avı (Quishing) Saldırılarının
Makine Öğrenmesi ile Tespiti.

Bu veri seti, URL tabanlı güvenlik analizi ve
makine öğrenmesi çalışmalarında kullanılmak üzere hazırlanmıştır.

## 2. Veri setinin kapsamı

- Toplam kayıt: {len(ana)}
- Normal etiketi (0): {int(etiketler.get(0, 0))}
- Oltalama etiketi (1): {int(etiketler.get(1, 0))}

### Veri kaynakları

{chr(10).join(f"- {kaynak}: {sayi} kayıt" for kaynak, sayi in kaynaklar.items())}

Ana veri seti LegitPhish ve OpenPhish kayıtlarından oluşturulmuştur.

USOM kayıtları doğrulanmamış oldukları için ana veri setine
dahil edilmemiştir. Tranco kayıtları da doğrulanmış normal
kayıtlar olmadıkları için ana veri setine eklenmemiştir.

## 3. Etiket açıklamaları

- 0: Normal
- 1: Oltalama

LegitPhish kaynak etiketleri proje etiketlerine dönüştürülmüştür.
OpenPhish kayıtları oltalama etiketiyle eklenmiştir.

Kaynak etiketlerinin kullanılması, her URL'nin bağımsız olarak
manuel doğrulandığı anlamına gelmez. Kaynakların etiketleme
yöntemleri ve kapsamları dikkate alınmalıdır.

## 4. Eğitim ve test bölmesi

- Eğitim kayıt sayısı: {len(egitim)}
- Test kayıt sayısı: {len(test)}
- Eğitim alan adı sayısı: {len(egitim_alanlari)}
- Test alan adı sayısı: {len(test_alanlari)}
- İki kümede ortak alan adı: {len(ortak_alan)}

Veri, kayıtlı alan adına göre gruplandırılarak ayrılmıştır.
Aynı kayıtlı alan adının eğitim ve test kümelerinde bulunması
engellenmiştir.

Bölme yöntemi GroupShuffleSplit, rastgelelik değeri 42,
hedef test oranı %20'dir. Grup bazlı bölme nedeniyle gerçek
oran tam olarak %80/%20 olmayabilir.

## 5. Veri özellikleri

Veri setinde bulunan başlıca özellikler:

- URL
- Protokol
- Alt alan adı
- Alan adı ve uzantı
- Kayıtlı alan adı
- URL yolu ve sorgu parametreleri
- Port
- IP adresi kullanımı
- Punycode bilgisi
- URL uzunluğu
- Nokta sayısı
- HTTPS bilgisi
- URL entropisi
- Token sayısı
- Alt alan adı sayısı
- Sorgu parametresi sayısı
- Şüpheli dosya uzantısı
- Sayısal karakter oranı

## 6. QR çözümleme ve dayanıklılık testi

Üç örnek QR görseli kullanılmıştır:

- Normal URL
- Wi-Fi bilgisi
- Normal metin

Beş görüntü koşulu denenmiştir:

- Orijinal
- Bulanık
- Düşük çözünürlük
- Eğik
- Perspektif

Toplam test: {qr_toplam}
Başarılı test: {qr_basarili}
Örnek testlerde başarı oranı: {qr_basarili / qr_toplam * 100 if qr_toplam else 0:.2f}%

Bu sonuç yalnızca kullanılan üç örnek görsel ve sentetik
bozulmalar için geçerlidir. Gerçek kamera koşullarındaki
genel performansı temsil etmez.

## 7. Sınırlılıklar

- Kaynak veri setlerinin etiketleme yöntemleri farklı olabilir.
- Etiketler bağımsız manuel doğrulama ile bütünüyle teyit edilmemiştir.
- OpenPhish kayıt sayısı diğer kaynağa göre düşüktür.
- Tranco adayları doğrulanmış normal veri olarak kullanılmamıştır.
- USOM kayıtları ayrı inceleme havuzunda tutulmaktadır.
- Sentetik QR testleri gerçek kamera performansını kanıtlamaz.
- Veri setindeki dağılım, gerçek dünyadaki saldırı dağılımını
  doğrudan temsil etmeyebilir.

## 8. Kullanım amacı

Bu veri seti akademik proje kapsamında URL özelliklerinin
incelenmesi, veri hazırlama ve makine öğrenmesi çalışmalarına
altyapı sağlamak amacıyla hazırlanmıştır.

## 9. İlgili dosyalar

- ana_veri_seti.csv
- egitim_verisi.csv
- test_verisi.csv
- alan_adi_cakisma_raporu.csv
- etiket_denetim_200.csv
- turkiye_test_adaylari.csv
- qr_dayaniklilik_sonuclari.csv
"""

    CIKTI.write_text(metin, encoding="utf-8")

    print("VERİ KARTI OLUŞTURULDU")
    print("Toplam veri:", len(ana))
    print("Eğitim:", len(egitim))
    print("Test:", len(test))
    print("Ortak alan adı:", len(ortak_alan))
    print("QR testi:", qr_basarili, "/", qr_toplam)
    print("Dosya:", CIKTI)


if __name__ == "__main__":
    main()
