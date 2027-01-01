import hashlib, json, os, sys, warnings
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression as LR, LinearRegression
import cleverly
from cleverly.estimators import TMLE, AdaptiveIPTW
from cleverly.estimators.serialize import dumps, loads
from cleverly.inference import interval_reference
from cleverly.interventions import Rule, Static
from cleverly.longitudinal import DynamicRegimen, LTMLE
from cleverly.longitudinal.estimator import _refit_bound

assert Path(cleverly.__file__).parent == Path(os.environ["PYTHONPATH"].split(os.pathsep)[0]) / "cleverly"

if len(sys.argv) == 4:
    a,b,m = [dict(map(json.loads,Path(p).read_text().splitlines())) for p in sys.argv[1:]]
    assert a.keys() == b.keys() == m.keys() and len(m) == 14
    counts = [0,0,0]
    for k,o in m.items():
        assert o.keys() == a[k].keys() == b[k].keys()
        for s,x in o.items():
            if s == "warnings":
                assert x == a[k][s] == (a if "1." in k else b)[k][s]
                continue
            if s.startswith("fit"):
                assert str(x) == str(o[s.replace("fit","load")])
            left = "1." in k and ("[d" in s or k == "point1.1")
            assert str(x) == str((a if left else b)[k][s]), (k,s)
            counts[0 if str(a[k][s]) == str(b[k][s]) else 1 if left else 2] += 1
    print("both, first only, second only", counts)
    sys.exit()

def read(e):
    def ref(**kw):
        v = interval_reference(e, **kw)
        return [v.lower, v.upper, v.std_error, v.interval_scale, v.reference,v.df,v.acceleration,v.supplies_inference]
    return dict(point=e.psi, curve=hashlib.sha256(e.influence_curve.tobytes()).hexdigest(),
                var=e.variance, status=e.inference,
                stats=[e.std_error,e.ci,e.pvalue] if e.supplies_inference else None,
                label=e.support.label, reason=e.support.reason, scale=e.interval_scale,
                added=e._added, split=e._split_added, own=ref(),
                moved=ref(psi=e.psi+.001, std_error=.01))

def fit(k, hit, rep):
    n = 1600
    r = np.random.default_rng(76009)
    w, a, b = r.integers(2, size=(3,n))
    x = r.normal(size=n)
    y = r.binomial(1, .32+.1*w+.12*a)
    if k == "adaptive":
        w = r.binomial(1,.12,n)
        a = r.binomial(1,.09,n)
    if hit:
        y[(w*a == 1) & ((x > 0) | (k != "visits"))] = 0
        y[np.flatnonzero((w*a == 1) & (x <= 0))[0]] = 1
    d = pd.DataFrame(dict(W=w, X=x, A=a, B=b, Y=y))
    opt = dict(n_folds=5, repeats=rep, random_state=71, simultaneous=False)
    def wide(h):
        return np.asarray(h["W"]).astype(int)
    def narrow(h):
        return wide(h)*(np.asarray(h["X"]) > 0)
    if k == "visits":
        rule = DynamicRegimen("d", (0, narrow), rule_kind="known")
        return LTMLE({"never":0, "w":DynamicRegimen("w",(0,wide),rule_kind="known"), "d":rule}, pseudo_learner=LinearRegression(), reference="never", outcome_learner=LR(),
                     treatment_learner=LR(), **opt).fit(
            d, treatment=["B","A"], baseline=["W","X"], outcome="Y")
    args = dict(outcome="Y", treatment="A", covariates=["W","X"])
    if k == "ratio":
        d["Y"] = r.binomial(1, np.where(a,.95,.99))
        return TMLE(estimands=["ey","rr"], outcome_learner=LR(), treatment_learner=LR(),
                    **opt).fit(d, **args).single()
    opt["interventions"] = [Static(0,name="never"), Rule(wide,"w",rule_kind="known"),
                            Rule(narrow,"d",rule_kind="known")]
    if k == "adaptive":
        return AdaptiveIPTW(reduced_outcome_learner=LR(), **opt).fit(
            d, treatment_probabilities=np.tile([.91,.09],(n,1)), **args).single()
    return TMLE(estimands=["ey_regime","ate_regime"], reference="never",
                treatment_learner=LR(), outcome_learner=LR(), **opt).fit(d, **args).single()

for k in ("point","visits","adaptive","ratio"):
    for hit in range(1 if k == "ratio" else 2):
        for rep in (1,3):
            with warnings.catch_warnings(record=True) as ws:
                warnings.simplefilter("always")
                f = fit(k,hit,rep)
                out = {}
                def save(tag, items):
                    for name,e in items.items():
                        out[tag+"/"+name] = read(e)
                for tag,g in [("fit",f),("load",loads(dumps(f)))]:
                    save(tag,g.estimates)
                    keys = [s for s in g.estimates if s.startswith("ey")]
                    for j in range(1,len(keys)):
                        pair = [keys[j],keys[0]]
                        c = g.contrast(lambda v:v[0]-v[1],pair)
                        save(tag+"-diff",{keys[j]:c})
                for i,draw in enumerate(f.repeats):
                    if k == "visits":
                        items = _refit_bound(f,draw,f.config.g_bounds).estimates
                    else:
                        items,_ = f.estimator.retarget(f.data,draw.nuisance,
                            estimands=tuple(f.config.estimands),g_bounds=f.config.g_bounds)
                    save("replay"+str(i),items)
                out["warnings"] = [(w.category.__name__,str(w.message)) for w in ws]
                print(json.dumps([f"{k}{hit}.{rep}",out],default=float),flush=True)
