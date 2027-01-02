"""Check distinct design rows only, without generating any study input."""

from itertools import product
import numpy as np
from cleverly._model_scope import _row_support


def test(name, x):
    x = np.asarray(x, float)
    seen = set()
    for i in range(len(x)):
        z = np.roll(x, i, axis=0)
        o = np.ones((len(z), 1))
        g, l, b = _row_support(z[:, None, :], o[:, 0], o, o)
        assert not b.any()
        seen.add(len(set(g[:, 0])))
    print(name, len(x), sorted(seen))


for k in [2, 3, 4, 5, 6]:
    test(f"duration{k}", [[1, d] for d in range(k)])
for k in [2, 3]:
    test(
        f"duration by V{k}", [[1, d, v, d * v] for d, v in product(range(k), range(2))]
    )
test("additive", [[1, d, v] for d, v in product(range(2), repeat=2)])
test(
    "centered products",
    [
        [1, d, *z, *(d * t for t in z)]
        for d in range(2)
        for z in (np.array(list(product(range(2), repeat=3))) - [0.5, 0.3, 0.1])
    ],
)
for k in [2, 3, 4, 5, 8, 20]:
    test(
        f"hazard{k}",
        [[1, d, t, d * v] for d, t, v in product(range(2), range(1, k + 1), range(2))],
    )
    test(
        f"hazard group{k}",
        [
            [1, d, t, v, d * v]
            for d, t, v in product(range(2), range(1, k + 1), range(2))
        ],
    )
test(
    "cumulative dose",
    [[1, d, t, d * v] for t in range(1, 4) for d in range(t + 1) for v in range(2)],
)
