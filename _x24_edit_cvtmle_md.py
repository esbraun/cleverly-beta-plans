from pathlib import Path

p = Path("docs/technical-reference/cv-tmle.md")
s = p.read_text(encoding="utf-8")


def sub(old: str, new: str) -> None:
    global s
    assert s.count(old) == 1, old[:100]
    s = s.replace(old, new)


sub(
    "Unequal cluster sizes and fewer than 40 clusters withhold the interval, as [clusters](inference.md#clusters) states |",
    "Below 40 clusters the interval uses a $t$ reference, and below 4 the fit withholds it, as [clusters](inference.md#clusters) states |",
)
sub(
    "| equal cluster sizes and mass | every cluster holds the same number of rows and, on a weighted fit, the same weight mass. The rule applies within each reported baseline stratum too |",
    "| a bounded random cluster size | the cluster size is a random attribute of the cluster with bounded support, as Assumption 1(b) of Wang, Park, Small and Li (2024) states. Sizes and weight masses may differ |",
)
start = s.index("At equal cluster sizes the argument reduces to Zheng and van der Laan (2011), Theorem 2, with")
end = s.index("### The Super Learner inner split")
s = (
    s[:start]
    + r"""With clusters in place of rows, the argument is Zheng and van der Laan (2011), Theorem 2. The
point estimate is a row mean, a ratio of the mean cluster total to the mean cluster size. Its
curve, summed within each cluster, is the delta-method curve of that ratio
([unequal cluster sizes](inference.md#unequal-cluster-sizes)). Wang et al. (2024), Section 4.2
and Theorem 4(b), prove a cross-fitted result under a random partition of the clusters, for an
AIPW-type estimator. The registered
[clustered point-treatment CV-TMLE study](method-evidence/clustered-point-treatment-cv-tmle.md)
covers equal sizes. No source read here proves this package's TMLE under clustering.

A fold-evaluated fit, `cv_evaluation=True`, needs 2 clusters in every validation fold. Its
variance takes the centered variance of the cluster totals inside each fold
([the algorithm as implemented](#the-algorithm-as-implemented)).

Below 40 clusters with positive weight mass, intervals use a Student $t$ reference. The table gives
what each source recommends. $J$ is the cluster count, which Nugent et al. write as $N$.

| source | locator | recommendation |
| --- | --- | --- |
| Nugent et al. (2024) | Section 2.2, last paragraph, citing Hayes and Moulton (2009) | a $t$ reference with $J - 2$ degrees of freedom below 40 clusters |
| Benitez et al. (2023) | Section 3.1.2, paragraph on inference, and Section 3.2.1, last paragraph | a $t$ reference with $J - 2$ degrees of freedom at every cluster count, as a finite-sample approximation |
| Wang et al. (2024) | Remark 3, Section 4.2, after Theorem 4 | parsimonious parametric nuisance models at about 20 clusters, and machine learning at about 100 |

The package follows Nugent et al. From 4 to 39 positive-mass clusters, in the fit or in the stratum
an estimate reads, each estimate uses $t$ with $J-2$ degrees of freedom. Below 4 such clusters the
fit takes the `"few_cluster_plugin"` status, in sample or cross-fitted. An in-sample `LTMLE` fit
with `id=` follows the same rules. The registered few-cluster evidence uses parametric nuisance
learners only. [Clusters](inference.md#clusters) gives the rules, and
[F28](../roadmap.md#f28-finite-sample-limits-of-clustered-intervals) records the floor.

"""
    + s[end:]
)
p.write_text(s, encoding="utf-8", newline="\n")
print("ok")
