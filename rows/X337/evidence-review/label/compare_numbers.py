"""Estimates, SEs, intervals, bands and floors, without support text, for a comparison by cmp."""
from common import *
def ci(x):
    try: return x.ci
    except Exception as z: return type(z).__name__
out=open(sys.argv[1],"w")
def rec(tag,r):
    print(tag,len(r.estimates))
    for n,x in r.estimates.items(): print(tag,n,repr(x.psi),repr(x.variance),repr(x.std_error),ci(x),x.inference,None if x.bootstrap is None else x.bootstrap.ci if hasattr(x.bootstrap,"ci") else repr(x.bootstrap)[:60],file=out)
    try:
        for j in r.diagnostics.score_equations().rows: print(tag,j.regimen,j.cause,j.horizon,j.outcome_floor,file=out)
    except Exception as z: print(tag,type(z).__name__,file=out)
    if r.simultaneous: print(tag,r.simultaneous.bands,file=out)
    if getattr(r,"bootstrap_band",None): print(tag,r.bootstrap_band.bands if hasattr(r.bootstrap_band,"bands") else "",file=out)
    for b in ((.05,1.0),r.config.g_bounds):
        try:
            for n,x in m._refit_bound(r,r.repeats[0],b).estimates.items(): print(tag,"replay",b,n,repr(x.psi),repr(x.variance),ci(x),file=out)
        except Exception as z: print(tag,"replay",type(z).__name__,file=out)
e,d,k=case("G13.cross_fitted")
rec("folds",fit(e,d,k)); rec("band+restricted",fit(e,d,k,simultaneous=True,restricted_horizons=(2,3)))
rec("repeats",fit(e,d,k,repeats=2,random_state=0)); rec("boot",fit(e,d,k,n_bootstrap=20,random_state=1,simultaneous=True))
for a in (0,1): rec(f"iso{a}",fit(*sparse_iso(a),simultaneous=True))
for row in ("G02","G12","G17.survival","G17.three_arm","G08.cross_fitted","G44.law_s","G48.in_sample","G62.msm","G60.competing","G31.competing","G31.weighted_per_horizon","G67.refit_in_sample_brr","G67.linearized_in_sample_jkn"):
    try: rec(row,fit(*case(row)))
    except Exception as z: print(row,type(z).__name__,str(z)[:80])
