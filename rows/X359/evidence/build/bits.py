from pathlib import Path
import sys, warnings, numpy as np, cleverly
here=Path(__file__).parent
tree=sys.argv[1]
module=Path(cleverly.__file__).resolve().relative_to(Path.cwd())
assert module==Path(tree+"/src/cleverly/__init__.py")
print(module.as_posix(),flush=True)
from tests.unit import test_drtmle_projection as p, test_composite_missing_data as missing
from cleverly.estimators import DRTMLE,TMLE
from sklearn.linear_model import LinearRegression,LogisticRegression
warnings.simplefilter("ignore")
rows=[]
def record(label,r):
    for name,e in r.estimates.items():
        stats=[e.psi,e.plugin_std_error]
        if e.supplies_inference:
            stats.extend([e.std_error,*e.ci])
        rows.append(" ".join([label,name,e.inference,*[float(v).hex() for v in stats]]))
f=p.law_p(1000,p.LAW_P_SEED)
for guard in [(),("Q",),("g",),("Q","g")]:
    for order in ("drtmle","benkeser"):
        est=DRTMLE(estimands=("ate","ey1","ey0"),guard=guard,update_order=order,
                   outcome_learner=LogisticRegression(),treatment_learner=LogisticRegression(),
                   cross_fit=False,random_state=0,simultaneous=False,**missing._reduced_learners())
        for strata in [None,["S"]]:
            r=est.fit(f.assign(S=np.arange(len(f))%2),outcome="Y",treatment="A",covariates=["W1","W2"]+(strata or []),strata=strata).single()
            record(str((guard,order,strata)),r)
    record("missing"+str(guard),missing._oracle_fit(missing.LAWS[0],guard=guard))
for known in [None,p.G_TIED]:
    l=p.Law(p.G_TIED,p.law.Q)
    record("empty"+str(known is None),p.fit(l.frame,p.estimator(p.G_TIED,p.Q_WRONG_ARM1,guard=()),known=known))
record("TMLE",TMLE(estimands=("ate",),cross_fit=False,outcome_learner=LogisticRegression(),treatment_learner=LogisticRegression(),random_state=0).fit(f,outcome="Y",treatment="A",covariates=["W1","W2"]).single())
out="\n".join(rows)+"\n"
(here/f"bits-{tree}.txt").write_text(out,newline="\n")
print(len(rows),"estimates")
if tree=="tmle":
    assert out==(here/"bits-base.txt").read_text()
    print("bitwise equal")
