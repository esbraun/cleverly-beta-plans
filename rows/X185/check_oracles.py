"""Verify the X185 numerical witnesses. Run from the library checkout."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))
from tests.unit import test_adaptive_iptw_exact as a, test_hazard_mtp as c
import inspect, textwrap, pytest


def check(fn, mod, args, line, change, expected):
    src = textwrap.dedent(inspect.getsource(fn))
    assert line in src
    d = vars(mod).copy()
    exec(src.replace(line, change + "\n" + line), d)
    try:
        d[fn.__name__](*args)
    except AssertionError as e:
        tb = e.__traceback__.tb_next
        assert (
            expected
            in src.replace(line, change + "\n" + line).splitlines()[tb.tb_lineno - 1]
        )
        print(change, "detected")
    else:
        raise RuntimeError(change)


for stride in (1, 2):
    for k in (0, 1):
        check(
            a.TestSolverPins.test_the_per_key_solver_equals_the_armwise_solver_bit_for_bit,
            a,
            (None, a.s.law_frame()),
            "            assert np.array_equal(single.propensity",
            f"            if stride == {stride} and k == {k}: fitted[0] = np.nextafter(fitted[0], np.inf)",
            "single.propensity",
        )
for i in (0, 1, None):
    with pytest.MonkeyPatch.context() as mp:
        from tests.conftest import exact_grid_law

        exact_grid_law.__wrapped__(mp)
        check(
            c.test_a_full_dose_cell_holds_every_slot,
            c,
            (mp,),
            "        assert state.full is not None",
            f"        h = state.hazards[:, 1, :, {i}]; h.flat[0] = np.nextafter(h.flat[0], np.inf)"
            if i is not None
            else "        state.full[..., 1, :] = False",
            "actual, expected" if i is not None else "state.full",
        )


from tests.unit import test_atmle_streamed as t
import inspect, numpy as np

d = vars(t).copy()
assert "prec = 60" in inspect.getsource(t._exact_gram)
exec(inspect.getsource(t._exact_gram).replace("prec = 60", "prec = 80"), d)
for seed, k, noise in [(3, 1, 1e-4), (5, 2, 1e-3), (7, 1, 1e-4)]:
    x, m, r = t._offset_problem(seed, 400, k, noise)
    a = t._exact_gram(x, m, r, k)
    b = d["_exact_gram"](x, m, r, k)
    assert all(u.tobytes() == v.tobytes() for u, v in zip(a, b))
    new = t.atmle._RLoss(x, m, r, k)
    print(seed, "stable", t._relative(new.gram, a[0]), t._relative(new.linear, a[1]))
