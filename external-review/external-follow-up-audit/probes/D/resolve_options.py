"""Single-data comparisons on two known laws. No Monte Carlo and no registered run."""
import platform
import sys
import warnings
from importlib.metadata import version
from pathlib import Path

root = Path(sys.argv[1]).resolve()
sys.path[:0] = [str(root), str(root/"src")]
import numpy as np
from cleverly.estimators import TMLE
from cleverly.inference.bootstrap import BootstrapResult
from cleverly.interventions import Shift, Scale
from tests import discrete_law
from tests.discrete_law_longitudinal import CellMeans
from tests.studies import canonical_shift_policies as shift

np.random.seed(712)
print(platform.platform(),platform.python_version(),{m:version(m) for m in
       ("numpy","pandas","scipy","scikit-learn","cleverly")})

def test(label, expectation, fn):
    print(label,"expect",expectation)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        try:
            fn()
        except Exception as exc:
            print("error",type(exc).__name__,str(exc))
        print("warnings",sorted(set((w.category.__name__,str(w.message)) for w in caught)))

def boot(b,target):
    r = TMLE(outcome_learner=CellMeans(),treatment_learner=CellMeans(),
             estimands=(target,),cross_fit=False,simultaneous=False,n_jobs=1,
             random_state=712,n_bootstrap=b).fit(
                discrete_law.frame(),outcome="Y",treatment="A",covariates=["W"]).single()
    e = r[target]
    z = e.bootstrap
    print("point",e.psi,e.ci,e.support)
    print("bootstrap",z.interval,z.n_replicates,z.n_failed,z.diagnostic,z.support,
          "CI",z.ci,"range",min(z.draws),max(z.draws),"first",z.draws[:3].tolist())
    if b<=3:
        print(r.summary())

# Conditional on a fixed ordered set of B+1 possible pivotal errors, check each rank.
# A target error x and B draws d produce percentile limits containing truth iff
# min quantile(d) <= x <= max quantile(d). The span is an upper bound.
for b in (3,20,200):
    ordered = np.arange(b+1,dtype=float)-b/2
    spans,inside = 0,0
    for i,x in enumerate(ordered):
        draws = np.delete(ordered,i)
        z = BootstrapResult({"x":draws},b,0,"iid").interval("x",.05)
        lo,hi = z.ci
        assert min(draws) <= lo < hi <= max(draws)
        spans += int(min(draws) <= x <= max(draws))
        inside += int(lo <= x <= hi)
    assert spans==b-1 and inside>0
    print("rank check",b,"span",spans,"of",b+1,"inside on equally spaced grid",inside)
for b,t in [(3,"ate"),(20,"ate"),(200,"ate"),(3,"rr")]:
    test(("bootstrap",b,t),"supported" if b==200 else "experimental, count warning or refusal",
         lambda:boot(b,t))

dgp = shift.shift_dgp(curvature=shift.PRIMARY_CURVATURE)
frame,_ = dgp.sample(2000,policies=shift.POLICIES,seed=712,backend="pandas")
def policy(p,bins):
    edges = tuple(map(float,shift.bin_edges(np.asarray(frame["A"]),bins)))
    model = TMLE(policies=(Shift(0.,cap=None,name="natural course"),p),
                 outcome_learner=shift.QuadraticShiftOutcome(),
                 treatment_learner=shift.OracleShiftDensity(dgp,edges),
                 density_bins=bins,cross_fit=False,simultaneous=False,max_iter=100,
                 tol=1e-10,n_jobs=1,random_state=712)
    r = model.fit(frame,outcome="Y",treatment="A",covariates=list(dgp.covariate_names)).single()
    for name,e in r.estimates.items():
        print(name,e.psi,e.ci,e.support)
for p,bins in [(Shift(d,cap=3.,name="rule"),320) for d in (.5,1.,2.)]+[
    (Shift(.5,cap=3.,name="rule"),20),(Shift(.5,cap=3.,name="rule"),4),
    (Scale(1.1,cap=None,name="rule"),320)]:
    test((p,bins),"supported for measured +.5 cap 3 at 320 bins, check scope elsewhere",
         lambda:policy(p,bins))

