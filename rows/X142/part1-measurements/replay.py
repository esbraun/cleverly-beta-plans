"""Replay supplement keys on the candidate and compare every reading (local p-values included)."""
import math, pandas as pd
from tests.studies import learner_assessment_dose_supplement as sup
from tests.studies import learner_assessment_dose as study
from tests.studies.evidence.manifest import read_rows
committed = read_rows(sup.study.STUDY.artifacts / "supplement" / "readings.parquet") if False else pd.read_parquet("tests/canonical/learner_assessment_dose/supplement/readings.parquet")
keys = [("replay", study.COVERAGE_FAMILY, name, i) for name in study.COVERAGE_SETS for i in range(3)]
keys += [("large", sup.STREAM, sup.LARGE_PIPELINE, i) for i in range(3)]
worst, compared, exact_miss = 0.0, 0, 0
for key in keys:
    out = sup.fit_key(key)
    _, fam, pipe, idx = key
    fam = study.COVERAGE_FAMILY if key[0] == "large" else fam
    n = sup.LARGE_N if key[0] == "large" else study.N
    mine = committed[(committed.family == fam) & (committed.pipeline == pipe) & (committed.replicate == idx) & (committed.n == n)]
    old = {(r.check, r.label): r.value for r in mine.itertuples()}
    for r in out["readings"]:
        k = (r["check"], r["label"])
        if k not in old: continue
        a, b = float(r["value"]), float(old[k])
        compared += 1
        if math.isnan(a) and math.isnan(b): continue
        d = abs(a - b) / max(1.0, abs(b)); worst = max(worst, d)
        if "pvalue" in r["label"] and a != b: exact_miss += 1; print("p-value differs", key, k, a, b)
    print(key, "readings", len(out["readings"]), "matched", len(old), flush=True)
print("compared", compared, "worst relative difference", worst, "p-value exact misses", exact_miss)
