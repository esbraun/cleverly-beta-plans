"""E[F_u F_v] = E[T_uv T_vu] at two nodes, by enumeration: 3 folds of one row, 16^3 samples.

One row is (A1, L, A2, Y), all binary, known mechanism. A fold's regressions are cell means of its
training rows (0.5 in an empty cell). ``exact`` refits the rule and the recursion without both folds.
"""
import itertools
import numpy as np

G1, G2 = 0.4, (0.35, 0.6)                       # P(A1 = 1), P(A2 = 1 | L)
PL = (0.3, 0.6)                                 # P(L = 1 | A1)
QY = lambda a1, l, a2: 0.3 + 0.2 * a1 * l + 0.25 * a2 * (1 - l) - 0.1 * a1 * a2
ROWS = list(itertools.product((0, 1), repeat=4))
b = lambda p, x: p if x else 1 - p
PROB = np.array([b(G1, a1) * b(PL[a1], l) * b(G2[l], a2) * b(QY(a1, l, a2), y) for a1, l, a2, y in ROWS])


def mean(rows, pick, value):
    v = [value(r) for r in rows if pick(r)]
    return sum(v) / len(v) if v else 0.5


def nuisance(rows):
    """Backward Q-learning, then the recursion of its rule, on ``rows``."""
    d2, carried = {}, {}
    for a1, l in itertools.product((0, 1), repeat=2):
        q = [mean(rows, lambda r: r[:3] == (a1, l, a2), lambda r: r[3]) for a2 in (0, 1)]
        d2[a1, l] = int(q[1] > q[0]); carried[a1, l] = q[d2[a1, l]]
    v = [mean(rows, lambda r: r[0] == a1, lambda r: carried[a1, r[1]]) for a1 in (0, 1)]
    d1 = int(v[1] > v[0])
    q2 = {l: mean(rows, lambda r: r[0] == d1 and r[1] == l and r[2] == d2[d1, l], lambda r: r[3]) for l in (0, 1)}
    q1 = mean(rows, lambda r: r[0] == d1, lambda r: q2[r[1]])
    return d1, (d2[d1, 0], d2[d1, 1]), q2, q1


def curve(fit):
    d1, d2, q2, q1 = fit
    out = []
    for a1, l, a2, y in ROWS:
        h1 = (a1 == d1) / b(G1, d1); h2 = h1 * (a2 == d2[l]) / b(G2[l], d2[l])
        out.append(h2 * (y - q2[l]) + h1 * (q2[l] - q1) + q1)
    return np.array(out)


ALL = {}
for size in (1, 2):
    for s in itertools.product(range(16), repeat=size):
        ALL[s] = curve(nuisance([ROWS[i] for i in s]))
MEAN = {s: PROB @ c for s, c in ALL.items()}
truth = {s: None for s in ALL}
pair = exact = raw = one_fold = 0.0
for s in itertools.product(range(16), repeat=3):
    p = PROB[s[0]] * PROB[s[1]] * PROB[s[2]]
    u, v, w = s
    dv, du, duv = (u, w), (v, w), (w,)          # training rows without v, without u, without both
    Fv, Fu = ALL[dv][v] - MEAN[dv], ALL[du][u] - MEAN[du]
    Tv = Fv - (ALL[duv][v] - MEAN[duv]); Tu = Fu - (ALL[duv][u] - MEAN[duv])
    pair += p * Fu * Fv; exact += p * Tv * Tu
    raw += p * (ALL[dv][v] - ALL[duv][v]) * (ALL[du][u] - ALL[duv][u])
print(f"E[FuFv] {pair:.12f}  E[TuvTvu] {exact:.12f}  difference {pair - exact:.1e}  uncentred {raw:.9f}")
