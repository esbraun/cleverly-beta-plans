"""S2 cells treated whole: J clusters of 20, `treated` of them treated. Usage: whole.py R"""
import sys; sys.path.insert(0,'.'); sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from t12c import *
def draw_whole(J,k,seed):
    r=np.random.default_rng(seed); c=np.repeat(np.arange(J),20)
    w=r.normal(size=(J,2))[c]; a=(r.permutation(J)<k).astype(int)[c]
    f=L._covariate_frame(w);f["A"]=a;f["Y"]=(r.random(c.size)<r.uniform(.15,.65,J)[c]+.1*a).astype(float);f["cluster"]=c
    return f
def one(J,k,s):
    import warnings; warnings.simplefilter('ignore')
    r=fit(draw_whole(J,k,[343,J,s+1]))
    return [v for q,t in T.items() for e in [r[q]] for v in (e.ci[0]<=t<=e.ci[1],np.log(e.psi/t) if q in("rr","or") else e.psi-t,e.std_error,e.support.row=="T12" and e.support.label=="supported")]
R=int(sys.argv[1])
for J,k in ((80,40),(110,41)):
    x=np.array(Parallel(4)(delayed(one)(J,k,s) for s in range(R)),float); print(f"j{J}w attempts 1")
    for i,q in enumerate(T): print("  %s cov %.4f SEratio %.4f sup %.3f"%(q,x[:,4*i].mean(),x[:,4*i+2].mean()/x[:,4*i+1].std(ddof=1),x[:,4*i+3].mean()),flush=True)
