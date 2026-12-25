"""Şekiller (siyah-beyaz). python sekiller.py <cikti>  (dosyalar <cikti>/sekiller altına yazılır)"""
import sys,json,pathlib,numpy as np,matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt, matplotlib.font_manager
from matplotlib.patches import FancyBboxPatch
OUT=pathlib.Path(sys.argv[1]); R=json.load(open(OUT/'sonuclar.json',encoding='utf-8'))
FIG=OUT/'sekiller'; FIG.mkdir(exist_ok=True,parents=True)
from matplotlib.ticker import FuncFormatter
VF=FuncFormatter(lambda v,_: (f'{v:g}').replace('.',','))
# yazı tipi: kurulu olan ilk seçenek (Carlito, Calibri, DejaVu Sans)
_kurulu={f.name for f in matplotlib.font_manager.fontManager.ttflist}
YAZI=next((a for a in ('Carlito','Calibri','DejaVu Sans') if a in _kurulu),'DejaVu Sans')
plt.rcParams.update({'font.family':YAZI,'font.size':9,'axes.edgecolor':'#333333','axes.linewidth':0.6,'xtick.color':'#333333','ytick.color':'#333333'})
AD={'MKTG_SLS':'Pazarlama ve satış (K2)','PRD':'Üretim (K3)','ORG_BAM':'Yönetim ve idari işler (K4)','LOG':'Lojistik (K5)',
    'ICT_SECU':'Bilişim güvenliği (K6)','FIN':'Muhasebe ve finans (K7)','RND_INN_ACT':'Ar-Ge ve yenilik (K8)','K1':'Genel benimseme (K1)'}
# Şekil 1: araştırma modeli
fig,ax=plt.subplots(figsize=(6.3,3.1)); ax.set_xlim(0,10); ax.set_ylim(0,5); ax.axis('off')
def kutu(x,y,w,h,t,dolgu='white',kalin=False):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.02,rounding_size=0.08',fc=dolgu,ec='black',lw=1.2 if kalin else 0.7))
    ax.text(x+w/2,y+h/2,t,ha='center',va='center',fontsize=8)
def ok(x1,y1,x2,y2,kesik=False): ax.annotate('',xy=(x2,y2),xytext=(x1,y1),arrowprops=dict(arrowstyle='->',lw=0.8,ls='--' if kesik else '-',color='black'))
def cizgi(x1,y1,x2,y2): ax.plot([x1,x2],[y1,y2],color='black',lw=0.8,solid_capstyle='butt')
kutu(0.1,2.75,2.35,1.3,'TÖÇ koşulları\n(teknoloji, örgüt, çevre)\nkuramsal öncül (Sav 1)','#eeeeee')
# noktalı çerçeve: birlikte ölçülen iki boyut
ax.add_patch(FancyBboxPatch((3.15,1.9),3.1,2.95,boxstyle='round,pad=0.02,rounding_size=0.08',fc='none',ec='#555555',lw=0.7,ls=':'))
kutu(3.35,3.75,2.7,0.95,'Benimseme düzeyi (K1)\nyayılımın genişliği',kalin=True)
kutu(3.35,2.05,2.7,1.15,'Benimseyenlerde işlevsel\nyoğunluk (K2–K8)\nbenimsemenin derinliği',kalin=True)
kutu(3.35,0.15,2.7,1.1,'Koşulsuz işlevsel pay\nU = K1 × C / 100\n(düzey ve yoğunluk ayrıştırması)')
kutu(7.05,3.7,2.85,1.0,'AS1: İşlevlere göre\nülkeler arası eşitsizlik')
kutu(7.05,2.05,2.85,1.0,'AS2: Ülke örüntüleri ve\nyoğunluk boyutu')
kutu(7.05,0.15,2.85,1.1,'AS3: Türkiye’nin konumu\n(Eurostat ve TÜİK uzlaştırması)')
# kuramsal öncüller (kesikli)
ok(2.45,3.7,3.35,4.2,True); ok(2.45,3.1,3.35,2.65,True)
# K1 ile K2–K8 arasındaki sıra ilintisi yönsüzdür: çift yönlü ok
ax.annotate('',xy=(4.7,3.2),xytext=(4.7,3.75),arrowprops=dict(arrowstyle='<->',lw=0.8,color='black'))
ax.text(4.6,3.47,'monoton ilinti (ρ)',fontsize=7,style='italic',ha='right',va='center')
# iki boyut birlikte koşulsuz payı verir
ok(4.7,1.9,4.7,1.25)
# iki boyut ve koşulsuz pay üç araştırma sorusunun girdisidir
cizgi(6.25,3.4,6.65,3.4); cizgi(6.05,0.7,6.65,0.7); cizgi(6.65,0.7,6.65,4.2)
ok(6.65,4.2,7.05,4.2); ok(6.65,2.55,7.05,2.55); ok(6.65,0.7,7.05,0.7)
plt.tight_layout(); fig.savefig(FIG/'sekil1_model.png',dpi=300); plt.close()
# Şekil 2: Gini ve BCa güven aralıkları
P=R['gini_sira'][::-1]+['K1']
fig,ax=plt.subplots(figsize=(6.0,3.0))
for i,p in enumerate(P):
    e=R['esitsizlik'][p]; ax.plot(e['gini_ga'],[i,i],color='black',lw=1); ax.plot(e['gini'],i,marker='s' if p=='K1' else 'o',ms=6,mfc='white' if p=='K1' else 'black',mec='black')
    ax.text(e['gini_ga'][1]+0.006,i,f"{e['gini']:.3f}".replace('.',','),va='center',fontsize=8)
ax.set_yticks(range(len(P))); ax.set_yticklabels([AD[p] for p in P]); ax.set_xlabel('Düzeltilmiş Gini katsayısı (%95 BCa güven aralığı, n = 18)')
ax.axhline(len(P)-1.5,color='#999999',lw=0.5,ls=':'); ax.set_xlim(0.05,0.42); ax.xaxis.set_major_formatter(VF); ax.grid(axis='x',color='#dddddd',lw=0.5); ax.set_axisbelow(True)
for s in ['top','right']: ax.spines[s].set_visible(False)
plt.tight_layout(); fig.savefig(FIG/'sekil2_gini.png',dpi=300); plt.close()
# Şekil 3: düzey ve yoğunluk
M=R['matris_2026']; KK=R['K1_2026']; U=R['uyelik']
Pp=['MKTG_SLS','PRD','ORG_BAM','LOG','ICT_SECU','FIN','RND_INN_ACT']
fig,ax=plt.subplots(figsize=(6.0,3.8))
for g,c in U.items():
    y=np.mean([M[g][p] for p in Pp]); x=KK[g]
    ax.plot(x,y,marker='o' if c==1 else '^',ms=7,mfc='black' if c==1 else 'white',mec='black',ls='none')
    ax.annotate(g,(x,y),xytext=(4,3),textcoords='offset points',fontsize=7.5)
for g,lab,mk in [('EU27_2020','AB-27','D'),('TR','TR','*')]:
    y=np.mean([M[g][p] for p in Pp]); x=KK[g]; ax.plot(x,y,marker=mk,ms=11 if mk=='*' else 7,mfc='#777777',mec='black',ls='none'); ax.annotate(lab,(x,y),xytext=(9,6) if lab=='AB-27' else (5,-10),textcoords='offset points',fontsize=8,fontweight='bold')
ax.set_xlabel('Genel benimseme, K1 (10+ çalışanlı işletmeler içinde %, 2026)'); ax.set_ylabel('Ortalama koşullu işlevsel yoğunluk\n(K2–K8 ortalaması, yapay zekâ benimseyenler içinde %)')
from matplotlib.lines import Line2D
ax.legend(handles=[Line2D([],[],marker='o',ls='none',mfc='black',mec='black',label='Keşifsel Küme 1'),Line2D([],[],marker='^',ls='none',mfc='white',mec='black',label='Keşifsel Küme 2'),
  Line2D([],[],marker='D',ls='none',mfc='#777777',mec='black',label='AB-27 toplamı'),Line2D([],[],marker='*',ms=10,ls='none',mfc='#777777',mec='black',label='Türkiye (izdüşüm)')],fontsize=7.5,frameon=False,loc='upper left',bbox_to_anchor=(0.42,1.0))
ax.grid(color='#e5e5e5',lw=0.5); ax.set_axisbelow(True)
for s in ['top','right']: ax.spines[s].set_visible(False)
rho=R['K1_genislik']['rho']; ax.text(0.40,0.03,f"Spearman ρ = {rho:.2f}".replace('.',',')+f" (p = {R['K1_genislik']['p']:.2f})".replace('.',',')+", AB ülkeleri, n = 18",transform=ax.transAxes,fontsize=7.5,style='italic')
plt.tight_layout(); fig.savefig(FIG/'sekil3_duzey_yogunluk.png',dpi=300); plt.close()
print('şekiller tamam')
