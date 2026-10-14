"""L6, M4: the adopted C6 n rule (rule B of c6_rule.py) read on the 4,000-draw calibration
pilot P5 that calibration_pilot.py sets.  Same construction as c6_rule.py, bias groups only.
"""
from __future__ import annotations

import types
from pathlib import Path

import numpy as np

# Reuse c6_rule.py's arms and rule B without running its simulations: execute its source up
# to its simulate() definition.
_src = (Path(__file__).resolve().parent / "c6_rule.py").read_text().split("\ndef simulate(")[0]
C = types.ModuleType("c6_rule_head")
exec(compile(_src, "c6_rule.py", "exec"), C.__dict__)
R0 = 4000


def simulate(true_bias=0.0, sims=10000, seed=13):
    rng = np.random.default_rng(seed)
    chols = [np.linalg.cholesky(c + 1e-12 * np.eye(len(c))) for c in C.ARMS]
    fires = 0
    for _ in range(sims):
        bg = []
        for i, c in enumerate(C.ARMS):
            b = (true_bias if i == 2 else 0.0) + chols[i] @ rng.standard_normal(len(c)) / np.sqrt(R0)
            bg.append(C.P.PilotGroup(b, c / R0))
        fires += C.bias_rule_probability(bg) < C.SHARE
    return fires / sims


print(f"rule B, P5 at {R0} draws, share {C.SHARE:.5f}")
print(f"P(fire | bias 0 in every cell), 10,000 sims: {simulate():.4f}")
for b in (0.05, 0.08, 0.10, 0.12, 0.15):
    print(f"  C6 common bias {b}: {simulate(true_bias=b, sims=2000):.3f}")
