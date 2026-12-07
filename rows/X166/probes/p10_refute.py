"""P26: refute() and the simulated common-cause surface on the three baselines."""
import time
import warnings
from _common import fit, frame

df, _ = frame(1000)
for kind in ("gcomp", "ipw", "gformula"):
    r = fit(kind, df)
    caps = [c for c in __import__("cleverly").assessment.assessment_capabilities(r)]
    names = {getattr(c, "operation", getattr(c, "name", "?")): getattr(c, "status", "?") for c in caps}
    print(kind, "capabilities:", {k: str(v) for k, v in names.items() if "refut" in str(k) or "common" in str(k) or "sensit" in str(k)})
    t = time.time()
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            out = r.diagnostics.refute(estimand="ate_regimen[always vs never]")
        print(" refute ok", round(time.time() - t, 1), "s", type(out).__name__)
        try:
            print(str(out.to_frame())[:600])
        except Exception as e:  # noqa: BLE001
            print(" to_frame", type(e).__name__, e)
    except Exception as e:  # noqa: BLE001
        print(" refute", type(e).__name__, str(e)[:300])

# Simulated common-cause surface: needs an uncensored panel with no time-varying covariate after node 1.
import numpy as np  # noqa: E402

d = frame(1000, 1, )[0] if False else __import__("cleverly").datasets.make_longitudinal(n=1000, seed=1, censoring=False)[0]
cols = dict(outcome="Y", treatment=["A1", "A2"], baseline=["W1", "W2"])
for kind in ("gcomp", "ipw", "gformula"):
    est_kw = {"covariate_types": {}} if kind == "gformula" else {}
    r = fit(kind, d, cols=cols, est_kw=est_kw)
    t = time.time()
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            s = r.sensitivity.simulated_confounding(estimand="ate_regimen[always vs never]")
        print(kind, "simulated_confounding ok", round(time.time() - t, 1), "s", type(s).__name__)
        try:
            print(str(s.to_frame())[:400])
        except Exception as e:  # noqa: BLE001
            print(" to_frame", type(e).__name__, e)
    except Exception as e:  # noqa: BLE001
        print(kind, "simulated_confounding", type(e).__name__, str(e)[:400])
