
"""QR kod çözme ve içerik türü belirleme modülü (Öğrenci 1)."""

import re
from pathlib import Path

import cv2
import numpy as np


def _oku_goruntu(yol):
    """Görüntüyü Türkçe karakter içeren dosya yollarında da okur."""
    yol = Path(yol)

    if not yol.exists():
        raise FileNotFoundError(f"Görüntü dosyası bulunamadı: {yol}")

    veri = np.fromfile(str(yol), dtype=np.uint8)
    img = cv2.imdecode(veri, cv2.IMREAD_COLOR)

    if img is None:
        raise ValueError(f"Görüntü okunamadı: {yol}")

    return img


def _zxing(img):
    import zxingcpp

    return [
        r.text
        for r in zxingcpp.read_barcodes(img)
        if "QRCode" in str(r.format)
    ]


def _opencv(img):
    det = cv2.QRCodeDetector()

    ok, metinler, _, _ = det.detectAndDecodeMulti(img)

    if ok and metinler is not None:
        return [m for m in metinler if m]

    # Tek QR kodu için ikinci deneme
    metin, _, _ = det.detectAndDecode(img)

    return [metin] if metin else []


def _wechat(img):
    det = cv2.wechat_qrcode_WeChatQRCode()

    metinler, _ = det.detectAndDecode(img)

    return [m for m in metinler if m]


def _on_isleme(img):
    """QR görüntüsünü okumayı kolaylaştırmak için ön işler."""
    gri = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    buyuk = cv2.resize(
        gri,
        None,
        fx=2,
        fy=2,
        interpolation=cv2.INTER_CUBIC
    )

    esik = cv2.adaptiveThreshold(
        buyuk,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        31,
        5
    )

    return [
        cv2.cvtColor(buyuk, cv2.COLOR_GRAY2BGR),
        cv2.cvtColor(esik, cv2.COLOR_GRAY2BGR)
    ]


def qr_coz(goruntu_yolu, yontem_bilgisi=False):
    """
    Görüntüdeki QR kodlarının içeriklerini çözer.

    yontem_bilgisi=False:
        İçerik listesini döndürür.

    yontem_bilgisi=True:
        (içerik listesi, kullanılan yöntem) döndürür.
    """

    img = _oku_goruntu(goruntu_yolu)

    adaylar = [img] + _on_isleme(img)

    yontemler = [
        ("zxing", _zxing),
        ("opencv", _opencv),
        ("wechat", _wechat)
    ]

    for gorsel_no, gorsel in enumerate(adaylar):
        for ad, fonksiyon in yontemler:

            try:
                sonuc = fonksiyon(gorsel)

            except Exception:
                continue

            if sonuc:
                tekil = list(dict.fromkeys(sonuc))

                yontem = ad

                if gorsel_no:
                    yontem += "+onisleme"

                if yontem_bilgisi:
                    return tekil, yontem

                return tekil

    if yontem_bilgisi:
        return [], None

    return []


_URL_RE = re.compile(
    r"^(https?://|hxxps?://|www\.)",
    re.I
)

_ALAN_RE = re.compile(
    r"^[a-z0-9\-]+(\.[a-z0-9\-]+)+(/.*)?$",
    re.I
)


def icerik_turu(metin: str) -> str:
    """QR içeriğinin türünü belirler."""

    m = (metin or "").strip()
    alt = m.lower()

    if _URL_RE.match(m):
        return "url"

    if alt.startswith("wifi:"):
        return "wifi"

    if alt.startswith(("smsto:", "sms:", "mms:", "mmsto:")):
        return "sms"

    if alt.startswith("tel:"):
        return "telefon"

    if alt.startswith(("mailto:", "matmsg:")):
        return "eposta"

    if alt.startswith(("begin:vcard", "mecard:")):
        return "vcard"

    if alt.startswith((
        "bitcoin:",
        "ethereum:",
        "litecoin:",
        "monero:"
    )):
        return "kripto"

    if (
        alt.startswith(("upi:", "bank://", "epc"))
        or re.match(r"^bcd\n", alt)
    ):
        return "odeme"

    if "://" not in m and _ALAN_RE.match(m):
        return "url"

    return "metin"


def qr_analiz_et(goruntu_yolu):
    """
    QR kodunu çözer ve her içeriğin türünü belirler.

    URL içerikleri ayrıca işaretlenir.
    URL'ler otomatik olarak ziyaret edilmez.
    """

    icerikler, yontem = qr_coz(
        goruntu_yolu,
        yontem_bilgisi=True
    )

    sonuclar = []

    for icerik in icerikler:
        tur = icerik_turu(icerik)

        sonuclar.append({
            "icerik": icerik,
            "icerik_turu": tur,
            "url_analizine_gonder": tur == "url"
        })

    return {
        "basarili": bool(icerikler),
        "yontem": yontem,
        "qr_sayisi": len(sonuclar),
        "sonuclar": sonuclar
    }
