"""Point, SE, interval, status and fits planned of the crashing fits (B2, M2)."""
from small_fits import *
import cleverly
def show(tag, d, kind, V, **kw):
    warnings.simplefilter("ignore")
    try:
        r = run(d, kind, V, **kw)
        e = r["ey_learned_rule[learned rule]"]
        try: s = f"SE {e.std_error:.4f} CI [{e.ci[0]:.4f}, {e.ci[1]:.4f}]"
        except Exception as x: s = "withheld: " + str(x)[:90]
        print(tag, f"{e.psi:.4f}", s, e.inference, getattr(getattr(e, 'support', None), 'label', None))
    except Exception as x: print(tag, type(x).__name__, str(x)[:120])
for n in (24, 29): show(f"n={n} blip V=3", frame(n, 0), "blip", 3)
for c in (3, 4, 5): show(f"clusters={c} blip stacked", frame(300, 1, False, clusters=c), "blip", 3, cv_evaluation=False)
show("clusters=6 ep fold", frame(300, 1, False, clusters=6), "ep", 3)
show("clusters=5 ep fold", frame(300, 1, False, clusters=5), "ep", 5)
show("clusters=3 default folds", frame(300, 1, False, clusters=3), "blip", 10, cv_evaluation=False)
show("rare 200", frame(200, 0, False, .02), "blip", 5)
show("rare 200b", frame(200, 3, False, .03), "class", 3)
for s in range(60):
    d = frame(500, s, False, .015)
    show(f"rare 500 V=3 s={s} treated={int(d.A.sum())}", d, "blip", 3) if d.A.sum() <= 7 else None
