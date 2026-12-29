"""Local image bytes only, without network requests or raw URL logging."""
import io
from PIL import Image
import zxingcpp
from tahmin import degerlendir

def decode_qr(blob):
    if not isinstance(blob,bytes) or not (0<len(blob)<=8*1024*1024):
        raise ValueError('image')
    with Image.open(io.BytesIO(blob),formats=['PNG','JPEG']) as im:
        if im.width*im.height>12000000 or getattr(im,'n_frames',1)!=1:
            raise ValueError('size')
        return [c.text for c in zxingcpp.read_barcodes(im.convert('L'),formats=zxingcpp.BarcodeFormat.QRCode)]

def qr_degerlendir(blob):
    try:
        codes=decode_qr(blob)
        if len(codes)!=1:raise ValueError('count')
    except Exception:
        return dict(durum='unreadable',sonuc='Tek bir QR kod okunamadı',
                    etiket=None,esik=None,model_skoru=None,deployment_ready=False)
    return degerlendir(codes[0])
