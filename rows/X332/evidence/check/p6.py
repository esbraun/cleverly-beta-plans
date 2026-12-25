from proto import *
# rule copies "treat everyone" (or nearly): native contrast vs contrast(), curve variance, and what a pair rule would add
import inspect
from cleverly.inference import results as R
calls=[]; old=R.smooth_contrast
def spy(*a,**k): calls.append(k.get("name")); return old(*a,**k)
R.smooth_contrast=spy
seen={"zero":0,"near":0}
for cv in (True,False):
  done=set()
  for s in range(60):
    d,g=law(500,s,"const"); 
    if True: d["Y"]=np.random.default_rng([7,s]).binomial(1,expit(.2+.5*d.W1+.45*d.A)).astype(float)
    calls.clear()
    res=fit(d,g,known=[Static(1,name="all")],cv_evaluation=cv,seed=s)
    at=np.asarray(res.repeats[0].nuisance.folds.assignment); dv=np.asarray(res.repeats[0].nuisance.regimes.values)[:,1,0]
    k=int((dv==0).sum()); kind="same" if k==0 else "near" if k<=3 else None
    if kind is None or kind in done: continue
    native=[e for n,e in res.estimates.items() if n.startswith("ate_learned")][0]
    names=[n for n in res.estimates if n.startswith("ey_")]; ncalls=len(calls)
    pr=pairs(d,at); T,m,nv=transfer(res,d,g,pr); c=C(T,m/m.sum()); 
    if kind=="same" and c<=0: continue
    done.add(kind)
    lv=[n for n in names if "learned" in n][0]; kn=[n for n in names if n!=lv][0]
    ctr=res.contrast(lambda x: x[0]-x[1],[lv,kn]) if True else None
    print("cv_evaluation",cv,kind,"rows that differ",k,"smooth_contrast calls while fitting",ncalls,"C/var(value) %.3g"%(c/res[lv].variance))
    print("   native   var %.3g ci %s p %s"%(native.variance,native.ci,native.pvalue)); print("   contrast var %.3g ci %s p %s label %s"%(ctr.variance,ctr.ci,ctr.pvalue,ctr.support.label if hasattr(ctr.support,'label') else ctr.support))
    print("   with C, Wald native would be +-%.4f"%(1.96*np.sqrt(native.variance+max(c,0))))
    if len(done)==2: break
