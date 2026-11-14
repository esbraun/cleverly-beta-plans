import sys, warnings
sys.path.insert(0, "/tmp/claude-0/fix9-ir/wt")
import numpy as np
import cleverly.learners.density as dm
from tests.unit import test_density_reconstruction as t
for floor in (1e-10, 0.0):
    dm._knots.__kwdefaults__["floor"] = floor
    for name in ("U", "B"):
        rows = [t._support_reading(name, 2000, d, support=False) for d in range(5)]
        rows_s = [t._support_reading(name, 2000, d, support=True) for d in range(5)]
        print(f"floor={floor} {name} no-support min share {min(r[0] for r in rows):.3g} max ratio err {max(r[2] for r in rows):.3g} | with support min {min(r[0] for r in rows_s):.3g} max err {max(r[2] for r in rows_s):.3g}", flush=True)
