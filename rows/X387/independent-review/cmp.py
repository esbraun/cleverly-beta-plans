import pickle
from collections import Counter
c=Counter(); odd=[]
for s in (0,40):
    a,b=(pickle.load(open(f"{v}-{s}.pkl","rb")) for v in ("x387","x387base"))
    assert a.keys()==b.keys()
    for k in a:
        if a[k]==b[k] or repr(a[k])==repr(b[k]): c["same",k[1] if isinstance(a[k],str) else "ok", a[k][2] if not isinstance(a[k],str) else a[k]]+=1
        else: c["moved",k[0][1],k[1],b[k][2],a[k][2],b[k][3],a[k][3],a[k][0]==b[k][0]]+=1
for k,v in c.items(): print(v,k)
