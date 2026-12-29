
import sys
from pathlib import Path

PROJE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJE))

from src.qr.qr_coz import qr_analiz_et

KLASOR = PROJE / "tests" / "qr_ornekleri"

dosyalar = [
    "normal_url.png",
    "wifi.png",
    "normal_metin.png"
]

print("\n--- QR GÖRÜNTÜ TESTLERİ ---")

for dosya in dosyalar:
    yol = KLASOR / dosya

    print(f"\nTest: {dosya}")

    try:
        sonuc = qr_analiz_et(yol)

        print("Başarılı:", sonuc["basarili"])
        print("Kullanılan yöntem:", sonuc["yontem"])
        print("QR sayısı:", sonuc["qr_sayisi"])

        for kayit in sonuc["sonuclar"]:
            print("İçerik türü:", kayit["icerik_turu"])
            print("İçerik:", kayit["icerik"])
            print(
                "URL analizine gönderilecek:",
                kayit["url_analizine_gonder"]
            )

    except Exception as hata:
        print("HATA:", hata)
