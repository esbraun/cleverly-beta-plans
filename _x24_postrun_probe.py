"""X24 post-run review probe: is the fold-evaluated bias at informative sizes the 1/V weighting?

Part 1 (no fitting): oracle witness. Each row carries m_1(N) - m_0(N). Compare the pooled row
mean with the equal 1/V average of per-fold row means (clusters dealt into V = 5 folds).
Part 2 (fits): fold-evaluated TMLE on the Study B law; compare the 1/V average (the report)
with the n_v / n weighted average of the same fold estimates.
"""

import sys

import numpy as np

import cleverly

assert "beta-x24" in cleverly.__file__, cleverly.__file__

from cleverly.estimators import TMLE  # noqa: E402
from tests.studies import clustered_unequal_laws as laws  # noqa: E402
from tests.studies.clustered_few_cluster_properties import draw, size_law_parameters  # noqa: E402
from tests.studies.clustered_unequal_cvtmle import tmle_settings  # noqa: E402

V = 5
SIZES = "unequal_informative"
params = size_law_parameters(SIZES)
truth = laws.informative_truth(**params)["ate"]
m0, m1 = laws.size_means(params["delta"], params["gamma"], params["effect_modifier"])
effect = dict(zip(laws.SIZES.tolist(), (m1 - m0).tolist(), strict=True))
print("truth", truth)

rng = np.random.default_rng(20261003)
print("part 1: oracle witness, 20000 draws per J")
for J in (10, 20, 30, 200):
    pooled, equal_v = [], []
    for _ in range(20000):
        n_c = rng.integers(int(laws.SIZES.min()), int(laws.SIZES.max()) + 1, size=J)
        tau_c = np.array([effect[int(s)] for s in n_c])
        pooled.append(np.sum(n_c * tau_c) / np.sum(n_c))
        fold = rng.permutation(np.arange(J) % V)
        equal_v.append(
            np.mean([np.sum((n_c * tau_c)[fold == v]) / np.sum(n_c[fold == v]) for v in range(V)])
        )
    print(
        f"J={J:3d} pooled bias {np.mean(pooled) - truth:+.5f}   "
        f"1/V-average bias {np.mean(equal_v) - truth:+.5f}"
    )

reps = int(sys.argv[1]) if len(sys.argv) > 1 else 300
print(f"part 2: fold-evaluated TMLE, {reps} draws per J")
roles = {"outcome": "Y", "treatment": "A", "covariates": ["W1", "W2"], "id": "cluster"}
for J in (10, 20, 30):
    report, weighted, stacked, failures = [], [], [], 0
    for r in range(reps):
        frame = draw(SIZES, J, 900_000 + 1000 * J + r)
        try:
            res = TMLE(**tmle_settings(n_folds=V, cv_evaluation=True, estimands=("ate",))).fit(
                frame, **roles
            )
            single = res.single()
            detail = single.cv_targeting
            folds = np.asarray(detail.fold_estimates["ate"], dtype=float)
            sizes = np.asarray(detail.fold_sizes, dtype=float)
            res_s = TMLE(**tmle_settings(n_folds=V, estimands=("ate",))).fit(frame, **roles)
        except Exception as exc:  # noqa: BLE001
            failures += 1
            print("fail", J, r, type(exc).__name__, str(exc)[:100])
            continue
        report.append(single["ate"].psi)
        weighted.append(float(np.sum(sizes * folds) / np.sum(sizes)))
        stacked.append(res_s.single()["ate"].psi)
    report_a, weighted_a, stacked_a = map(np.asarray, (report, weighted, stacked))
    sd = report_a.std(ddof=1)
    print(
        f"J={J:3d} n={report_a.size} fails={failures}  report(1/V) bias {report_a.mean() - truth:+.4f}"
        f" (se {sd / np.sqrt(report_a.size):.4f}, std.bias {(report_a.mean() - truth) / sd:+.3f})  "
        f"n_v-weighted bias {weighted_a.mean() - truth:+.4f}  stacked bias {stacked_a.mean() - truth:+.4f}"
        f"  max|n_v-weighted - stacked| {np.max(np.abs(weighted_a - stacked_a)):.2e}"
    )
