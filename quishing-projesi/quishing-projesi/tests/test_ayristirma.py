import sys
from pathlib import Path

import pytest

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "src" / "url"))
sys.path.insert(0, str(KOK / "src" / "qr"))

from url_ayristir import url_ayristir  # noqa: E402
from qr_coz import icerik_turu, qr_coz  # noqa: E402


def test_ornek_url():
    p = url_ayristir("https://giris.ornekbank-dogrula.xyz/hesap.php?id=8f3a")
    assert p["protokol"] == "https"
    assert p["alt_alan"] == "giris"
    assert p["alan_adi"] == "ornekbank-dogrula"
    assert p["uzanti"] == "xyz"
    assert p["kayitli_alan_adi"] == "ornekbank-dogrula.xyz"
    assert p["yol"] == "/hesap.php"
    assert p["sorgu"] == "id=8f3a"


def test_com_tr_ve_semasiz():
    p = url_ayristir("  WWW.OrnekBank.com.tr/giris ")
    assert p["protokol"] == "http"
    assert p["kayitli_alan_adi"] == "ornekbank.com.tr"
    assert p["uzanti"] == "com.tr"


def test_etkisizlestirilmis():
    p = url_ayristir("hxxps://edevlet-iade[.]xyz/basvuru")
    assert p["protokol"] == "https"
    assert p["kayitli_alan_adi"] == "edevlet-iade.xyz"


def test_ip_ve_punycode():
    assert url_ayristir("http://192.168.1.5/login")["ip_mi"] is True
    p = url_ayristir("http://xn--gvenli-v2a.com/")
    assert p["punycode_mi"] is True


def test_bos_url():
    with pytest.raises(ValueError):
        url_ayristir("   ")


@pytest.mark.parametrize("metin,beklenen", [
    ("https://ornek.com", "url"),
    ("www.ornek.com.tr/menu", "url"),
    ("WIFI:S:Ag;T:WPA;P:sifre;;", "wifi"),
    ("SMSTO:5551234:merhaba", "sms"),
    ("tel:+905551234567", "telefon"),
    ("mailto:a@b.com", "eposta"),
    ("BEGIN:VCARD\nVERSION:3.0", "vcard"),
    ("bitcoin:bc1qxyz", "kripto"),
    ("sadece bir yazi", "metin"),
])
def test_icerik_turu(metin, beklenen):
    assert icerik_turu(metin) == beklenen


def test_qr_gidis_donus(tmp_path):
    qrcode = pytest.importorskip("qrcode")
    adres = "https://www.ornekbank.com.tr/giris?x=1"
    yol = tmp_path / "qr.png"
    qrcode.make(adres).save(yol)
    assert qr_coz(yol) == [adres]


def test_qr_yok(tmp_path):
    np = pytest.importorskip("numpy")
    cv2 = pytest.importorskip("cv2")
    yol = tmp_path / "bos.png"
    cv2.imwrite(str(yol), np.full((200, 200, 3), 255, dtype=np.uint8))
    assert qr_coz(yol) == []
