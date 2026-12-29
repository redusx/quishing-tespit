"""Academic OpenPhish snapshot updater. Never visits listed URLs."""
import argparse, hashlib, json, os, subprocess, tempfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'sonuclar'/'tehdit_listesi'
SOURCE='https://raw.githubusercontent.com/openphish/public_feed/refs/heads/main/feed.txt'
LIMIT=2_000_000

def validate(raw):
    if not raw or len(raw)>LIMIT: raise ValueError('Bos veya fazla buyuk veri')
    urls=set()
    for line in raw.decode('utf-8-sig').splitlines():
        u=line.strip()
        if not u or u.startswith('#'): continue
        p=urlsplit(u)
        if p.scheme not in ('http','https') or not p.hostname or any(c.isspace() or ord(c)<32 for c in u) or '\\' in u: raise ValueError('Gecersiz liste satiri')
        _=p.port
        urls.add(u)
    if not urls: raise ValueError('Liste bos')
    return urls

def update(raw, out=OUT):
    urls=validate(raw)
    out.mkdir(parents=True,exist_ok=True)
    digest=hashlib.sha256(raw).hexdigest()
    stamp=datetime.now(timezone.utc).isoformat()
    # Each snapshot contains data and metadata in a single atomic file.
    data={'source':SOURCE,'downloaded_at_utc':stamp,'sha256':digest,'count':len(urls),'urls':sorted(urls)}
    for name, content in [('guncel_feed.txt','\n'.join(sorted(urls))+'\n'),('guncelleme_bilgi.json',json.dumps({k:v for k,v in data.items() if k!='urls'},indent=2))]:
        fd,tmp=tempfile.mkstemp(dir=out)
        try:
            with os.fdopen(fd,'w',encoding='utf-8') as f: f.write(content)
            os.replace(tmp,out/name)
        finally:
            if os.path.exists(tmp): os.unlink(tmp)
    print('Guncelleme basarili:',len(urls),'URL')
    print('UTC:',stamp,'\nKlasor:',out)

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--durum',action='store_true'); a=ap.parse_args()
    if a.durum:
        p=OUT/'guncelleme_bilgi.json'
        if not p.exists(): raise SystemExit('Henuz guncel liste yok')
        d=json.loads(p.read_text()); age=(datetime.now(timezone.utc)-datetime.fromisoformat(d['downloaded_at_utc'])).total_seconds()/3600
        print(json.dumps(d,indent=2)); print('Indirme yasi (saat):',round(age,2)); print('Durum:', 'GUNCEL INDIRME' if 0<=age<=24 else 'ESKI LISTE'); return
    try:
        with tempfile.TemporaryDirectory() as temp:
            p=Path(temp)/'feed.txt'
            subprocess.run(['curl','--fail','--silent','--show-error','--proto','=https','--max-time','45','--max-filesize',str(LIMIT),'--output',str(p),SOURCE],check=True)
            update(p.read_bytes())
    except (OSError,ValueError,subprocess.SubprocessError) as e:
        raise SystemExit('Guncelleme basarisiz; onceki liste silinmedi. '+str(e))
if __name__=='__main__': main()
