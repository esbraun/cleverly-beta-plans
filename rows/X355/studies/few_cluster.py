"""few_cluster_longitudinal_designs: screen registered draws for an empty history of the stochastic plan.

    python few_cluster.py OUT.csv DESIGNS CLUSTERS FIRST:LAST [fit]

An empty history is a level that the stochastic plan gives (0 or the top) after a history of such
levels that some unit at risk has, and that nobody received. With ``fit``, every draw with one is
fitted by the study's own fits, and each declared estimate that the rule newly withholds is listed.
"""
import os, sys, time, warnings
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from tests.studies import clustered_panel_laws as law, few_cluster_longitudinal_designs as D


def empty(de, d):
    k, top = de.nodes, de.top
    a = np.column_stack([d[f"A{j}"].to_numpy(float) for j in range(1, k + 1)])
    h = np.zeros(len(d), int); on = np.ones(len(d), bool)
    for t in range(k):
        r = on & np.isfinite(a[:, t])
        seen = np.bincount(h[r] * 2 + (a[r, t] == top), weights=(a[r, t] == 0) | (a[r, t] == top), minlength=2 ** (t + 1))
        held = np.repeat(np.bincount(h[r], minlength=2 ** t), 2)
        if ((held > 0) & (seen == 0)).any(): return True
        on = r & ((a[:, t] == 0) | (a[:, t] == top)); h = np.where(on, h * 2 + (a[:, t] == top), 0)
    return False


def main():
    out, names, js, span = sys.argv[1:5]; first, last = map(int, span.split(":")); fits = sys.argv[5:] == ["fit"]
    if os.path.exists(out): return  # screened already
    for name in names.split(","):
        de = law.DESIGNS_BY_NAME[name]
        for sizes in ("equal40", "unequal40"):
            for J in map(int, js.split(",")):
                found, rows, start = [], [], time.time()
                for r in range(first, last):
                    d = law.draw(de, J, sizes, D.draw_seed(name, sizes, J, r, D.PROPERTY_STREAM))
                    if empty(de, d):
                        found.append(r)
                        if fits:
                            for fit in D.fits_of(de, J): rows += judge(de, d, J, fit, r, sizes)
                line = pd.DataFrame([dict(design=name, sizes=sizes, J=J, first=first, last=last, empty=len(found), seconds=round(time.time() - start, 1))])
                line.to_csv(out, mode="a", header=False, index=False)
                if rows: pd.DataFrame(rows).to_csv(out + ".fits", mode="a", header=False, index=False)


def judge(de, d, J, fit, r, sizes):
    try: res, dropped = D.fit_draw(de, d, J, D.family_of(fit), D.mechanism_of(fit))
    except Exception as e: return [dict(design=de.name, sizes=sizes, J=J, r=r, fit=fit, name=f"{type(e).__name__}", kind="", B=np.nan, before="", after="lost")]
    out = []
    for q in D.estimands(de.name):
        if q.regimen in dropped or q.versus in dropped: continue
        e = res.estimates.get(q.name)
        if e is None: e = D.compose(res, q)
        if e.unseen is None or e.unseen.shift == 0: continue
        se = e.plugin_std_error
        out.append(dict(design=de.name, sizes=sizes, J=J, r=r, fit=fit, name=q.name, kind=q.kind, B=e.unseen.shift / se if se else np.inf, before=e.design_status or e.inference, after=e.inference))
    return out


if __name__ == "__main__": main()
