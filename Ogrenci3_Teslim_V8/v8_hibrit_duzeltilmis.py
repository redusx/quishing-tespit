from pathlib import Path
from urllib.parse import urlsplit
import argparse, hashlib, json, sys
import pandas as pd
import numpy as np
import sklearn, joblib
from sklearn.compose import ColumnTransformer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'sonuclar'/'v8_hibrit'
LO,HI=.20,.35

def parse(url):
    if not isinstance(url,str) or not url or len(url)>16384 or any(c.isspace() or ord(c)<32 for c in url): raise ValueError('Gecersiz URL')
    p=urlsplit(url)
    if p.scheme.lower() not in ('http','https') or not p.hostname or '\\' in url: raise ValueError('HTTP(S) URL gerekli')
    _=p.port
    return p

def text_inputs(urls):
    parts=[parse(u) for u in urls]
    return pd.DataFrame({'host_text':[(p.hostname or '').lower() for p in parts], 'route_text':[(p.path+'?'+p.query if p.query else p.path)[:4096] or '/' for p in parts]})

def vectorizer():
    return TfidfVectorizer(analyzer='char',ngram_range=(2,5),min_df=3,max_features=40000,sublinear_tf=True,dtype=np.float64)

def build():
    return Pipeline([('features',ColumnTransformer([('host',vectorizer(),'host_text'),('route',vectorizer(),'route_text')],sparse_threshold=1.0)),('model',LogisticRegression(C=2,max_iter=1500,solver='liblinear',random_state=42))])

def train():
    p=ROOT/'sonuclar/v7_veri/v7_gelistirme_verisi.csv'
    if not p.exists(): p=ROOT/'v7_gelistirme_verisi.csv'
    d=pd.read_csv(p); y=d.y.to_numpy(); assert set(y)=={0,1} and not d.url.duplicated().any()
    valid=[]; errors=[]
    for i,u in enumerate(d.url):
        try: parse(u); valid.append(True)
        except ValueError as exc: valid.append(False); errors.append({'satir':i+2,'etiket':int(d.y.iloc[i]),'neden':str(exc)})
    OUT.mkdir(parents=True,exist_ok=True)
    pd.DataFrame(errors,columns=['satir','etiket','neden']).to_csv(OUT/'elenen_kayitlar.csv',index=False)
    d=d.loc[valid].reset_index(drop=True); y=d.y.to_numpy()
    if set(y)!={0,1}: raise ValueError('Iki sinif da gerekli')
    print(f'Egitim: {len(d)} kayit; elenen: {len(errors)}',flush=True)
    w=np.where(d.gecici.astype(str).str.lower().eq('true'),.5,1.)
    for c in (0,1):
        mask=y==c; w[mask]*=len(d)/(2*w[mask].sum())
    m=build(); m.fit(text_inputs(d.url),y,model__sample_weight=w)
    OUT.mkdir(parents=True,exist_ok=True); joblib.dump(m,OUT/'v8_metin.joblib',compress=3)
    info={'records':len(d),'excluded_records':len(errors),'low_threshold':LO,'high_threshold':HI,'sklearn':sklearn.__version__,'python':sys.version.split()[0],'training_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'deployment_ready':False,'score_calibrated':False}
    (OUT/'model_bilgi.json').write_text(json.dumps(info,indent=2)); print(json.dumps(info,indent=2))

def load_feed(path):
    if path is None: return None
    lines=Path(path).read_text(encoding='utf-8-sig').splitlines(); result=set()
    for line in lines:
        u=line.strip()
        if not u or u.startswith('#'): continue
        try: parse(u)
        except ValueError: continue
        result.add(u)
    if not result: raise ValueError('Tehdit listesi bos')
    return result

def assess(model,url,feed=None):
    try: x=text_inputs([url])
    except ValueError: return {'karar':'gecersiz','skor':None,'tehdit':'kontrol_edilmedi','gerekce':'Gecerli HTTP(S) URL degil'}
    score=float(model.predict_proba(x)[0,list(model.classes_).index(1)])
    hit=feed is not None and url in feed
    status='yuksek_risk' if hit or score>=HI else 'belirsiz' if score>=LO else 'dusuk_risk'
    return {'karar':status,'skor':score,'tehdit':'eslesme' if hit else 'eslesme_yok' if feed is not None else 'kontrol_edilmedi','gerekce':'Yerel tehdit listesinde tam URL eslesmesi' if hit else 'TF-IDF model skoru; guvenlik garantisi degil'}

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--egit',action='store_true'); ap.add_argument('--url'); ap.add_argument('--feed'); ap.add_argument('--ornek',action='store_true'); a=ap.parse_args()
    if a.egit: train()
    if a.url or a.ornek:
        m=joblib.load(OUT/'v8_metin.joblib'); feed=load_feed(a.feed)
        urls=[a.url] if a.url else ['https://www.nike.com/','https://www.nike.com/tr/','https://www.adidas.com.tr/tr','https://www.skechers.com/?utm_source=qr','https://example.com/','not-a-url']
        for u in urls: print(json.dumps({'url':u,**assess(m,u,feed)},ensure_ascii=False))
    if not (a.egit or a.url or a.ornek): ap.print_help()
if __name__=='__main__': main()
