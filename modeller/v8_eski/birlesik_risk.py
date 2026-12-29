"""V8 prototype decision layer. No visits to submitted URLs."""
import argparse, json, math
from datetime import datetime, timezone
from pathlib import Path

ROOT=Path(__file__).resolve().parent
FEED=ROOT/'sonuclar/tehdit_listesi/guncel_feed.txt'


def decide(base, rdap, feed_status):
    score=base.get('skor')
    if base.get('karar')=='gecersiz':
        return 'gecersiz', ['Gecerli HTTP(S) URL degil']
    if base.get('tehdit')=='eslesme':
        return 'yuksek_risk', ['Tehdit listesinde tam eslesme; liste durumu: '+feed_status]
    if score is None or not math.isfinite(score) or not 0<=score<=1:
        return 'belirsiz', ['Model skoru alinamadi']
    reasons=['TF-IDF model skoru; kalibre edilmis olasilik degil']
    if score>=.35: return 'yuksek_risk', reasons
    if score>=.20: return 'belirsiz', reasons
    if feed_status!='guncel_indirme':
        return 'belirsiz', reasons+['Guncel tehdit kontrolu mevcut degil']
    age=rdap.get('yas_gun')
    if rdap.get('rdap_durum')=='basarili' and isinstance(age,(int,float)) and 0<=age<30:
        return 'belirsiz', reasons+['Alan adi 30 gunden yeni; deneysel ek uyari']
    return 'dusuk_risk', reasons+['Guvenlik garantisi degil; RDAP yoklugu tek basina risk kaniti degil']


def read_feed(v8):
    try: feed=v8.load_feed(FEED)
    except (OSError,ValueError): return None,'liste_yok'
    try:
        meta=json.loads(FEED.with_name('guncelleme_bilgi.json').read_text())
        age=(datetime.now(timezone.utc)-datetime.fromisoformat(meta['downloaded_at_utc'])).total_seconds()/3600
        if meta['count']!=len(feed): return feed,'metadata_uyusmazligi'
        return feed,'guncel_indirme' if 0<=age<=24 else 'eski_indirme'
    except (OSError,ValueError,KeyError,TypeError): return feed,'tarih_bilinmiyor'


def selftest():
    def check(score,expected,hit=False,age=None,status='guncel_indirme'):
        base={'karar':'dusuk_risk','skor':score,'tehdit':'eslesme' if hit else 'eslesme_yok'}
        rdap={'rdap_durum':'basarili' if age is not None else 'sunucu_yok','yas_gun':age}
        assert decide(base,rdap,status)[0]==expected
    check(.01,'yuksek_risk',True,12000)
    check(.38,'yuksek_risk',False,12000)
    check(.35,'yuksek_risk')
    check(.20,'belirsiz')
    check(.19,'dusuk_risk')
    check(.19,'belirsiz',age=10)
    check(.19,'belirsiz',status='eski_indirme')
    check(.19,'belirsiz',status='liste_yok')
    check(float('nan'),'belirsiz')
    assert decide({'karar':'gecersiz'}, {}, 'liste_yok')[0]=='gecersiz'
    print('10/10 karar kurali testi basarili')


def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--test',action='store_true'); ap.add_argument('--ornek',action='store_true'); ap.add_argument('--url'); ap.add_argument('--rdap-yok',action='store_true'); a=ap.parse_args()
    if a.test: selftest(); return
    if not (a.ornek or a.url): ap.error('--test, --ornek veya --url gerekli')
    import v8_hibrit_duzeltilmis as v8
    import rdap_analizi as r
    import joblib
    model=joblib.load(v8.OUT/'v8_metin.joblib')
    feed,status=read_feed(v8)
    bootstrap=None
    if not a.rdap_yok:
        try: bootstrap=r.fetch(r.IANA)
        except Exception: pass
    urls=[a.url] if a.url else ['https://www.nike.com/tr/','https://www.adidas.com.tr/tr','https://www.skechers.com/?utm_source=qr','https://example.com/','not-a-url']
    rows=[]
    for u in urls:
        base=v8.assess(model,u,feed)
        rdap=r.inspect(u,bootstrap) if bootstrap is not None and base['karar']!='gecersiz' else {'rdap_durum':'kontrol_edilmedi','yas_gun':None}
        decision,reasons=decide(base,rdap,status)
        row={'url':u,'onceki_karar':base['karar'],'karar':decision,'skor':base['skor'],'tehdit':base['tehdit'],'liste_durumu':status,'rdap':rdap,'gerekceler':reasons,'deployment_ready':False}
        rows.append(row); print(json.dumps(row,ensure_ascii=False))
    out=ROOT/'sonuclar/birlesik_risk'; out.mkdir(parents=True,exist_ok=True)
    (out/'ornek_sonuclari.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')

if __name__=='__main__': main()
