import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))); sys.path.insert(0,'.')
import time,numpy as np
from joblib import Parallel,delayed
from t12 import L,fit
def draw(J,law,seed,m):
    r=np.random.default_rng(seed); c=np.repeat(np.arange(J),m); n=c.size
    w=r.normal(size=(J,2))[c]
    p=r.uniform(*law[1:],J) if law[0]=="u" else r.beta(law[1],law[1],J)
    a=(r.random(n)<p[c]).astype(int); u0=r.uniform(.1,.7,J)[c];u1=r.uniform(.2,.8,J)[c]
    f=L._covariate_frame(w);f["A"]=a;f["Y"]=(r.random(n)<np.where(a==1,u1,u0)).astype(float);f["cluster"]=c
    return f
CELLS={"j40":(40,("u",.42,.58),200),"j50":(50,("u",.1,.9),20),"j68":(68,("b",.25),20)}
T={"ate":.1,"ey1":.5,"ey0":.4,"rr":1.25,"or":1.5}
def one(c,s):
    import warnings; warnings.simplefilter('ignore')
    J,law,m=CELLS[c]
    for k in range(200):
        f=draw(J,law,[342,sorted(CELLS).index(c)+1,s+1,k+1],m)
        if not L.shares_vary(f): continue
        r=fit(f)
        if r["ate"].support.row!="T12": continue
        o=[]
        for q,v in T.items():
            e=r[q]; o.append((e.ci[0]<=v<=e.ci[1], np.log(e.psi/v) if q in("rr","or") else e.psi-v, e.std_error, e.support.label=="supported" and e.support.row=="T12", e.reference_df is None))
        return k+1,o
    raise RuntimeError
_a=sys.argv
if __name__!="__main__": sys.argv=["x","0","none"]
R=int(sys.argv[1])
for c in ([] if sys.argv[-1]=="none" else (sys.argv[2:] or CELLS)):
    t0=time.time(); z=Parallel(4)(delayed(one)(c,s) for s in range(R))
    print(c,"attempts",np.mean([q[0] for q in z]),"sec",round(time.time()-t0,1))
    x=np.array([q[1] for q in z],float)
    for i,k in enumerate(T):
        y=x[:,i]; print("  %s cov %.4f SEratio %.4f bias/sd %.3f sup %.3f normal %.3f"%(k,y[:,0].mean(),y[:,2].mean()/y[:,1].std(ddof=1),y[:,1].mean()/y[:,1].std(),y[:,3].mean(),y[:,4].mean()),flush=True)
sys.argv=_a
