
from pathlib import Path
import qrcode

PROJE = Path(__file__).resolve().parents[1]
KLASOR = PROJE / "tests" / "qr_ornekleri"
KLASOR.mkdir(parents=True, exist_ok=True)

testler = {
    "normal_url.png": "https://www.google.com",
    "wifi.png": "WIFI:T:WPA;S:TestAg;P:Test123456;;",
    "normal_metin.png": "Bu bir QR kod testidir."
}

for dosya_adi, icerik in testler.items():
    qr = qrcode.make(icerik)
    qr.save(KLASOR / dosya_adi)
    print(f"Oluşturuldu: {dosya_adi}")

print("\nToplam test görüntüsü:", len(testler))
