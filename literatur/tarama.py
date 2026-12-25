"""OpenAlex taraması. python -I tarama.py <cikti>"""
import sys, json, time, urllib.request, urllib.parse, pathlib, datetime
OUT=pathlib.Path(sys.argv[1]); OUT.mkdir(parents=True,exist_ok=True)
SORGULAR=[
 ("T1","artificial intelligence adoption firms determinants technology organization environment"),
 ("T1","artificial intelligence adoption enterprises Europe survey evidence"),
 ("T1","AI adopters across countries firm-level"),
 ("T2","artificial intelligence business functions marketing production use firms"),
 ("T2","purposes of artificial intelligence use enterprises functional"),
 ("T3","digital divide European Union countries enterprises inequality"),
 ("T3","Gini Theil index technology diffusion inequality countries"),
 ("T4","cluster analysis European Union countries digitalization enterprises"),
 ("T4","cluster analysis artificial intelligence adoption countries Europe"),
 ("T5","yapay zeka işletme Türkiye kullanım"),
 ("T5","Türkiye Avrupa Birliği dijitalleşme kümeleme analizi"),
 ("T6","innovation assimilation gap adoption usage depth"),
 ("T6","post-adoption usage information technology firms countries"),
]
def get(u):
    for k in range(5):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'academic-lit-check/1.0'}),timeout=60))
        except Exception as e: time.sleep(4*(k+1))
    raise SystemExit('erişim hatası '+u)
kayit={'tarih_utc':datetime.datetime.now(datetime.UTC).isoformat(timespec='seconds'),'sorgular':[]}; havuz={}
for tema,s in SORGULAR:
    u='https://api.openalex.org/works?'+urllib.parse.urlencode({'search':s,'per-page':25,
      'filter':'from_publication_date:2005-01-01,has_doi:true,type:article|book-chapter|report',
      'select':'id,doi,title,publication_year,authorships,primary_location,cited_by_count,type,abstract_inverted_index'})
    d=get(u); n=0
    for it in d['results']:
        doi=it['doi'].replace('https://doi.org/','').lower(); n+=1
        h=havuz.setdefault(doi,{'doi':doi,'baslik':it['title'],'yil':it['publication_year'],'yazarlar':[a['author']['display_name'] for a in it['authorships']],
          'kaynak':((it.get('primary_location') or {}).get('source') or {}).get('display_name'),'atif':it['cited_by_count'],'tur':it['type'],'temalar':[],'sorgular':[]})
        ii=it.get('abstract_inverted_index')
        if ii and 'oz' not in h:
            pos=sorted((p,w) for w,ps in ii.items() for p in ps); h['oz']=' '.join(w for _,w in pos)
        if tema not in h['temalar']: h['temalar'].append(tema)
        h['sorgular'].append(s)
    kayit['sorgular'].append({'tema':tema,'sorgu':s,'toplam_eslesme':d['meta']['count'],'alinan':n}); time.sleep(1)
(OUT/'aday_havuz.json').write_text(json.dumps(list(havuz.values()),ensure_ascii=False,indent=1),encoding='utf-8')
kayit['benzersiz_kayit']=len(havuz); (OUT/'tarama_kaydi.json').write_text(json.dumps(kayit,ensure_ascii=False,indent=1),encoding='utf-8')
print(json.dumps(kayit,ensure_ascii=False,indent=0)[:3000])
