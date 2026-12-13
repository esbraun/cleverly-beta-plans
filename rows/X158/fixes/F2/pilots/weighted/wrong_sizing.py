"""usage: wrong_sizing.py ROOT DIR : predictive pass probability of the wrong-outcome slope cells (R = 1,200 and others)."""
import json, sys
import numpy as np
root, d = sys.argv[1], sys.argv[2]
sys.path.insert(0, root); sys.path.insert(0, root + "/src")
from tests.studies import repeated_sizing as rs
from tests.studies import stratified_alternating_law as law
from tests.studies.canonical_stratified_incremental_msm import STUDY
m = STUDY.margins
print("margin", m.standardized_bias)
for which in ("new", "old"):
    for link in ("identity", "logit"):
        T = law.l2_truths(link)
        D = [json.loads(x) for x in open(f"{d}/w-{which}-{link}.jsonl")]
        names = [k for k in T if k.startswith("msm[a]")]
        est = np.array([[x[k][0] for k in names] for x in D])
        b = {f"fam/{k}": (est[:, i].mean() - T[k]) / est[:, i].std(ddof=1) for i, k in enumerate(names)}
        C = np.corrcoef(est.T)
        idx = {f"fam/{k}": i for i, k in enumerate(names)}
        corr = lambda labels: C[np.ix_([idx[l] for l in labels], [idx[l] for l in labels])]
        corr2 = lambda labels: C[np.ix_([idx.get(l, idx.get("fam/" + l)) for l in labels], [idx.get(l, idx.get("fam/" + l)) for l in labels])]
        out = []
        for R in (1200, 1600, 2000):
            try:
                p = rs.property_bias_pass_probability(m, b, len(D), {"fam": R}, corr2)
            except Exception as e:
                p = f"err {e!r}"
            plug = float(np.prod([rs.bias_equivalent_probability(m, v, R) for v in b.values()]))
            out.append(f"R={R}: pred {p if isinstance(p,str) else round(p,4)} plug-in {plug:.4f}")
        print(which, link, {k.split('/')[1]: round(v, 3) for k, v in b.items()}, "|", "; ".join(out))
