"""Aday havuzunun elenmesi. python eleme.py <aday_havuz_klasoru> [cikti_klasoru]
Özler telif nedeniyle depoda yer almaz. Havuzdaki "isaret" alanı, özden türetilen üç eleme ölçütünün sonucunu taşır.
Yeni bir taramada (tarama.py) özler havuzda bulunduğundan ölçütler doğrudan özden hesaplanır.
Aşama 0 yinelenen kayıt, Aşama 1 otomatik ölçüt (öz var, yayın türü, birim ve konu sözcükleri),
Aşama 2 okuyucu (başlık ve öz okunarak D/X kodu), Aşama 3 hedefli arama (kuram ve karşılaştırma kaynakları).
Dahil kodları: D1 işletmelerde YZ benimsemesine dair görgül kanıt, D2 YZ kullanımının işlevlere dağılımı,
D3 ülkeler arası dijital eşitsizlik ölçümü, D4 ülkelerin dijital ya da YZ göstergeleriyle gruplanması,
D5 Türkiye ile AB karşılaştırması ya da Türkiye'de işletme düzeyinde YZ, D6 benimseme ile kullanım derinliğinin ayrıştırılması.
Dışlama kodları: X1 konu dışı, X2 birim dışı (birey, hane, kamu kurumu, tek sektör vaka), X3 Crossref künyesi eksik ya da kayıtsız,
X4 öz ya da tam metin okunamadı, X5 nitelik (hakemli dergi ya da resmî çalışma dizisi dışında, ya da yöntem özde belirsiz), X6 yineleyen kayıt."""
import sys,json,re,csv,pathlib,unicodedata
from collections import Counter
L=pathlib.Path(sys.argv[1]); C=pathlib.Path(sys.argv[2]) if len(sys.argv)>2 else L; C.mkdir(parents=True,exist_ok=True); h=json.load(open(L/'aday_havuz.json',encoding='utf-8'))
def norm(s): return re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFKD',(s or '').lower()))
seen={}; yin=0; havuz=[]
for x in h:
    k=norm(x['baslik'])
    if k in seen: yin+=1; continue
    seen[k]=1; havuz.append(x)
BIRIM=r"(firm|enterprise|sme|compan|business|countr|member state|europe|işletme|girişim|ülke|avrupa)"
KONU=r"(artificial intelligence|\bai\b|digital|ict|technolog|innovation|yapay zek|dijital|endüstri 4)"
DISI=r'(individual|household|student|citizen|patient|public organi|hospital|consumer|tourist|bireyler|hane)'
def isaret(x):
    if 'isaret' in x: return x['isaret']
    t=((x['baslik'] or '')+' '+(x.get('oz') or '')).lower()
    return {'oz_var':bool(x.get('oz')),'birim_konu':bool(re.search(BIRIM,t) and re.search(KONU,t)),'birim_disi':bool(re.search(DISI,t))}
a1=Counter(); gec=[]
for x in havuz:
    q=isaret(x)
    if not q['oz_var']: a1['oz_yok']+=1; x['kod']='X4'; continue
    if x['tur'] not in ('article','report','book-chapter'): a1['tur']+=1; x['kod']='X5'; continue
    if not q['birim_konu']: a1['birim_konu']+=1; x['kod']='X1'; continue
    gec.append(x)
# Aşama 2: okuyucu kararları (dahil edilenler ve gerekçeli dışlananlar). Kalanlar varsayılan X1 ya da X2.
DAHIL={
 '10.1016/j.jebo.2023.05.008':('D1;D6','T1;T6'),'10.1016/j.respol.2023.104917':('D1','T1'),'10.1108/intr-02-2024-0195':('D1','T1'),
 '10.1016/j.econlet.2024.111949':('D1;D2','T1;T2'),'10.3386/w28290':('D1;D6','T1;T6'),'10.31341/jios.50.2.3':('D1;D3;D4','T1;T3;T4'),
'10.1016/j.jfineco.2023.103745':('D1;D2','T1;T2'),'10.1007/s10796-021-10186-w':('D2;D6','T2;T6'),
 '10.1371/journal.pone.0254993':('D3;D4','T3;T4'),'10.17233/sosyoekonomi.2020.03.13':('D3','T3'),'10.3390/economies13050145':('D2;D4','T2;T4'),
 '10.24136/eq.2021.012':('D4','T4'),'10.1057/s41599-023-02415-1':('D4','T4'),'10.2478/crdj-2026-0008':('D4','T4'),
 '10.35774/econa2026.03.375':('D4','T4'),'10.35774/jee2026.03.579':('D3;D4','T3;T4'),'10.32450/aacd.512006':('D4;D5','T4;T5'),
'10.34248/bsengineering.1620747':('D2;D5','T2;T5'),'10.3390/su15032412':('D6','T6'),
}
DISLA={'10.1787/0fb79bb9-en':'X3','10.24818/ea/2024/67/703':'X3','10.30546/09090.2026.001.20.2032':'X3','10.2867/1772538':'X3',
 '10.1108/ejim-07-2024-0828':'X1','10.3386/w30659':'X1','10.24136/eq.2899':'X1','10.2478/bsrj-2021-0013':'X1'}
for x in gec:
    if x['doi'] in DAHIL: x['kod'],x['tema_kod']=DAHIL[x['doi']]
    elif x['doi'] in DISLA: x['kod']=DISLA[x['doi']]
    else:
        x['kod']='X2' if isaret(x)['birim_disi'] else 'X1'
HEDEFLI={'10.1287/isre.10.3.255':('D6','T6'),'10.1287/isre.1050.0045':('D6','T1;T6'),'10.1287/mnsc.1050.0487':('D6','T1;T6'),
 '10.1257/mac.20150175':('D3;D6','T3;T6'),'10.1257/aer.100.5.2031':('D3','T3'),'10.1016/j.im.2012.09.003':('D3;D4','T3;T4'),
 '10.30561/sinopusd.1561011':('D2','T2'),
 '10.1007/s11747-020-00749-9':('D2','T2'),'10.21076/vizyoner.1259158':('D5','T5')}
HEDEFLI_DIS={'10.1016/j.telpol.2010.12.013':'X4','10.1007/978-1-4419-6108-2_12':'X4'}
dahil=[x for x in havuz if x.get('kod','').startswith('D')]
oz={'havuz':len(h),'yineleyen':yin,'asama1_okunan':len(havuz),'asama1':dict(a1),'asama2_okunan':len(gec),
    'asama2_dahil':len(dahil),'asama2_dislanan':dict(Counter(x['kod'] for x in gec if x['kod'].startswith('X'))),
    'hedefli_dahil':len(HEDEFLI),'hedefli_dislanan':dict(Counter(HEDEFLI_DIS.values())),'toplam_dahil':len(dahil)+len(HEDEFLI)}
tema=Counter(); 
for x in dahil: tema.update(x['tema_kod'].split(';'))
for v in HEDEFLI.values(): tema.update(v[1].split(';'))
oz['tema_dagilim']=dict(sorted(tema.items())); 
coklu=sum(1 for x in dahil if ';' in x['tema_kod'])+sum(1 for v in HEDEFLI.values() if ';' in v[1]); oz['coklu_tema']=coklu
json.dump(oz,open(C/'eleme_ozet.json','w',encoding='utf-8',newline='\n'),ensure_ascii=False,indent=1)
with open(C/'eleme.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f); w.writerow(['doi','yil','baslik','kaynak','asama','kod','tema'])
    for x in havuz: w.writerow([x['doi'],x['yil'],x['baslik'],x['kaynak'],'2' if x in gec else '1',x.get('kod',''),x.get('tema_kod','')])
    for d,(k,t) in HEDEFLI.items(): w.writerow([d,'','','','3',k,t])
    for d,k in HEDEFLI_DIS.items(): w.writerow([d,'','','','3',k,''])
print(json.dumps(oz,ensure_ascii=False,indent=1))
