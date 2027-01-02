"""Price and coverage of plan rev 1 (withhold all) against a sized rule, on exposed fits only.

Sized rule: at each flagged visit eta_i = w_i sum_{flagged cells} h C x'a, missing variance
(3/m) sum eta^2 / n^2, m = Kish count of eta (rule of three, event distance 1, no netting).
Withhold when missing/(missing+reported) > .10, the shipped X343 line; else show (as today).
usage: narrow.py law lo hi
"""
from lib import *
from collections import Counter, defaultdict
from check import fit, design
from cleverly.longitudinal import DynamicRegimen
import time
LAWS={ # n, P(A), P(B=1), (h1a,h1b), (h2a,h2b); plans a=(1,1) b=(0,1)
 "hard":(2400,.5,.06,(.2,.2),(.055,.001)),
 "ord":(600,.5,None,(.2,.2),(.01,.2)),
 "early_rare":(600,.5,None,(.02,.02),(.01,.01)),
 "small":(200,.5,None,(.2,.2),(.03,.2)),
 "thin_a":(1000,.1,None,(.1,.1),(.03,.1)),
 "low_both":(2000,.5,None,(.01,.01),(.003,.003)),
 "late":(1500,.5,.2,(.1,.1),(.02,.05)),
}
def draw(law,i):
    n,pa,pb,h1,h2=LAWS[law]
    r=np.random.default_rng([0x401,200+list(LAWS).index(law),i]); w=r.integers(2,size=n); a=(r.random(n)<pa)*1
    y=r.random(n)<np.where(a,*h1)
    b=np.where(y,np.nan,(r.random(n)<(pb or .5))*1.)
    z=y|(r.random(n)<np.where(a,*h2))
    d=dict(W=w,A=a,B=b,Y1=y*1.,Y2=z*1.,wt=1.)
    if pb: d.update(late=True,both=True)
    R=lambda k:1-(1-h1[k])*(1-h2[k])
    return pd.DataFrame(d),{"msm_regimen[a]":R(0)-R(1),"msm_regimen[intercept]":R(1)}
def share(res,name,z=1):
    m=res.msm_fits[0]; e=res.estimates[name]; a=np.linalg.inv(m.projection.jacobian)[list(m.model.terms).index(name[12:-1])]; w=m.fits[0].obs_weights; x=np.asarray(m.model.design)
    eta=defaultdict(lambda:0.)
    for k,f in enumerate(m.fits):
        for t in constant_nodes(f):
            c=np.where(f.scored_nodes[t-1].trained_on,f.scored_nodes[t-1].clever,0.)
            eta[t]=eta[t]+w*m.model.weights[:,k]*c*(x[:,k]@a)
    miss=0.
    for v in eta.values():
        s=v**2
        if s.sum()>0: miss+=3/(s.sum()**2/(s**2).sum())*s.sum()
    miss/=len(w)**2
    return miss/(miss+e.plugin_std_error**2)
if __name__=="__main__":
    warnings.simplefilter("ignore"); t=time.time(); law=sys.argv[1]; lo,hi=map(int,sys.argv[2:4]); c=Counter(); S=[]
    for i in range(lo,hi):
        d,truth=draw(law,i)
        m=(d.Y1==0)&((d.B==1) if LAWS[law][2] else True)
        if all(d.Y2[m&(d.A==k)].sum() for k in (0,1)): continue
        c["exposed"]+=1
        try: r=fit(d,SDR)
        except Exception as x: c[type(x).__name__]+=1; continue
        for name,h in hits(r).items():
            if not h: continue
            e=r.estimates[name]
            if e.inference!="influence_curve" and e.inference!="sparse_arm_plugin": c[name[12:-1],e.inference]+=1; continue
            cov=bool(e.ci[0]<=truth[name]<=e.ci[1]); s=share(r,name); S.append(s)
            c[name[12:-1],"sized shows" if s<=.10 else "sized withholds","covers" if cov else "misses"]+=1
    print(law,hi-lo,{str(k):v for k,v in c.items()},"share q",np.round(np.quantile(S,[0,.5,1]),3) if S else "",round(time.time()-t),"s")
