import json, itertools, pandas as pd
def load(f):
    d=json.load(open(f,encoding='utf-8'))
    ids=d['id']; size=d['size']
    cats=[]
    for k in ids:
        idx=d['dimension'][k]['category']['index']
        inv=sorted(idx.items(), key=lambda x:x[1])
        cats.append([c for c,_ in inv])
    val=d['value']; st=d.get('status',{})
    rows=[]
    n=1
    for s in size: n*=s
    strides=[]
    acc=1
    for s in reversed(size): strides.insert(0,acc); acc*=s
    for key in set(list(val.keys())+list(st.keys())):
        i=int(key); comb=[]
        for s,stv in zip(size,strides): comb.append(i//stv % s)
        r={k:cats[j][comb[j]] for j,k in enumerate(ids)}
        r['value']=val.get(key); r['flag']=st.get(key,'')
        rows.append(r)
    return pd.DataFrame(rows), d.get('updated')
