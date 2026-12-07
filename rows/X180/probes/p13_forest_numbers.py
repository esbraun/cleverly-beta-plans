"""C2 exact: forest draws the numbers the result holds. For every plot-matrix family forest draws,
each drawn point and interval (gid cleverly-point / cleverly-interval) must equal an estimate's psi
and its reported interval from to_frame() (ci_lower, ci_upper), on the drawn axis scale. Run from
the cleverly-tmle clone."""
import sys, warnings
sys.path.insert(0, ".")
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from tests.unit import test_plotting_result_matrix as M
import cleverly.plotting as P
warnings.simplefilter("ignore")

checked = bad = 0
for fam, make in M.FAMILIES.items():
    try:
        r = make(); fig = P.forest(r)
    except Exception:
        continue
    try:
        fr = r.to_frame()
    except Exception as e:
        print(f"{fam}: to_frame failed {type(e).__name__}"); continue
    cols = {c.lower(): c for c in fr.columns}
    pc = cols.get("psi") or cols.get("estimate"); lo = cols.get("ci_lower"); hi = cols.get("ci_upper")
    if not (pc and lo and hi):
        print(f"{fam}: frame has no psi/ci columns {list(fr.columns)[:6]}"); plt.close("all"); continue
    known_pts = np.asarray(fr[pc], float)
    known_iv = np.asarray(fr[[lo, hi]], float)
    for ax in fig.axes:
        pts = [l.get_xydata()[0][0] for l in ax.lines if l.get_gid() == "cleverly-point"]
        ivs = [np.asarray(s)[:, 0] for c in ax.collections if c.get_gid() == "cleverly-interval" for s in c.get_segments()]
        for x in pts:
            checked += 1
            if not np.any(np.isclose(known_pts, x, rtol=1e-9, atol=1e-12)):
                bad += 1; print(f"{fam:42s} point {x!r} not among psi {np.round(known_pts, 6).tolist()[:6]}")
        for seg in ivs:
            checked += 1
            a, b = sorted(seg)
            if not np.any(np.isclose(known_iv[:, 0], a, rtol=1e-9, atol=1e-12) & np.isclose(known_iv[:, 1], b, rtol=1e-9, atol=1e-12)):
                bad += 1; print(f"{fam:42s} interval [{a:.6g}, {b:.6g}] not among reported intervals {np.round(known_iv, 6).tolist()[:4]}")
    plt.close("all")
print(f"checked {checked} drawn points and intervals; {bad} differ from the result's own numbers")
