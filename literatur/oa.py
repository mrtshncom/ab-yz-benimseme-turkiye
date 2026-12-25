"""OpenAlex özlerinin yerel okunması. python oa.py <doi> [<doi> ...]. Özler literatur/ozet klasörüne yazılır, depoya eklenmez."""
import sys,json,urllib.request,urllib.parse,time,pathlib
OUT=pathlib.Path(__file__).resolve().parent/'ozet'; OUT.mkdir(exist_ok=True)
for doi in sys.argv[1:]:
    f=OUT/(doi.replace('/','_')+'.txt')
    if not f.exists():
        try:
            d=json.load(urllib.request.urlopen(urllib.request.Request('https://api.openalex.org/works/doi:'+urllib.parse.quote(doi),headers={'User-Agent':'academic-lit-check/1.0'}),timeout=40))
            ii=d.get('abstract_inverted_index')
            t=' '.join(w for _,w in sorted((p,w) for w,ps in ii.items() for p in ps)) if ii else 'OZ_YOK'
        except Exception as e: t='HATA '+str(e)
        f.write_text(t,encoding='utf-8'); time.sleep(0.5)
    print('=====',doi); print(f.read_text(encoding='utf-8')[:1800])
