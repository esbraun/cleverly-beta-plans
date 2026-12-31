"""Run from each checkout, reference first, with the same temporary binary file."""

from pathlib import Path
import sys
from unittest.mock import patch

import cleverly
from cleverly._model_scope import _row_support
import numpy as np
import scipy
from scipy.linalg.lapack import dgeqp3

source = Path(cleverly.__file__).resolve()
assert source == Path("src/cleverly/__init__.py").resolve()
print(source.relative_to(Path.cwd()), np.__version__, scipy.__version__)
rng = np.random.default_rng(385)
reference = sys.argv[1] == "write"
matches = np.zeros(3, int)
counts = np.zeros(3, int)


def check(x, w, m, d):
    result = _row_support(x, w, m, d)
    for i, array in enumerate(result):
        data = array.tobytes()
        if reference:
            stream.write(data)
        else:
            assert stream.read(len(data)) == data, (case, i)
            matches[i] += 1
    return result


with open(sys.argv[2], "wb" if reference else "rb") as stream:
    for case in range(5000):
        n, cells, p = map(int, rng.integers([3, 1, 1], [55, 5, 10]))
        x = rng.normal(size=(n, cells, p))
        kind = case % 10
        if kind == 0:
            x = rng.integers(-2, 3, x.shape)
        elif kind == 1:
            x = x.astype(np.float32)
        elif kind == 2:
            x = np.asfortranarray(x)
        elif kind == 3:
            x[..., -1] = x[..., 0]
        elif kind == 4:
            x = np.eye(p)[rng.integers(p, size=(n, cells))]
        elif kind == 5:
            x[1::2] = x[::2][: n // 2]
        elif kind == 6:
            x *= 10.0 ** rng.uniform(-10, 10, p)
        elif kind == 7:
            x[rng.random(x.shape) < 0.6] = 0
        elif kind == 8:
            x[..., -1] = x[..., 0] + 1e-10 * x[..., -1]
        w = rng.random(n)
        m = rng.random((n, cells))
        d = rng.random(m.shape)
        w[w < 0.12] = 0
        m[m < 0.12] = 0
        if case % 13 == 0:
            d[d < 0.2] = 0
        groups, loads, bad = check(x, w, m, d)
        counts += [np.unique(groups[groups >= 0]).size > 1, loads.any(), bad.any()]
    print("5000 designs, multiple groups / any loading / any unresolved", counts)
    if not reference:
        print("exact matches, partitions / loadings / unresolved", matches)
    for dtype in (int, np.float32, np.float64):
        for order in "CF":
            for case, rows in dict(
                regular=[[1, 2], [2, 1], [1, 1]],
                empty=np.empty((0, 2)),
                single=[[2]],
                short=[[2, 1]],
                wide=[[1, 2, 3], [2, 1, 4]],
                nan=[[1, 2], [np.nan, 1]],
            ).items():
                if case == "nan" and dtype == int:
                    continue
                x = np.array(rows, dtype=dtype, order=order)[:, None, :]
                n = len(x)
                original = x.copy()
                groups, loads, bad = check(x, np.ones(n), np.ones((n, 1)), np.ones((n, 1)))
                np.testing.assert_array_equal(x, original)
                refused = case not in ("regular", "single")
                assert np.all(bad == refused)
                print(x.dtype, order, case, "refused" if refused else "resolved")
    if not reference:
        assert not stream.read(1)
        print("including edge cases", matches)
        for info in (-8, 1):
            with patch(
                "scipy.linalg.lapack.dgeqp3",
                side_effect=lambda *a, **kw: (*dgeqp3(*a, **kw)[:-1], info),
            ):
                g, l, u = _row_support(
                    np.eye(2)[:, None], np.ones(2), np.ones((2, 1)), np.ones((2, 1))
                )
                assert (g == -1).all() and not l.any() and u.all()
                print("info", info, "refused")
