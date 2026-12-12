"""Offline research inference. Only load a trusted local artifact."""
from urllib.parse import urlsplit,unquote_plus
import re,math,ipaddress
from collections import Counter
from pathlib import Path
import numpy as np
import joblib

def parts(url):
    if not isinstance(url,str) or len(url)>8192 or re.search(r'[\s\x00-\x1f\x7f\\]',url):
        raise ValueError('invalid URL')
    p=urlsplit(url)
    if p.scheme not in ('http','https') or not p.hostname: raise ValueError('invalid URL')
    h=p.hostname.rstrip('.').encode('idna').decode().lower()
    h=re.sub(r'^(www\.)+','',h)
    try: ipaddress.ip_address(h)
    except ValueError:
        if '.' not in h or not all(re.fullmatch(r'[a-z0-9_-]+',x) for x in h.split('.')):raise ValueError('invalid host')
    q='&'.join(s for s in p.query.split('&') if s and not unquote_plus(s.partition('=')[0]).lower().startswith('utm_'))
    return h,p.path.strip('/'),q,p.fragment,str(p.port or ''),str(int(p.username is not None))

def clean(row):
    h,path,q,f,port,user=row
    q='&'.join(x for x in q.split('&') if not re.fullmatch(r'(campaign|ref)=[a-zA-Z0-9_-]{1,48}',x,re.I))
    return h,path,q,f,port,user

def numeric(row):
    h,path,q,f,port,user=row
    a=[h.count('.'),len(h.split('.')[-1]),int(bool(port)),int(user),path.count('/'),q.count('&'),int('xn--' in h)]
    for s in (h,path,q,f):
        n=max(len(s),1)
        a.extend([math.log1p(len(s)),sum(c.isdigit() for c in s)/n,s.count('-'),s.count('%'),
                  sum(not c.isalnum() for c in s)/n,-sum(v/n*math.log2(v/n) for v in Counter(s).values())])
    for s in (h.split('.')[-2] if '.' in h else h,path,q):
        a.extend([len(re.findall(r'[a-zA-Z]+',s)),sum(c.isupper() for c in s),
                  max(map(len,re.findall(r'[a-zA-Z]+',s)),default=0),
                  max(map(len,re.findall(r'[0-9]+',s)),default=0),
                  len(set(s)),s.count('_'),s.count('.'),s.count('=')])
    return a

def encode(r):
    host,path,q,frag,port,user=r
    raw='^'+host+' /'+path+' ?'+q+' #'+frag+' :'+port+' @'+user
    shape=re.sub('[a-z]','a',re.sub('[A-Z]','A',re.sub('[0-9]','0',raw)))
    return raw+' | '+shape+' | '+re.sub(r'(.)\1{2,}',r'\1\1',shape)

def matrix(rows):
    rows=[clean(r) for r in rows]
    return np.array([numeric(r) for r in rows]),[encode(r) for r in rows]

def raw(bundle,rows):
    x,t=matrix(rows)
    from scipy.special import expit
    return np.mean([expit(m.decision_function(t)) for m in bundle['models'].values()],axis=0)

def logit(s):
    s=np.clip(s,1e-6,1-1e-6)
    return np.log(s/(1-s)).reshape(-1,1)

def score(bundle,rows):
    return bundle['cal'].predict_proba(logit(raw(bundle,rows)))[:,1]

def verified_model(root=None):
    import hashlib,json,io
    root=Path(__file__).resolve().parent if root is None else Path(root)
    data=(root/'model.joblib').read_bytes()
    lock=json.loads((root/'lock.json').read_text())
    if hashlib.sha256(data).hexdigest()!=lock['hashes']['model.joblib']:
        raise ValueError('Model bütünlük hatası')
    b=joblib.load(io.BytesIO(data))
    if b['threshold']!=lock['threshold'] or not 0<b['threshold']<1:
        raise ValueError('Eşik hatası')
    return b

def predict(url,bundle=None):
    try:r=parts(url)
    except (ValueError,UnicodeError):return dict(decision='invalid',score=None,deployment_ready=False)
    if bundle is None:bundle=verified_model()
    s=float(score(bundle,[r])[0])
    if not (0<=s<=1 and 0<bundle['threshold']<1):
        raise ValueError('Geçersiz model çıktısı')
    return dict(score=s,threshold=float(bundle['threshold']),decision='alert' if s>=bundle['threshold'] else 'below_threshold',deployment_ready=False)

if __name__=='__main__':
    import sys,json
    print(json.dumps(predict(sys.argv[1])))
