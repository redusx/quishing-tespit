from pathlib import Path

import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.qr.qr_coz import qr_analiz_et
from src.url.url_ayristir import url_ayristir


PROJE_KLASORU = Path(__file__).resolve().parents[1]
TEST_KLASORU = PROJE_KLASORU / "tests" / "qr_ornekleri"

TEST_GORSELLERI = [
    "normal_url.png",
    "wifi.png",
    "normal_metin.png",
]


def entegrasyon_testi():
    for dosya_adi in TEST_GORSELLERI:
        goruntu_yolu = TEST_KLASORU / dosya_adi

        print("\n" + "=" * 55)
        print(f"Test edilen görüntü: {dosya_adi}")
        print("=" * 55)

        try:
            sonuc = qr_analiz_et(str(goruntu_yolu))

            print(f"QR çözümleme başarılı: {sonuc['basarili']}")

            if not sonuc["basarili"]:
                print("QR kod çözümlenemedi.")
                continue

            for qr in sonuc["sonuclar"]:
                print(f"\nİçerik türü: {qr['icerik_turu']}")
                print(f"QR içeriği: {qr['icerik']}")

                if qr["url_analizine_gonder"]:
                    print("\nURL ayrıştırma başlatılıyor...")

                    url_sonuc = url_ayristir(qr["icerik"])

                    print(f"Protokol: {url_sonuc['protokol']}")
                    print(f"Alan adı: {url_sonuc['alan_adi']}")
                    print(f"Uzantı: {url_sonuc['uzanti']}")
                    print(f"Kayıtlı alan adı: {url_sonuc['kayitli_alan_adi']}")
                    print(f"Yol: {url_sonuc['yol']}")
                    print(f"Sorgu: {url_sonuc['sorgu']}")
                else:
                    print("URL ayrıştırmaya gönderilmedi.")

        except Exception as hata:
            print(f"Test sırasında hata oluştu: {hata}")


if __name__ == "__main__":
    entegrasyon_testi()