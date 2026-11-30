"""Plan rev 8.6: g2+b1's must-fail retention and its P(discriminated) under the projection limits.

The prediction is the new limit (limits86_S.txt) over the cell's own/eff from its own-SD pilot
(own8_S_static_cand1.txt, iie own/eff 1.103).  The engine pilot keeps the cell must fail when its
R_p = 1,000 |mean| reaches 0.377 + 1.645/sqrt(1000) = 0.429 (5.1); P(discriminated) at R = 2,000
is Phi(sqrt(R)(|b| - 0.25) - 2.5758)."""
from math import erf, sqrt
Phi = lambda x: 0.5 * (1 + erf(x / sqrt(2)))
pred = 0.437 / 1.103
print(f"g2+b1 iie prediction {pred:.3f}; kept must fail at the engine pilot "
      f"{1 - Phi((0.429 - pred) * sqrt(1000)):.2f}; P(discriminated) at R = 2,000 "
      f"{Phi(sqrt(2000) * (pred - 0.25) - 2.5758):.4f}")
