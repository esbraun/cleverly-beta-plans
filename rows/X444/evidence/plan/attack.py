"""Test the existing floor on ordinary, unequal sites. No library edits."""
from frequency import *
from dataclasses import replace
import cleverly.longitudinal.estimator as engine
assert "scratch" in engine.__file__
original=engine._follow_arms
def prefix(data,fits):
    return original(data,[replace(f,policy=()) for f in fits])
for k,mult in [(8,1),(4,1),(3,1),(2,1),(4,5),(8,10)]:
    rng=np.random.default_rng([seed,74,k,mult,1])
    d=draw(rng,24,k,size=30*mult)
    d=d[(d.g==0)|(d.groupby("g").cumcount()<30)].reset_index(drop=True)
    for cls in (IPSI,LTMLE):
        for fn in (original,prefix):
            engine._follow_arms=fn
            e,w=fit(cls,d)
            print(k,mult,len(d),cls.__name__,fn.__name__,e.effective_clusters,e.reference_df,
                  e.psi,e.ci if e.supplies_inference else "withheld",e.inference,e.supplies_inference,e.support.label,w,flush=True)
        engine._follow_arms=original
print("positive vs Kish for 8 high,16 low, observed arms segregated, g=.5")
for p in [0,1e-12,.01,.25,.5]:
    z=np.r_[np.full(8,1-p),np.full(16,p)]
    print(p,(z>0).sum(),z.sum()**2/(z@z))
