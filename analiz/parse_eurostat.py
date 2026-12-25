"""Eurostat elektronik tablosunun (.xlsx) uzun biçime çevrilmesi. python parse_eurostat.py <tablo.xlsx> <cikti.csv>"""
import pandas as pd, sys, warnings
warnings.filterwarnings('ignore')
def parse(f):
    x=pd.read_excel(f,sheet_name=None,header=None,dtype=str)
    rows=[]
    for k,df in x.items():
        if not k.startswith('Sheet'): continue
        meta={}
        for i in range(1,10):
            a=df.iloc[i,0]
            if isinstance(a,str):
                v=[c for c in df.iloc[i,1:] if isinstance(c,str)]
                meta[a]=v[0] if v else None
        # find TIME row
        ti=[i for i in range(len(df)) if df.iloc[i,0]=='TIME'][0]
        times={}
        for j in range(1,df.shape[1]):
            t=df.iloc[ti,j]
            if isinstance(t,str) and t.strip(): times[j]=t.strip()
        for i in range(ti+2,len(df)):
            g=df.iloc[i,0]
            if not isinstance(g,str) or g.strip()=='' : break
            if g in ('Special value',): break
            for j,t in times.items():
                v=df.iloc[i,j]; fl=df.iloc[i,j+1] if j+1<df.shape[1] else None
                rows.append(dict(sheet=k,**meta,geo=g,time=t,value=v,flag=fl if isinstance(fl,str) else ''))
    return pd.DataFrame(rows)
if __name__=='__main__':
    d=parse(sys.argv[1]); d.to_csv(sys.argv[2],index=False,encoding='utf-8')
    print(d.shape); print(d.columns.tolist())
    for c in d.columns[1:8]: print(c, d[c].nunique(), d[c].unique()[:12])
