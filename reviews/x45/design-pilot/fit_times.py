"""CPU seconds of one fit per method, law and size (median of REPS draws; one process)."""
import json
import sys
import time
import warnings
from pathlib import Path

import numpy as np

from tests.studies import canonical_parametric_gformula as s
from tests.studies import parametric_gformula_properties as p

warnings.simplefilter("ignore")
REPS = int(sys.argv[1]) if len(sys.argv) > 1 else 3
CASES = [
    ("nice", "G1", 2000, {}), ("nice", "G2", 2000, {}), ("nice", "G3", 2000, {}), ("nice", "G4", 2000, {}),
    ("nice", "G1", 8000, {}), ("nice", "G2", 8000, {}), ("nice", "G3", 8000, {}), ("nice", "G4", 8000, {}),
    ("nice", "G2", 32000, {}),
    ("nice", "G2", 2000, {"n_draws": 1, "static_only": True}),
    ("nice", "G2", 2000, {"n_draws": 500, "n_derivative_draws": 10, "static_only": True}),
    ("nice", "G1", 2000, {"n_draws": 500, "n_derivative_draws": 10, "static_only": True}),
    ("nice", "G4", 2000, {"n_draws": 500, "n_derivative_draws": 10}),
    ("ice", "G1", 2000, {}), ("ice", "G2", 2000, {}), ("ice", "G2", 32000, {}),
    ("ltmle", "G1", 2000, {}), ("ltmle", "G2", 2000, {}), ("ltmle", "G2", 8000, {}),
    ("ipsi", "G1", 2000, {}), ("nice", "G4Q", 2000, {}),
]
out = []
for method, law, n, kw in CASES:
    times = []
    for r in range(REPS):
        frame = p.draw(law, n, 7_700 + r)
        t = time.process_time()
        s.fit(method, law, frame, seed=r, **kw)
        times.append(time.process_time() - t)
    row = dict(method=method, law=law, n=n, kw=kw, cpu=float(np.median(times)))
    out.append(row)
    print(row, flush=True)
Path(__file__).with_name("fit_times.json").write_text(json.dumps(out, indent=1))
