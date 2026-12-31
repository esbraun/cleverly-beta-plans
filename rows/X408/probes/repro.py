"""Run from workspace root on f692d5fe, one BLAS thread."""
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[1]/"evidence"))
from common import *
import cleverly
assert Path(cleverly.__file__).resolve().is_relative_to(Path("tmle/src").resolve())
warnings.resetwarnings()
np.random.seed(408001)
def seeded(d, m="iterated_mean", **kw):
    opts=dict(outcome_learner=T2().set_params(random_state=408002),
              treatment_learner=LogisticRegression(random_state=408003), random_state=408004)
    return fit(d,m,**(opts|kw))

def total(r,lab="rule",k=2):
    return r.contrast(lambda x:float(x.sum()), [f"cif_regimen[{lab}, {c} @ t={k}]" for c in "PQ"],scale="level")

if __name__=="__main__":
    d=law(408005,p=(.5,.999))
    print("followers, survivors",sum(d.W==d.A),sum((d.W==d.A)&(d.E2==0)), "truth",.9995)
    for m in ("hazard","iterated_mean"):
        with warnings.catch_warnings(record=True) as logs:
            warnings.simplefilter("always")
            r=seeded(d,m)
            e=total(r)
            print(m,r.converged,line(e),r.incidence_total().to_string(index=False))
            print(set((w.category.__name__,str(w.message)[:240]) for w in logs))
        print("any",line(seeded(d,m,any_event=True).estimates["risk_regimen[rule @ t=2]"]))
        assert e.ci[0]>.9995
