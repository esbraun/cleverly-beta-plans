"""Entry readings of entry_cand.jsonl with cleverly's band_readings (the stage 0 rule)."""
import json
import sys

import numpy as np

import oracle as O
from cleverly.validation._readings import EquivalenceBands, band_readings

truth = O.core.truth("L2")
recs = [json.loads(x) for x in open(sys.argv[1] if len(sys.argv) > 1 else "entry_cand.jsonl")]
names = [k for k, v in recs[0].items() if isinstance(v, dict)]
print(f"draws {len(recs)}")
for v in names:
    ok = [r[v] for r in recs if "psi" in r.get(v, {})]
    psi = np.array([x["psi"] for x in ok]); se = np.array([x["se"] for x in ok])
    b, s, c = band_readings(psi, se, truth, EquivalenceBands())
    r2 = np.array([x["r2"] for x in ok]) / psi.std(ddof=1)
    errors = sum(1 for r in recs if "error" in r.get(v, {}))
    print(f"{v:11s} n {len(psi)} errors {errors}  bias {b.estimate:+.3f} [{b.lower:+.3f}, {b.upper:+.3f}]"
          f"  SE ratio {s.estimate:.3f} [{s.lower:.3f}, {s.upper:.3f}]  coverage {c.estimate:.3f} [{c.lower:.3f}, {c.upper:.3f}]"
          f"  -> {'enters' if b.inside and c.inside else 'FAILS'}  r2 {r2.mean():+.3f}  rmse_g {np.mean([x['rmse_g'] for x in ok]):.4f}"
          f"  secs {np.mean([x['secs'] for x in ok]):.2f}")
if len(names) == 2:
    a, bb = names
    pairs = [(r[a]["psi"], r[bb]["psi"]) for r in recs if "psi" in r.get(a, {}) and "psi" in r.get(bb, {})]
    d = np.array([x - y for x, y in pairs]); sd = np.std([x for x, _ in pairs], ddof=1)
    print(f"{a} minus {bb}: {d.mean() / sd:+.3f} ± {1.96 * d.std(ddof=1) / np.sqrt(len(d)) / sd:.3f} SD")
