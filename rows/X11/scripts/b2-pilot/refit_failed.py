"""Refit the pilot's failed control draws under OutcomeLogistic and write all rows to one file.

Run from a cleverly-tmle checkout: PYTHONPATH=src python <this file> <raw dir> <out.jsonl>
The failed rows were fold_locality controls whose validation-row node-3 stratum held one class;
every other row is kept as drawn. Each refit row carries "refit": true.
"""

import glob
import json
import sys
import warnings

import numpy as np

sys.path.insert(0, ".")
warnings.filterwarnings("ignore")
from tests.studies import _learned_regimen_k3_law as law  # noqa: E402

rows = [json.loads(line) for path in sorted(glob.glob(sys.argv[1] + "/2027196*.jsonl")) for line in open(path)]
out = []
for row in rows:
    if "error" in row:
        sample_seed, fold_seed = (int(x) for x in np.random.SeedSequence([row["label"], row["draw"]]).generate_state(2))
        fitted = law.measured(law.draw(law.DECLARED_N, sample_seed), row["pseudo"], fold_seed, mutation=row["mutation"])
        row = {k: row[k] for k in ("label", "draw", "pseudo", "mutation")}
        row.update(psi=float(fitted.estimate.psi), se=float(fitted.estimate.std_error), truth=fitted.truth.truth,
                   untargeted=law.untargeted_estimate(fitted.result), refit=True, seconds=0.0,
                   **{k: (int(v) if isinstance(v, (int, np.integer)) else float(v)) for k, v in law.harness_columns(fitted).items()})
    out.append(row)
with open(sys.argv[2], "w") as handle:
    for row in sorted(out, key=lambda r: (r["label"], r["draw"], r["mutation"])):
        handle.write(json.dumps(row) + "\n")
print(len(out), sum(1 for r in out if r.get("refit")))
