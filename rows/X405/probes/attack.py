"""Recheck only flagged keys, per reading, preserving the study's rule checks."""

import csv
import time
import warnings
from pathlib import Path

import numpy as np
from tests.studies import learned_rule_fold_covariance_properties as f
from tests.studies import learned_rule_optimal_regret_properties as r

here = Path(__file__).parent
out = here / "attacks.csv"
seen = set()
if out.exists():
    seen = {int(row["sample"]) for row in csv.DictReader(out.open())}
else:
    out.write_text("setting,i,sample,fold,cpu,held,shown\n", newline="")
flags = {
    int(x["position"])
    for x in csv.DictReader((here.parent / "learned-rule-withheld.csv").open())
    if x["withheld"] == "1"
}
for m in (r, f):
    original = m.law.reading

    def read(e, *args, m=m, original=original):
        se, lo, hi = m.law.reported_inference(e)
        if e.inference != "separated_score_plugin":
            return original(e, *args)
        assert (
            np.isfinite([se, e.psi, *args]).all()
            and se >= 0
            and np.isnan([lo, hi]).all()
        )
        assert e.folds is not None and (m is f or e.regret is not None)
        return None

    m.law.reading = read
    start = 0
    suffix = m.suffixes(m.STUDY)
    for s in m.PROPERTY_DRAWS:
        name = s.label
        indices = (
            [k - start for k in sorted(flags) if start <= k < start + s.replicates]
            if m is f
            else ([16] if name == "small_constant_effect" else [])
        )
        if name in (
            "clusters_200",
            "weights",
            "five_splits",
            "settled",
            "no_effect",
            "contrasts_reversed",
            "fold_targeting",
            "strata",
            "levels",
        ):
            indices += [0]
        start += s.replicates
        for i in indices:
            sample, fold = (
                m.stream_seed(m.STUDY, stream, "fit", name, i, *suffix["fit", name])
                for stream in ("property_sample", "fold_partition")
            )
            if sample in seen:
                continue
            t = time.process_time()
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                cell = m.law.CELLS[name]
                a = m.law.measured(cell, m.law.draw(cell, sample), fold)
            items = a.readings | {
                "call_" + k: v for k, v in getattr(a, "calls", {}).items()
            }
            with out.open("a", newline="") as file:
                csv.writer(file, lineterminator="\n").writerow(
                    [
                        name,
                        i,
                        sample,
                        fold,
                        round(time.process_time() - t, 4),
                        *[
                            " ".join(k for k, v in items.items() if (v is None) == held)
                            for held in (True, False)
                        ],
                    ]
                )
