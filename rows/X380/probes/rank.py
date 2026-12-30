"""Public fits with warnings on. Run separately for indices 0, 1, 2 then 'table'."""
from collections import Counter
from pathlib import Path
import pickle
import sys
import time
import warnings

import numpy as np
from tests.studies import clustered_panel_laws as law
from tests.studies import few_cluster_longitudinal_designs as D
from tests.studies import few_cluster_longitudinal_msm as M

CASES = [
    ("k3_l2_censored_survival", "unequal40", 30, "estimated_identity"),
    ("k3_l3_none_survival", "equal40", 40, "known_identity"),
    ("k3_l3_censored_end", "unequal40", 40, "estimated_log"),
]
START = 50000
ROOT = Path(__file__).parent


def draw(case, x, verbose=False):
    name, sizes, j, fit = case
    d = law.DESIGNS_BY_NAME[name]
    seed = D.draw_seed(name, sizes, j, x, "property", M.SEED)
    frame = law.draw(d, j, sizes, seed, latent="scaled")
    nodes = law.columns(d)
    outcome = nodes.pop("outcome")
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        try:
            r = M.subject(d, j, "ltmle_cross_fitted_" + fit).fit(
                frame, outcome=outcome, id=law.ID, **nodes)
        except Exception as err:
            if verbose:
                print(repr(err))
            return type(err).__name__
        out = []
        for q in M.estimands(name):
            e = r.estimates[q.name]
            ci = e.ci if e.supplies_inference else (np.nan, np.nan)
            if verbose:
                print(x, q.name, e.psi, e.plugin_std_error, ci, e.inference,
                      e.support.label, e.support.reason[:150])
            out.append((float(e.plugin_std_error), int(e.support.label=="supported"),
                        float(e.psi), *map(float,ci), str(e.inference)))
        if verbose:
            print("warnings",[(z.category.__name__, str(z.message)[:220]) for z in caught][:6])
        return out, tuple(sorted(set(z.category.__name__ for z in caught)))


def path(i):
    return ROOT / f"rank{i}.checkpoint"


def run(i):
    p = path(i)
    rows = pickle.loads(p.read_bytes()) if p.exists() else []
    t = time.perf_counter()
    for k in range(len(rows), 2000):
        rows.append(draw(CASES[i], START+k, k==0))
        if k==4 or (k+1)%50==0:
            temp = p.with_suffix(".part")
            temp.write_bytes(pickle.dumps(rows))
            temp.replace(p)
            print(i,k+1,round(time.perf_counter()-t,2),flush=True)


def table(i):
    rows = pickle.loads(path(i).read_bytes())
    assert len(rows)==2000
    ok = [x for x,r in enumerate(rows) if not isinstance(r,str)]
    print(CASES[i],len(ok), Counter(r for r in rows if isinstance(r,str)))
    nums = np.array([[a[:5] for a in rows[x][0]] for x in ok])
    se = nums[:,:,0]
    ratio = se / np.median(se,axis=0)
    shown = np.isfinite(nums[:,:,3:]).all(axis=2)
    for label,mask in [("all",shown),("supported",shown & (nums[:,:,1]==1))]:
        hits = mask & (ratio>10)
        print(label,mask.sum(),mask.any(1).sum(),[(mask & (ratio>k)).sum().item()
              for k in (5,10,30)],hits.any(1).sum(),np.max(ratio,where=mask,initial=0))
        if hits.any():
            a,b = np.unravel_index(np.where(hits,ratio,0).argmax(),ratio.shape)
            print("worst",START+ok[a],M.estimands(CASES[i][0])[b].name if i<3 else ("intercept","W1","W3")[b],
                  np.median(se[:,b]),rows[ok[a]][0][b],rows[ok[a]][1])
            print("warning sets",Counter(rows[ok[t]][1] for t in np.where(hits.any(1))[0]))


if __name__ == "__main__":
    if sys.argv[1]=="table":
        for i in range(3):
            table(i)
    elif sys.argv[1]=="reproduce":
        draw((*CASES[0][:2],12,CASES[0][-1]),33547,True)
    else:
        run(int(sys.argv[1]))
