"""C5 on figures: notes(fig) says experimental exactly when the estimate's label is experimental,
and agrees with summary(). Sweeps the plot result matrix families (forest and curve) and compares
each drawn estimate's support label with the notes. Run from the cleverly-tmle clone."""
import sys, warnings, re
sys.path.insert(0, ".")
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from tests.unit import test_plotting_result_matrix as M
import cleverly.plotting as P
warnings.simplefilter("ignore")

def labels(r):
    out = {}
    est = getattr(r, "estimates", None)
    try:
        items = dict(est).items() if est is not None else []
    except Exception:
        items = []
    for k, e in items:
        s = getattr(e, "support", None)
        out[k] = getattr(s, "label", None)
    return out

mismatch = 0; checked = 0
for fam, make in M.FAMILIES.items():
    try:
        r = make()
    except Exception as e:
        print(f"{fam}: fit failed {type(e).__name__}"); continue
    labs = labels(r)
    if not labs:
        continue
    exp = any(v == "experimental" for v in labs.values())
    for name in ("forest", "curve"):
        try:
            fig = getattr(P, name)(r)
        except Exception:
            continue
        notes = " ".join(P.notes(fig)).lower()
        says = "experimental" in notes
        try:
            summ = str(r.summary()).lower(); s_says = "experimental" in summ
        except Exception:
            s_says = None
        checked += 1
        if says != exp or (s_says is not None and s_says != exp):
            mismatch += 1
            print(f"{fam:40s} {name:7s} labels={sorted(set(labs.values()))} notes_experimental={says} summary_experimental={s_says}")
        plt.close("all")
print(f"checked {checked} figures, {mismatch} disagreements")
