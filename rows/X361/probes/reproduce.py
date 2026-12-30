"""Run from probes. Public intervals on paired draws of law two."""
import sys, warnings, csv
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[1]/"evidence"))
import measure as M
import numpy as np
from sklearn.linear_model import LinearRegression
from cleverly.estimators import DRTMLE

def record(r, target, w):
    e = next(iter(r.estimates.values()))
    return [e.psi, e.plugin_std_error, *e.ci, int(e.ci[0]<=target<=e.ci[1]),
            e.support.value if hasattr(e.support,"value") else e.support.label,
            int(all(x.passed for x in M.score_check(r).rows if x.kind not in ("identity","diagnostic"))),
            "|".join(sorted({x.category.__name__ for x in w}))]

if __name__=="__main__":
    p=Path("repro.csv")
    done=len(p.read_text().splitlines())-1 if p.exists() else 0
    with p.open("a",newline="") as h:
        out=csv.writer(h,lineterminator="\n")
        if not h.tell(): out.writerow("seed k psi se lo hi hit label pass warnings".split())
        for j in range(done,400):
            s,k=36100+j//2,("tree","cubic")[j%2]
            f,_=M.draw("two","continuous",1000,np.random.default_rng([s,1000]))
            with warnings.catch_warnings(record=True) as w:
                warnings.simplefilter("always")
                r=DRTMLE(outcome_learner=LinearRegression(),cross_fit=False,
                    simultaneous=False,random_state=0,estimands=("ate",),**M.reduced(k)).fit(
                    f,outcome="Y",treatment="A",covariates=["V","W"],
                    treatment_probabilities={0:"p0",1:"p1"}).single()
                out.writerow([s,k,*record(r,1,w)])
                h.flush()
    a=M.pd.read_csv(p)
    print(a.head(2).to_string())
    for key,g in a.groupby(["k","label"]):
        print(key,len(g),g.hit.mean(),g.se.mean()/g.psi.std(),g["pass"].mean(),g.warnings.fillna("-").value_counts())
