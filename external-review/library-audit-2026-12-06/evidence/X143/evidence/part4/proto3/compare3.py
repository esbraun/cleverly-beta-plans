"""Rev 3 head (stream3) against main, or against the rev 2 head (stream2) where main was already
compared to rev 2 (agq.out): refusal key, the whole refusal text, nu2, the correction, psi_nu2.

  compare3.py main <pickle|@wiring|@cells|@singular> [keys]
  compare3.py rev2 <pickle> <keys>
"""
import pickle
import sys
import time
import warnings

import numpy as np
import pytest

warnings.simplefilter("ignore")
import cleverly.sensitivity.omitted_variable as ov  # noqa: E402
import stream2  # noqa: E402
import stream3  # noqa: E402


def elements(result, key, side):
    with pytest.MonkeyPatch.context() as patch:
        if side == "rev2":
            stream2.install(patch)
        elif side == "rev3":
            stream3.install(patch)
        t0 = time.perf_counter()
        e = ov.sensitivity_elements(result, key, nu2_estimator="plugin")
        return e, time.perf_counter() - t0


def rel(a, b):
    if a is None or b is None:
        return "-" if a is None and b is None else "MISSING"
    a, b = np.asarray(a, float), np.asarray(b, float)
    return f"{float(np.max(np.abs(a - b)) / max(np.max(np.abs(b)), 1e-300)):.1e}"


def check(name, result, key, reference):
    m, tm = elements(result, key, reference)
    s, ts = elements(result, key, "rev3")
    km, ks = getattr(m.limit_refusal, "key", None), getattr(s.limit_refusal, "key", None)
    tm_, ts_ = getattr(m.limit_refusal, "text", None), getattr(s.limit_refusal, "text", None)
    print(f"{name:34s} vs {reference:4s} refusal {km}/{ks} {'same' if km == ks else 'DIFFERENT'} "
          f"text {'same' if tm_ == ts_ else 'DIFFERENT'}  nu2 {rel(s.nu2, m.nu2)}  "
          f"correction {rel(s.nu2_correction, m.nu2_correction)} ({m.nu2_correction})  "
          f"psi_nu2 {rel(s.psi_nu2, m.psi_nu2)}  {reference} {tm:.2f}s rev3 {ts:.2f}s", flush=True)


reference, what = sys.argv[1], sys.argv[2]
if what == "@wiring":
    import tests.unit.test_omitted_variable_plugin_second_order as t
    for cf in (False, True):
        for est in ("ate", "att"):
            check(f"wiring cf={int(cf)} {est}", t.wiring_fit(cf), est, reference)
elif what == "@cells":
    import tests.unit.test_omitted_variable_plugin_second_order as t
    for bounds in [(0.3, 0.7), (0.15, 0.85), (0.1, 0.9)]:
        check(f"cell {bounds}", t.cell_fit(400, (0.2, 0.5), bounds), "ate", reference)
elif what == "@singular":
    import pandas as pd
    from sklearn.linear_model import LogisticRegression
    import tests.unit.test_omitted_variable_plugin_refusals as T
    rng = np.random.default_rng(0); n = 200
    x = rng.normal(size=n); x = np.sign(x) * (np.abs(x) + 1.0); z = rng.normal(size=n)
    arm = (x > 0).astype(float)
    frame = pd.DataFrame({"Y": 0.5 * arm + 0.3 * z + 0.5 * rng.normal(size=n), "A": arm, "X": 1000.0 * x, "Z": z})
    res = T.fit_binary(LogisticRegression(C=1e12, max_iter=10000, tol=1e-14), frame, g_bounds=(0.01, 0.99))
    check("separated (test_singular's fit)", res, "ate", reference)
else:
    with open(what, "rb") as fh:
        res = pickle.load(fh)
    name = what.rsplit("/", 1)[-1].replace(".pkl", "")
    for key in sys.argv[3].split(","):
        check(f"{name} {key}", res, key, reference)
