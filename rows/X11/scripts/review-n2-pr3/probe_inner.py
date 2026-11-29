"""Probe the inner maxima of uniform_gains.

1. _contrast_maximum skips a face with a zero coefficient even when the face has an isolated
   interior maximum.  Witness: c = (0, -1, 1), K = (0.1, 0.1, 0.8): the true maximum 0.64 is at
   pi = (0.9, 0.1, 0), the code returns 0.63.
2. A random search of _value_maximum and _contrast_maximum against a dense grid (3 arms).
3. A value / known contrast with an infinite short moment (a short probability 0).
"""
import itertools, sys
import numpy as np
sys.path.insert(0, "/home/user/cleverly-tmle-n2b/src")
from cleverly.sensitivity import _rule_bound as rb

def grid(arms, ticks):
    pts = [np.array(c) / ticks for c in itertools.product(range(ticks + 1), repeat=arms - 1) if sum(c) <= ticks]
    return np.array([np.append(p, 1 - p.sum()) for p in pts])

c = np.array([[0.0, -1.0, 1.0]]); K = np.array([[0.1, 0.1, 0.8]])
v, reg = rb._contrast_maximum(c, K)
G = grid(3, 200)
true = np.max(((G - K) ** 2) @ c[0])
print("1. zero-coefficient face: code", v[0], "grid", true, "at", G[np.argmax(((G - K) ** 2) @ c[0])])

rng = np.random.default_rng(0)
G = grid(3, 300)
worst_v = worst_c = 0.0
for _ in range(3000):
    c = rng.normal(size=(1, 3))
    K = rng.dirichlet(np.ones(3))[None, :]
    if rng.random() < 0.3:
        K = np.eye(3)[[rng.integers(3)]]
    v, _ = rb._value_maximum(c); tv = np.max((G ** 2) @ c[0])
    worst_v = max(worst_v, tv - v[0])
    vc, regc = rb._contrast_maximum(c, K); tc = np.max(((G - K) ** 2) @ c[0])
    worst_c = max(worst_c, tc - vc[0])
    # the reported regime attains the reported value
    assert abs(((regc - K) ** 2) @ c[0] - vc[0]) < 1e-9, (c, K)
print("2. random: largest grid - code, value", worst_v, "contrast", worst_c, "(<= 0 up to grid means sound)")

with np.errstate(all="ignore"):
    r = np.array([[2.5, 2.5], [3.0, 2.0]]); h = np.array([[2.0, np.inf], [2.0, 2.0]])
    w = np.ones(2) / 2
    try:
        g = rb.uniform_gains(r, h, w)
        print("3. value with inf h:", g.lambda_star, g.nu2_long, g.nu2_short)
    except Exception as e:
        print("3. value with inf h raises", type(e).__name__, e)
    try:
        g = rb.uniform_gains(r, h, w, comparator=np.array([[1.0, 0.0], [1.0, 0.0]]))
        print("3. Static(0) contrast with inf h:", g.lambda_star, g.nu2_long, g.nu2_short)
    except Exception as e:
        print("3. contrast with inf h raises", type(e).__name__, e)
    # population answer for the Static(0) contrast: pi must avoid arm 1 on row 0 (inf short moment)
    # so on row 0 pi = K (0/0 excluded only jointly), row 1 free: ratio of row 1 at pi=(0,1): (3+2)/(2+2)
    print("   expected Static(0) contrast lambda* = 5/4 =", 1.25, "; value lambda* = sup over rows ->")
