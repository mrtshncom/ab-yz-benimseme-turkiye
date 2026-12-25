"""Sektör çözümlemesinin ayrı kod yoluyla yeniden hesaplanması (farklı Gini formülü, elle BCa ve Spearman).
python -I bagimsiz_sektor.py <ham_klasor> <sektor_sonuclar.json>"""
import json,sys,numpy as np,pandas as pd
from statistics import NormalDist as ND
N=ND()
def df(f):
    d=json.load(open(f,encoding='utf-8')); ks=[list(sorted(d['dimension'][k]['category']['index'],key=d['dimension'][k]['category']['index'].get)) for k in d['id']]
    r=[]
    idx=pd.MultiIndex.from_product(ks,names=d['id']); s=pd.Series(np.nan,index=idx)
    pos=np.array([int(k) for k in d['value']]); s.iloc[pos]=[float(x) for x in d['value'].values()]
    return s
A=df(sys.argv[1]+'/isoc_e_aipn.json').xs(('A','GE10','PC_ENT_AI_TANY','2026'),level=('freq','sizeclas','unit','time'))
T=df(sys.argv[1]+'/isoc_e_aitn.json').xs(('A','GE10','ANY','PC_ENT','2026'),level=('freq','sizeclas','ai_tech','unit','time'))
S=json.load(open(sys.argv[2],encoding='utf-8')); EU=S['ulkeler']; P=list(S['sektorler']['C']['gini'])
def gini(x):
    x=sorted(x);n=len(x);return 2*sum((i+1)*v for i,v in enumerate(x))/((n-1)*sum(x))-(n+1)/(n-1)
def gini_s(x):
    x=np.sort(x,axis=-1);n=x.shape[-1];return 2*(np.arange(1,n+1)*x).sum(-1)/((n-1)*x.sum(-1))-(n+1)/(n-1)
def rk(x): return pd.Series(x).rank().to_numpy()
def rho(a,b): return float(np.corrcoef(rk(a),rk(b))[0,1])
def bca(f,n,seed):
    g=np.random.default_rng(seed);t=f(np.arange(n));b=np.concatenate([f(g.integers(0,n,(50000,n))) for _ in range(20)])
    z0=N.inv_cdf(((b<t).mean()+(b<=t).mean())/2);j=np.array([f(np.delete(np.arange(n),i)) for i in range(n)]);d=j.mean()-j
    a=(d**3).sum()/(6*(d**2).sum()**1.5);q=[N.cdf(z0+(z0+N.inv_cdf(p))/(1-a*(z0+N.inv_cdf(p)))) for p in(.025,.975)]
    return np.quantile(b,q)
mx=0
for s,q in S['sektorler'].items():
    M=A.xs(s,level='nace_r2_1').unstack('purpose')[P]; K=T.xs(s,level='nace_r2_1'); E=M.loc[EU].to_numpy(); k=K.loc[EU].to_numpy()
    for i,p in enumerate(P): mx=max(mx,abs(gini(E[:,i])-q['gini'][p]))
    mx=max(mx,abs(rho(k,E.mean(1))-q['rho']),abs(M.loc['TR'].mean()-q['TR_yogunluk']),abs(K['TR']-q['TR_K1']))
    a,b=E[:,1],E[:,2]; assert P[1:3]==['PRD','ORG_BAM']
    ga=bca(lambda i:gini_s(a[i])-gini_s(b[i]),18,777)
    print(s,'PRD-ORG',round(gini(a)-gini(b),3),ga.round(3),'| betik',np.round(q['prd_org_ga'],3),'| sıra ORG',sorted(P,key=lambda p:gini(M.loc[EU,p])).index('ORG_BAM')+1,'TR sıra',int((E.mean(1)>M.loc['TR'].mean()).sum()+1),'n',np.isfinite(E).all())
print('en buyuk nokta sapmasi',mx)
