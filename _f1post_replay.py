"""F1 post-run review: replay a few primary replicates at HEAD against the committed rows."""

from __future__ import annotations

import sys
from pathlib import Path

WT = Path(sys.argv[1])
sys.path.insert(0, str(WT))
sys.path.insert(0, str(WT / "src"))

import cleverly  # noqa: E402

assert str(WT).replace("/", "\\").lower() in cleverly.__file__.lower(), cleverly.__file__

import pandas as pd  # noqa: E402

from tests.studies import canonical_stochastic_categorical_ltmle as study  # noqa: E402

committed = pd.read_csv(
    WT / "tests/canonical/stochastic_categorical_ltmle/replicates.csv.gz",
    float_precision="round_trip",
)
committed = committed[committed.implementation == study.STUDY.implementation]
cols = ["estimate", "std_error", "ci_lower", "ci_upper", "initial_estimate"]
worst = 0.0
exact = True
for replicate in (0, 1, 777, 1999):
    _, _, rows = study._replicate(next(iter(study.STUDY.scenarios)), replicate, study.PRIMARY_N)
    for row in rows:
        ref = committed[
            (committed.replicate == replicate) & (committed.estimand == row["estimand"])
        ].iloc[0]
        for c in cols:
            d = abs(float(ref[c]) - row[c])
            worst = max(worst, d)
            exact &= float(ref[c]) == row[c]
print("replicates 0,1,777,1999 max abs diff", worst, "bit-exact", exact)
