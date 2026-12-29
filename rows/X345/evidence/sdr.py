"""Counterfactual only. The actual SDR reader raises a fatal CapabilityError."""

import time

import pandas as pd
from tests.studies.canonical_longitudinal_sdr import STUDY as r
from tests.studies.canonical_longitudinal_sdr import SURVIVAL
from tests.studies.evidence import failures as f
from tests.studies.evidence.seeds import replicate_seed

rows = pd.read_parquet(r.artifacts / "replicates.parquet")
lost = [436, 574]
records = []
for rep in lost:
    entry = dict.fromkeys(f.FAILURE_COLUMNS, "")
    entry.update(
        implementation=r.implementation,
        scenarios=SURVIVAL,
        group_id=str(rep),
        replicates=str(rep),
        seed=replicate_seed(r, SURVIVAL, rep),
    )
    entry["class"] = "CapabilityError"
    records.append(entry)
subject = pd.DataFrame(records)
both = pd.concat([subject, f.induced(subject, record=r)], ignore_index=True)
keep = rows.loc[~((rows.scenario == SURVIVAL) & rows.replicate.isin(lost))]
print(r.publication_policy, r.paired_role, len(rows) - len(keep))
for fn in [f.truth_accounting, f.paired_accounting]:
    table = fn(keep, both, record=r, n_jobs=1)
    print(table.columns)
    print(f.red(table).to_string(index=False))
    print(time.process_time())
