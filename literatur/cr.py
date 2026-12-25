"""Crossref künyelerinin indirilmesi ve özetlenmesi. python cr.py <doi> [<doi> ...]"""
import sys,json,urllib.request,urllib.parse,time,pathlib
OUT=pathlib.Path(__file__).resolve().parent/'crossref'
def cr(doi):
    f=OUT/(doi.replace('/','_')+'.json')
    if not f.exists():  # DOI büyük-küçük harfe duyarsızdır, önbellekte farklı yazımla duran kayıt da kullanılır
        f=next((g for g in OUT.glob('*.json') if g.name.lower()==f.name.lower()),f)
    if f.exists():
        d=json.load(open(f,encoding='utf-8'))
        return d.get('message',d)
    for k in range(4):
        try:
            d=json.load(urllib.request.urlopen(urllib.request.Request('https://api.crossref.org/works/'+urllib.parse.quote(doi),headers={'User-Agent':'academic-lit-check/1.0 (mailto:noreply@example.org)'}),timeout=40))['message']
            json.dump(d,open(f,'w',encoding='utf-8'),ensure_ascii=False); return d
        except urllib.error.HTTPError as e:
            if e.code==404: return None
            time.sleep(3)
        except Exception: time.sleep(3)
    return 'HATA'
for doi in sys.argv[1:]:
    d=cr(doi)
    if d is None: print('YOK',doi); continue
    if d=='HATA': print('HATA',doi); continue
    au='; '.join(f"{a.get('family','?')}, {a.get('given','')}" for a in d.get('author',[]))
    y=(d.get('published-print') or d.get('published-online') or d.get('issued'))['date-parts'][0][0]
    print(f"{doi} | {y} | {au} | {d.get('title',[''])[0]} | {(d.get('container-title') or [''])[0]} | {d.get('volume','')}({d.get('issue','')}) {d.get('page',d.get('article-number',''))} | {d.get('type')} | upd:{[u.get('type') for u in d.get('update-to',[])]} rel:{list(d.get('relation',{}).keys())}")
    time.sleep(0.3)
