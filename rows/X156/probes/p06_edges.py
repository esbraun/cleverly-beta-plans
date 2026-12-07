"""X156 p06: input edge cases (C3) and the summary-vs-to_frame check for a point MTP fit.

Each case fits ModifiedTreatmentPolicyEffect([Shift(0), Shift(0.5)]) on the classifier route
(and the density route where it differs) and prints: ok with the estimate and SE, or the error
type and message; and any warnings. Run: python -I p06_edges.py
"""

import sys, os, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import _law as L
from cleverly import CausalStudy, ModifiedTreatmentPolicyEffect as MTPE
from cleverly.interventions import Shift

POL = lambda: MTPE([Shift(0.0, cap=None), Shift(0.5, cap=None)])
base = L.draw(1500, 21)


def run(label, frame, design=None, route="classifier", **kw):
    extra = {} if route == "classifier" else {"ratio": "density", "density_bins": 20}
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        try:
            r = CausalStudy(frame, design=design or L.design()).estimate(
                POL(), **L.learners(), random_state=4, **extra, **kw)
            fr = r.to_frame()
            kind = ""
            if not isinstance(fr, pd.DataFrame):  # polars or Arrow input returns its own frame type
                kind = f" to_frame type={type(fr).__module__}.{type(fr).__name__}"
                fr = fr.to_pandas()
            out = f"ok{kind} psi={fr.psi.iloc[0]:.4f} se={fr.std_err.iloc[0]:.4f} label={fr.iloc[0].get('support', '?')}"
        except Exception as e:
            out = f"{type(e).__name__}: {str(e)[:220]}"
    ws = sorted({f"{x.category.__name__}: {str(x.message)[:120]}" for x in w})
    print(f"== {label} [{route}]\n   {out}")
    for m in ws:
        print(f"   warn {m}")


# summary vs to_frame
r = CausalStudy(base, design=L.design()).estimate(POL(), **L.learners(), random_state=4)
print("== summary vs to_frame")
print("  ", r.to_frame()[["estimand", "psi", "std_err"]].to_string(index=False).replace("\n", "\n   "))
print("  ", str(r.summary()).replace("\n", "\n   "))

f = base.copy(); f.loc[3, "W1"] = np.nan
run("NaN in a covariate", f)
f = base.copy(); f.loc[3, "A"] = np.inf
run("inf dose", f)
f = base.copy(); f.loc[3, "Y"] = np.nan
run("NaN outcome (undeclared)", f)
f = base.copy(); f["A"] = 1.0
run("constant dose", f)
f = base.copy(); f["A"] = np.round(f.A * 2) / 2
run("dose on a half-unit grid (ties)", f)
run("dose on a half-unit grid (ties)", f, route="density")
f = base.copy(); f.loc[: len(f) // 3, "A"] = 0.0
run("one third of doses at zero, undeclared atom", f)
run("one third of doses at zero, undeclared atom", f, route="density")
run("one third of doses at zero, dose_atoms=(0,)", f, design=L.design(dose_atoms=(0.0,)))
run("n = 8 (below the fold count)", base.iloc[:8].reset_index(drop=True))
f = base.copy(); f["W3"] = 1.0
run("constant covariate", f, design=L.design().__class__(outcome="Y", treatment="A", adjustment=["W1", "W2", "W3"], treatment_kind="continuous"))
f = base.copy(); f["Y"] = 0.0
run("all-zero outcome", f)
f = base.copy(); f["W1"] = f.W1.astype("float32")
run("float32 covariate", f)
try:
    import polars as pl
    run("polars frame", pl.from_pandas(base))
except ImportError:
    print("== polars frame\n   polars not installed")
try:
    import pyarrow as pa
    run("pyarrow Table", pa.Table.from_pandas(base))
except ImportError:
    print("== pyarrow Table\n   pyarrow not installed")
run("zero weight rows", base.assign(w=np.where(np.arange(len(base)) < 10, 0.0, 1.0)), design=L.design(weights="w"))
run("negative weight", base.assign(w=np.where(np.arange(len(base)) < 1, -1.0, 1.0)), design=L.design(weights="w"))
f = base.copy(); f["Y"] = 0.3 + 0.4 * f.Y
run("continuous outcome at its bounds (q_bounds)", f, q_bounds=(0.3, 0.7))
