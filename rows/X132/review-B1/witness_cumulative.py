"""Review B1 probe: does 4.6(a)'s witness exist, and which mutations can fail at the truth?

Enumerated two-node law (a third node adds nothing to the argument). L in {0,1} w.p. 1/2.
A1 ~ Bern(g1(L)), A2 ~ Bern(g2(L)) on followers A1 = 1 (always regimen).
Scores: s1 = g1 (correct); s2 = c, the follower mean of g2 (calibrated on its own followers).
Moments are exact expectations per unit, grouped by distinct Omega values.
"""
import itertools

g1 = {0: 0.3, 1: 0.7}
g2 = {0: 0.2, 1: 0.8}


def law(s2_of, g2_true):
    """Yield (prob, steps) with steps = [(Omega, M_prev, M_post, rho - 1, s)] per unit path."""
    for L, a1, a2 in itertools.product((0, 1), (0, 1), (0, 1)):
        p = 0.5 * (g1[L] if a1 else 1 - g1[L])
        steps = [(1 / g1[L], 1.0, a1 / g1[L], a1 / g1[L] - 1, g1[L])]
        if a1:
            p *= g2_true[L] if a2 else 1 - g2_true[L]
            s2 = s2_of(L)
            m1 = 1 / g1[L]
            steps.append((m1 / s2, m1, m1 * a2 / s2, a2 / s2 - 1, s2))
        elif a2:
            continue  # non-followers stop; enumerate a2 once
        yield p, steps


def moments(s2_of, g2_true, key, weight):
    m = {}
    for p, steps in law(s2_of, g2_true):
        for omega, mprev, mpost, r, s in steps:
            k = round(key(omega, mprev, mpost, s), 9)
            m[k] = m.get(k, 0.0) + p * weight(mprev) * r
    return {k: round(v, 6) for k, v in sorted(m.items())}


follower_mean = (0.5 * g1[0] * g2[0] + 0.5 * g1[1] * g2[1]) / (0.5 * g1[0] + 0.5 * g1[1])
print("s2 (follower mean):", follower_mean)

# Per-node member at node 2 on followers, grouped by s2 (one group): mean must be 0.
node2 = sum(
    p * steps[1][3] for p, steps in law(lambda L: follower_mean, g2) if len(steps) == 2
)
print("per-node member node 2 mean:", round(node2, 12))

omega = lambda o, mp, mq, s: o  # noqa: E731
print("cumulative member, groups of Omega, weight M_prev:",
      moments(lambda L: follower_mean, g2, omega, lambda mp: mp))
print("mutation unit weights (same law):",
      moments(lambda L: follower_mean, g2, omega, lambda mp: 1.0))

# At the truth (s2 = g2): every listed variant has zero means except post-label grouping.
truth = lambda L: g2[L]  # noqa: E731
print("truth, Omega/M_prev:", moments(truth, g2, omega, lambda mp: mp))
print("truth, unit weights:", moments(truth, g2, omega, lambda mp: 1.0))
print("truth, node-score groups:", moments(truth, g2, lambda o, mp, mq, s: s, lambda mp: mp))
print("truth, groups of post-label M_k (mutation):",
      moments(truth, g2, lambda o, mp, mq, s: mq, lambda mp: mp))
