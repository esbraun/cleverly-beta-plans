from tests.unit.test_cluster_status import fit_arms
from tests.unit.test_support_review_fixes import drtmle_estimated_weights
from tests.unit.test_score_assessment_tmle import six, six_scores
from cleverly.effect_curves import score_assessment

for n in (19, 20):
    for fit in (fit_arms(n, n_bootstrap=20), drtmle_estimated_weights(n)):
        for name, e in fit.estimates.items():
            print(
                n,
                name,
                e.effective_clusters,
                [
                    [c.count for c in v.cautions if c.code == "few_clusters"]
                    for v in (e, e.bootstrap, fit.bootstrap.interval(name))
                ],
            )
fit, data, frame = six(g_bounds=(0.3, 0.7))
report = score_assessment(fit, data, six_scores(frame, ("S", "SB")))
print(
    [
        (e.name, [c.count for c in e.cautions if c.code == "limits_bind"])
        for e in report.estimates.values()
    ]
)
print("supported" in str(report.summary()), list(report.to_frame()))
