"""One targeted persistence diagnostic. Do not repeat the scalar battery."""
import importlib.util
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import warnings

import numpy as np

spec = importlib.util.spec_from_file_location("scalar", Path(__file__).with_name("postfit_scalar.py"))
scalar = importlib.util.module_from_spec(spec)
spec.loader.exec_module(scalar)


def same(a, b):
    x, y = np.asarray(a), np.asarray(b)
    if x.shape != y.shape or x.dtype != y.dtype:
        return False
    if x.dtype.kind == "O":
        return all(type(u) is type(v) and u == v for u, v in zip(x.flat, y.flat, strict=True))
    return bool(np.array_equal(x, y, equal_nan=x.dtype.kind in "fc"))


def fields(a, b):
    scalar.emit(event="inventory", n=len(a), loaded=len(b), keys_equal=a.keys() == b.keys())
    for key in sorted(a.keys() | b.keys(), key=str):
        try:
            x, y = np.asarray(a[key]), np.asarray(b[key])
            scalar.emit(event="array", key=str(key), shape=x.shape, shape_loaded=y.shape,
                        dtype=str(x.dtype), dtype_loaded=str(y.dtype), exact=same(x, y),
                        earlier=scalar.read(lambda: bool(np.array_equal(x, y, equal_nan=True))))
        except Exception as exc:
            scalar.emit(event="array", key=str(key), **scalar.error(exc))


def assignments(label, r):
    f = r.data.to_long_panel()
    units = np.arange(900)
    times = np.tile([10, 20], 900)
    scalar.emit(event="frame", which=label, rows=len(f),
                ordered_ids=np.array_equal(f["pid"].to_numpy(), np.repeat(units, 2)),
                original_ids=np.array_equal(r.data.unit_ids, units),
                ordered_times=np.array_equal(f["t"].to_numpy(), times))
    expected = (f["x"].to_numpy() > .1).astype(int).reshape(900, 2)
    targets = {"always": np.ones_like(expected), "never": np.zeros_like(expected),
               "guided": expected}
    for key, fit in r.repeats[0].fits.items():
        try:
            target = targets[fit.regimen.label]
            x = np.asarray(fit.assignment)
            if x.shape != target.shape:
                raise ValueError(f"unexpected shape {x.shape}")
            scalar.emit(event="assignment", which=label, key=str(key), plan=fit.regimen.label,
                        mismatches=int(np.sum(x != target)), opposite=int(np.sum(x != (1-target))))
        except Exception as exc:
            scalar.emit(event="assignment", which=label, key=str(key), **scalar.error(exc))


def main():
    ids = np.array([11, 13], dtype=object)
    numeric = np.array([.5, np.nan])
    checks = dict(labels=same(ids, ids.copy()), numeric=same(numeric, numeric.copy()),
                  swapped=not same(ids, ids[::-1]), shape=not same(ids, ids[:, None]),
                  altered=not same(numeric, np.array([.6, np.nan])),
                  type_changed=not same(ids, np.array([11., 13], dtype=object)))
    scalar.emit(event="controls", revision=sys.argv[1], seed=scalar.SEED, **checks)
    if not all(checks.values()) or scalar.SEED != 47610:
        raise ValueError("diagnostic prerequisites")
    with TemporaryDirectory() as tmp, warnings.catch_warnings(record=True) as seen:
        warnings.simplefilter("always")
        live = scalar.panel()
        path = Path(tmp)/"panel.joblib"
        live.save(path)
        back = scalar.cl.load(path)
        fields(scalar.panel_arrays(live), scalar.panel_arrays(back))
        for label, result in (("live", live), ("loaded", back)):
            try:
                assignments(label, result)
            except Exception as exc:
                scalar.emit(event="frame", which=label, **scalar.error(exc))
        scalar.emit(event="end", exact_frame=scalar.read(lambda: scalar.same_frame(
            live.data.to_long_panel(), back.data.to_long_panel())),
            warnings=[(w.category.__name__, str(w.message)) for w in seen])


if __name__ == "__main__":
    main()
