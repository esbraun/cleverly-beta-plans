"""X27 property smoke: budget=2 per fit set, declared-vs-published, summary, timings."""

import sys
import time

WT = "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x27"
sys.path[:0] = [WT, WT + "/src"]
import numpy as np  # noqa: E402

from tests.studies import canonical_crossfit_longitudinal_msm as study  # noqa: E402
from tests.studies import crossfit_longitudinal_msm_properties as p  # noqa: E402

budget = int(sys.argv[1]) if len(sys.argv) > 1 else 2
t0 = time.time()
times = {}
for family, label, configuration, n, _, law_name in p.FIT_SETS:
    start = time.time()
    p._fit_set_rows((family, label, configuration, 0, n, 1, law_name))
    times[f"{family}/{label}"] = time.time() - start
start = time.time()
p._band_rows((0, 1))
times["band"] = time.time() - start
for key, value in times.items():
    print(f"seconds per draw {key}: {value:.2f}")

rows = p.generate_property_rows(n_jobs=1, budget=budget)
declared = {(c.property, c.cell): c for c in p.declared_cells()}
published = {tuple(k) for k in rows.groupby(["property", "cell"]).groups}
print("declared == published:", published == set(declared))
print("missing", set(declared) - published, "extra", published - set(declared))
for (family, name), cell in declared.items():
    selected = rows.loc[(rows["property"] == family) & (rows["cell"] == name)]
    truth = cell.dgp.truth()[cell.estimand]
    assert np.allclose(selected["truth"], truth, rtol=1e-12, atol=0), (family, name)
    assert set(selected["n"]) == {cell.n}, (family, name)
summary = p.summarize_properties(rows)
cells = {(r.property, r.cell) for r in summary.itertuples()}
expected = {(f, c) for f, cs in study.STUDY.property_cells.items() for c in cs}
print("summary == property_cells:", cells == expected, cells ^ expected)
print(f"total {time.time() - t0:.1f}s")
