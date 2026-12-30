"""How many shipped few-cluster floors plan rev 3 would raise to 40.  usage: count_floors.py designs|msm DESIGN...
For each entry below 40 of a rule or stochastic plan, or of a working model, it makes the study's property draws
again at the shipped floor and each higher count, up to each cell's deciding look, and stops at the first draw in
which the rows that a plan reads hold a level with one outcome while the whole node varies.  No fit is needed: a
known plan's scored rows are its followers with an outcome.  Prints entry, floor, first flagged count and draw,
and on a "share" line the largest flagged share of one estimate in 1,000 draws at the floor itself."""
import re, sys
import numpy as np, pandas as pd
import cleverly._inference_status as S
from tests.studies import few_cluster_longitudinal_designs as D, few_cluster_longitudinal_msm as M
law, study = D.law, sys.argv[1]
spec = D.S_L2 if study == "designs" else M.S_L3 if hasattr(M, "S_L3") else None
seed = D.SEED if study == "designs" else M.SEED
cells = pd.read_csv(f"tests/canonical/few_cluster_longitudinal_{study}/properties.csv", usecols=["cell", "role", "decision_look"])
cells = cells[cells.role.isin(["positive", "control"])]
part = cells.cell.str.extract(r"^(?P<fit>ltmle_[a-z_]+)-(?P<design>k\d[a-z0-9_]+)-(?P<est>.*?)__(?P<sizes>\w+?)__j(?P<j>\d+)__")
cells = pd.concat([cells, part], axis=1).dropna(subset=["fit"]); cells["j"] = cells.j.astype(int)
cells["family"] = cells.fit.str.extract(r"^(ltmle_cross_fitted|ltmle_in_sample)")[0]

def flags(design, f):
    """{(regimen, horizon, cause)} whose mean reads a constant level in this draw."""
    k, out = design.nodes, set()
    A = [f[f"A{t}"].to_numpy() for t in range(1, k + 1)]
    Ls = [np.zeros(len(f))] + [f[f"L{t}"].to_numpy() for t in range(2, k + 1)]
    for g in law.regimens(design):
        if g.kind not in ("rule", "adverse", "stochastic"): continue
        keep = np.ones(len(f), bool)
        for t in range(1, k + 1):
            keep &= np.isin(A[t - 1], (0, design.top)) if g.kind == "stochastic" else A[t - 1] == law.rule_level(g, design, t, f["W1"].to_numpy(), f["W2"].to_numpy(), Ls[t - 1])
            if design.outcome == "end" and t < k: continue
            for cause in D.causes(design):
                y = OUT[design.name](f, t, cause); on = keep & np.isfinite(y) & RISK[design.name](f, t)
                if not on.any() or np.ptp(y[on]) == 0: continue
                if any(np.ptp(y[on & (a == v)]) == 0 for a in A[:t] for v in np.unique(a[on])): out.add((g.name, t, cause))
    return out

OUT, RISK = {}, {}
def outcomes(design):
    names = law.columns(design)["outcome"]
    if design.outcome == "end":
        return (lambda f, t, c: f[names if isinstance(names, str) else names[0]].to_numpy(float)), (lambda f, t: np.ones(len(f), bool))
    if design.outcome == "survival":
        return (lambda f, t, c: f[names[t - 1]].to_numpy(float)), (lambda f, t: np.ones(len(f), bool) if t == 1 else f[names[t - 2]].to_numpy(float) == 0)
    get = lambda f, t, c: f[names[c][t - 1]].to_numpy(float)
    return get, (lambda f, t: np.ones(len(f), bool) if t == 1 else sum(get(f, t - 1, c) for c in names) == 0)

for name in sys.argv[2:]:
    design = law.DESIGNS_BY_NAME[name]; OUT[name], RISK[name] = outcomes(design)
    key = S.PanelDesign(design.nodes, design.levels, design.censoring, design.outcome)
    own = {e.name: e for e in D.estimands(name)}
    entries = {}
    for family in ("ltmle_cross_fitted", "ltmle_in_sample"):
        for kind in (("rule_mean", "rule_contrast", "stochastic_mean", "stochastic_contrast") if study == "designs" else ("msm_identity", "msm_log", "msm_logit")):
            low = S.LONGITUDINAL_ESTIMAND_FLOORS.get((family, key, kind))
            if low is None or low >= 40: print(study, name, family, kind, low, "already 40", sep=","); continue
            c = cells[(cells.design == name) & (cells.family == family) & (cells.j >= low)]
            looks = {}
            for r in c.itertuples():
                if study == "designs":
                    e = own[r.est]
                    if e.kind != kind: continue
                    reads = [(e.regimen, e.horizon, e.cause)]
                else:
                    if not r.fit.endswith(kind[3:]): continue
                    cause = next((x for x in D.causes(design) if x and x in r.est), None)
                    reads = [(g, t, cause) for g in ("rule", "stochastic") for t in D.horizons(design)]
                for x in reads:
                    q = looks.setdefault((r.j, r.sizes), {}); q[x] = max(q.get(x, 0), r.decision_look)
            entries[family, kind] = (low, looks)
    # The share of flagged draws at the shipped floor itself, for the first size law, in 1,000 draws.
    share = {}
    for j in sorted({low for low, _ in entries.values()}):
        seen = [flags(design, law.draw(design, j, "equal40", D.draw_seed(name, "equal40", j, i, D.PROPERTY_STREAM, seed), latent="scaled")) for i in range(1000)]
        share[j] = lambda reads, seen=seen: max(np.mean([x in s for s in seen]) for x in reads)
    for (family, kind), (low, looks) in entries.items():
        reads = {x for w in looks.values() for x in w}
        print("share", study, name, family, kind, low, round(share[low](reads), 4), sep=",", flush=True)
    todo = dict(entries); drawn = 0
    for place in sorted({p for _, l in entries.values() for p in l}):
        j, sizes = place; step = sizes in D.STEP_LAWS; stream = D.PROPERTY_STEP_STREAM if step else D.PROPERTY_STREAM
        want = {e: l[place] for e, (_, l) in todo.items() if place in l}
        for i in range(max((max(w.values()) for w in want.values()), default=0)):
            want = {e: w for e, w in want.items() if e in todo and max(w.values()) > i}
            if not want: break
            f = law.draw(design, j, D.STEP_LAWS.get(sizes, sizes), D.draw_seed(name, sizes, j, i, stream, seed), latent="step" if step else "scaled"); drawn += 1
            hit = flags(design, f)
            for e, w in want.items():
                if any(w.get(x, 0) > i for x in hit):
                    print(study, name, *e, todo.pop(e)[0], f"flagged at {j} {sizes} draw {i}", sep=",", flush=True)
    for e, (low, _) in todo.items(): print(study, name, *e, low, "no flag", sep=",", flush=True)
    print("#", name, "draws made", drawn, flush=True)
