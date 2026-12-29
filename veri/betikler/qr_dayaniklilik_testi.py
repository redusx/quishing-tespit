
from pathlib import Path
import cv2
import numpy as np
import pandas as pd

import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.qr.qr_coz import qr_coz


# Proje yolları
PROJE = Path(__file__).resolve().parents[1]
ORNEK_KLASORU = PROJE / "tests" / "qr_ornekleri"
VERI_KLASORU = PROJE / "data" / "processed"
GECICI_KLASOR = VERI_KLASORU / "qr_test_gecici"

CIKTI = VERI_KLASORU / "qr_dayaniklilik_sonuclari.csv"


def sonuc_listesi(sonuc):
    if sonuc is None:
        return []

    if isinstance(sonuc, tuple):
        sonuc = sonuc[0]

    if isinstance(sonuc, str):
        return [sonuc]

    return list(sonuc)


def goruntu_olustur(goruntu, tur):
    h, w = goruntu.shape[:2]

    if tur == "Orijinal":
        return goruntu.copy()

    elif tur == "Bulanık":
        return cv2.GaussianBlur(goruntu, (5, 5), 1.5)

    elif tur == "Düşük çözünürlük":
        kucuk = cv2.resize(
            goruntu,
            (max(1, w // 4), max(1, h // 4))
        )

        return cv2.resize(
            kucuk,
            (w, h),
            interpolation=cv2.INTER_LINEAR
        )

    elif tur == "Eğik":
        kenarlikli = cv2.copyMakeBorder(
            goruntu,
            60, 60, 60, 60,
            cv2.BORDER_CONSTANT,
            value=(255, 255, 255)
        )

        kh, kw = kenarlikli.shape[:2]
        merkez = (kw // 2, kh // 2)

        matris = cv2.getRotationMatrix2D(
            merkez,
            12,
            1.0
        )

        return cv2.warpAffine(
            kenarlikli,
            matris,
            (kw, kh),
            borderValue=(255, 255, 255)
        )

    elif tur == "Perspektif":
        kaynak = np.float32([
            [0, 0],
            [w - 1, 0],
            [0, h - 1],
            [w - 1, h - 1]
        ])

        hedef = np.float32([
            [w * 0.08, h * 0.04],
            [w * 0.92, 0],
            [0, h * 0.94],
            [w * 0.88, h * 0.88]
        ])

        matris = cv2.getPerspectiveTransform(
            kaynak,
            hedef
        )

        return cv2.warpPerspective(
            goruntu,
            matris,
            (w, h),
            borderValue=(255, 255, 255)
        )

    return goruntu.copy()


def main():

    ORNEK_KLASORU.mkdir(parents=True, exist_ok=True)
    VERI_KLASORU.mkdir(parents=True, exist_ok=True)
    GECICI_KLASOR.mkdir(parents=True, exist_ok=True)

    goruntuler = [
        "normal_url.png",
        "wifi.png",
        "normal_metin.png"
    ]

    donusumler = [
        "Orijinal",
        "Bulanık",
        "Düşük çözünürlük",
        "Eğik",
        "Perspektif"
    ]

    tur_kodlari = {
        "Orijinal": "original",
        "Bulanık": "blur",
        "Düşük çözünürlük": "low_resolution",
        "Eğik": "tilt",
        "Perspektif": "perspective"
    }

    rapor = []

    try:

        for dosya_adi in goruntuler:

            kaynak_yolu = ORNEK_KLASORU / dosya_adi

            if not kaynak_yolu.exists():
                print("Görsel bulunamadı:", dosya_adi)
                continue

            goruntu = cv2.imread(str(kaynak_yolu))

            if goruntu is None:
                print("Görsel okunamadı:", dosya_adi)
                continue

            beklenen = set(
                sonuc_listesi(
                    qr_coz(str(kaynak_yolu))
                )
            )

            print("\nTest edilen görsel:", dosya_adi)

            for tur in donusumler:

                yeni_goruntu = goruntu_olustur(
                    goruntu,
                    tur
                )

                dosya_kodu = tur_kodlari[tur]

                gecici_yol = (
                    GECICI_KLASOR /
                    f"{Path(dosya_adi).stem}_{dosya_kodu}.png"
                )

                yazildi = cv2.imwrite(
                    str(gecici_yol),
                    yeni_goruntu
                )

                if not yazildi or not gecici_yol.exists():
                    print("Görsel kaydedilemedi:", dosya_kodu)

                    rapor.append({
                        "gorsel": dosya_adi,
                        "test_turu": tur,
                        "qr_baslangicta_cozuldu": bool(beklenen),
                        "cozme_basarili": False,
                        "test_durumu": "Görsel kaydedilemedi",
                        "beklenen_icerik_sayisi": len(beklenen),
                        "bulunan_icerik_sayisi": 0
                    })

                    continue

                try:
                    bulunan = set(
                        sonuc_listesi(
                            qr_coz(str(gecici_yol))
                        )
                    )

                    basarili = (
                        bool(beklenen)
                        and bool(beklenen & bulunan)
                    )

                    durum = "Başarılı" if basarili else "Çözülemedi"

                except Exception as hata:
                    bulunan = set()
                    basarili = False
                    durum = f"Hata: {type(hata).__name__}"

                rapor.append({
                    "gorsel": dosya_adi,
                    "test_turu": tur,
                    "qr_baslangicta_cozuldu": bool(beklenen),
                    "cozme_basarili": basarili,
                    "test_durumu": durum,
                    "beklenen_icerik_sayisi": len(beklenen),
                    "bulunan_icerik_sayisi": len(bulunan)
                })

                print(tur, ":", durum)

        if not rapor:
            print("Test edilecek QR görseli bulunamadı.")
            return

        df = pd.DataFrame(rapor)

        df.to_csv(
            CIKTI,
            index=False,
            encoding="utf-8-sig"
        )

        print("\nQR DAYANIKLILIK TESTİ TAMAMLANDI")

        print("\nAyrıntılı sonuçlar:")
        print(
            df[
                ["gorsel", "test_turu", "test_durumu"]
            ].to_string(index=False)
        )

        print("\nTest türüne göre başarı:")

        print(
            df.groupby("test_turu")["cozme_basarili"]
            .agg(["sum", "count", "mean"])
            .to_string()
        )

        print("\nToplam test:", len(df))
        print("Başarılı test:", int(df["cozme_basarili"].sum()))

        print("\nRapor dosyası:")
        print(CIKTI)

    finally:

        # Yalnızca bu testin oluşturduğu PNG dosyalarını temizle
        if GECICI_KLASOR.exists():

            for dosya in GECICI_KLASOR.glob("*.png"):
                dosya.unlink()

            try:
                GECICI_KLASOR.rmdir()
            except OSError:
                pass


if __name__ == "__main__":
    main()
