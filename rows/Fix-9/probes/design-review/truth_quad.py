"""The design test's quadrature value of psi0 for each law, printed against the module truth
in units of the 4,000,000-draw Monte Carlo SE of psi0 (SD(Q0(d(A), W)) / 2000)."""
import math
import numpy as np
from tests import mtp_density_tails_law as law
from tests.unit.test_mtp_density_tails_study_design import _inner, _w1_nodes

rng = np.random.default_rng(5)
for name in law.LAWS:
    nodes, weights = _w1_nodes(name)
    value = sum(0.5 * w * _inner(name, float(x), w2) for x, w in zip(nodes, weights) for w2 in (0.0, 1.0))
    f = law.draw(name, 400_000, 77)
    w1, w2, a, _ = law.columns(f)
    sd_plug = float(np.std(law.q0(law.assign(name, a, w1, w2), w1, w2)))
    se = sd_plug / math.sqrt(4_000_000)
    print(f"{name}: quadrature {value:.6f}  module {law.TRUTH[name][0]:.6f}  diff {value - law.TRUTH[name][0]:+.6f} = {(value - law.TRUTH[name][0]) / se:+.2f} MC SE (SD(Q0(d)) {sd_plug:.3f}); test tolerance {5 * law.EFFICIENCY_SD[name] / 2000:.4f}")
