import sys, numpy as np, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/plans-c/rows/X130/c-probe")
sys.path.insert(0,"/tmp/claude-0/-home-user/29d1a2e2-f2d1-5474-a3e1-23484ea4bada/scratchpad/wt"); sys.path.insert(0,"/tmp/claude-0/-home-user/29d1a2e2-f2d1-5474-a3e1-23484ea4bada/scratchpad/wt/src")
from tests.studies.refuter_calibration_longitudinal import draw_end_of_study
from probe import basis, oof
from scipy.special import expit
def stats(a,p,b,rng,M=199):
    q,_=np.linalg.qr(b)
    st=lambda y: np.mean((q@(q.T@(y-p)))**2)
    s=st(a); null=np.array([st(rng.binomial(1,p).astype(float)) for _ in range(M)])
    v=rng.random(); pv=(1+np.sum(null>s)+v*np.sum(null==s))/(M+1)
    return s, null.mean(), pv
res={k:[] for k in ("oracle","ok","drop")}
for k in range(int(sys.argv[1])):
    f=draw_end_of_study(1000,5000+k); rng=np.random.default_rng(6000+k)
    h=f[["W1","W2","A1","L2"]].to_numpy(); a=f["A2"].to_numpy(); b=basis(h)
    pt=expit(-0.3+0.4*h[:,0]-0.3*h[:,1]+0.8*h[:,2]+0.5*h[:,3])
    for name,p in (("oracle",pt),("ok",oof(h,a,k)),("drop",oof(h[:,:3],a,k))):
        res[name].append(stats(a,p,b,rng))
print("basis columns", b.shape[1])
for name,r in res.items():
    r=np.array(r); print(name,"mean nS/mean nS*",(r[:,0].mean()/r[:,1].mean()).round(3),
      "rej5%",np.mean(r[:,2]<=0.05).round(3),"p==1/200 (only Bonferroni k>=6 rejection)",np.mean(r[:,2]<=0.0051).round(3))
