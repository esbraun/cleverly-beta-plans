"""Promise: 'Table-returning output comes back in the backend the study was built from' (data-design.md)."""
import warnings; warnings.filterwarnings("ignore")
import polars as pl, pyarrow as pa
from _common import law, LEARN
from cleverly import CausalStudy, PointTreatment, ATE
df = law()
for name, frame in [("polars", pl.from_pandas(df)), ("pyarrow", pa.Table.from_pandas(df))]:
    s = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1","W2","W3","W4")))
    e = s.identify(ATE())
    r = e.estimate(**LEARN, random_state=3)
    outs = {
        "result.to_frame": lambda: r.to_frame(),
        "available_methods().to_frame": lambda: e.available_methods().to_frame(),
        "planned_fits().to_frame": lambda: e.planned_fits(**LEARN, random_state=3).to_frame(),
        "diagnostics.support().to_frame": lambda: r.diagnostics.support().to_frame(),
        "assess().to_frame": lambda: r.assess().to_frame(),
        "summary().tables[0]": lambda: r.summary().tables[0] if r.summary().tables else None,
    }
    for k, f in outs.items():
        try:
            o = f(); print(f"{name:8s} {k:32s} -> {type(o).__module__}.{type(o).__name__}")
        except Exception as ex:
            print(f"{name:8s} {k:32s} -> ERR {type(ex).__name__}: {str(ex)[:120]}")
