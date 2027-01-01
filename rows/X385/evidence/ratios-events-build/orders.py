"""Compare the ruling's extra cut with the existing reversed-order cut."""

from contextlib import redirect_stdout
import io
import numpy as np
from cleverly.inference._hidden import _cuts, _groups, hidden_variance
from cleverly.inference.delta import reference_quantile
from cleverly.longitudinal.sequential import boundary_coefficient, _level_rows

with redirect_stdout(io.StringIO()):
    import pair

for swap in (False, True):
    r = pair.fit(swap=swap)
    a, b, _ = r.estimates.values()
    first, second = r.fits.values()
    ((_, _, value, mask),) = _level_rows(r.data, first)
    assert value == 0 and mask.sum() == 4
    for kind, u, v in [
        ("diff", 1, -1),
        ("rr", 1 / a.psi, -1 / b.psi),
        ("or", 1 / (a.psi * (1 - a.psi)), -1 / (b.psi * (1 - b.psi))),
    ]:
        net = (
            u * boundary_coefficient(first, 2) + v * boundary_coefficient(second, 2)
        )[mask]
        cut = _cuts(abs(net), abs(net), np.zeros(4), np.ones(4), 0.05)
        raw = (cut / r.n / reference_quantile(0.05)) ** 2
        left, right = a._record, b._record
        old = hidden_variance(left, right, 0.05, (u, v))
        groups = _groups(left, right, 0.05, (u, v))
        if swap:
            assert np.isclose(raw, max(x[-1] for x in groups), atol=1e-15)
        else:
            assert old == 0
        credit = np.sum((net * left.residuals[-1][mask]) ** 2) / r.n**2
        print(
            "BA" if swap else "AB",
            kind,
            f"raw={raw:.9g} final_credit={credit:.9g} old={old:.9g}",
            f"extra_without_credit={0 if swap else raw:.9g}",
        )
