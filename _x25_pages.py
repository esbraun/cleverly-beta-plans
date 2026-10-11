from pathlib import Path


def edit(path, pairs):
    p = Path(path)
    s = p.read_text(encoding="utf-8")
    for o, n in pairs:
        assert s.count(o) == 1, (path, o[:80])
        s = s.replace(o, n)
    p.write_text(s, encoding="utf-8", newline="\n")


edit("docs/technical-reference/longitudinal-tmle.md", [
    ("""Two registered studies measure the fit. `clustered-cross-fitted-ltmle` is gated and pairs the fit
with R `lmtp` 1.5.4 at 100 clusters of 40 rows. `few-cluster-cross-fitted-ltmle` is reporting and
measures the $t$ reference at 20 and 30 clusters. Their pages publish after the declared runs.""",
     """Two registered studies measure the fit, and both publish under `reporting`. The
[clustered cross-fitted study](method-evidence/clustered-cross-fitted-longitudinal-tmle.md) pairs
the fit with R `lmtp` 1.5.4 at 100 clusters of 40 rows. Its four cluster-robust pairs and five
paired comparisons pass. Its band covers 0.933, below the 0.92 lower bound of its interval band,
and F28 owns that cell. The
[few-cluster study](method-evidence/few-cluster-cross-fitted-longitudinal-tmle.md) measures the
$t$ reference at 20 and 30 clusters, and all 12 cells pass."""),
    ("| [the implementation validation grid](method-evidence/validation-grid.md) | the ten registered longitudinal TMLE rows and each row's declared limits",
     "| [clustered cross-fitted end-of-study longitudinal TMLE](method-evidence/clustered-cross-fitted-longitudinal-tmle.md) | against R `lmtp` 1.5.4 with `ife` 0.2.3 at 100 clusters of 40 rows, on the realized whole-cluster folds, with four cluster-robust pairs and a cluster multiplier band |\n| [cross-fitted clustered longitudinal TMLE at few clusters](method-evidence/few-cluster-cross-fitted-longitudinal-tmle.md) | the $t_{J-2}$ reference at 20 and 30 clusters of equal and unequal sizes, with an IID control |\n| [the implementation validation grid](method-evidence/validation-grid.md) | the twelve registered longitudinal TMLE rows and each row's declared limits"),
])
edit("docs/technical-reference/method-evidence/index.md", [
    ("clustered-few-cluster-tmle\n", "clustered-few-cluster-tmle\nclustered-cross-fitted-longitudinal-tmle\nfew-cluster-cross-fitted-longitudinal-tmle\n"),
])
grid = Path("docs/technical-reference/method-evidence/validation-grid.md")
s = grid.read_text(encoding="utf-8")
anchor = next(line for line in s.split("\n") if line.startswith("| clustered TMLE intervals on a t reference at few clusters |"))
rows = (
    "| clustered cross-fitted end-of-study longitudinal TMLE | R `lmtp` 1.5.4 at commit `f04a2b4` with `ife` 0.2.3, on the pinned `lmtp` image, with `id=`, the realized whole-cluster folds and the exact per-node density ratios | three censored two-node regimen means and two contrasts at 100 clusters of 40 rows; five whole-cluster folds and a cluster-summed curve | [10/10 implementation-estimand tests against known truth pass using 99% confidence bounds](clustered-cross-fitted-longitudinal-tmle.md#accuracy-against-known-truth) | [5/5 paired similarity and non-inferiority tests pass using 99% confidence bounds](clustered-cross-fitted-longitudinal-tmle.md#agreement-with-the-canonical-implementation) | [9/10 cells pass: four cluster-robust pairs (static, dynamic, unequal sizes, survival) and their IID controls, and the band's pointwise control; the cluster multiplier band is red under `F28`](clustered-cross-fitted-longitudinal-tmle.md#repeated-sampling-properties) | 1,600 replications x n=4,000 on one law; worst standardized bias 0.0155, lowest coverage 0.9381 | [five declared limits; reporting after the declared red-cell route: parametric learners, 100 clusters, equal sizes in the pair, no competing-risk cell and no informative size](clustered-cross-fitted-longitudinal-tmle.md#limits) |\n"
    "| cross-fitted clustered longitudinal TMLE on a t reference at few clusters | none claimed. No pinned comparator cross-fits a clustered longitudinal fit with a t reference, so a zero-row equivalence artifact records the absence | the static contrast of the cross-fitted clustered `LTMLE` at 20 and 30 clusters of equal and unequal sizes, on a Student t reference with J - 2 degrees of freedom | [5/5 implementation-estimand tests against known truth pass using 99% confidence bounds](few-cluster-cross-fitted-longitudinal-tmle.md#accuracy-against-known-truth) | [0/0 external comparisons; the row rests on the other two columns](few-cluster-cross-fitted-longitudinal-tmle.md) | [12/12 cells pass: the t-reference arms and the IID controls at 20 and 30 clusters, and the reported normal arms](few-cluster-cross-fitted-longitudinal-tmle.md#repeated-sampling-properties) | 1,000 replications x n=800 on one law; worst standardized bias 0.0383, lowest coverage 0.9380 | [four declared limits; reporting, not gated: 20 and 30 clusters only, parametric learners, the scaled latent and no comparator](few-cluster-cross-fitted-longitudinal-tmle.md#limits) |"
)
s = s.replace(anchor, anchor + "\n" + rows)
grid.write_text(s, encoding="utf-8", newline="\n")
print("ok")
