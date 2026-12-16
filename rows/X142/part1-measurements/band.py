"""X142 part 1 sec. 7: does any committed local-p-value design have a singular value in the band
(1e-15, max(n, c) eps] x s_max, where np.linalg.pinv and the rank cut differ?"""
import sys, json, numpy as np
from cleverly.validation import _density_checks as dc
from tests.studies import learner_assessment_dose_supplement as sup
from tests.studies import learner_assessment_dose as study
seen = []
real = dc.projection
def spy(rows, columns, build):
    out = real(rows, columns, build)
    # all singular values of the design, from a direct SVD of the full design
    design = np.vstack([build(a, b) for a, b in dc.block_bounds(rows, columns)])
    s = np.linalg.svd(design, compute_uv=False)
    cut = s.max() * max(rows, columns) * np.finfo(float).eps
    band = int(((s > 1e-15 * s.max()) & (s <= cut)).sum())
    seen.append({"n": rows, "c": columns, "kept": out.columns, "min_ratio": float(s.min() / s.max()),
                 "cut_ratio": float(cut / s.max()), "in_band": band})
    return out
dc.projection = spy
keys = []
for name in study.COVERAGE_SETS:
    keys += [("replay", study.COVERAGE_FAMILY, name, i) for i in range(2)]
keys += [("large", sup.STREAM, sup.LARGE_PIPELINE, i) for i in range(2)]
for key in keys:
    before = len(seen)
    try:
        sup.fit_key(key)
    except Exception as e:
        print(key, "ERROR", type(e).__name__, e, flush=True)
    rows = seen[before:]
    print(key, json.dumps({"projections": len(rows), "in_band": sum(r["in_band"] for r in rows),
          "min_ratio": min((r["min_ratio"] for r in rows), default=None),
          "nc": sorted({(r["n"], r["c"], r["kept"]) for r in rows})}), flush=True)
print("TOTAL in_band", sum(r["in_band"] for r in seen), "of", len(seen), "projections")
