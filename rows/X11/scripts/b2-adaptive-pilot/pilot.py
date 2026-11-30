"""Adaptive-arm pilot: label, start, count; one JSON line per draw."""
import json, sys, time, warnings
import numpy as np
from tests.studies import _learned_regimen_k3_law as law
warnings.simplefilter("ignore")
label, start, count, out = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
with open(out, "a") as fh:
    for r in range(start, start + count):
        frame = law.draw(3200, (label * 1000 + r) % 2**32)
        t = time.process_time()
        m = law.measured(frame, "adaptive", (label * 1000 + r + 500000) % 2**32)
        e = m.estimate
        row = dict(label=label, replicate=r, psi=float(e.psi), se=float(e.std_error),
                   truth=m.truth.truth, oracle_se=m.truth.oracle_se, warnings=m.solver_warnings,
                   lower=float(e.ci[0]), upper=float(e.ci[1]),
                   seconds=time.process_time() - t, **law.weight_errors(m.result, frame))
        fh.write(json.dumps(row) + "\n"); fh.flush()
