from surfaces import surfaces
from base import data,fit,warnings
from read import cuts,np
from check import check
from unittest.mock import patch
from cleverly.inference import results

orig = results.attributable
def capture(x,a,n,b,o,**kw):
    info["parts"] = a,n,b,o
    return orig(x,a,n,b,o,**kw)


for design,law,i in [("smooth","ordinary",20),("ids","few",2),("ids","few",3)]:
    d,t = data(law,i,design)
    info = {}
    with warnings.catch_warnings(record=True) as ws, patch.object(results,"attributable",capture), surfaces(info):
        warnings.simplefilter("always")
        f = fit(d,["par","paf"],design,id="Z")
    for k in ["par","paf"]:
        x = f[k]
        print(design,law,i,k,x.support.label,x.psi,x.ci,x.std_error,[w.category.__name__ for w in ws])
        print(check(d,info,x,k,t[k],False))
        for j in (0,1):
            print(j,max(((M[h].sum()/w.sum()*(1-.025**(1/m) if m else 1),
                          m,r,len(h),list(y),cr) for a,m,r,y,h,H,G,U,M,w,cr
                         in cuts(d,info,k) if a==j and m<10),default=None))

d,t = data("ref_p2",25)
info = {}
with warnings.catch_warnings(), patch.object(results,"attributable",capture), surfaces(info):
    warnings.simplefilter("ignore")
    f = fit(d,t,id="Z")
a,n,B,O = info["parts"]
J = a.population.nodes[0].taken==0
for j,m,r,y,h,H,G,U,M,w,cr in cuts(d,info,"paf"):
    if j==0 and len(h)==505 and m==1:
        T = .025 if y[0] else .975
        mask = np.isin(np.arange(len(w)),h)
        b = np.average(np.where(mask,T,info["B"]),weights=w)
        o = np.average(np.where(mask&J,T,info["O"]),weights=w)
        np.testing.assert_allclose([b,o],[B+np.average(mask*(T-info["B"]),weights=w),
                                         O+np.average(mask*J*(T-info["O"]),weights=w)],atol=1e-12,rtol=0)
        print("direct",B,O,b,o,B/O-b/o)
        break
else:
    raise AssertionError("missing reference cut")

from base import pd
rng = np.random.default_rng([0xA9C428B1,3,732])
w,a = rng.binomial(1,.5,(2,2000))
r = rng.binomial(1,np.where(a*w,.002,.9))
y = rng.binomial(1,np.array([[.01,.30],[.05,.01]])[a,w])
d = pd.DataFrame(dict(A=a,W=w,R=r,Y=np.where(r,y,np.nan),Z=np.arange(2000)//4))
info = {}
with warnings.catch_warnings(), surfaces(info), patch.object(results,"attributable",capture):
    warnings.simplefilter("ignore")
    x = fit(d,["par","paf"],opts=dict(cross_fit=True,n_folds=5),id="Z")["paf"]
arm,n,B,O = info["parts"]
np.testing.assert_allclose([B,O],[info["B"].mean(),info["O"].mean()],atol=1e-12,rtol=0)
for j,m,r,v,h,H,G,U,M,wt,cr in cuts(d,info,"paf"):
    if j==1 and not m and len(h)==sum(w) and w[h].all():
        old = O-G[h]@U[h]/len(w)
        new = O-info["O"][h][a[h]==j].sum()/len(w)
        direct = np.where(w*a,0,info["O"]).mean()
        assert abs(new-direct)<1e-12 and abs(old-direct)>.001
        print("extrap",len(h),a[h].sum(),old,new,B/O-B/new)
        break
else:
    raise AssertionError("missing empty cut")
