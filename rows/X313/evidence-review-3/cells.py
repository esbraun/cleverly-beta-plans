"""Recomputes each later-code cell of X313 from the refit files: python cells.py REFITS

Run from the root of a cleverly-tmle checkout at ddf513c6afc with that root on PYTHONPATH. REFITS is the
folder of the refit parquets, with its before/ folder."""

import sys, pandas as pd, numpy as np, pathlib
from joblib import Parallel, delayed
import tests.diagnostics.x313_later_code.run as run
from tests.studies import few_cluster_point_estimands as study
from tests.studies import few_cluster_point_estimands_properties as pr

D = pathlib.Path(sys.argv[1])  # the extracted refit files
J = run._judged()
A = study.STUDY.artifacts
C = pd.read_csv(A / "properties.csv").set_index("cell")
most = {}
for p in D.glob("*.parquet"):
    n, d = p.name.removesuffix(".parquet").rsplit(".", 1)
    if n not in most or int(d) > most[n][0]:
        most[n] = (int(d), p)
by = {}
for c, f in J.items():
    by.setdefault("__".join(map(str, f)), set()).add(c)


def one(n):
    d, p = most[n]
    x = pd.read_parquet(p)
    out = []
    x = x[x.cell.str.endswith((run.POSITIVE, run.CONTROL))].assign(requested_replicates=d)
    s = pr.summarize_properties(x).set_index("cell")
    for c in sorted(by[n]):
        k = c.removesuffix(run.POSITIVE)
        ok = c in s.index
        if not ok:
            out.append(dict(cell=k, present=False))
            continue
        m = x[x.cell == c]
        full = sorted(m.replicate) == list(range(d))
        a = run._before(p, k)
        w = m.set_index("replicate").loc[a.index]
        s0 = (a["withheld"] == 0) if "withheld" in a else (a.trigger.fillna("") == "")
        s1 = w.withheld == 0
        h0 = run._covers(a) & s0
        h1 = run._covers(w) & s1
        b = s0 & s1
        ser = w.std_error[b].mean() / a.std_error[b].mean()
        sdr = w.estimate[b].std() / a.estimate[b].std()
        u = C.loc[k + run.CONTROL, "paired_positive_se_ratio_ci_upper"]
        out.append(
            dict(
                cell=k,
                present=True,
                full=full,
                truth=np.allclose(a.truth, w.truth),
                draws=d,
                paired=len(a),
                loss=int((h0 & ~h1).sum()),
                gain=int((h1 & ~h0).sum()),
                net=(h0.sum() - h1.sum()) / len(a),
                lo=C.loc[c, "all_draw_ci_lower"],
                ownpass=bool(s.loc[c, "passed"]),
                ownlo=s.loc[c, "all_draw_ci_lower"],
                ownw=s.loc[k + run.CONTROL, "paired_positive_se_ratio_ci_upper"],
                oldw=u,
                ser=ser,
                sdr=sdr,
                projw=u * ser / sdr,
            )
        )
    return out


o = pd.DataFrame([r for q in Parallel(n_jobs=4)(delayed(one)(n) for n in by) for r in q])
o["proj"] = o.lo - o.net
o["grp"] = np.where(
    o.cell.str.startswith("drtmle"), "dr", np.where(o.cell.str.contains("-learned_rule-"), "lr", "tmle")
)
print(len(o), o.present.all(), o.full.all(), o.truth.all(), len(by))
f = o[o.draws == 8000]
print("full", len(f), f.ownpass.all(), f.ownw.max())
print(f[f.ownw > 1.2])
s = o[o.draws < 8000]
print(
    s.groupby("grp")
    .agg(
        n=("cell", "size"),
        minproj=("proj", "min"),
        maxnet=("net", "max"),
        meannet=("net", "mean"),
        loss=("loss", "sum"),
        gain=("gain", "sum"),
        maxsd=("sdr", "max"),
        minsd=("sdr", "min"),
        pw=("projw", "max"),
        ow=("ownw", "max"),
    )
    .to_string()
)
print("proj coverage fails", (s.proj < 0.9).sum(), "proj gross", ((s.lo - s.loss / s.paired) < 0.9).sum())
print("width proj>1.2:")
q = s[(s.projw > 1.2)]
print(q[["cell", "draws", "paired", "oldw", "ser", "sdr", "projw", "ownw"]].to_string())
print("own width>1.2", s[s.ownw > 1.2].groupby("grp").size().to_dict())
