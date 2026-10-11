from pathlib import Path

ROOT = Path(r"C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x13")
GRID = ROOT / "docs/technical-reference/method-evidence/validation-grid.md"

ROWS = [
    "| point-treatment survival | R `survtmle` 1.1.1, `method = \"mean\"`, from its digest-pinned "
    "CRAN archive tarball on the digest-pinned R 4.5.2 image | the risks of two arms and their "
    "difference at visits 1, 3 and 5, and two causes' incidences and their differences at visits 2 "
    "and 4, on a held baseline treatment read from one time and one event column; pointwise 95% "
    "Wald intervals "
    "| [42/42 implementation-estimand tests against known truth pass using 99% confidence bounds]"
    "(point-treatment-survival.md#accuracy-against-known-truth) "
    "| [21/21 paired similarity and non-inferiority tests pass using 99% confidence bounds; the "
    "targeting submodels differ by construction, so the pairs read under the default margins]"
    "(point-treatment-survival.md#agreement-with-the-canonical-implementation) "
    "| [34/35 cells pass: double robustness and its control, three-size and root-n checks, "
    "exact-EIF efficiency and calibration of seven labels with their controls (RMST, competing "
    "risks, three arms, a binned continuous time, a held end-of-study outcome and weights), "
    "power, cluster-robust inference with its IID control, and the default band; the weighted "
    "calibration cell is red under `reporting` on its SE-ratio band (SE ratio 1.027)]"
    "(point-treatment-survival.md#theory-properties) "
    "| 1,600 replications x n=2,000 on two laws; worst standardized bias 0.0538, lowest "
    "coverage 0.9287 "
    "| [six declared limits; finite laws with discrete covariates, per-horizon targeting, "
    "discrete time, and `survtmle`'s `bounds=` not paired](point-treatment-survival.md#limitations) |",
    "| cross-fitted point-treatment survival | none claimed. No maintained package fits five-fold "
    "cross-fitting with pooled targeting on a held baseline treatment, so a zero-row equivalence "
    "artifact records the absence | the risks of two arms and their difference at visits 1, 3 and "
    "5, and three arms' risks and differences at visits 1 and 3; five outer folds, one pooled "
    "fluctuation per node, and pointwise 95% Wald intervals "
    "| [17/17 implementation-estimand tests against known truth pass using 99% confidence bounds]"
    "(cross-fitted-point-treatment-survival.md#accuracy-against-known-truth) "
    "| [0/0 external comparisons; the row rests on the other two columns]"
    "(cross-fitted-point-treatment-survival.md) "
    "| [11/12 cells pass: double robustness and its control, exact-EIF efficiency and calibration "
    "of two labels with their controls, and the default band; the three-arm calibration cell is "
    "red under `reporting` on its empirical efficiency band, a finite-sample cost of "
    "cross-fitting]"
    "(cross-fitted-point-treatment-survival.md#theory-properties) "
    "| 1,600 replications x n=2,000 on two laws; worst standardized bias 0.0559, lowest "
    "coverage 0.9394 "
    "| [four declared limits; no comparator, saturated cell means only, and five fixed folds]"
    "(cross-fitted-point-treatment-survival.md#limitations) |",
    "| point-treatment survival policies | R `lmtp` 1.5.4 at commit `f04a2b4`, with K copied "
    "treatment columns and the identity policy after node 1, reading the density ratio from the "
    "law's own probabilities | the natural-course risk, a known stochastic policy's risk and a "
    "modified treatment policy's risk at visits 1, 3 and 5, with each contrast against the natural "
    "course, on a held baseline treatment; pointwise 95% Wald intervals "
    "| [36/36 implementation-estimand tests against known truth pass using 99% confidence bounds]"
    "(point-treatment-survival-policies.md#accuracy-against-known-truth) "
    "| [18/18 paired similarity and non-inferiority tests pass using 99% confidence bounds; the two "
    "fluctuations differ by construction, so the pairs read under the default margins]"
    "(point-treatment-survival-policies.md#agreement-with-the-canonical-implementation) "
    "| [6/6 cells pass: exact-EIF efficiency and calibration of the policy and the modified "
    "treatment policy contrasts, with their controls]"
    "(point-treatment-survival-policies.md#theory-properties) "
    "| 1,600 replications x n=2,000 on two laws; worst standardized bias 0.0472, lowest "
    "coverage 0.9400 "
    "| [five declared limits; a policy at node 1 only, the law's own mechanism in the paired fits, "
    "one categorical dose law, and calibration cells only]"
    "(point-treatment-survival-policies.md#limitations) |",
]

lines = GRID.read_text(encoding="utf-8").split("\n")
anchor = next(i for i, l in enumerate(lines) if l.startswith("| cross-fitted competing-risk longitudinal TMLE |"))
lines[anchor + 1 : anchor + 1] = ROWS
GRID.write_bytes("\n".join(lines).encode("utf-8"))
