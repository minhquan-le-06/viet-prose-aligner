import json, zipfile, re, unicodedata as U
from pathlib import Path
B='thien-uyen-tap-anh'; out=Path(f'auto-aligner/out/{B}/02_ocr_tho')
for side,sub,pre,dst,rv in (('han','zh','han','han','zh'),('viet','vi','vi','viet','vi')):
    z=zipfile.ZipFile(f'ttvh2-ocr/{B}/out_{pre}/bundle_{pre}.zip')
    (out/dst).mkdir(parents=True,exist_ok=True); text={}
    for n in z.namelist():
        m=re.search(rf'(?:^|/)ocr/{pre}_(\d{{4}})\.json$',n)
        if not m: continue
        t=''.join(l['text']+'\n' for l in json.loads(z.read(n))['lines'] if l.get('text'))
        text[int(m[1])]=t; (out/dst/f'{m[1]}.txt').write_text(t,encoding='utf-8')
    K=lambda s:''.join(c for c in U.normalize('NFC',s) if U.category(c)[0] in 'LNM')
    d=json.load(open(f'ocr-{rv}/review/{B}/GiaHuy.json',encoding='utf-8'))['items']; d=list(d.values()) if isinstance(d,dict) else d
    c=dict(new=0,old=0,both=0,neither=0)
    for x in d:
        a,b=K(x.get('merged') or ''),K(x.get('text') or '')
        if a==b or len(b)<6 or not a or x['page'] not in text: continue
        t=K(text[x['page']]); i,j=b in t,a in t
        c['both' if i and j else 'new' if i else 'old' if j else 'neither']+=1
    print(dst,'pages',len(text),min(text),max(text),'| reviewed lines:',c)
