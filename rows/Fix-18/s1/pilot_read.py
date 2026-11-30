"""Read the S1 part C pilot by `pilot-declaration.md`: controls first, then the median paired
ratio rel_mse(A1) / rel_mse(A0) per law.   usage: python pilot_read.py PILOT_DIR"""
import json
import sys
from pathlib import Path

import numpy as np

rows = [json.loads(line) for p in sorted(Path(sys.argv[1]).glob("*.jsonl")) for line in open(p)]
ok = True
for law in ("K", "J"):
    rs = [r for r in rows if r["law"] == law]
    a0 = np.array([r["arms"]["A0"]["rel_mse"] for r in rs])
    ratio = lambda arm: np.array([r["arms"][arm]["rel_mse"] for r in rs]) / a0  # noqa: E731
    oracle = max(r["arms"]["oracle"]["rel_mse"] for r in rs)
    pos, p12, a1 = ratio("positive"), ratio("power_1.2"), ratio("A1")
    controls = oracle == 0 and np.allclose(pos, 0.25) and np.median(p12) > 0.75
    ok &= controls
    print(f"{law}: draws {len(rs)}; controls {'pass' if controls else 'FAIL'} "
          f"(oracle max {oracle}, positive {pos.min():.3f}-{pos.max():.3f}, "
          f"r^1.2 median {np.median(p12):.3f})")
    print(f"   A1/A0 median {np.median(a1):.3f} (range {a1.min():.3f}-{a1.max():.3f}); "
          f"A0 rel_mse median {np.median(a0):.3f}; mean CPU-s {np.mean([r['cpu_secs'] for r in rs]):.0f}")
    w = [np.mean([f.get("sieve_fixed", 0.0) for f in r["weights"]["A1"]]) for r in rs]
    print(f"   sieve weight in A1, median {np.median(w):.2f}")
    rs_a1 = np.median(a1)
    print(f"   rule: {'part C stops (median above 0.85)' if rs_a1 > 0.85 else 'continue to confirmation'}")
print("controls:", "pass" if ok else "FAIL (stop before reading arms)")
