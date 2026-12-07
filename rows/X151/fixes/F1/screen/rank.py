import pickle, numpy as np
A=pickle.load(open('cand.pkl','rb'))
cands=list(next(iter(A.values())).keys())
out=[]
for c in cands:
    unsafe=[]; spec=0; cal=0; wid=[]
    for cell,rows in A.items():
        r=rows[c]
        if r['sup']>=0.05 and r['cov_sup']<0.93: unsafe.append((cell[0],cell[1],cell[2],round(r['sup'],2),round(r['cov_sup'],3)))
        if r['sup']>=0.95 and r['cov_sup']>=0.93: spec+=1
        cal+=r['sup']
    out.append((len(unsafe),-spec,c,unsafe,cal))
for u,s,c,un,cal in sorted(out, key=lambda x:(x[0],x[1])):
    print(u,-s,round(cal,1),c, un[:3])
