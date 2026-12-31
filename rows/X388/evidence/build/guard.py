"""Count fresh residuals per solve and exercise invalid numeric inputs."""

from collections import Counter
import numpy as np
import pytest
from cleverly import msm, effect_modification as em
from cleverly.longitudinal import blip
from cleverly.validation.refute import _zero_projection_row
from tests.unit import test_projection_units as point
from tests.unit import test_longitudinal_projection_units as panel

original = msm._refine_projection
counts = Counter()


def spy(route):
    def wrapped(gram, beta, residual):
        expected = 0 if 1 / np.linalg.cond(gram) >= 1e-10 else 2
        seen = []

        def rows(b):
            seen.append(b.copy())
            return residual(b)

        original(gram, beta, rows)
        assert len(seen) == expected
        counts[route, expected] += 1

    return wrapped


with pytest.MonkeyPatch.context() as mp:
    for module, route in ((msm, "MSM"), (em, "difference"), (blip, "observed blip")):
        mp.setattr(module, "_refine_projection", spy(route))
    point.test_public_projection("difference")
    point.test_quadrature_tiles(mp, False)
    point.test_local_weighted_refinement(mp)
    for node in (1, 3):
        with pytest.MonkeyPatch.context() as nested:
            panel.test_blip_units(nested, node, 2)
for key, value in sorted(counts.items()):
    print(key, value)
assert len(counts) == 6

terms = ["1", "V"]
with pytest.MonkeyPatch.context() as mp:

    def fail(*a, **kw):
        raise np.linalg.LinAlgError

    mp.setattr(np.linalg, "cond", fail)
    with pytest.raises(msm.DataError):
        msm.check_projection_rank(np.eye(2), terms)
    mp.setattr(np.linalg, "qr", fail)
    design = np.ones((2, 2, 2))
    measure = np.ones((2, 2))
    assert not _zero_projection_row(np.eye(2), design, measure, [np.ones((2, 2))], 0)
design = np.eye(2).reshape(2, 1, 2)
measure = np.ones((2, 1))
for diagonal in (np.nan, np.inf, 0.0, -1.0):
    assert not _zero_projection_row(np.diag([1.0, diagonal]), design, measure, [np.eye(2)], 0)
assert not _zero_projection_row(np.eye(2), design, measure, [np.full((2, 2), np.nan)], 0)
for factor in (1e-15, 1.0, 1e15):
    assert not _zero_projection_row(np.eye(2), design, measure, [np.eye(2) * factor], 0)
    assert _zero_projection_row(np.eye(2), design, measure, [np.diag([1e-9, 1.0]) * factor], 0)
print(
    "condition failure, QR failure, invalid lengths, nonfinite loadings and relative zero boundary passed"
)
