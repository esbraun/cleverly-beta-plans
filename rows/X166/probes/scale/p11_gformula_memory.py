"""X166 p11: what the parametric g-formula holds in memory on the harness longitudinal law.

Records each stacked model's curve projection (n x P float64, all held at once by run_gformula)
and the traced peak. Usage (from the audit folder): python p11_gformula_memory.py N P
"""
import sys
import tracemalloc
import warnings

warnings.simplefilter("ignore")
import cleverly
import importlib
gf = importlib.import_module("cleverly.longitudinal.gformula")
from harness.data import make

n, p = int(sys.argv[1]), int(sys.argv[2])
frame, truth = make("longitudinal", n=n, p=p, seed=0)
design = dict(truth.design)
sizes = []
original = gf.ModelBook.projection


def recording(self, model):
    out = original(self, model)
    if model.key not in {k for k, _ in sizes}:
        sizes.append((model.key, out.nbytes))
    return out


gf.ModelBook.projection = recording
width = len(design["baseline"]) + sum(len(b) for b in design["time_varying"]) + len(design["treatment"])
study = cleverly.CausalStudy(frame, design=cleverly.LongitudinalTreatment(**design))
method = cleverly.ParametricGFormulaMethod(covariate_types={c: "normal" for b in design["time_varying"] for c in b})
tracemalloc.start()
study.estimate(cleverly.RegimeContrast({"always": 1, "never": 0}, reference="never"), method=method, random_state=0)
_, peak = tracemalloc.get_traced_memory()
held = sum(b for _, b in sizes)
history = 8 * n * (width + 1)
print(f"n={n} p={p} nodes={len(design['treatment'])} history width={width} design={history / 1e6:.1f} MB")
print(f"stacked models={len(sizes)}  projections held={held / 1e6:.1f} MB ({held / history:.1f} designs)")
print(f"traced peak={peak / 1e6:.1f} MB ({peak / history:.1f} designs)")
