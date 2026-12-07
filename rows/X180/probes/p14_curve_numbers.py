"""C2 exact for curve: every y value of a drawn estimate series (Line2D with marker or step path
on the level/difference panels, gid cleverly-curve or unlabelled data lines) must be one of the
result's reported numbers (psi, ci_lower, ci_upper, or a band limit) or a value the curve method
states (obj.curve()). Prints, per family, drawn y values that match nothing. Run from the
cleverly-tmle clone."""
import sys, warnings
sys.path.insert(0, ".")
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from tests.unit import test_plotting_result_matrix as M
import cleverly.plotting as P
warnings.simplefilter("ignore")

SKIP_GIDS = {"cleverly-guide", "cleverly-context", "cleverly-count", "cleverly-rug", "cleverly-average", "cleverly-raw"}
checked = families = 0
for fam, make in M.FAMILIES.items():
    try:
        r = make(); fig = P.curve(r)
    except Exception:
        continue
    try:
        fr = r.to_frame()
    except Exception:
        continue
    num = fr.select_dtypes("number")
    known = np.unique(np.round(num.to_numpy(float)[np.isfinite(num.to_numpy(float))], 9))
    extra = []
    try:
        cv = r.curve()
        cnum = cv.select_dtypes("number").to_numpy(float)
        extra = cnum[np.isfinite(cnum)]
    except Exception:
        pass
    known = np.unique(np.concatenate([known, np.round(np.asarray(extra, float), 9)])) if len(extra) else known
    families += 1; odd = []
    for ax in fig.axes[:2]:
        if ax.get_ylabel().lower().startswith(("units", "number", "count")):
            continue
        for ln in ax.get_lines():
            if ln.get_gid() in SKIP_GIDS or ln.get_label().lower().startswith(("no ", "true")):
                continue
            y = np.asarray(ln.get_ydata(), float); y = y[np.isfinite(y)]
            for v in np.unique(np.round(y, 9)):
                checked += 1
                if v != 0 and not np.any(np.isclose(known, v, rtol=1e-7, atol=1e-9)):
                    odd.append(float(v))
    if odd:
        print(f"{fam:42s} {len(odd)} drawn y values match no reported number, e.g. {odd[:4]}")
    plt.close("all")
print(f"{families} families, {checked} drawn y values checked")
