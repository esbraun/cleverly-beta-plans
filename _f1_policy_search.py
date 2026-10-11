import itertools

import numpy as np

from tests import discrete_law_longitudinal_multivalue as law
from tests import discrete_law_longitudinal_policy as p

base = np.array([0.5, 0.25, 0.25])
det = list(p.deterministic_means().values()) + [p.observed_mean()]
results = []
for r0, r1 in itertools.product(range(3), repeat=2):
    pol1 = np.array([np.roll(base, r0), np.roll(base, r1)])
    for c1, c2, c3, c0 in itertools.product(range(3), repeat=4):
        if c1 == 0:
            continue
        pol2 = np.array(
            [[[np.roll(base, (c1 * a1 + c2 * l2 + c3 * w + c0) % 3) for l2 in range(2)] for a1 in range(3)] for w in range(2)]
        )
        mix = float(p.functional_policy(p.PROBS, (("policy", pol1), ("policy", pol2))))
        taper = float(p.functional_policy(p.PROBS, (("label", 1), ("policy", pol2))))
        perm = float(p.functional_policy(p.PROBS, (("policy", pol1[:, [1, 2, 0]]), ("policy", pol2[..., [1, 2, 0]]))))
        part2 = np.array(
            [[[np.roll(np.array([0.5, 0.5, 0.0]), a1) if l2 == 1 else pol2[w, a1, l2] for l2 in range(2)] for a1 in range(3)] for w in range(2)]
        )
        partial = float(p.functional_policy(p.PROBS, (("policy", pol1), ("policy", part2))))
        sep = min(abs(mix - d) for d in det)
        sep_t = min(abs(taper - d) for d in det)
        g1 = law.G1
        g2 = law.G2
        diff1 = np.max(np.abs(pol1 / g1 - 1))
        diff2 = np.max(np.abs(pol2 / g2 - 1))
        neq = np.mean(pol2 != g2)
        score = min(sep, sep_t, abs(mix - perm), abs(partial - mix))
        results.append((score, sep, sep_t, abs(mix - perm), abs(partial - mix), neq, diff1, diff2, r0, r1, c1, c2, c3, c0, mix, taper))
results.sort(reverse=True)
for row in results[:8]:
    print([round(x, 4) if isinstance(x, float) else x for x in row])
