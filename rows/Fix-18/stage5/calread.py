"""The declared reading of calprobe.py: each variant against dose/log, per law."""
import glob
import json
from pathlib import Path

import numpy as np

here = Path(__file__).resolve().parent
for law in ("M", "P"):
    rows = [json.loads(l) for p in sorted([here / f"cal_{law}.jsonl"]) for l in open(p)]
    base = np.array([r["stacks"]["dose/log"]["mse"] for r in rows])
    base2 = np.array([r["stacks"]["dose/log"]["second"] for r in rows])
    print(f"law {law}: {len(rows)} draws")
    for v in rows[0]["stacks"]:
        mse = np.array([r["stacks"][v]["mse"] for r in rows])
        sec = np.array([r["stacks"][v]["second"] for r in rows])
        kap = np.array([r["stacks"][v]["kappa"] for r in rows])
        cut = 1 - np.median(mse) / np.median(base)
        toward = np.mean(np.abs(sec - 1) < np.abs(base2 - 1))
        dose_w = np.median([sum(r["stacks"][v]["weights"][3:]) for r in rows]) if v.startswith("dose") else float("nan")
        verdict = "PASS" if (cut >= 0.20 and toward > 0.5) else ""
        print(f"  {v:18s} median MSE {np.median(mse):.4f} (cut {cut:+.0%})  median r2-ratio {np.median(sec):.3f}"
              f"  toward 1 on {toward:.0%}  median kappa {np.median(kap):.3f}  dose weight {dose_w:.2f}  {verdict}")
