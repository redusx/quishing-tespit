"""RDAP observation layer; never visits the submitted URL or changes its model decision."""
import argparse, ipaddress, json, re, subprocess
from datetime import datetime, timezone
from urllib.parse import quote, urlsplit
from pathlib import Path
IANA='https://data.iana.org/rdap/dns.json'

def fetch(url):
    # No redirects; only fixed IANA URL or HTTPS registry endpoint from IANA.
    p=urlsplit(url)
    if p.scheme!='https' or not p.hostname or p.username or p.password: raise ValueError('HTTPS registry required')
    raw=subprocess.check_output(['curl','--fail','--silent','--show-error','--proto','=https','--connect-timeout','5','--max-time','15','--max-filesize','2000000','--header','Accept: application/rdap+json, application/json',url])
    return json.loads(raw)

def domain_of(url):
    from v8_hibrit_duzeltilmis import parse
    import tldextract
    host=parse(url).hostname.rstrip('.').encode('idna').decode('ascii').lower()
    try: ipaddress.ip_address(host); return None
    except ValueError: pass
    if len(host)>253 or not all(re.fullmatch(r'[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?',x) for x in host.split('.')): return None
    e=tldextract.TLDExtract(suffix_list_urls=(),include_psl_private_domains=False)(host)
    return e.domain+'.'+e.suffix if e.domain and e.suffix else None

def endpoint(domain, bootstrap):
    candidates=[]
    for suffixes, bases in bootstrap['services']:
        for s in suffixes:
            if domain==s or domain.endswith('.'+s):
                for base in bases:
                    if base.startswith('https://'): candidates.append((len(s),base))
    if not candidates: return None
    return max(candidates,key=lambda x:x[0])[1].rstrip('/')+'/domain/'+quote(domain,safe='')

def summarize(domain,data,now=None):
    now=now or datetime.now(timezone.utc)
    if data.get('objectClassName')!='domain' or str(data.get('ldhName','')).lower().rstrip('.')!=domain: raise ValueError('Registry response mismatch')
    events={}
    for e in data.get('events',[]):
        action=e.get('eventAction'); date=e.get('eventDate')
        if action not in ('registration','last changed','expiration') or not isinstance(date,str): continue
        try:
            dt=datetime.fromisoformat(date.replace('Z','+00:00'))
            if dt.tzinfo is not None: events.setdefault(action,[]).append(dt)
        except ValueError: pass
    reg=min(events.get('registration',[]),default=None)
    age=(now-reg).days if reg and reg<=now else None
    return {'rdap_durum':'basarili','alan_adi':domain,'kayit_tarihi':reg.isoformat() if reg else None,'yas_gun':age,'son_degisim':max(events['last changed']).isoformat() if events.get('last changed') else None,'kayit_durumu':data.get('status',[]),'not':'Kayitli ana alan adi bilgisi; alt alan adi yasi veya guvenlik kaniti degil.'}

def inspect(url,bootstrap=None):
    try:
        domain=domain_of(url)
        if not domain: return {'rdap_durum':'desteklenmiyor','yas_gun':None}
        ep=endpoint(domain,bootstrap if bootstrap is not None else fetch(IANA))
        if not ep: return {'rdap_durum':'sunucu_yok','alan_adi':domain,'yas_gun':None}
        return summarize(domain,fetch(ep))
    except Exception as e:
        return {'rdap_durum':'bilgi_alinamadi','yas_gun':None,'hata_turu':type(e).__name__}

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--url'); ap.add_argument('--ornek',action='store_true'); ap.add_argument('--feed',default='sonuclar/tehdit_listesi/guncel_feed.txt'); a=ap.parse_args()
    if not (a.url or a.ornek): ap.error('--url veya --ornek gerekli')
    import v8_hibrit_duzeltilmis as v8
    import joblib
    model=joblib.load(v8.OUT/'v8_metin.joblib')
    try: feed=v8.load_feed(a.feed)
    except (OSError,ValueError): feed=None
    urls=[a.url] if a.url else ['https://www.nike.com/tr/','https://www.adidas.com.tr/tr','https://www.skechers.com/?utm_source=qr','https://example.com/','not-a-url']
    try: bootstrap=fetch(IANA)
    except Exception: bootstrap={ 'services':[] }
    for u in urls:
        result=v8.assess(model,u,feed)
        rdap=inspect(u,bootstrap) if result['karar']!='gecersiz' else {'rdap_durum':'kontrol_edilmedi','yas_gun':None}
        print(json.dumps({'url':u,**result,'rdap':rdap,'rdap_karari_degistirdi':False},ensure_ascii=False))
if __name__=='__main__': main()
