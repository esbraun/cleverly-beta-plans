"""X151-F1 rev 3: rank the cand3.pkl candidates (unsafe cells, score, label agreement)."""
import pickle, numpy as np, sys
from scipy import stats
A=pickle.load(open('cand3.pkl','rb'))
RANDOM=("lnorm","geom","unif")
FLOORCELLS=[c for c in A if c[0] in ("floor9","floor10","equal100","equal40") and c[1] in ("ate","mean")]
base=('V0','raw')
def cpu(x,n): return stats.beta.ppf(0.995,x+1,n-x) if x<n else 1.0
out=[]
for c in next(iter(A.values())).keys():
    unsafe=[]; spec=0; r1=[]
    for cell,rows in A.items():
        r=rows[c]; n=r['nsup']
        if n>=100:
            bad = cpu(round(r['cov_sup']*n),n)<0.935
            rr=r['ratio_sup']; sd=rr*np.sqrt(0.55/n)
            bad |= (rr+2.576*sd)<0.93
            fixed = not cell[0].startswith(RANDOM)
            if fixed and r['sup']>=0.95 and not (0.96<=rr<=1.09): bad=True
            if bad: unsafe.append((cell[0],cell[1],cell[2],cell[3],round(r['sup'],2),round(r['cov_sup'],3),round(rr,3)))
        if r['sup']>=0.95 and r['cov_sup']>=0.935 and 0.96<=r['ratio_sup']<=1.09: spec+=1
        if cell in FLOORCELLS: r1.append(1-abs(r['sup']-rows[base]['sup']))
    out.append((len(unsafe),-spec,c,min(r1),unsafe))
for u,s,c,r1,un in sorted(out,key=lambda x:(x[0],x[1]))[:int(sys.argv[1]) if len(sys.argv)>1 else 15]:
    print(u,-s,"rule1 %.3f"%r1,c,un[:4])
