import hashlib
import sys
import warnings
from pathlib import Path

import cleverly
from cleverly.estimators.serialize import dumps, loads
from cleverly.inference import Transform, interval_reference
from cleverly.inference import results as r
from cleverly.plotting._core import estimate_interval
from cleverly.sensitivity.missingness import missingness_tilt
from tests.unit import (
    test_attributable_mar_stack as a,
)
from tests.unit import (
    test_longitudinal_repeats as l,
)
from tests.unit import (
    test_structural_deciding_clusters as s,
)

assert Path(cleverly.__file__).resolve() == Path("src/cleverly/__init__.py").resolve()
warnings.simplefilter("always")
warnings.showwarning = lambda m, c, *args: print("warning", c.__name__, str(m))
original = r.transform_estimate


def checked(e, t, **kw):
    print(
        "input",
        sys._getframe(2).f_code.co_filename.split("cleverly/")[-1].split("build/")[-1],
        t.name,
        e._split_added,
        e._split_withheld,
        e.transform,
    )
    assert (
        e.transform is None
        and e._split_added is None
        and not e._split_withheld
        and not getattr(e, "_pooled", False)
    )
    return original(e, t, **kw)


r.transform_estimate = checked


def show(label, e):
    print(
        label,
        e.psi.hex() if isinstance(e.psi, float) else float(e.psi).hex(),
        float(e.variance).hex(),
        e.ci,
        e.inference,
        e.support.label,
        hashlib.sha256(e.influence_curve.tobytes()).hexdigest(),
        e.to_dict(),
    )


def maps(f, names):
    for t in (Transform.log(), Transform.logit()):
        show(t.name, f.contrast(l._mean_of_two, names, scale="level", transform=t))
    show("ratio", f.ratio(*names))
    m = f[names[0]]
    print("plot", estimate_interval(m), "reference", interval_reference(m))


def main():
    f = a._fit(("ey1", "ey0"), cross_fit=True, repeats=3)
    maps(f, ["ey1", "ey0"])
    maps(loads(dumps(f)), ["ey1", "ey0"])
    print("tilt", missingness_tilt(f, [-1.0, 0.0, 1.0]).to_frame().to_csv(index=False))
    g = l._fit("ltmle", repeats=3)
    maps(g, [l.LEVEL_B, l.REF])
    show("rmst", l._fit("survival", repeats=3).rmst("always", 3, versus="never"))
    print(l._fit("competing", repeats=3).incidence_total().to_csv(index=False))
    h = s._fit(s._panel(s.EQUAL, 12), n_folds=5, repeats=3)
    for t in (Transform.log(), Transform.logit()):
        show(
            "structural",
            h.contrast(
                lambda x: 0.5 + 0.01 * (x[0] - x[1]), [s.FIRST, s.SECOND], transform=t
            ),
        )
    print("complete")


if __name__ == "__main__":
    main()
