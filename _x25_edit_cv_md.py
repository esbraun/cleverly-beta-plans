from pathlib import Path

p = Path("docs/technical-reference/cv-tmle.md")
s = p.read_text(encoding="utf-8")


def rep(o, n):
    global s
    assert s.count(o) == 1, o[:70]
    s = s.replace(o, n)


rep(
    "`TMLE._refuse_unbounded_cross_fitted_scale`, `LTMLE._refuse_cross_fitted_design` |",
    "`TMLE._refuse_unbounded_cross_fitted_scale`, `LTMLE._refuse_unbounded_cross_fitted_scale` |",
)
rep(
    "| clusters | a grouped whole-cluster draw for point-treatment TMLE and DR-TMLE. C-TMLE refuses `id=`, and cross-fitted longitudinal TMLE refuses `id=` | `random_partition(cluster=...)`, `CTMLE._resolve_estimands_for_data`, `LTMLE._refuse_cross_fitted_design` |",
    "| clusters | a grouped whole-cluster draw for point-treatment TMLE, DR-TMLE and longitudinal TMLE. `LTMLE.fit` checks the drawn split before any learner. C-TMLE refuses `id=` | `random_partition(cluster=...)`, `check_integrity` in `LTMLE.fit`, `CTMLE._resolve_estimands_for_data` |",
)
rep(
    '| `id=` on a cross-fitted longitudinal fit | `LongitudinalError` | "Fit in sample (CrossFitting(enabled=False), or n_folds=1 on the engine), which reports a cluster-robust variance, or drop id= from fit." |\n',
    "",
)
rep(
    '"The split reads none of the data, so trying fold counts or seeds until one fits would choose the partition by the values it must not read.',
    '"The split reads no treatment, outcome or covariate, so trying fold counts or seeds until one fits would choose the partition by the values it must not read.',
)
rep(
    """package refuses them. Cross-fitted longitudinal TMLE with whole-cluster folds qualifies as a
natural extension, with the cluster as the unit. The package refuses it until
[X25](../roadmap.md#x25-cross-fitted-clustered-longitudinal-tmle) ships it.""",
    """package refuses them. Cross-fitted longitudinal TMLE with whole-cluster folds qualifies as a
natural extension of Díaz, Williams, Hoffman and Schenck (2023), Theorem 3, with the cluster as
the iid unit. The package ships it, and
[longitudinal clusters](longitudinal-tmle.md#clusters) states the step.""",
)
p.write_text(s, encoding="utf-8", newline="\n")
print("ok")
