"""X182 p19: fit a witness per wald_t clustered row and read reference_df."""
import sys, csv
sys.path.insert(0, ".")
import numpy as np
from tests.studies import _learned_rule_compositions_law as law
from tests.studies import _learned_rule_law as base
from tests.studies import longitudinal_sdr_properties as sdrp
out = []
for row, scen, n in (("T37.clustered", "clustered", 2000), ("T37.few_cluster", "clustered_few", 1020)):
    frame = law.draw(scen, n, 12345)
    res = law.fit(frame, scen, base.outcome_learner(), 7)
    est = res.estimates[law.ESTIMAND]
    out.append((row, scen, n, est.reference_df, ""))
for label in ("clusters_20", "clusters_200"):
    frame, _ = sdrp.clustered_draw(label, 12345)
    res = sdrp.clustered_fit(frame)
    for name, est in res.estimates.items():
        out.append(("G26." + label, label, len(frame), est.reference_df, name))
w = csv.writer(sys.stdout)
w.writerow(["row", "cell", "n", "reference_df", "note"])
for r in out: w.writerow(r)
