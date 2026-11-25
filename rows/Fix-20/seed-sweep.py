"""Fix-20 seed sweep: every witness of tests/unit/test_outcome_screen.py and its controls.

Run from the cleverly-tmle checkout: python <this file>. Output: seed-sweep.txt beside it.
"""
import numpy as np
from tests.unit.test_outcome_screen import C, P, _order, dose_law, instrument_law, interaction_law

SEEDS = range(200)

def categorical(seed, n=3000):
    rng = np.random.default_rng(seed)
    w = rng.normal(size=(n, 3))
    logits = np.column_stack([np.zeros(n), 2.0 * w[:, 0], -2.0 * w[:, 0]])
    prob = np.exp(logits) / np.exp(logits).sum(axis=1, keepdims=True)
    a = (rng.uniform(size=n)[:, None] > np.cumsum(prob, axis=1)).sum(axis=1).astype(float)
    y = 3.0 * (a == 2) + 0.5 * w[:, 1] + rng.normal(size=n)
    return w, a, y

checks = {
    "instrument: C,P lead": lambda s: set(_order(*instrument_law(s), discrete=True)[1][:2]) == {C, P},
    "instrument control marginal: C,P lead": lambda s: set(_order(*instrument_law(s), discrete=True, mutation="marginal")[1][:2]) == {C, P},
    "instrument control on_treatment: C,P lead": lambda s: set(_order(*instrument_law(s), discrete=True, mutation="on_treatment")[1][:2]) == {C, P},
    "interaction: C first": lambda s: _order(*interaction_law(s), discrete=True)[1][0] == 0,
    "interaction control additive: C first": lambda s: _order(*interaction_law(s), discrete=True, mutation="additive")[1][0] == 0,
    "dose: C,P lead": lambda s: set(_order(*dose_law(s), discrete=False)[1][:2]) == {C, P},
    "dose control linear: C,P lead": lambda s: set(_order(*dose_law(s), discrete=False, mutation="linear_dose")[1][:2]) == {C, P},
    "categorical: P first": lambda s: _order(*categorical(s), discrete=True)[1][0] == 1,
    "categorical control marginal: P first": lambda s: _order(*categorical(s), discrete=True, mutation="marginal")[1][0] == 1,
}
lines = []
for name, check in checks.items():
    held = sum(bool(check(s)) for s in SEEDS)
    lines.append(f"{name}: holds on {held}/200 seeds")
    print(lines[-1], flush=True)
import pathlib
pathlib.Path(__file__).with_name("seed-sweep.txt").write_text("\n".join(lines) + "\n")
