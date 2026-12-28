import sys

sys.path.insert(0, ".")
import pandas as pd
from pathlib import Path
from tests.studies.evidence import asymmetric_audit as a
from tests.studies.evidence.registry import registered

p = Path("../plans/rows/X334/evidence")
d = pd.read_csv(p / "se-length-refits.csv")
out = []
for rec in registered():
    if rec.slug not in ("incremental-interventions", "deterministic-regimes", "mtp-pricing"):
        continue
    groups = d[(d.study == rec.slug) & d.in_audit]
    moments = pd.concat(
        [
            pd.read_csv(file)
            for file in (Path("tests/canonical/asymmetric-refit") / rec.slug).glob("*.csv")
            if file.stem in ("scope", "refits", "settle")
        ]
    ).drop_duplicates(["group", "replicate"], keep="last")
    gates = {
        row.group: "rejection" if row.gate == "rejection" else "se" for row in groups.itertuples()
    }
    selected, reasons, flips = a.contrast_audit(rec, gates, moments)
    print(rec.slug, len(selected), set(reasons.values()), flips)
    for key, reason in reasons.items():
        out.append((rec.slug, key, reason, len(selected.get(key, []))))
pd.DataFrame(out, columns=["study", "group", "reading", "refit_count"]).to_csv(
    p / "committed-audit.csv", index=False
)
