"""X151 S1: clustered TMLE intervals when cluster mass is concentrated (confirms alarm X150-F5).

Usage: python s1.py <cell> <R> <out.jsonl>   (one JSON line per replicate; resumes by skipping done reps)
       python s1.py truth                      (prints both truths)
Design and gates: design.md beside this file.
"""
import json, os, sys, warnings, zlib
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures
from _law import P, COV, g_true, Q_bin, expit

N = 2000
TAU = 0.8  # SD of the cluster random effect on the outcome logit (law "re")

def sizes(design):
    """Fixed cluster-size vector of a design at n = N (sums to N)."""
    if design == "single":
        return np.ones(N, int)
    if design.startswith("giant"):
        s = float(design[5:]); k = int(round(N * s))
        return np.r_[k, np.ones(N - k, int)]
    if design.startswith("equal"):
        J = int(design[5:]); base = np.full(J, N // J); base[: N - base.sum()] += 1
        return base
    if design == "tenlarge":  # 10 clusters of 5% each, 100 clusters share the other 50%
        return np.r_[np.full(10, N // 20), np.full(100, N // 200)]
    if design == "fewlarge":  # 4 clusters of 15% each, 96 clusters share the other 40%
        big = np.full(4, int(0.15 * N)); rest = N - big.sum(); small = np.full(96, rest // 96)
        small[: rest - small.sum()] += 1
        return np.r_[big, small]
    raise ValueError(design)

CELLS = {  # name: (law, design, cross_fit)  cross_fit None = library default
    "iid_single": ("iid", "single", None),
    "iid_giant0.1": ("iid", "giant0.1", None),
    "iid_giant0.3": ("iid", "giant0.3", None),
    "iid_giant0.5": ("iid", "giant0.5", None),
    "iid_giant0.7": ("iid", "giant0.7", None),
    "iid_giant0.9": ("iid", "giant0.9", None),
    "iid_equal201": ("iid", "equal201", None),
    "iid_fewlarge": ("iid", "fewlarge", None),
    "iid_giant0.9_insample": ("iid", "giant0.9", False),
    "iid_fewlarge_insample": ("iid", "fewlarge", False),
    "re_equal100": ("re", "equal100", None),
    "re_fewlarge": ("re", "fewlarge", None),
    "re_giant0.5": ("re", "giant0.5", None),
    "re_giant0.3": ("re", "giant0.3", None),
    "iid_tenlarge": ("iid", "tenlarge", None),
    "re_tenlarge": ("re", "tenlarge", None),
}

def draw(law, design, seed):
    rng = np.random.default_rng(seed)
    sz = sizes(design); cl = np.repeat(np.arange(sz.size), sz)
    W = rng.normal(size=(N, P)); A = rng.binomial(1, g_true(W))
    if law == "iid":
        p = Q_bin(A, W)
    else:
        b = rng.normal(scale=TAU, size=sz.size)[cl]
        p = expit(np.log(Q_bin(A, W) / (1 - Q_bin(A, W))) + b)
    Y = rng.binomial(1, p).astype(float)
    d = pd.DataFrame(W, columns=list(COV)); d["A"] = A; d["Y"] = Y; d["cl"] = cl
    return d, sz

def truth(law):
    rng = np.random.default_rng(20261206)
    W = rng.normal(size=(2_000_000, P))
    if law == "iid":
        return float((Q_bin(1, W) - Q_bin(0, W)).mean())
    b = rng.normal(scale=TAU, size=W.shape[0])
    lg = lambda a: np.log(Q_bin(a, W) / (1 - Q_bin(a, W)))
    return float((expit(lg(1) + b) - expit(lg(0) + b)).mean())

def learners():
    q = make_pipeline(PolynomialFeatures(2, interaction_only=True, include_bias=False), LogisticRegression(max_iter=2000))
    return q, LogisticRegression(max_iter=2000)

def run(cell, R, out):
    from cleverly import CausalStudy, PointTreatment, ATE
    law, design, cf = CELLS[cell]
    done = set()
    if os.path.exists(out):
        done = {json.loads(l)["rep"] for l in open(out) if l.strip()}
    # an in-sample cell draws the same data as its cross-fitted twin (paired comparison)
    base = zlib.crc32(cell.removesuffix("_insample").encode()) * 10_000
    with open(out, "a") as fh:
        for rep in range(R):
            if rep in done:
                continue
            d, sz = draw(law, design, base + rep)
            q, g = learners()
            kw = {} if cf is None else {"cross_fit": cf}
            row = {"cell": cell, "rep": rep}
            try:
                r = CausalStudy(d, design=PointTreatment(outcome="Y", treatment="A", adjustment=COV, cluster="cl")).identify(ATE(reference=0)).estimate(
                    outcome_learner=q, treatment_learner=g, random_state=rep, **kw)
                e = r["ate"]
                row.update(psi=float(e.psi), se=float(e.std_error), lo=float(e.ci[0]), hi=float(e.ci[1]), label=str(e.support.label))
                # pieces of the cluster variance (review 1, B1 and S3)
                ic = np.asarray(r.influence_curves["ate"], float)
                cl = d["cl"].to_numpy(); S = np.bincount(cl, weights=ic); Nj = np.bincount(cl)
                big = Nj == Nj.max()  # every cluster of maximal size: meaningful only in the giant designs
                row.update(ic_mean=float(ic.mean()), sum_s2=float((S ** 2).sum()), s_largest=float(S[big].sum()),
                           sum_s2_other=float((S[~big] ** 2).sum()),
                           icvar_largest=float(ic[big[cl]].var()), icvar_other=float(ic[~big[cl]].var()) if (~big[cl]).any() else None,
                           se_lev=float(np.sqrt(((S ** 2) / (1 - Nj / N)).sum()) / N))
            except Exception as ex:
                row.update(error=f"{type(ex).__name__}: {str(ex)[:200]}")
            fh.write(json.dumps(row) + "\n"); fh.flush()

if __name__ == "__main__":
    if sys.argv[1] == "truth":
        print(json.dumps({"iid": truth("iid"), "re": truth("re")}))
    else:
        run(sys.argv[1], int(sys.argv[2]), sys.argv[3])
