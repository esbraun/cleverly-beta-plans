"""Compare unchanged outputs in independent interpreter processes."""
from pathlib import Path
from dataclasses import replace
import warnings,json,hashlib
import numpy as np
import cleverly
from cases import case
from tests.unit import test_adaptive_iptw_repeats as ai, test_policy_ratio_interval as ratio
from tests.unit.test_hidden_flag import _two
from tests.unit.test_correlated_contrast_interval import _pair
from cleverly.interventions.learned import mean_over_splits
from cleverly.inference.influence import median_estimates
from cleverly.estimators.serialize import dumps,loads
warnings.filterwarnings("ignore")
tree=Path(cleverly.__file__).resolve().parents[2].name
assert tree in ("base","tmle")
print("import",tree,flush=True)
out={}
def save(key,x):
    values=(x.psi,x.variance,x._added,x.plugin_std_error,*x.plugin_interval,x.pvalue if x.supplies_inference else np.nan)
    h=hashlib.sha256(np.asarray(values,float).tobytes()+x.influence_curve.tobytes()).hexdigest()
    out[key]=[h,x.inference,x.support.label,x.support.reason,x.variance_source,x.interval_scale,x._flag,x._inherited_flag,
        hashlib.sha256(repr((x.to_dict(),str(x.summary()),x.support)).encode()).hexdigest()]
def check(tag,f,levels=False):
    for label,fit in [("fit",f),("load",loads(dumps(f)))]:
        for k,x in fit.estimates.items():
            if tag=="paf True 3" and k in ("par","paf") and tree=="tmle":
                # Section 3.3 changes only the leverage multiplication here.
                parts=[r.estimates[k] for r in fit.repeats]
                base=float(np.median([p.variance+(p.psi-x.psi)**2 for p in parts]))
                full=float(np.median([p._split_variance+(p.psi-x.psi)**2 for p in parts]))
                lev=x.leverage.multiplier
                print(label,k,"base",base,"complete",full,"factor",lev,"old",full*lev,"new",x.variance,
                      "covariance",fit.covariance([k])[0,0])
                assert fit.covariance([k])[0,0]==x.variance==base*lev+(full-base)
                x=replace(x,variance=full*lev)
            if tag.startswith("estimated_weights") and k.startswith("ate"):
                assert x.inference=="estimated_weight_plugin" and x.support.label=="experimental"
                if tree=="tmle":
                    assert x._adaptive_checked and x._added>0
                out[tag+" "+label+" "+k]=[x.psi,x.inference,x.support.label]
            elif not levels or not k.startswith("ate"):
                save(tag+" "+label+" "+k,x)
for rep in (1,3):
    for missing in (False,True):
        check(f"paf {missing} {rep}",ratio._paf(missing,rep))
    for name in ai.CASES:
        f,*_=ai._case(name,ai.pd_frame.__wrapped__(),ai.c_frame.__wrapped__(),repeats=rep)
        check(f"{name} {rep}",f,name=="known_regimes")
for form in ("targeted","one_step"):
    for mode in "cluster constant continuous disjoint estimated missing estimated_weights plain even strata weight".split():
        key=mode+" "+form
        try:
            f=case(mode,form)
            check(key,f,mode in ("plain","even","strata","weight"))
        except Exception as exc:
            out[key]=[type(exc).__name__,str(exc)[:165]]
            print(key,out[key],flush=True)
for shared in (True,False):
    e=_pair(shared=shared)
    save("pair "+str(shared),e)
    save("ratio "+str(shared),ratio._ratio(e))
    save("unbounded "+str(shared),replace(e,bounds=None,components=None))
    if not shared:
        save("mover",median_estimates([{"x":e}]*3)["x"])
high=_two(1.4)
a,b=high.components
same=replace(high,components=(a,replace(b,_record=a._record)))
save("mean",mean_over_splits([{"ate":high},{"ate":same}],variance=lambda _:high.variance)["ate"])
p=Path(__file__).with_name("before.txt")
if tree=="base":
    p.write_text(json.dumps(out,indent=1)+"\n",encoding="utf8",newline="\n")
else:
    before=json.loads(p.read_text())
    for k in sorted(set(before)|set(out)):
        if before.get(k)!=out.get(k):print("changed",k,[j for j,(a,b) in enumerate(zip(before[k],out[k])) if a!=b])
    print(len(out),"compared",sum(len(v)>2 for v in out.values()),"estimates")
    assert before==out
