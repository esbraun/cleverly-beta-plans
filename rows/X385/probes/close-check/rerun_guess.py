"""A guess at which raised floors a full new run would give back.  usage: rerun_guess.py designs|msm DESIGN...
New coverage of a cell = committed coverage less (flagged share, from 600 registered draws) x (share of flagged draws
whose committed interval covers, from the 100 draws per cell that the study keeps, pooled over an entry).  The new
floor is the smallest count from which on every cell stays above .90.  Coverage only; the other gates are not read.
Prints entry, today's floor, guessed floor, and the lowest new coverage at 39 clusters."""
import re, sys
import numpy as np, pandas as pd
import cleverly._inference_status as S
from tests.studies import few_cluster_longitudinal_designs as D, few_cluster_longitudinal_msm as M
law, study = D.law, sys.argv[1]
spec = D.S_L2 if study == "designs" else M.S_L3 if hasattr(M, "S_L3") else None
seed = D.SEED if study == "designs" else M.SEED
cells = pd.read_csv(f"tests/canonical/few_cluster_longitudinal_{study}/properties.csv", usecols=["cell", "role", "decision_look", "all_draw_coverage"])
cells = cells[cells.role == "positive"]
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


import pyarrow.dataset as ds, glob
N = 600
raw = ds.dataset(sorted(glob.glob(f"tests/canonical/few_cluster_longitudinal_{study}/property-audit-rows*.parquet")))
out_lines = [l.strip().split(",") for l in open(sys.argv[-1])]
raised = {(x[1], x[2], x[3]): int(x[4]) for x in out_lines if x[0] == study and len(x) > 5 and x[5].startswith("flagged at")}
from scipy.stats import t as tdist
for name in sys.argv[2:-1]:
    design = law.DESIGNS_BY_NAME[name]; OUT[name], RISK[name] = outcomes(design); own = {e.name: e for e in D.estimands(name)}
    want = {k[1:]: v for k, v in raised.items() if k[0] == name}
    if not want: continue
    c = cells[cells.design == name].copy()
    c["kind"] = [own[e].kind if study == "designs" else "msm_" + f.rsplit("_", 1)[1] for e, f in zip(c.est, c.fit)]
    c["low"] = [want.get(k, 99) for k in zip(c.family, c.kind)]; c = c[c.j >= c.low]
    stem = c.cell.str.replace(r"__t_reference$", "", regex=True); c["stem"] = stem
    a = raw.to_table(columns=["estimate_cell", "replicate", "truth", "estimate", "std_error", "reference_df"], filter=ds.field("estimate_cell").isin(list(stem))).to_pandas()
    a["hit"] = (a.estimate - a.truth).abs() <= tdist.ppf(.975, a.reference_df) * a.std_error
    hits = {k: dict(zip(g.replicate, g.hit)) for k, g in a.groupby("estimate_cell", observed=True)}
    rows = []
    for (j, sizes), g in c.groupby(["j", "sizes"]):
        step = sizes in D.STEP_LAWS; stream = D.PROPERTY_STEP_STREAM if step else D.PROPERTY_STREAM
        seen = [flags(design, law.draw(design, j, D.STEP_LAWS.get(sizes, sizes), D.draw_seed(name, sizes, j, i, stream, seed), latent="step" if step else "scaled")) for i in range(N)]
        for r in g.itertuples():
            if study == "designs": reads = {(own[r.est].regimen, own[r.est].horizon, own[r.est].cause)}
            else:
                cause = next((x for x in D.causes(design) if x and x in r.est), None); reads = {(q, t, cause) for q in ("rule", "stochastic") for t in D.horizons(design)}
            on = [bool(reads & s) for s in seen]; h = hits.get(r.stem, {})
            f = [h[i] for i in range(100) if on[i] and i in h]
            rows.append((r.family, r.kind, j, r.all_draw_coverage, np.mean(on), sum(f), len(f)))
    t = pd.DataFrame(rows, columns=["family", "kind", "j", "cov", "share", "hit", "n"])
    for (family, kind), g in t.groupby(["family", "kind"]):
        q = g.hit.sum() / g.n.sum() if g.n.sum() else 1.0
        g = g.assign(new=g["cov"] - g.share * q); bad = g[g.new <= .90].j; counts = sorted(g.j.unique())
        guess = 40 if len(bad) and bad.max() == counts[-1] else next((x for x in counts if not len(bad) or x > bad.max()), 40)
        print("guess", study, name, family, kind, want[family, kind], guess, round(q, 3), round(g[g.j == counts[-1]].new.min(), 3), sep=",", flush=True)
