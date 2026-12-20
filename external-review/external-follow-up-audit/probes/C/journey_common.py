"""Short checks only. A failed check is an inspection flag, never a verdict."""
import json
import sys
import traceback
import warnings
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import cleverly as cl

PIN = "e42b72ba6b8aea7dde178f4c02ab8eb85654a62e"
inspection = []
attempts = []


def emit(**row):
    def convert(x):
        if isinstance(x, np.generic):
            return x.item()
        if isinstance(x, np.ndarray):
            if x.size > 50:
                raise ValueError("large array in log")
            return x.tolist()
        return str(x)
    print(json.dumps(json.loads(json.dumps(row, default=convert), parse_constant=str),
                     allow_nan=False), flush=True)


def check(label, condition, **record):
    if not condition:
        inspection.append(label)
    emit(check=label, expected=True, observed=bool(condition), **record)


def compare(label, got, expected, *, different=False, exact=False):
    a, b = [np.asarray(x, dtype=float) for x in (got, expected)]
    valid = a.shape == b.shape and a.size > 0 and np.isfinite(a).all() and np.isfinite(b).all()
    error = float(np.max(abs(a-b))) if valid else None
    match = valid and (np.array_equal(a, b) if exact else
                       np.allclose(a, b, atol=1e-10, rtol=1e-9))
    # Invalid or differently shaped arrays cannot validate a negative control.
    check(label, valid and (not match if different else match), want="different" if different
          else "equal", exact=exact, observed_shape=a.shape, reference_shape=b.shape,
          max_error=error, values=a if a.size <= 8 else None, reference=b if b.size <= 8 else None)


def attempt(label, fn, *, refusal=None, hint=None):
    attempts.append(label)
    expectation = "returns" if refusal is None else refusal.__name__
    with warnings.catch_warnings(record=True) as seen:
        warnings.simplefilter("always")
        result = None
        try:
            result = fn()
            outcome = {"observed": "returned"}
            good = refusal is None
        except Exception as exc:
            good = refusal is not None and isinstance(exc, refusal) and (
                not hint or hint.lower() in str(exc).lower())
            outcome = dict(observed=type(exc).__name__, message=str(exc)[:1600],
                           trace=None if good else traceback.format_exc()[-1500:])
    if not good:
        inspection.append(label)
    emit(case=label, expected=expectation, hint=hint, **outcome,
         warnings=sorted({(w.category.__name__, str(w.message)) for w in seen}))
    return result


def loaded(r):
    with TemporaryDirectory() as td:
        path = Path(td)/"result"
        r.save(path)
        return cl.load(path)


def run(seed, n, cases):
    root = Path(sys.argv[1]).resolve()
    assert Path(cl.__file__).resolve().is_relative_to(root/"src")
    emit(case="revision", pin=PIN, seed=seed, rows=n, planned=list(cases))
    for name, fn in cases.items():
        attempt(name, fn)
    emit(case="end", attempts=attempts, inspect=inspection)
