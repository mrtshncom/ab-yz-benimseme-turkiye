"""Eurostat elektronik tablolarının ham JSON-stat kayıtlarıyla hücre hücre karşılaştırılması.
python karsilastir.py <excel_klasoru> <ham_klasor>"""
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from parse_eurostat import parse
XL=pathlib.Path(sys.argv[1]); HAM=pathlib.Path(sys.argv[2])
def sayi(v):
    try: return float(v)
    except (TypeError, ValueError): return None
toplam=hata=0
for ad in ('isoc_e_aips','isoc_e_aits'):
    d=json.load(open(HAM/f'{ad}.json',encoding='utf-8')); ids=d['id']; size=d['size']
    ix={k:d['dimension'][k]['category']['index'] for k in ids}
    etiket={k:{v:c for c,v in d['dimension'][k]['category']['label'].items()} for k in ids}
    x=parse(XL/f'{ad}.xlsx'); s=[c for c in x.columns if c not in ('sheet','geo','time','value','flag')]
    # başlık satırlarındaki boyutlar, değerleri boyut etiketlerinin içinde yer alan sütunlardır
    boyut={}
    for k in ids:
        if k in ('geo','time'): continue
        aday=[c for c in s if c not in boyut.values() and set(x[c].dropna())<=set(etiket[k])]
        boyut[k]=aday[0]
    n=f=0
    for r in x.to_dict('records'):
        i=0
        for k,b in zip(ids,size):
            kod=r['time'] if k=='time' else etiket[k][r['geo'] if k=='geo' else r[boyut[k]]]
            i=i*b+ix[k][kod]
        n+=1; f+=sayi(r['value'])!=sayi(d['value'].get(str(i)))
    print(ad,'karşılaştırılan hücre',n,'farklı hücre',f); toplam+=n; hata+=f
print('TOPLAM',toplam,'FARK',hata)
sys.exit(1 if hata else 0)
