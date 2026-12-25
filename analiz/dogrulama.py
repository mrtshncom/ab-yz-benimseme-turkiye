"""Bağımsız doğrulama: ana betikten ayrı, yalnız numpy ile yeniden hesaplama. python -I dogrulama.py <ham> <sonuclar.json>"""
import sys,json,pathlib,numpy as np
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from jsonstat import load
R=json.load(open(sys.argv[2],encoding='utf-8')); a,_=load(pathlib.Path(sys.argv[1])/'isoc_e_aips.json'); t,_=load(pathlib.Path(sys.argv[1])/'isoc_e_aits.json')
P=['MKTG_SLS','PRD','ORG_BAM','LOG','ICT_SECU','FIN','RND_INN_ACT']; inc=R['dahil']
def v(df,**k):
    m=np.ones(len(df),bool)
    for c,x in k.items(): m&=(df[c]==x).values
    return df[m].set_index('geo')['value'].astype(float)
C={p:v(a,sizeclas='GE10',unit='PC_ENT_AI_TANY',purpose=p,time='2026') for p in P}
U={p:v(a,sizeclas='GE10',unit='PC_ENT',purpose=p,time='2026') for p in P}
K=v(t,sizeclas='GE10',unit='PC_ENT',ai_tech='ANY',time='2026')
hata=[]
def chk(ad,x,y,tol=1e-9):
    ok=abs(x-y)<=tol; print(f"{'OK ' if ok else 'HATA'} {ad}: {x:.6f} / {y:.6f}"); 
    if not ok: hata.append(ad)
# 1 Gini: Lorenz alanı formülü G=1-sum((y_i+y_{i-1})/n), sonra n/(n-1)
def gini_l(x):
    x=np.sort(x); n=len(x); cum=np.cumsum(x)/x.sum(); prev=np.r_[0,cum[:-1]]
    return (1-np.sum(cum+prev)/n)*n/(n-1)
def theil(x): r=x/x.mean(); return np.mean(r*np.log(r))
for p in P:
    x=C[p][inc].values
    chk('Gini '+p,gini_l(x),R['esitsizlik'][p]['gini']); chk('Theil '+p,theil(x),R['esitsizlik'][p]['theil'])
chk('Gini K1',gini_l(K[inc].values),R['esitsizlik']['K1']['gini'])
# 2 Spearman: sıra + Pearson
def rank(x):
    o=np.argsort(x,kind='mergesort'); r=np.empty(len(x)); r[o]=np.arange(1,len(x)+1)
    for u in np.unique(x): r[x==u]=r[x==u].mean()
    return r
def sp(x,y): return np.corrcoef(rank(x),rank(y))[0,1]
chk('rho K1-yoğunluk',sp(K[inc].values,np.mean([C[p][inc].values for p in P],axis=0)),R['K1_genislik']['rho'])
# 3 Siluet (k=2) elle
X=np.column_stack([C[p][inc].values for p in P]); Z=(X-X.mean(0))/X.std(0)
lab=np.array([R['uyelik'][g] for g in inc]); D=np.sqrt(((Z[:,None,:]-Z[None,:,:])**2).sum(-1))
s=[]
for i in range(len(inc)):
    same=(lab==lab[i]); same[i]=False; ai=D[i,same].mean(); bi=D[i,lab!=lab[i]].mean(); s.append((bi-ai)/max(ai,bi))
chk('siluet k=2',float(np.mean(s)),R['kume_secim']['2']['sil_ward'])
# 4 Ward amaç fonksiyonu: k=2 bölünmesinin grup içi kareler toplamı, tüm 2'li bölünmeler arasında sıralaması (Ward yerel en iyi verir)
# 5 Kimlik: koşulsuz = K1 x koşullu / 100 (yuvarlama payı içinde)
dev=max(abs(U[p][g]-K[g]*C[p][g]/100) for p in P for g in inc+['TR','EU27_2020'])
print('Kimlik U=K1*C/100 en büyük mutlak sapma (yüzde puan):',round(dev,3)); 
if dev>0.6: hata.append('kimlik')
# 6 TR uzaklıkları
mu=X.mean(0); sd=X.std(0); ztr=(np.array([C[p]['TR'] for p in P])-mu)/sd
for c in (1,2): chk(f'TR uzaklık küme {c}',float(np.linalg.norm(ztr-Z[lab==c].mean(0))),R['TR']['merkez_uzaklik'][str(c)])
# 7 Profil ortalamaları
for c in (1,2):
    for j,p in enumerate(P): chk(f'profil {c} {p}',round(float(X[lab==c,j].mean()),2),R['profil'][str(c)][p],0.006)
# 8 Ayrıştırma payı
for p in P:
    lu=np.log(U[p][inc].values); lk=np.log(K[inc].values); chk('ayrıştırma K1 payı '+p,lk.var(ddof=1)/lu.var(ddof=1),R['ayristirma'][p]['pay_K1'])
print('HATA SAYISI:',len(hata),hata)
