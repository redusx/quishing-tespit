"""Offline Student 3 adapter. No redirects, DNS, or URL logging."""
from functools import lru_cache
import json,sys
from risk import predict,verified_model,parts

@lru_cache(maxsize=1)
def load_model():
    return verified_model()

def degerlendir(url):
    unavailable=dict(etiket=None,model_skoru=None,esik=None,deployment_ready=False)
    try:
        parts(url)
    except (ValueError,UnicodeError):
        return dict(unavailable,durum='invalid',sonuc='Geçersiz URL')
    try:
        r=predict(url,load_model())
        if r['decision'] not in ('alert','below_threshold'):
            raise ValueError('Beklenmeyen karar')
        alarm=r['decision']=='alert'
        return dict(etiket=int(alarm),model_skoru=r['score'],esik=r['threshold'],
                    durum=r['decision'],deployment_ready=False,
                    sonuc='Oltalama şüphesi' if alarm else 'Eşik altında, güvenlik doğrulanmadı')
    except Exception:
        return dict(unavailable,durum='unavailable',sonuc='Analiz yapılamadı')

def tahmin_et(url):
    r=degerlendir(url)
    if r['durum']=='invalid':raise ValueError(r['sonuc'])
    if r['durum']=='unavailable':raise RuntimeError(r['sonuc'])
    return r

if __name__=='__main__':
    r=degerlendir(sys.argv[1] if len(sys.argv)==2 else None)
    print(json.dumps(r,ensure_ascii=False,allow_nan=False))
    sys.exit({'invalid':2,'unavailable':3}.get(r['durum'],0))
