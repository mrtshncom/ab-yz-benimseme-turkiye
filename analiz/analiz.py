"""Ana analiz. python -I analiz.py <ham_klasor> <cikti_klasor>"""
import sys, json, pathlib, numpy as np, pandas as pd
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from jsonstat import load
from scipy import stats
from scipy.cluster.hierarchy import linkage, fcluster
from scipy.spatial.distance import pdist, squareform
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score, silhouette_samples, adjusted_rand_score, calinski_harabasz_score, davies_bouldin_score
from sklearn.manifold import MDS
HAM=pathlib.Path(sys.argv[1]); OUT=pathlib.Path(sys.argv[2]); OUT.mkdir(exist_ok=True,parents=True)
SEED=20261223; B=999999   # güven aralığı uçlarının üçüncü ondalıkta kararlı kalması için
EU=['BE','BG','CZ','DK','DE','EE','IE','EL','ES','FR','HR','IT','CY','LV','LT','LU','HU','MT','NL','AT','PL','PT','RO','SI','SK','FI','SE']
P=['MKTG_SLS','PRD','ORG_BAM','LOG','ICT_SECU','FIN','RND_INN_ACT']
a,_=load(HAM/'isoc_e_aips.json'); t,_=load(HAM/'isoc_e_aits.json')
def num(s): return pd.to_numeric(s,errors='coerce')
a['v']=num(a.value); t['v']=num(t.value)
def mat(year,unit='PC_ENT_AI_TANY',size='GE10'):
    s=a[(a.sizeclas==size)&(a.unit==unit)&(a.time==str(year))]
    return s.pivot(index='geo',columns='purpose',values='v').reindex(EU+['EU27_2020','TR'])
def k1(year,size='GE10'):
    s=t[(t.sizeclas==size)&(t.unit=='PC_ENT')&(t.ai_tech=='ANY')&(t.time==str(year))]
    return s.set_index('geo').v
R={}
def gini(x):
    x=np.sort(np.asarray(x,float)); n=len(x)
    g=np.abs(x[:,None]-x[None,:]).sum()/(2*n*n*x.mean())
    return g*n/(n-1)
def theil(x):
    x=np.asarray(x,float); r=x/x.mean(); return float(np.mean(r*np.log(r)))
def cv(x): x=np.asarray(x,float); return float(x.std(ddof=1)/x.mean())
rng=np.random.default_rng(SEED)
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
def boot(x,f):
    x=np.asarray(x,float)
    return bca((x,),{gini:gini_v,theil:theil_v}[f]), None
# ---------- Veri
M26=mat(2026); K1_26=k1(2026)
inc=[g for g in EU if M26.loc[g,P].notna().all()]; exc=[g for g in EU if g not in inc]
X=M26.loc[inc,P]; R['n_dahil']=len(inc); R['dahil']=inc; R['dislanan']=exc
R['K1_2026']=K1_26.loc[EU+['EU27_2020','TR']].round(1).to_dict()
R['matris_2026']=M26.loc[inc+['EU27_2020','TR'],P+['ANY','GE2','GE3']].to_dict(orient='index')
# temsil sınaması: dahil / dışlanan K1
u=stats.mannwhitneyu(K1_26[inc],K1_26[exc],alternative='two-sided')
def cliff(x,y):
    x=np.asarray(x);y=np.asarray(y); return float(((x[:,None]>y[None,:]).sum()-(x[:,None]<y[None,:]).sum())/(len(x)*len(y)))
R['temsil']={'K1_dahil_medyan':float(K1_26[inc].median()),'K1_dislanan_medyan':float(K1_26[exc].median()),
 'K1_dahil_ort':float(K1_26[inc].mean()),'K1_dislanan_ort':float(K1_26[exc].mean()),'U':float(u.statistic),'p':float(u.pvalue),'cliff':cliff(K1_26[inc],K1_26[exc])}
# ---------- Betimsel
bet={}
for p in P+['ANY']:
    x=M26.loc[inc,p]
    bet[p]=dict(ort=x.mean(),ss=x.std(ddof=1),medyan=x.median(),min=x.min(),max=x.max(),min_ulke=x.idxmin(),max_ulke=x.idxmax(),
               carp=float(stats.skew(x,bias=False)),AB27=float(M26.loc['EU27_2020',p]),TR=float(M26.loc['TR',p]))
x=K1_26[inc]; bet['K1']=dict(ort=x.mean(),ss=x.std(ddof=1),medyan=x.median(),min=x.min(),max=x.max(),min_ulke=x.idxmin(),max_ulke=x.idxmax(),carp=float(stats.skew(x,bias=False)),AB27=float(K1_26['EU27_2020']),TR=float(K1_26['TR']))
x=K1_26[EU]; bet['K1_27']=dict(ort=x.mean(),ss=x.std(ddof=1),medyan=x.median(),min=x.min(),max=x.max(),min_ulke=x.idxmin(),max_ulke=x.idxmax())
R['betimsel']=bet
# ---------- AS1 eşitsizlik
es={}; bootv={}
for p in P+['K1']:
    x=(K1_26[inc] if p=='K1' else M26.loc[inc,p]).values
    ci,v=boot(x,gini); ci2,_=boot(x,theil)
    es[p]=dict(gini=gini(x),gini_ga=ci,theil=theil(x),theil_ga=ci2,cv=cv(x)); bootv[p]=v
x=K1_26[EU].values; ci,_=boot(x,gini); es['K1_27']=dict(gini=gini(x),gini_ga=ci,theil=theil(x),cv=cv(x))
srt=sorted(P,key=lambda p:es[p]['gini'])
R['esitsizlik']=es; R['gini_sira']=srt
# Theil ile Gini sıralama uyumu
R['gini_theil_spearman']=float(stats.spearmanr([es[p]['gini'] for p in P],[es[p]['theil'] for p in P]).statistic)
# ---------- Spearman
D=M26.loc[inc,P].copy(); D['K1']=K1_26[inc]; D['ANY']=M26.loc[inc,'ANY']
cols=P+['ANY','K1']; rho=pd.DataFrame(index=cols,columns=cols,dtype=float); pv=rho.copy()
for i in cols:
    for j in cols:
        r=stats.spearmanr(D[i],D[j]); rho.loc[i,j]=r.statistic; pv.loc[i,j]=r.pvalue
# Holm düzeltmesi: K2-K8 arası 21 çift
from statsmodels.stats.multitest import multipletests
pairs=[(P[i],P[j]) for i in range(7) for j in range(i+1,7)]
ph=multipletests([pv.loc[i,j] for i,j in pairs],method='holm')[1]
R['spearman']=rho.round(3).to_dict(); R['spearman_p']=pv.to_dict()
R['spearman_holm']={f'{i}|{j}':float(q) for (i,j),q in zip(pairs,ph)}
R['spearman_ozet']=dict(min=float(min(rho.loc[i,j] for i,j in pairs)),max=float(max(rho.loc[i,j] for i,j in pairs)),medyan=float(np.median([rho.loc[i,j] for i,j in pairs])),
  holm_anlamli=int((ph<0.05).sum()), yuksek_07=[f'{i}|{j}' for i,j in pairs if rho.loc[i,j]>=0.7])
# K1 ile ortalama işlevsel yoğunluk
gen=M26.loc[inc,P].mean(axis=1)
r=stats.spearmanr(K1_26[inc],gen); R['K1_genislik']=dict(rho=float(r.statistic),p=float(r.pvalue))
for p in P+['ANY','GE2']:
    r=stats.spearmanr(K1_26[inc],M26.loc[inc,p]); R.setdefault('K1_islev',{})[p]=dict(rho=float(r.statistic),p=float(r.pvalue))
R['K1_islev_holm']=dict(zip(P,multipletests([R['K1_islev'][p]['p'] for p in P],method='holm')[1].tolist()))

# K1 ile ortalama koşullu yoğunluk: BCa güven aralığı
def rho_f(a,b): return stats.spearmanr(a,b).statistic
R['K1_genislik']['ga']=bca((K1_26[inc].values.astype(float),X.mean(axis=1).values.astype(float)),rho_v)
R['K1_genislik']['pearson_log']=float(stats.pearsonr(np.log(K1_26[inc].astype(float)),np.log(X.mean(axis=1).astype(float))).statistic)
# ---------- AS2 kümeleme
def kumele(Xd, ks=range(2,7), tag=''):
    Z=(Xd-Xd.mean())/Xd.std(ddof=0)
    L=linkage(Z.values,method='ward',metric='euclidean')
    out={'k':{}}
    for k in ks:
        w=fcluster(L,k,'maxclust'); km=KMeans(k,n_init=1000,random_state=SEED).fit(Z.values)
        out['k'][k]=dict(sil_ward=float(silhouette_score(Z,w)),sil_km=float(silhouette_score(Z,km.labels_)),
            ch_ward=float(calinski_harabasz_score(Z,w)),db_ward=float(davies_bouldin_score(Z,w)),
            ari=float(adjusted_rand_score(w,km.labels_)),boyut_ward=sorted(np.bincount(w)[1:].tolist(),reverse=True),boyut_km=sorted(np.bincount(km.labels_).tolist(),reverse=True))
    return Z,L,out
Z,L,ko=kumele(X); R['kume_secim']=ko['k']
kbest=max(ko['k'],key=lambda k:ko['k'][k]['sil_ward']); R['k_secilen_sil']=kbest
# eşleştirilmiş farklar için BCa (ülke indeksleri üzerinden)
def pfark(p1,p2):
    x1=(K1_26[inc] if p1=='K1' else M26.loc[inc,p1]).values; x2=(K1_26[inc] if p2=='K1' else M26.loc[inc,p2]).values
    return dict(fark=gini(x1)-gini(x2),ga=bca((x1.astype(float),x2.astype(float)),fark_v))
fark={f'{p}-K1':pfark(p,'K1') for p in P}
for i in range(len(srt)):
    for j in range(i+1,len(srt)): fark[f'{srt[j]}-{srt[i]}']=pfark(srt[j],srt[i])
R['gini_fark']=fark
# çoklu karşılaştırma: 21 işlev çifti için Bonferroni düzeyinde (1-0.05/21) BCa aralıkları
def pfark_b(p1,p2,cl):
    x1=M26.loc[inc,p1].values; x2=M26.loc[inc,p2].values
    return bca((x1.astype(float),x2.astype(float)),fark_v,cl)
R['gini_fark_bonferroni']={k:pfark_b(*k.split('-'),1-0.05/21) for k,v in fark.items() if not k.endswith('-K1') and not (v['ga'][0]<=0<=v['ga'][1])}
def pfark_k1(p1,cl):
    x1=M26.loc[inc,p1].values; x2=K1_26[inc].values
    return bca((x1.astype(float),x2.astype(float)),fark_v,cl)
R['gini_fark_K1_bonferroni']={'ORG_BAM-K1':pfark_k1('ORG_BAM',1-0.05/7)}
R['gini_fark_sifir_disi']=[k for k,v in fark.items() if not k.endswith('-K1') and not (v['ga'][0]<=0<=v['ga'][1])]
# ---------- küme yapısının rastlantısal veriye karşı sınanması (sütun içi permütasyon)
def best_sil(Zv):
    L_=linkage(Zv,method='ward'); return max(silhouette_score(Zv,fcluster(L_,k,'maxclust')) for k in range(2,7))
obs=best_sil(Z.values); prng=np.random.default_rng(SEED+7); NP=999
null=np.array([best_sil(np.column_stack([prng.permutation(Z.values[:,j]) for j in range(Z.shape[1])])) for _ in range(NP)])
R['perm']=dict(gozlenen=float(obs),null_ort=float(null.mean()),null_95=float(np.percentile(null,95)),p=float((1+(null>=obs).sum())/(NP+1)))
# ---------- k=2 üyelik ve profiller
K=2
w=fcluster(L,K,'maxclust'); km=KMeans(K,n_init=1000,random_state=SEED).fit(Z.values)
lab=pd.Series(w,index=inc)
# küme adlarını ortalama yoğunluğa göre sırala: 1 = yüksek yoğunluk
mi=X.mean(axis=1); order=lab.groupby(lab).apply(lambda g: mi[g.index].mean()).sort_values(ascending=False).index.tolist()
ren={o:i+1 for i,o in enumerate(order)}; lab=lab.map(ren)
R['uyelik']=lab.to_dict()
prof=X.groupby(lab).mean(); prof['K1']=K1_26[inc].groupby(lab).mean(); prof['ANY']=M26.loc[inc,'ANY'].groupby(lab).mean(); prof['GE2']=M26.loc[inc,'GE2'].groupby(lab).mean(); prof['n']=lab.value_counts()
prof['ort_yogunluk']=X.mean(axis=1).groupby(lab).mean()
R['profil']=prof.round(2).to_dict(orient='index')
# kümeler arası farklar: Mann-Whitney + Holm + Cliff delta (kümeleme girdisi olduğu için betimsel büyüklük)
# p değerleri: sıra toplamının 8.568 olası 5-13 bölünmesi üzerinden tam permütasyon dağılımı (eşitlikler dahil, tüm göstergelerde aynı yöntem)
from itertools import combinations
def tam_p(v,g):
    rk=stats.rankdata(v); n1=int(g.sum()); mu0=n1*(len(v)+1)/2; ob=abs(rk[g].sum()-mu0)
    S=np.array([rk[list(c)].sum() for c in combinations(range(len(v)),n1)]); return float((np.abs(S-mu0)>=ob-1e-9).mean())
mw={}
for p in P+['K1','ANY']:
    v=(K1_26[inc] if p=='K1' else M26.loc[inc,p])
    g1=v[lab==1];g2=v[lab==2]; u=stats.mannwhitneyu(g1,g2); mw[p]=dict(U=float(u.statistic),p=tam_p(v[inc].values,(lab[inc]==1).values),cliff=cliff(g1,g2))
hp=multipletests([mw[p]['p'] for p in P],method='holm')[1]
for p,q in zip(P,hp): mw[p]['p_holm']=float(q)
R['kume_fark']=mw
sil_i=silhouette_samples(Z,lab.values); R['sil_ulke']=dict(zip(inc,np.round(sil_i,3).tolist()))
# ---------- birini dışarıda bırakma kararlılığı
loo=[]
for g in inc:
    keep=[c for c in inc if c!=g]; Xd=X.loc[keep]; Zd=(Xd-Xd.mean())/Xd.std(ddof=0)
    wd=fcluster(linkage(Zd.values,'ward'),K,'maxclust')
    loo.append(adjusted_rand_score(lab[keep].values,wd))
R['loo']=dict(ort=float(np.mean(loo)),min=float(np.min(loo)),tam_uyum=int(sum(np.isclose(loo,1))),n=len(loo))
# ---------- önyükleme Jaccard (Hennig 2007)
brng=np.random.default_rng(SEED+3); NB=1000; jac={1:[],2:[]}
for _ in range(NB):
    ii=np.unique(brng.integers(0,len(inc),len(inc))); keep=[inc[i] for i in ii]
    if len(keep)<5: continue
    Xd=X.loc[keep]; Zd=(Xd-Xd.mean())/Xd.std(ddof=0); wd=pd.Series(fcluster(linkage(Zd.values,'ward'),K,'maxclust'),index=keep)
    for c in (1,2):
        A=set(lab[lab==c].index)&set(keep)
        if not A: continue
        jac[c].append(max(len(A&set(wd[wd==b].index))/len(A|set(wd[wd==b].index)) for b in (1,2)))
R['jaccard']={c:float(np.mean(v)) for c,v in jac.items()}
# ---------- MDS (metrik, Öklid uzaklığı) ve Kruskal stres-1
Dm=squareform(pdist(Z.values))
mds=MDS(n_components=2,metric_mds=True,metric='precomputed',init='classical_mds',n_init=1,max_iter=3000,eps=1e-9,random_state=SEED,normalized_stress=False)
Y=mds.fit_transform(Dm); Dy=squareform(pdist(Y))
iu=np.triu_indices(len(inc),1); stress1=float(np.sqrt(((Dm[iu]-Dy[iu])**2).sum()/(Dm[iu]**2).sum()))
R['mds']=dict(stress1=stress1,koordinat={g:Y[i].tolist() for i,g in enumerate(inc)})
# ---------- Türkiye konumlandırması (dışarıdan izdüşüm)
mu=X.mean(); sd=X.std(ddof=0)
ztr=(M26.loc['TR',P]-mu)/sd; zeu=(M26.loc['EU27_2020',P]-mu)/sd
cent=Z.groupby(lab).mean()
dtr={int(c):float(np.linalg.norm(ztr.values-cent.loc[c].values)) for c in cent.index}
# ülkelerin kendi kümelerinin merkezine uzaklık dağılımı
dself=[float(np.linalg.norm(Z.loc[g].values-cent.loc[lab[g]].values)) for g in inc]
dist_all={g:float(np.linalg.norm(ztr.values-Z.loc[g].values)) for g in inc}
nn=sorted(dist_all.items(),key=lambda x:x[1])[:3]
rank={p:int((M26.loc[inc,p]>M26.loc['TR',p]).sum()+1) for p in P+['ANY','GE2','GE3']}
rank['K1']=int((K1_26[EU]>K1_26['TR']).sum()+1)
dself_k={int(c):max(float(np.linalg.norm(Z.loc[g].values-cent.loc[c].values)) for g in inc if lab[g]==c) for c in cent.index}
R['TR']=dict(z=ztr.round(3).to_dict(),merkez_uzaklik=dtr,atanan=int(min(dtr,key=dtr.get)),oz_uzaklik_max=max(dself),oz_uzaklik_kume_max=dself_k,oz_uzaklik_medyan=float(np.median(dself)),
  en_yakin=nn,sira=rank,ort_yogunluk=float(M26.loc['TR',P].mean()),fark_AB={p:float(M26.loc['TR',p]-M26.loc['EU27_2020',p]) for p in P},
  oran_AB={p:float(M26.loc['TR',p]/M26.loc['EU27_2020',p]) for p in P},K1_oran=float(K1_26['TR']/K1_26['EU27_2020']))
# TR koşulsuz (tüm işletmeler paydası)
U26=mat(2026,'PC_ENT')
R['ozdeslik_sapma_18']=float(np.nanmax(np.abs(U26.loc[inc,P].values-K1_26[inc].values[:,None]*X.values/100)))
R['ozdeslik_sapma_TR']=float(np.nanmax(np.abs(U26.loc['TR',P].values-K1_26['TR']*M26.loc['TR',P].values/100)))
R['TR']['kosulsuz_AB_altinda']=int(sum(U26.loc['TR',p]<U26.loc['EU27_2020',p] for p in P))
R['TR']['PL_yogunluk']=float(X.loc['PL'].mean())
R['TR']['kosulsuz']={p:dict(TR=float(U26.loc['TR',p]),AB=float(U26.loc['EU27_2020',p]),sira=int((U26.loc[inc,p]>U26.loc['TR',p]).sum()+1)) for p in P}
# ---------- Duyarlılık
def uyum(Xd,tag,ref=lab,k=K):
    Zd=(Xd-Xd.mean())/Xd.std(ddof=0); Ld=linkage(Zd.values,'ward')
    sil={kk:float(silhouette_score(Zd,fcluster(Ld,kk,'maxclust'))) for kk in range(2,7)}
    wd=pd.Series(fcluster(Ld,k,'maxclust'),index=Xd.index); com=[g for g in Xd.index if g in ref.index]
    return dict(n=len(Xd),sil=sil,k_best=max(sil,key=sil.get),ari=float(adjusted_rand_score(ref[com].values,wd[com].values)),n_ortak=len(com),uyelik=wd.to_dict())
D2={}
D2['S1_any_olcek']=uyum(X.div(M26.loc[inc,'ANY'],axis=0)*100,'any')
D2['S2_kosulsuz']=uyum(U26.loc[inc,P],'kos')
D2['S3_bilesim']=uyum(X.sub(X.mean(axis=1),axis=0),'bil')
# S4 ortalama bağlantı
Lav=linkage(Z.values,'average'); D2['S4_ortalama_baglanti']=dict(ari=float(adjusted_rand_score(lab.values,fcluster(Lav,K,'maxclust'))),sil=float(silhouette_score(Z,fcluster(Lav,K,'maxclust'))))
# S5 2025 verisi
M25=mat(2025); inc25=[g for g in EU if M25.loc[g,P].notna().all()]
D2['S5_2025']=uyum(M25.loc[inc25,P],'25'); D2['S5_2025']['dislanan']=[g for g in EU if g not in inc25]
# S6 KMeans k=2
D2['S6_kmeans']=dict(ari=float(adjusted_rand_score(lab.values,km.labels_)))
# S7 2025 eşitsizlik sırası (26 ülke)
es25={p:gini(M25.loc[inc25,p].values) for p in P}
D2['S7_gini_2025']=dict(gini=es25,sira=sorted(P,key=lambda p:es25[p]),spearman_2026=float(stats.spearmanr([es[p]['gini'] for p in P],[es25[p] for p in P]).statistic))
# S8 ANY ölçekli ve koşulsuz eşitsizlik sırası
esA={p:gini((M26.loc[inc,p]/M26.loc[inc,'ANY']).values) for p in P}; esU={p:gini(U26.loc[inc,p].values) for p in P}
D2['S8_gini_any']=dict(gini=esA,sira=sorted(P,key=lambda p:esA[p]),spearman=float(stats.spearmanr([es[p]['gini'] for p in P],[esA[p] for p in P]).statistic))
D2['S8_gini_kosulsuz']=dict(gini=esU,sira=sorted(P,key=lambda p:esU[p]),spearman=float(stats.spearmanr([es[p]['gini'] for p in P],[esU[p] for p in P]).statistic))
# S9 2025'te aynı 18 ülke ile K1-işlev ilişkisi
r=stats.spearmanr(k1(2025)[inc25],M25.loc[inc25,P].mean(axis=1)); D2['S9_K1_genislik_2025']=dict(rho=float(r.statistic),p=float(r.pvalue),n=len(inc25))
r=stats.spearmanr(K1_26[inc],(X.div(M26.loc[inc,'ANY'],axis=0)).mean(axis=1)); D2['S10_K1_genislik_any']=dict(rho=float(r.statistic),p=float(r.pvalue))
r=stats.spearmanr(K1_26[inc],U26.loc[inc,P].mean(axis=1)); D2['S11_K1_kosulsuz_genislik']=dict(rho=float(r.statistic),p=float(r.pvalue))

# ---------- Düzey-bileşim ayrıştırması: ln U = ln K1 + ln C (U koşulsuz, C koşullu pay)
dec={}
for p in P:
    lu=np.log(U26.loc[inc,p].astype(float)); lk=np.log(K1_26[inc].astype(float)); lc=np.log(X[p].astype(float))
    vu=lu.var(ddof=1); vk=lk.var(ddof=1); vc=lc.var(ddof=1); cov=np.cov(lk,lc,ddof=1)[0,1]
    dec[p]=dict(var_lnU=float(vu),pay_K1=float(vk/vu),pay_C=float(vc/vu),pay_kov=float(2*cov/vu),kalan=float((vu-(vk+vc+2*cov))/vu))
R['ayristirma']=dec
# ---------- Temel bileşenler (yoğunluk boyutu)
from sklearn.decomposition import PCA
pca=PCA().fit(Z.values); R['pca']=dict(oran=pca.explained_variance_ratio_.round(4).tolist(),yuk1=dict(zip(P,np.round(pca.components_[0]*np.sign(pca.components_[0].sum()),3).tolist())))
pc1=pd.Series(Z.values@ (pca.components_[0]*np.sign(pca.components_[0].sum())),index=inc)
r=stats.spearmanr(pc1,M26.loc[inc,'ANY']); R['pca']['pc1_any']=dict(rho=float(r.statistic),p=float(r.pvalue))
r=stats.spearmanr(pc1,M26.loc[inc,'GE2']); R['pca']['pc1_ge2']=dict(rho=float(r.statistic),p=float(r.pvalue))
r=stats.spearmanr(pc1,K1_26[inc]); R['pca']['pc1_K1']=dict(rho=float(r.statistic),p=float(r.pvalue))
# ---------- 2025, aynı 18 ülke
inc18_25=[g for g in inc if g in inc25]
D2['S5b_2025_ayni18']=uyum(M25.loc[inc18_25,P],'25b')
es25b={p:gini(M25.loc[inc18_25,p].values) for p in P}
D2['S7b_gini_2025_ayni18']=dict(gini=es25b,sira=sorted(P,key=lambda p:es25b[p]),spearman_2026=float(stats.spearmanr([es[p]['gini'] for p in P],[es25b[p] for p in P]).statistic))
r=stats.spearmanr(k1(2025)[inc18_25],M25.loc[inc18_25,P].mean(axis=1)); D2['S9b_K1_genislik_2025_ayni18']=dict(rho=float(r.statistic),p=float(r.pvalue),n=len(inc18_25))
# ORG_BAM en düşük Gini mi? tüm tanımlarda sıra
R['orgbam_sira']={'2026_kosullu':srt.index('ORG_BAM')+1,'2026_any':D2['S8_gini_any']['sira'].index('ORG_BAM')+1,'2026_kosulsuz':D2['S8_gini_kosulsuz']['sira'].index('ORG_BAM')+1,'2025_26ulke':D2['S7_gini_2025']['sira'].index('ORG_BAM')+1,'2025_18ulke':D2['S7b_gini_2025_ayni18']['sira'].index('ORG_BAM')+1}
R['prd_sira']={'2026_kosullu':srt.index('PRD')+1,'2026_any':D2['S8_gini_any']['sira'].index('PRD')+1,'2026_kosulsuz':D2['S8_gini_kosulsuz']['sira'].index('PRD')+1,'2025_26ulke':D2['S7_gini_2025']['sira'].index('PRD')+1,'2025_18ulke':D2['S7b_gini_2025_ayni18']['sira'].index('PRD')+1}
# ---------- Seçilim açıklamasının sınanması: büyüklük gruplarında koşullu yoğunluk
bs={}
for sz in ['10-49','50-249','GE250']:
    Ms=mat(2026,'PC_ENT_AI_TANY',sz); ks=k1(2026,sz)
    ok=[g for g in inc if Ms.loc[g,P].notna().all()]
    m=Ms.loc[ok,P].mean(axis=1)
    bs[sz]=dict(n=len(ok),TR_yogunluk=float(Ms.loc['TR',P].mean()),TR_sira=int((m>Ms.loc['TR',P].mean()).sum()+1),AB_ort=float(m.mean()),AB27=float(Ms.loc['EU27_2020',P].mean()),TR_K1=float(ks['TR']),AB27_K1=float(ks['EU27_2020']))
R['buyukluk']=bs
gap={g:float(k1(2026,'GE250')[g]/k1(2026,'10-49')[g]) for g in EU+['TR','EU27_2020']}
R['buyukluk_oran']=dict(TR=gap['TR'],AB27=gap['EU27_2020'],sira_TR=int(sum(gap[g]>gap['TR'] for g in EU)+1),min=min(gap[g] for g in EU),max=max(gap[g] for g in EU))
r=stats.spearmanr([gap[g] for g in inc],X.mean(axis=1)[inc]); R['buyukluk_oran']['rho_yogunluk']=dict(rho=float(r.statistic),p=float(r.pvalue))
R['duyarlilik']=D2
# ---------- Ek duyarlılık: AB-27 özdeşliği, uç gözlem, ölçekleme, güç, istikrar
E_={}
E_['AB27_ozdeslik']={p:dict(U=float(U26.loc['EU27_2020',p]),carpim=float(K1_26['EU27_2020']*M26.loc['EU27_2020',p]/100)) for p in P}
h=[g for g in inc if g!='HR']; gh={p:gini(M26.loc[h,p]) for p in P}; th_={p:theil(M26.loc[h,p]) for p in P}
lu=np.log(U26.loc[h,'FIN'].astype(float)); lk=np.log(K1_26[h].astype(float))
E_['HR_haric']=dict(gini_FIN=gh['FIN'],theil_FIN=th_['FIN'],sira_FIN=sorted(P,key=gh.get).index('FIN')+1,gini_theil_rho=float(stats.spearmanr([gh[p] for p in P],[th_[p] for p in P]).statistic),pay_K1_FIN=float(lk.var()/lu.var()))
f_=[g for g in inc if g!='FI']; gf={p:gini(M26.loc[f_,p]) for p in P}
E_['FI_haric']=dict(gini_PRD=gf['PRD'],gini=gf,sira_PRD=sorted(P,key=gf.get).index('PRD')+1,sira_ORG=sorted(P,key=gf.get).index('ORG_BAM')+1,PRD_2025=float(M25.loc['FI','PRD']),PRD_2026=float(M26.loc['FI','PRD']))
E_['uretim_artis']={g:dict(PRD_2025=float(M25.loc[g,'PRD']),PRD_2026=float(M26.loc[g,'PRD'])) for g in ('FI','AT','SE')}
# 2026'da işlev verisi yayımlanmayan ülkelerin 2025 işlevsel örüntüsü: dahil edilen 18 ülkeyle karşılaştırma
exc25=[g for g in exc if g in inc25]; yi=M25.loc[inc,P].mean(axis=1); ye=M25.loc[exc25,P].mean(axis=1); u=stats.mannwhitneyu(yi,ye,alternative='two-sided')
ul=stats.mannwhitneyu(M25.loc[inc,'LOG'],M25.loc[exc25,'LOG'],alternative='two-sided')
E_['dislanan_2025']=dict(ulkeler=exc25,n_dahil=len(inc),n_dislanan=len(exc25),ortanca_dahil=float(yi.median()),ortanca_dislanan=float(ye.median()),U=float(u.statistic),p=float(u.pvalue),cliff=cliff(yi,ye),
    islev_p={q:float(stats.mannwhitneyu(M25.loc[inc,q],M25.loc[exc25,q],alternative='two-sided').pvalue) for q in P},
    LOG_ortanca_dahil=float(M25.loc[inc,'LOG'].median()),LOG_ortanca_dislanan=float(M25.loc[exc25,'LOG'].median()),LOG_p=float(ul.pvalue))
olc=lambda g: float(M26.loc[g,P].mean()/M26.loc[g,'ANY']*100)
E_['olcek']=dict(TR=olc('TR'),AB27=olc('EU27_2020'),AB27_ham=float(M26.loc['EU27_2020',P].mean()),fark_ham=float((M26.loc['TR',P]-M26.loc['EU27_2020',P]).mean()),fark_olcekli=olc('TR')-olc('EU27_2020'))
sa=X.div(M26.loc[inc,'ANY'],axis=0).mean(axis=1);
E_['olcek']['rho_ga']=bca((K1_26[inc].values.astype(float),sa.values.astype(float)),rho_v)
z_=np.arctanh(D2['S10_K1_genislik_any']['rho'])*np.sqrt(len(inc)-3); E_['olcek']['guc']=float(stats.norm.sf(1.959964-z_)+stats.norm.cdf(-1.959964-z_))
E_['loo_rho']={}
for ad,q in (('ana',gen),('olcekli',sa)):
    l=[float(stats.spearmanr(K1_26[inc].drop(g),q.drop(g)).statistic) for g in inc]; E_['loo_rho'][ad]=[min(l),max(l)]
kt=stats.kendalltau(K1_26[inc],gen); E_['kendall']=dict(tau=float(kt.statistic),p=float(kt.pvalue))
E_['loo_kume']={g:float(v) for g,v in zip(inc,loo)}
d1=(ztr-cent.loc[1])**2; E_['TR_kume1_kareli_pay']=(d1/d1.sum()).to_dict()
def perm_t(Xd,yon,tohum):
    Zv=((Xd-Xd.mean())/Xd.std(ddof=0)).values.astype(float)
    def bs(Q):
        L_=linkage(Q,yon); o=[]
        for k_ in range(2,7):
            w_=fcluster(L_,k_,'maxclust')
            if len(set(w_))>1: o.append(silhouette_score(Q,w_))
        return max(o)
    o=bs(Zv); g=np.random.default_rng(tohum); nl=np.array([bs(np.column_stack([g.permutation(Zv[:,j]) for j in range(Zv.shape[1])])) for _ in range(999)])
    L_=linkage(Zv,yon); s_={k_:silhouette_score(Zv,fcluster(L_,k_,'maxclust')) for k_ in range(2,7)}; kb=max(s_,key=s_.get)
    com=[g for g in Xd.index if g in lab.index]; ar=lambda k_: float(adjusted_rand_score(lab[com].values,pd.Series(fcluster(L_,k_,'maxclust'),index=Xd.index)[com].values))
    return dict(p=float((1+(nl>=o).sum())/1000),null_95=float(np.percentile(nl,95)),k_best=int(kb),dri_k2=ar(2),dri_kbest=ar(kb),boyut=sorted(np.bincount(fcluster(L_,kb,'maxclust'))[1:].tolist(),reverse=True))
E_['perm']={ad:perm_t(xd,yn,SEED+20+i) for i,(ad,xd,yn) in enumerate([('S1_any_olcek',X.div(M26.loc[inc,'ANY'],axis=0)*100,'ward'),('S2_kosulsuz',U26.loc[inc,P],'ward'),('S3_bilesim',X.sub(X.mean(axis=1),axis=0),'ward'),('S4_ortalama_baglanti',X,'average'),('S5b_2025_ayni18',M25.loc[inc18_25,P],'ward'),('S5_2025',M25.loc[inc25,P],'ward')])}
ev=np.linalg.eigvalsh(np.corrcoef(X.values.astype(float).T))[::-1]; g_=np.random.default_rng(SEED+30)
nv=np.array([np.linalg.eigvalsh(np.corrcoef(np.column_stack([g_.permutation(X.values[:,j].astype(float)) for j in range(7)]).T))[::-1] for _ in range(999)])
E_['paralel']=dict(ozdeger=ev.tolist(),null_95=np.percentile(nv,95,axis=0).tolist())
R['ek']=E_
# ---------- TÜİK ile Eurostat uzlaştırması
R['tuik']={'K1':14.043875,'MKTG_SLS':51.026537,'PRD':43.353495,'ORG_BAM':42.553185,'LOG':18.384947,'ICT_SECU':24.411984,'FIN':34.393267,'RND_INN_ACT':46.277056}
R['Lorenz']={p:sorted(M26.loc[inc,p].tolist()) for p in P}
R['Lorenz']['K1']=sorted(K1_26[inc].tolist())
json.dump(R,open(OUT/'sonuclar.json','w',encoding='utf-8',newline='\n'),ensure_ascii=False,indent=1,default=lambda o: o.item() if hasattr(o,'item') else str(o))
X.assign(K1=K1_26[inc],ANY=M26.loc[inc,'ANY'],kume=lab).to_csv(OUT/'analiz_matrisi_2026.csv',encoding='utf-8',lineterminator='\n')
print('tamam')
