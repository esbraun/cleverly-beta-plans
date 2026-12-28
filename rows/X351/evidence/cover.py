"""Coverage of the slope of the effect in an age-like modifier (truth 1 per SD), 300 rows, in sample, before and after."""
import sys,probe,prototype,warnings,numpy as np
from multiprocessing import Pool
import cleverly.estimators.targeting as T
def go(a):
    how,rule,s=a
    if how=="after": prototype.install("info")
    else: T.solve_one_step=prototype.shipped
    r=probe.job(("age",300,"difference","in_sample",rule,"iterative" if how=="newton" else "one_step",s,(50,60)))
    if len(r)==2: return (how,rule),None
    lo,hi=(float(x) for x in r[3].split(" ci ")[1].split()[0].split(","))
    return (how,rule),(r[1],r[2],lo<=1<=hi,r[4],hi-lo)
if __name__=="__main__":
    J=[("before",ru,s) for ru in("relative","scaled_var") for s in range(int(sys.argv[1]))]+[(h,ru,s) for h in("newton","after") for ru in("relative","scaled_var") for s in range(int(sys.argv[2]))]
    R={}
    with Pool(4) as p:
        for k,v in p.imap_unordered(go,J,4): R.setdefault(k,[]).append(v)
    for k,v in R.items():
        g=np.array([x for x in v if x],float); print(k,len(g),"failed",len(v)-len(g),f"mean {g[:,0].mean():.3f} sd {g[:,0].std():.3f} mean se {g[:,1].mean():.3f} cover {g[:,2].mean():.3f} solved {g[:,3].mean():.2f} width {g[:,4].mean():.2f}")
