"""Run in each checkout, one thread, PYTHONHASHSEED=0. Compare the output bytes."""

import hashlib
import pickle
import warnings
from datetime import UTC, datetime
from unittest.mock import patch

from cleverly.estimators.serialize import dumps, loads
from tests.unit._capability_sweep_support import KINDS
from tests.unit.test_ctmle_derivative_support import ALL, _fit


def digest(payload):
    return hashlib.sha256(payload).hexdigest()


def check(name, build):
    with warnings.catch_warnings(record=True) as seen:
        warnings.simplefilter("always")
        with patch("cleverly.provenance.datetime") as clock:
            clock.now.return_value = datetime(2026, 1, 1, tzinfo=UTC)
            result = build()
    payload = dumps(result)
    restored = loads(payload)
    print(
        name,
        type(result.estimator).__name__,
        len(result.repeats),
        digest(payload),
        digest(dumps(restored)),
        digest(repr([(w.category.__name__, str(w.message)) for w in seen]).encode()),
    )
    for alias, e in result.estimates.items():
        assert restored.estimates[alias].influence_curve.tobytes() == e.influence_curve.tobytes()
        print(
            alias,
            float(e.psi).hex(),
            digest(e.influence_curve.tobytes()),
            digest(pickle.dumps(e, protocol=5)),
        )


for key in (
    "ordinary",
    "binary",
    "weighted",
    "clustered",
    "stratified",
    "missing",
    "fold_targeted_repeated",
    "projection+bootstrap",
    "replicate_brr",
    "drtmle",
    "iptw_known",
    "riesz:analytic-ate",
    "riesz:direct-ate",
):
    check(key, KINDS[key].fit)
for design in ("stacked", "missing_outcome", "clustered"):
    check(design, lambda design=design: _fit(design, ALL))
