from pathlib import Path

p = Path("docs/technical-reference/longitudinal-tmle.md")
s = p.read_text(encoding="utf-8")


def rep(o, n):
    global s
    assert s.count(o) == 1, o[:70]
    s = s.replace(o, n)


rep('''This replay keeps the realized data, resolved plans, folds, weights, clusters, and parameter
structure fixed. A clustered fit runs at one fold alone, so a clustered replay is an in-sample
replay.''', '''This replay keeps the realized data, resolved plans, folds, weights, clusters, and parameter
structure fixed. A clustered replay keeps the whole-cluster folds of its fit, and its variance
stays cluster-summed.''')
rep('''Two designs are refused above one fold. A fit with `id=` is refused, because the cluster-robust
variance of this targeted recursion under a grouped draw is not established. A continuous outcome
with `q_bounds=None` is refused, because the sample outcome range would take the scale from
held-out rows. Each message names the in-sample fit, which is `CrossFitting(enabled=False)`, or
`n_folds=1` on the engine.''', '''One design is refused above one fold. A continuous outcome with `q_bounds=None` is refused,
because the sample outcome range would take the scale from held-out rows. The message names the
in-sample fit, which is `CrossFitting(enabled=False)`, or `n_folds=1` on the engine. A fit with
`id=` cross-fits with whole-cluster folds, as [clusters](#clusters) states.''')
rep('''Longitudinal `msm=` requires `n_folds=1`. A saturated identity shows that two constructions reduce
to the same regimen means. It does not validate an unsaturated coefficient projection under
cross-fitting. That composition needs a separate property and repeated-sampling study.''', '''Longitudinal `msm=` requires `n_folds=1`. A saturated identity shows that two constructions reduce
to the same regimen means. It does not validate an unsaturated coefficient projection under
cross-fitting. That composition needs a separate property and repeated-sampling study.
[X27](../roadmap.md#x27-cross-fitted-longitudinal-msm-targeting) holds the work.''')
rep('''| `id=` above one fold | not written yet | a grouped draw keeps each cluster whole, and the cluster-robust variance of the targeted sequential recursion under one is not established. The package permits the in-sample clustered fit. Below 40 clusters with positive weight mass it reports Student $t$ intervals, and below 10 it takes `"few_cluster_plugin"` and reports no interval ([clusters](inference.md#clusters)) |
''', '')
rep('''See [scope and refusals](scope-and-refusals.md#how-to-read-a-refusal) for what each `kind` means.

## Validation issues special to this method''', r'''See [scope and refusals](scope-and-refusals.md#how-to-read-a-refusal) for what each `kind` means.

### Clusters

`LTMLE.fit(id=...)` treats the cluster as the unit. The cluster is the fold unit and the variance
unit, in sample and under cross-fitting. The table gives each part of a clustered fit.

| part | rule |
| --- | --- |
| outer split | `random_partition` draws whole clusters from the labels and `random_state`. `LTMLE.fit` checks the drawn split with `check_integrity` before any learner. A split cluster raises `DataError` |
| fold count | the requested `n_folds`, capped at the cluster count with a `UserWarning` |
| inner Super Learner folds | grouped on the same labels, at every mechanism and node regression |
| targeting | the pooled fluctuation over every follower of each node, as on an unclustered fit |
| curve and variance | the row curve summed within each cluster. The variance is $J\,\widehat{\mathrm{var}}(S_c)/n^2$, with $S_c = \sum_{i \in c} D_i$ and $J$ clusters |
| status, reference and bands | the rules of [clusters](inference.md#clusters). From 10 to 39 positive-mass clusters the reference is Student $t$ with $J - 2$ degrees of freedom. Below 10 the fit takes `"few_cluster_plugin"`. Simultaneous bands need 40 or more |
| bootstrap | the design kind `<outcome>/cluster_cross_fit`, which no study licenses, so the percentile output is a diagnostic. Each replicate redraws a grouped split over its resampled clusters, so two copies of one cluster can land in different folds |

The base result is Díaz, Williams, Hoffman and Schenck (2023), Section 5.2, journal page 852, and
Theorem 3, page 853. Theorem 3 takes $n$ iid units and a random partition of them. Take the unit to
be the cluster $O_c = (O_{c1}, \dots, O_{cN_c})$, with $\varphi_c = \sum_i \varphi(O_{ci})$. The
row estimating equation is then $\sum_c \{\varphi_c - N_c \hat\theta\} = 0$. That is a
cluster-level equation for $E\varphi_c / E N_c$. A partition of clusters is a random partition of
the iid units, so each training fold is independent of its validation fold. The remainder rates
then read $o_P(J^{-1/2})$, and the curve is $(\varphi_c - N_c\theta)/E(N)$.

The targeting pools every follower, so the curve is centred at the pooled estimate. The variance
therefore takes `ddof=1` over all $J$ cluster sums, and the fold count does not enter the degrees
of freedom. A fold-targeted or fold-evaluated `LTMLE` would need the centred rule of the
fold-evaluated point-treatment fit. The package ships neither.

The result inherits five conditions: independent clusters, no interference between units, a
bounded cluster size, the Theorem 3 rates and bounded density ratios in the cluster count, and the
unequal-size and few-cluster rules of [clusters](inference.md#clusters). Wang, Park, Small and Li
(2024), Remark 3, caution against complex learners at about 20 clusters. The registered evidence
uses parametric nuisances.

The cluster handling does not depend on the target. The split, the inner groups, the
cluster-summed curve and the status are the same for every target. `shifts=`, `incremental=`, a
stochastic categorical node and cross-fitted `msm=` stay refused for their own reasons. Each one
inherits this handling when it ships.

Two side effects follow from the cross-fitted default. A fit with fewer than 10 clusters warns that
it reduces `n_folds` to the cluster count. At few clusters a training fold can lack a first-node
level, or hold one outcome value among a regimen's followers. The fit then raises
`LongitudinalError` after the draw, and the message names the in-sample fit.

`tests/unit/test_clustered_cross_fitted_ltmle.py` holds the fast evidence. Each witness has a
mutation control that fails it.

| claim | witness |
| --- | --- |
| every cluster lands in one fold | the fit's split equals the grouped draw. A draw without `cluster=`, or an overriding `_folds`, raises `DataError` before any learner |
| the inner folds are grouped | a recording learner receives the codes of exactly its training rows at every nuisance fit |
| a held-out cluster is unseen | a learner that memorizes a site cannot see its own cluster. Under row-level folds, the flip of a cluster mate moves the prediction |
| the curve is cluster-summed | the variance of every reported and derived estimate equals the cluster-sum variance of its curve to `rel=1e-12`. At 60 clusters of 10 to 70 rows it exceeds the row variance by a factor above 3 |
| the size term is carried | the variance reads $A_c - N_c\hat\psi$, which differs from $A_c$ by more than 10% at unequal sizes |
| every target kind | end of study (static, dynamic, categorical), survival, competing risks with `incidence_total()`, weights with a zero-mass cluster, ratios, RMST and RMTL, at 40 and 12 clusters |

Two registered studies measure the fit. `clustered-cross-fitted-ltmle` is gated and pairs the fit
with R `lmtp` 1.5.4 at 100 clusters of 40 rows. `few-cluster-cross-fitted-ltmle` is reporting and
measures the $t$ reference at 10, 20 and 30 clusters. Their pages publish after the declared runs.

| limit | reason |
| --- | --- |
| no competing-risk study | `make_longitudinal_competing` has no cluster option. The fast tier pins the exact clustered identity for every incidence and for `incidence_total()` |
| no informative-size cell | the size enters no longitudinal study law. `clustered-unequal-cvtmle` measures the row-weighted target for point treatment |
| no bootstrap licence | the `cluster_cross_fit` kind has no study cell |
| the `lmtp` pair at equal sizes only | `ife` aggregates cluster means, which equal cluster sums at equal sizes only |
| 4 to 9 clusters | the fit takes `"few_cluster_plugin"`, and no cross-fitted study measures that range. [F28](../roadmap.md#f28-finite-sample-limits-of-clustered-intervals) owns it |

## Validation issues special to this method''')
p.write_text(s, encoding="utf-8", newline="\n")
print("ok")
