"""Sektör çözümlemesi: isoc_e_aipn (amaç x NACE) ve isoc_e_aitn (teknoloji x NACE), 2026, GE10.
python -I sektor.py <ham_klasor> <cikti_klasor>"""
import json, sys, pathlib, numpy as np
from scipy import stats
HAM=pathlib.Path(sys.argv[1]); OUT=pathlib.Path(sys.argv[2]); OUT.mkdir(parents=True,exist_ok=True)
SEED=20261223; B=999999
EU18=['BE','BG','DE','IE','EL','ES','HR','CY','LU','HU','NL','AT','PL','PT','SI','SK','FI','SE']
P=['MKTG_SLS','PRD','ORG_BAM','LOG','ICT_SECU','FIN','RND_INN_ACT']
SEKTORLER={'C':'İmalat (C)','G':'Toptan ve perakende ticaret (G)','N':'Mesleki, bilimsel ve teknik faaliyetler (N)','C10-T951_X_L':'Tüm faaliyetler (referans)'}
def oku(path):
    d=json.load(open(path,encoding='utf-8')); ids=d['id']; size=d['size']
    A=np.full(size,np.nan,dtype=object); F=np.full(size,'',dtype=object)
    for k,v in d['value'].items(): A.flat[int(k)]=v
    for k,v in d.get('status',{}).items(): F.flat[int(k)]=v
    ix={k:d['dimension'][k]['category']['index'] for k in ids}
    return A,F,ix
A,F,ix=oku(HAM/'isoc_e_aipn.json'); T,FT,ixt=oku(HAM/'isoc_e_aitn.json')
def val(s,p,g):
    i=(0,0,ix['nace_r2_1'][s],ix['purpose'][p],ix['unit']['PC_ENT_AI_TANY'],ix['geo'][g],ix['time']['2026'])
    v=A[i]; assert F[i]=='' ; return float(v)
def k1(s,g):
    i=(0,0,ixt['nace_r2_1'][s],ixt['ai_tech']['ANY'],ixt['unit']['PC_ENT'],ixt['geo'][g],ixt['time']['2026'])
    assert FT[i]=='' ; return float(T[i])
def gini(x):
    x=np.sort(np.asarray(x,float)); n=len(x)
    return float(np.abs(x[:,None]-x[None,:]).sum()/(2*n*n*x.mean())*n/(n-1))
# önyükleme için satır bazında çalışan karşılıklar (gini, theil ve Spearman ile aynı değerler)
def gini_v(x,axis=-1):
    x=np.sort(np.moveaxis(np.asarray(x,float),axis,-1),axis=-1); n=x.shape[-1]
    return ((2*np.arange(1,n+1)-n-1)*x).sum(-1)/(n*(n-1)*x.mean(-1))
def theil_v(x,axis=-1):
    x=np.moveaxis(np.asarray(x,float),axis,-1); q=x/x.mean(-1,keepdims=True); return (q*np.log(q)).mean(-1)
def sira_v(x):
    return (x[...,:,None]>x[...,None,:]).sum(-1)+((x[...,:,None]==x[...,None,:]).sum(-1)+1)/2
def rho_v(a,b,axis=-1):
    q=sira_v(np.moveaxis(np.asarray(a,float),axis,-1)); w=sira_v(np.moveaxis(np.asarray(b,float),axis,-1))
    q=q-q.mean(-1,keepdims=True); w=w-w.mean(-1,keepdims=True); return (q*w).sum(-1)/np.sqrt((q*q).sum(-1)*(w*w).sum(-1))
def fark_v(a,b,axis=-1): return gini_v(a,axis)-gini_v(b,axis)
def bca(veri,f,cl=0.95):
    r=stats.bootstrap(veri,f,paired=len(veri)>1,n_resamples=B,batch=50000,confidence_level=cl,method='BCa',vectorized=True,random_state=np.random.default_rng(SEED))
    return [float(r.confidence_interval.low),float(r.confidence_interval.high)]
R={'ulkeler':EU18,'sektorler':{}}
for s in SEKTORLER:
    M=np.array([[val(s,p,g) for p in P] for g in EU18]); K=np.array([k1(s,g) for g in EU18]); mi=M.mean(1)
    G=[gini(M[:,j]) for j in range(7)]
    ci=[bca((M[:,j],),gini_v) for j in range(7)]
    rank=dict(zip(P,(np.argsort(np.argsort(G))+1).tolist()))
    dp=M[:,P.index('PRD')]; do=M[:,P.index('ORG_BAM')]
    fark=gini(dp)-gini(do); fci=bca((dp,do),fark_v)
    rho=stats.spearmanr(K,mi); rci=bca((K,mi),rho_v)
    tr=np.array([val(s,p,'TR') for p in P]); ktr=k1(s,'TR')
    # amaç bildirenlere (ANY) ölçekli yoğunluk: Türkiye'nin sırası payda seçimine duyarlı mı
    amac=np.array([val(s,'ANY',g) for g in EU18]); mo=(M/amac[:,None]*100).mean(1); tro=float((tr/val(s,'ANY','TR')*100).mean())
    R['sektorler'][s]=dict(ad=SEKTORLER[s],gini={p:G[j] for j,p in enumerate(P)},gini_ga={p:ci[j] for j,p in enumerate(P)},sira=rank,
        prd_org_fark=fark,prd_org_ga=fci,K1_ort=float(K.mean()),K1_min=float(K.min()),K1_max=float(K.max()),
        rho=float(rho.statistic),rho_p=float(rho.pvalue),rho_ga=rci,
        TR={p:float(tr[j]) for j,p in enumerate(P)},TR_K1=float(ktr),TR_yogunluk=float(tr.mean()),
        yogunluk_sira=int((mi>tr.mean()).sum()+1),AB_yogunluk=float(mi.mean()),
        tum_ulke_yogunluk={g:float(m) for g,m in zip(EU18,mi)},
        TR_yogunluk_olcekli=tro,yogunluk_sira_olcekli=int((mo>tro).sum()+1))
# %5 iki yönlü sınamada %80 güçle saptanabilecek en küçük ilinti (Fisher z yaklaşımı)
R['guc']=dict(n=len(EU18),en_kucuk_ilinti_80=float(np.tanh((stats.norm.ppf(.975)+stats.norm.ppf(.8))/np.sqrt(len(EU18)-3))))
json.dump(R,open(OUT/'sektor_sonuclar.json','w',encoding='utf-8',newline='\n'),ensure_ascii=False,indent=1)
print('tamam')
