"""Ana betikten bagimsiz yeniden hesaplama. Ham JSON-stat dosyalarindan makaledeki tablolari ve metin degerlerini
farkli kod yoluyla (sirali Gini formulu, elle BCa, elle siluet, elle k-ortalamalar, elle Holm) yeniden uretir.
Kullanim: python bagimsiz_yeniden_hesaplama.py <ham_klasor> [sonuclar.json]"""
import json, sys, itertools, math
import numpy as np
from scipy import stats
H=sys.argv[1]; SONUC=sys.argv[2] if len(sys.argv)>2 else None
def oku(ad):
    d=json.load(open(f'{H}/{ad}.json',encoding='utf-8')); ids=d['id']; size=d['size']
    A=np.full(size,np.nan); F=np.full(size,'',dtype=object)
    for k,v in d['value'].items(): A.flat[int(k)]=v
    for k,v in d.get('status',{}).items(): F.flat[int(k)]=v
    ix={k:d['dimension'][k]['category']['index'] for k in ids}
    return A,F,ix,ids
A,FA,IA,_=oku('isoc_e_aips'); T,FT,IT,_=oku('isoc_e_aits')
def ga(purpose,geo,unit='PC_ENT_AI_TANY',size='GE10',year='2026',flag=False):
    X=(FA if flag else A)
    return X[0,IA['sizeclas'][size],0,IA['purpose'][purpose],IA['unit'][unit],IA['geo'][geo],IA['time'][year]]
def gt(geo,tech='ANY',unit='PC_ENT',size='GE10',year='2026',flag=False):
    X=(FT if flag else T)
    return X[0,IT['sizeclas'][size],0,IT['ai_tech'][tech],IT['unit'][unit],IT['geo'][geo],IT['time'][year]]
EU=['BE','BG','CZ','DK','DE','EE','IE','EL','ES','FR','HR','IT','CY','LV','LT','LU','HU','MT','NL','AT','PL','PT','RO','SI','SK','FI','SE']
P=['MKTG_SLS','PRD','ORG_BAM','LOG','ICT_SECU','FIN','RND_INN_ACT']
def tam(year,size='GE10'): return [g for g in EU if all(not np.isnan(ga(p,g,size=size,year=year)) for p in P)]
inc=tam('2026'); exc=[g for g in EU if g not in inc]
k1={g:gt(g) for g in EU+['TR','EU27_2020']}
X=np.array([[ga(p,g) for p in P] for g in inc]); K=np.array([k1[g] for g in inc])
ANY=np.array([ga('ANY',g) for g in inc]); GE2=np.array([ga('GE2',g) for g in inc])
inc25=tam('2025'); c18=[g for g in inc if g in inc25]
from scipy.cluster.hierarchy import linkage, fcluster
from scipy.spatial.distance import pdist, squareform, cdist
print('dahil',len(inc),inc); print('dislanan',exc)
print('bayraklar 2026 kosullu:',{(g,p):ga(p,g,flag=True) for g in inc+['TR','EU27_2020'] for p in P+['ANY','GE2'] if ga(p,g,flag=True)})
print('bayraklar K1 2026:',{g:gt(g,flag=True) for g in EU+['TR','EU27_2020'] if gt(g,flag=True)})
k1={g:gt(g) for g in EU+['TR','EU27_2020']}
print('K1',k1, 'K1 2025 AB',gt('EU27_2020',year='2025'))
X=np.array([[ga(p,g) for p in P] for g in inc]); K=np.array([k1[g] for g in inc])
def gini(x):
    x=np.sort(np.asarray(x,float)); n=len(x); i=np.arange(1,n+1)
    g=(2*(i*x).sum()/(n*x.sum()))-(n+1)/n      # sirali formul (ana betikten farkli)
    return g*n/(n-1)
def theil(x): x=np.asarray(x,float); m=x.mean(); return float(np.mean(x/m*np.log(x/m)))
print('\n-- temsil'); a=np.array([k1[g] for g in inc]); b=np.array([k1[g] for g in exc])
u=stats.mannwhitneyu(a,b,alternative='two-sided'); cl=(sum(int(x>y)-int(x<y) for x in a for y in b))/(len(a)*len(b))
print('medyan',np.median(a),np.median(b),'U',u.statistic,'p',round(u.pvalue,4),'cliff',round(cl,4),'gini18',round(gini(a),4),'gini27',round(gini([k1[g] for g in EU]),4))
print('\n-- Tablo 2'); 
for p in ['K1']+P:
    if p=='K1': print(p,k1['EU27_2020'],k1['TR'])
    else: print(p,ga(p,'EU27_2020'),ga(p,'TR'))
print('\n-- Tablo 3 betimsel')
for j,p in enumerate(P):
    x=X[:,j]; print(p,round(x.mean(),2),round(x.std(ddof=1),2),x.min(),inc[int(x.argmin())],x.max(),inc[int(x.argmax())],'gini',round(gini(x),4),'theil',round(theil(x),4))
print('K1',round(K.mean(),2),round(K.std(ddof=1),2),K.min(),inc[int(K.argmin())],K.max(),inc[int(K.argmax())],'gini',round(gini(K),4),'theil',round(theil(K),4))
g26=[gini(X[:,j]) for j in range(7)]; t26=[theil(X[:,j]) for j in range(7)]
def sira(v): return (stats.rankdata(v)).astype(int).tolist()
print('gini sira 2026',dict(zip(P,sira(g26))),'gini-theil rho',round(stats.spearmanr(g26,t26).statistic,3))
ANY=np.array([ga('ANY',g) for g in inc]); GE2=np.array([ga('GE2',g) for g in inc])
XA=X/ANY[:,None]*100; gA=[gini(XA[:,j]) for j in range(7)]; print('gini sira AMB',dict(zip(P,sira(gA))))
U=np.array([[ga(p,g,unit='PC_ENT') for p in P] for g in inc]); gU=[gini(U[:,j]) for j in range(7)]; print('gini sira kosulsuz',dict(zip(P,sira(gU))),np.round(gU,3))
inc25=tam('2025'); X25=np.array([[ga(p,g,year='2025') for p in P] for g in inc25]); g25=[gini(X25[:,j]) for j in range(7)]
print('2025 n',len(inc25),[g for g in EU if g not in inc25],'gini sira 2025',dict(zip(P,sira(g25))),np.round(g25,3))
c18=[g for g in inc if g in inc25]; X25b=np.array([[ga(p,g,year='2025') for p in P] for g in c18]); g25b=[gini(X25b[:,j]) for j in range(7)]
print('2025 ortak',len(c18),'gini sira',dict(zip(P,sira(g25b))))
print('ozdeslik en yuksek sapma', round(np.nanmax(np.abs(U-K[:,None]*X/100)),3))
print('\n-- ayristirma')
for j,p in enumerate(P):
    lu=np.log(U[:,j]); lk=np.log(K); lc=np.log(X[:,j]); print(p,'payK1',round(lk.var(ddof=1)/lu.var(ddof=1),3),'payC',round(lc.var(ddof=1)/lu.var(ddof=1),3),'kov',round(2*np.cov(lk,lc)[0,1]/lu.var(ddof=1),3))
print('\n-- BCa (elle)')
# satir bazinda calisan karsiliklar (son eksen ulkeler)
def gini_s(x):
    x=np.sort(x,axis=-1); n=x.shape[-1]; return 2*(np.arange(1,n+1)*x).sum(-1)/((n-1)*x.sum(-1))-(n+1)/(n-1)
def theil_s(x): m=x.mean(-1,keepdims=True); return (x/m*np.log(x/m)).mean(-1)
def rho_s(x,y):
    def sr(v): d=v[...,:,None]-v[...,None,:]; return ((d>1e-9).sum(-1)+(np.abs(d)<=1e-9).sum(-1)/2)
    a=sr(x);b=sr(y);a=a-a.mean(-1,keepdims=True);b=b-b.mean(-1,keepdims=True);return (a*b).sum(-1)/np.sqrt((a*a).sum(-1)*(b*b).sum(-1))
def bca(data,f,B=1000000,seed=777):
    rng=np.random.default_rng(seed); data=[np.asarray(d,float) for d in data]; n=len(data[0]); th=f(*[d[None] for d in data])[0]
    bs=np.concatenate([f(*[d[i] for d in data]) for i in (rng.integers(0,n,(50000,n)) for _ in range(B//50000))])
    e=np.abs(bs-th)<1e-12; z0=stats.norm.ppf(((bs<th)&~e).mean()+0.5*e.mean())
    jk=f(*[np.array([np.delete(d,i) for i in range(n)]) for d in data]); jm=jk.mean()
    acc=((jm-jk)**3).sum()/(6*((jm-jk)**2).sum()**1.5)
    out=[]
    for al in (0.025,0.975):
        z=stats.norm.ppf(al); out.append(np.quantile(bs,stats.norm.cdf(z0+(z0+z)/(1-acc*(z0+z)))))
    return round(float(th),3),[round(float(o),3) for o in out]
for j,p in enumerate(P): print(p,'gini',bca((X[:,j],),gini_s),'theil',bca((X[:,j],),theil_s))
print('K1 gini',bca((K,),gini_s),'theil',bca((K,),theil_s))
col={p:X[:,j] for j,p in enumerate(P)}; col['K1']=K
n0=0; tot=0
for a_,b_ in itertools.combinations(P,2):
    hi,lo=(a_,b_) if gini(col[a_])>gini(col[b_]) else (b_,a_)
    r=bca((col[hi],col[lo]),lambda x,y:gini_s(x)-gini_s(y)); tot+=1; s=r[1][0]<=0<=r[1][1]; n0+=s
    print(' ',hi,'-',lo,r,'sifir icerir' if s else 'SIFIR DISI')
print('cift',tot,'sifir iceren',n0)
for p in P: 
    r=bca((col[p],K),lambda x,y:gini_s(x)-gini_s(y)); print(' ',p,'-K1',r,'sifir icerir' if r[1][0]<=0<=r[1][1] else 'SIFIR DISI')
print('\n-- Spearman islevler')
rs=[];ps=[];pr=[]
for i,j in itertools.combinations(range(7),2):
    r=stats.spearmanr(X[:,i],X[:,j]); rs.append(r.statistic); ps.append(r.pvalue); pr.append((P[i],P[j]))
o=np.argsort(ps); m=len(ps); adj=np.empty(m); run=0
for rank,idx in enumerate(o): run=max(run,min(1,(m-rank)*ps[idx])); adj[idx]=run
print('min',round(min(rs),3),'max',round(max(rs),3),'medyan',round(float(np.median(rs)),3),'holm<0.05',int((adj<0.05).sum()))
for k_ in np.argsort(rs)[::-1][:4]: print('  ',pr[k_],round(rs[k_],3),round(adj[k_],4))
mi=X.mean(axis=1); r=stats.spearmanr(K,mi); print('K1-yogunluk rho',round(r.statistic,3),'p',round(r.pvalue,3),'BCa',bca((K,mi),rho_s))
print('K1-islev',{p:(round(stats.spearmanr(K,X[:,j]).statistic,3),round(stats.spearmanr(K,X[:,j]).pvalue,3)) for j,p in enumerate(P)})
print('\n-- PCA')
Z=(X-X.mean(0))/X.std(0); ev,evec=np.linalg.eigh(np.cov(Z.T,ddof=0)); v=evec[:,-1]*np.sign(evec[:,-1].sum()); pc1=Z@v
print('PC1 pay',round(ev[-1]/ev.sum(),4),'yukler',np.round(v,3),'rho GE2',round(stats.spearmanr(pc1,GE2).statistic,3),'rho ANY',round(stats.spearmanr(pc1,ANY).statistic,3),'rho K1',round(stats.spearmanr(pc1,K).statistic,3),round(stats.spearmanr(pc1,K).pvalue,3))
print('ANY aralik',ANY.min(),inc[int(ANY.argmin())],ANY.max(),inc[int(ANY.argmax())],'TR ANY',ga('ANY','TR'),'AB ANY',ga('ANY','EU27_2020'))
# --- ozdeslik sapmasi: farkli kapsamlar
for ad,geos in [('18',inc),('18+TR+AB',inc+['TR','EU27_2020']),('27+TR+AB',EU+['TR','EU27_2020'])]:
    for ps in (P,P+['ANY','GE2','GE3']):
        d=[abs(ga(p,g,unit='PC_ENT')-gt(g)*ga(p,g)/100) for g in geos for p in ps]
        print('ozdeslik',ad,len(ps),round(np.nanmax(d),3))
# --- siluet (elle)
def sil(Z,lab):
    D=squareform(pdist(Z)); s=[]
    for i in range(len(Z)):
        own=lab==lab[i]
        if own.sum()==1: s.append(0); continue
        a=D[i,own].sum()/(own.sum()-1); b=min(D[i,lab==c].mean() for c in set(lab) if c!=lab[i]); s.append((b-a)/max(a,b))
    return float(np.mean(s))
def ari(a,b):
    from math import comb
    ua,ub=sorted(set(a)),sorted(set(b)); C=np.array([[np.sum((np.array(a)==x)&(np.array(b)==y)) for y in ub] for x in ua])
    s=sum(comb(int(v),2) for v in C.flat); sa=sum(comb(int(v),2) for v in C.sum(1)); sb=sum(comb(int(v),2) for v in C.sum(0)); n=comb(len(a),2)
    e=sa*sb/n; return (s-e)/((sa+sb)/2-e)
def kmeans(Z,k,seed=1,n_init=300):
    rng=np.random.default_rng(seed); best=None
    for _ in range(n_init):
        c=Z[rng.choice(len(Z),k,replace=False)]
        for _ in range(200):
            l=cdist(Z,c).argmin(1)
            if len(set(l))<k: break
            c2=np.array([Z[l==j].mean(0) for j in range(k)])
            if np.allclose(c,c2): break
            c=c2
        if len(set(l))<k: continue
        w=((Z-c[l])**2).sum()
        if best is None or w<best[0]: best=(w,l.copy())
    return best[1]
def zs(M): return (M-M.mean(0))/M.std(0)
Z=zs(X); L=linkage(Z,'ward')
print('\n-- Tablo 4A')
for k in range(2,7):
    w=fcluster(L,k,'maxclust'); km=kmeans(Z,k)
    print(k,'sil ward',round(sil(Z,w),3),'sil km',round(sil(Z,km),3),'ari',round(ari(w,km),2),'boyut',sorted(np.bincount(w)[1:],reverse=True),'km boyut',sorted(np.bincount(km),reverse=True))
w=fcluster(L,2,'maxclust'); mi=X.mean(1)
c1=w[np.argmax([mi[w==c].mean() for c in (1,2)])+0] if False else (1 if mi[w==1].mean()>mi[w==2].mean() else 2)
lab=np.where(w==c1,1,2); print('Kume1',[g for g,l in zip(inc,lab) if l==1]); print('Kume2',sorted(g for g,l in zip(inc,lab) if l==2))
print('\n-- Tablo 4B profil')
for c in (1,2):
    print(c,np.round(X[lab==c].mean(0),1),'K1',round(K[lab==c].mean(),1),'GE2',round(GE2[lab==c].mean(),1),'ort yogunluk',round(mi[lab==c].mean(),1))
def cliff(a,b): return sum(int(x>y)-int(x<y) for x in a for y in b)/(len(a)*len(b))
def tam_mw(a,b):
    # tum grup atamalari uzerinden iki yonlu tam p (bag durumunda ortalama sira)
    v=np.r_[a,b]; sr=np.array([(v<x).sum()+((v==x).sum()+1)/2 for x in v]); m=len(a); bek=m*(len(v)+1)/2
    g=abs(sr[:m].sum()-bek); top=[abs(sum(c)-bek)>=g-1e-9 for c in itertools.combinations(sr,m)]
    return sum(top)/len(top)
pv=[tam_mw(X[lab==1,j],X[lab==2,j]) for j in range(7)]
o=np.argsort(pv); adj=np.empty(7); run=0
for r,i in enumerate(o): run=max(run,min(1,(7-r)*pv[i])); adj[i]=run
for j,p in enumerate(P): print(p,'cliff',round(cliff(X[lab==1,j],X[lab==2,j]),2),'p',round(pv[j],4),'holm',round(adj[j],3))
print('K1 cliff',round(cliff(K[lab==1],K[lab==2]),2),'p',round(tam_mw(K[lab==1],K[lab==2]),3))
# --- permutasyon (bagimsiz tohum, 1999)
def best(Zv):
    L_=linkage(Zv,'ward'); return max(sil(Zv,fcluster(L_,k,'maxclust')) for k in range(2,7))
obs=best(Z); rng=np.random.default_rng(777); nul=np.array([best(np.column_stack([rng.permutation(Z[:,j]) for j in range(7)])) for _ in range(1999)])
print('\nperm gozlenen',round(obs,3),'null95',round(np.percentile(nul,95),3),'p',round((1+(nul>=obs).sum())/2000,3))
# --- LOO
loo=[]
for i in range(18):
    m=np.arange(18)!=i; wd=fcluster(linkage(zs(X[m]),'ward'),2,'maxclust'); loo.append(ari(lab[m],wd))
print('LOO ort',round(np.mean(loo),3),'tam',int(np.isclose(loo,1).sum()),'bozulan',[inc[i] for i in range(18) if not np.isclose(loo[i],1)],np.round([l for l in loo if not np.isclose(l,1)],2))
# --- Jaccard (bagimsiz tohum)
rng=np.random.default_rng(555); J={1:[],2:[]}
for _ in range(2000):
    ii=np.unique(rng.integers(0,18,18))
    if len(ii)<5: continue
    wd=fcluster(linkage(zs(X[ii]),'ward'),2,'maxclust')
    for c in (1,2):
        AA=set(ii[lab[ii]==c])
        if AA: J[c].append(max(len(AA&set(ii[wd==b]))/len(AA|set(ii[wd==b])) for b in (1,2)))
print('Jaccard',{c:round(float(np.mean(v)),3) for c,v in J.items()})
# --- Turkiye
mu=X.mean(0); sd=X.std(0); tr=np.array([ga(p,'TR') for p in P]); ztr=(tr-mu)/sd
cen={c:Z[lab==c].mean(0) for c in (1,2)}
print('\nTR',tr,'ort',round(tr.mean(),2),'uzaklik',{c:round(float(np.linalg.norm(ztr-cen[c])),2) for c in cen})
print('kume1 oz uzaklik max',round(max(np.linalg.norm(Z[i]-cen[1]) for i in range(18) if lab[i]==1),2),'tum oz max',round(max(np.linalg.norm(Z[i]-cen[lab[i]]) for i in range(18)),2),'hangi',inc[int(np.argmax([np.linalg.norm(Z[i]-cen[lab[i]]) for i in range(18)]))])
dd=sorted((round(float(np.linalg.norm(ztr-Z[i])),2),inc[i]) for i in range(18)); print('en yakin',dd[:4])
print('sira',{p:int((X[:,j]>tr[j]).sum()+1) for j,p in enumerate(P)},'GE2',ga('GE2','TR'),int((GE2>ga('GE2','TR')).sum()+1),'K1 sira',sum(k1[g]>k1['TR'] for g in EU)+1,'altinda',[g for g in EU if k1[g]<k1['TR']],'K1 oran',round(k1['TR']/k1['EU27_2020'],3))
o=np.argsort(-mi); print('yogunluk sirasi',[(inc[i],round(mi[i],2)) for i in o[:4]],'TR ustunde',int((mi>tr.mean()).sum()),'AB27 yogunluk',round(np.mean([ga(p,'EU27_2020') for p in P]),2),'AB18 ort',round(mi.mean(),2))
U=np.array([[ga(p,g,unit='PC_ENT') for p in P] for g in inc])
for j,p in enumerate(P): print('kosulsuz',p,'TR',ga(p,'TR',unit='PC_ENT'),'AB',ga(p,'EU27_2020',unit='PC_ENT'),'sira/19',int((U[:,j]>ga(p,'TR',unit='PC_ENT')).sum()+1))
print('\n-- buyukluk')
for sz in ['10-49','50-249','GE250']:
    ok=[g for g in inc if all(not np.isnan(ga(p,g,size=sz)) for p in P)]
    m=np.array([np.mean([ga(p,g,size=sz) for p in P]) for g in ok]); t=np.mean([ga(p,'TR',size=sz) for p in P])
    print(sz,'n',len(ok),'TR',round(t,2),'sira',int((m>t).sum()+1),'ust',[ok[i] for i in np.where(m>t)[0]],'TR K1',gt('TR',size=sz),'AB K1',gt('EU27_2020',size=sz))
gap={g:gt(g,size='GE250')/gt(g,size='10-49') for g in EU+['TR','EU27_2020']}
r=stats.spearmanr([gap[g] for g in inc],mi); print('oran TR',round(gap['TR'],3),'AB',round(gap['EU27_2020'],3),'rho',round(r.statistic,3),'p',round(r.pvalue,3))
# --- AMB olcekli TR
XA=X/ANY[:,None]*100; ma=XA.mean(1); ta=(tr/ga('ANY','TR')*100).mean()
print('AMB TR',round(ta,2),'ustunde kaldigi ulke',int((ma<ta).sum()),'AB18 ort',round(ma.mean(),2),'AB27',round(np.mean([ga(p,'EU27_2020') for p in P])/ga('ANY','EU27_2020')*100,2))
print('\n-- Tablo 5')
def satir(ad,M,ref_idx=None,kk=None):
    Zd=zs(M); Ld=linkage(Zd,'ward'); s={k:sil(Zd,fcluster(Ld,k,'maxclust')) for k in range(2,7)}; kb=max(s,key=s.get)
    wd=fcluster(Ld,2,'maxclust')
    a=ari(lab if ref_idx is None else lab[ref_idx[0]], wd if ref_idx is None else wd[ref_idx[1]])
    print(ad,'n',len(M),'k',kb,round(s[kb],3),'DRI(k=2)',round(a,2), '' if kk is None else ('rho',round(stats.spearmanr(kk,M.mean(1)).statistic,2),'p',round(stats.spearmanr(kk,M.mean(1)).pvalue,3)))
    return wd
satir('ana',X,kk=K); satir('AMB',XA,kk=K); wu=satir('kosulsuz',U,kk=K); satir('bilesim',X-X.mean(1,keepdims=True))
La=linkage(Z,'average'); wa=fcluster(La,2,'maxclust'); print('ortalama baglanti sil',round(sil(Z,wa),3),'DRI',round(ari(lab,wa),2), 'en iyi k', max(range(2,7),key=lambda k:sil(Z,fcluster(La,k,'maxclust'))))
print('kosulsuz kume',{c:[g for g,l in zip(inc,wu) if l==c] for c in (1,2)})
K25={g:gt(g,year='2025') for g in EU}
X25b=np.array([[ga(p,g,year='2025') for p in P] for g in c18]); satir('2025 ortak18',X25b,ref_idx=([inc.index(g) for g in c18],list(range(len(c18)))),kk=[K25[g] for g in c18])
X25=np.array([[ga(p,g,year='2025') for p in P] for g in inc25]); satir('2025 26',X25,ref_idx=([inc.index(g) for g in c18],[inc25.index(g) for g in c18]),kk=[K25[g] for g in inc25])
print('2025 bayrak:',set(ga(p,g,year='2025',flag=True) for g in inc25 for p in P),'2026 b bayragi K1:',set(gt(g,flag=True) for g in EU))
if SONUC:
    R=json.load(open(SONUC,encoding='utf-8')); Y=np.array([R['mds']['koordinat'][g] for g in inc]); Dm=pdist(Z); Dy=pdist(Y)
    print('stres-1',round(float(np.sqrt(((Dm-Dy)**2).sum()/(Dm**2).sum())),3))
