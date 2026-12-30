from common import *
import sys
d = law(4)
for model in ("hazard", "iterated_mean"):
    for ev in (False, True):
        try: r = fit(d, model, any_event=ev)
        except Exception as x: print(model, ev, type(x).__name__, str(x)[:300]); continue
        print("==", model, "any event" if ev else "two causes")
        for k, e in r.estimates.items(): print("  ", k, line(e))
        if not ev: print(r.incidence_total().to_string())
