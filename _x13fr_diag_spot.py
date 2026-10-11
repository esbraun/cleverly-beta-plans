import pandas as pd, numpy as np
import cleverly
assert "beta-x13" in cleverly.__file__
from tests.diagnostics.x13_crossfit_three_arm import run as d
rows = pd.read_csv(d.HERE / "rows.csv.gz", float_precision="round_trip")
print("rows", len(rows), rows.groupby(["n","folds"], sort=False).size().to_dict())
committed = pd.read_csv(d.HERE / "reading.csv", float_precision="round_trip")
rebuilt = d.reading(rows)
print("reading rebuilt to 6g equal:", all(f"{a:.6g}" == f"{b:.6g}" for a, b in zip(rebuilt["reported_over_bound"], committed["reported_over_bound"])) and all(f"{a:.6g}" == f"{b:.6g}" for a, b in zip(rebuilt["reported_over_bound_se"], committed["reported_over_bound_se"])))
for design, rep in [(0, 0), (1, 0), (2, 7)]:
    n, folds, _ = d.DESIGNS[design]
    got = d._fit((design, n, folds, rep))
    row = rows[(rows.n == n) & (rows.folds == folds) & (rows.replicate == rep)].iloc[0]
    print(design, rep, "estimate equal", got["estimate"] == row.estimate, "se equal", got["std_error"] == row.std_error, got["std_error"], row.std_error)
