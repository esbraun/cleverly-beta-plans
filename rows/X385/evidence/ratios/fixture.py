from screens import *
from tests.unit.test_constant_level import _level_pair, fit, panel
from cleverly.estimators.serialize import dumps, loads
from cleverly.inference.influence import interval_reference

r, d = _level_pair()
saved = loads(dumps(r))
off = fit(panel(0, True), binary=True, reference="never", off=True)
for a in [r, saved]:
    for k in ("rr", "or"):
        n = [x.name for x in d.components]
        for order in [n, n[::-1]]:
            h, m, e = check(a, order, k)
            ref = off.ratio(*order, kind=k)
            print(
                "loaded" if a is saved else "fit",
                k,
                order,
                h,
                m,
                e._added,
                e.ci if e.supplies_inference else e.inference,
            )
            if e.supplies_inference:
                assert np.allclose(
                    [*e.ci, e.pvalue, e.std_error], [*ref.ci, ref.pvalue, ref.std_error]
                )
                assert np.isclose(
                    interval_reference(e, psi=e.psi * 1.02).std_error, e.std_error
                )
print("smoke", draw("single", 1, 50000))
