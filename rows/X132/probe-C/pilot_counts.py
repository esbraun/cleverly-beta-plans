"""Assemble PILOT counts for every gated cell from the probe CSVs and P0-C; print sizing."""
import glob, json, sys
import numpy as np, pandas as pd
from tests.studies import inverse_weight_calibration_families as m
S = sys.argv[1] if len(sys.argv) > 1 else "rows/X132/probe-C"
SRC = {  # group -> (glob, source label); learned and detection groups re-probed on the fold fix
    "O-S": ("probe8/O-S.*.csv", "probe O-S"), "O-SI": ("probe8/O-SI.*.csv", "probe O-SI"),
    "O-CS": ("probe/O-CS.*.csv", "probe O-CS"), "T-CS": ("probe-t/T12.*.csv", "probe T-CS"),
}
for g in ("F-S","D-S-h","D-S-r","D-S-g","D-S-c","F-SI","F-CS","D-CS","B-F-CS","B-D-CS","F-CL","D-CL-a","D-CL-c","F-AT","F-AT-pooled","F-AT-c","D-AT-g","D-AT-m","F-EP"):
    SRC[g] = (f"probe8/{g}.*.csv", f"probe {g}")
SRC["D-CL-c"] = ("probe8/P-CL-c6.*.csv", "probe P-CL-c6")
SRC["D-CL-a"] = ("probe9/D-CL-a.*.csv", "probe D-CL-a")
SRC["B-CS"] = ("probe/B-CS.*.csv", "probe B-CS")
p0c = json.load(open("tests/studies/inverse_weight_calibration_families_p0c.json"))["gates"]
pilot, total = {}, 1.0
frames = {}
for name, cell in m.CELLS.items():
    if not cell.gated:
        continue
    if False:  # S-CS__any now reads the probe on the declared code (study review C finding 5)
        g = p0c["cs-ties family-wise"]; k, n, src = g["rejections"], g["replicates"], "P0-C cs-ties"
    else:
        pat, src = SRC[cell.group]
        files = sorted(glob.glob(f"{S}/{pat}"))
        if cell.group not in frames:
            frames[cell.group] = pd.concat([pd.read_csv(f) for f in files]) if files else pd.DataFrame()
        df = frames[cell.group]
        if cell.column not in df:
            print("MISSING", name, cell.column, len(df)); continue
        v = pd.to_numeric(df[cell.column], errors="coerce").to_numpy(float)
        if cell.rule == m.FLOOR:  # unreadable counts against
            k, n = int(np.sum(v == 1)), len(v)
        else:
            k, n = int(np.sum(v == 1) + np.sum(~np.isfinite(v))), len(v)
    pp = m.sizing_pass_probability(cell, k, n)
    total *= pp
    pilot[name] = (k, n, src)
    print(f"{name:28s} {cell.rule:8s} {k:5d}/{n:<6d} rate {k/n:.4f} reps {m.GROUPS[cell.group].replicates:6d} pass {pp:.4f}")
print("product", total)
json.dump(pilot, open(f"{S}/pilot.json", "w"), indent=0)
