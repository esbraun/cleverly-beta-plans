# G · 401(k) eligibility and omitted-variable sensitivity

**Decision.** The public calculation agreed with the independently reconstructed
point bounds on one **experimental** in-sample fit. Its radius exceeded the
paper's by $928.12. A separate cross-fitted calculation on the same sample
exceeded the paper's radius by $10.79. The [brief](briefs/G-pension-fixed.md)
specified arithmetic tolerances within a fitted procedure and descriptive
comparisons across procedures. All arithmetic checks passed and detected
the deliberate errors. No new library defect or confirmation run is indicated.

## What ran

The first [conversion attempt](runs/G-worked/pension.stderr) stopped because
pyreadr lacked a dataframe package. After conversion was fixed, the
[cross-fitted assessment](runs/G-worked/pension-reader.stderr) stopped at
preflight. The continuous outcome had no declared finite support. Estimating
its scale using all outcomes would have used the held-out rows. The refusal
agrees with [the pinned rule](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/tmle.py#L6029-L6089).
That analysis produced no estimate. Both original records are preserved.

The [new probe](probes/G/pension_fixed.py) ran at plans revision
`382b3d0c7dc49e8041a4b9dd02f85e8fd19c887e` against library
`e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. Results are at
`4bd6b55936cd4d2d4fa6474f2335eee08595c5d0`. The [environment](runs/wave-pension-fixed.txt)
records Debian 12, eight CPUs, Python 3.13.18, NumPy 2.5.4, scikit-learn
1.9.1 and native thread limits of one. Both processes exited zero with
empty stderr and a final completion record. Wall times were
[13.85 seconds](runs/G-worked/pension-fixed.time) and
[68.28 seconds](runs/G-worked/pension-npm.time).

Both verified the authors' public blob `560067b247eab8000b3e4f895cc575a047eecafa`.
The [vignette](https://github.com/carloscinelli/dml.sensemakr/blob/3738a3a1fe4d75fff00f1ed57e4a8e8b104b621b/vignettes/dml-401k.Rmd)
and [data dictionary](https://github.com/carloscinelli/dml.sensemakr/blob/3738a3a1fe4d75fff00f1ed57e4a8e8b104b621b/man/pension.Rd)
specify eligibility (`e401`) and net financial assets (`net_tfa`) in dollars.
Among 9,915 complete records, 3,682 were eligible and 6,233 ineligible.
The eligible-minus-ineligible mean difference was $19,559.34, within $1
of the paper. Both calculations used its eight covariates and the overall
ATE. Participation, income-quartile effects and the partially linear model
were outside this check.

## Main scenario

[Chernozhukov et al., §5.2.2](https://arxiv.org/pdf/2112.13398#page=30)
and [Remark 3](https://arxiv.org/pdf/2112.13398#page=18) give the
nonparametric interpretation. Set the omitted share of residual outcome
variation to .04, the precision parameter 1 − R² between the long and
short Riesz representers to .03, and absolute alignment to one.
The [authors' formula](https://github.com/carloscinelli/dml.sensemakr/blob/3738a3a1fe4d75fff00f1ed57e4a8e8b104b621b/R/bias-bounds.R#L3-L28)
gives radius √(σ² ν² × .04 × .03/.97). Differences below are calculation
minus the [published nonparametric values in Tables 1–2](https://arxiv.org/pdf/2112.13398#page=36),
in dollars.

| Quantity | Paper | In-sample TMLE | Difference | Cross-fitted reference | Difference |
| --- | ---: | ---: | ---: | ---: | ---: |
| ATE | 7,949 | 8,103.73 | +154.73 | 7,765.85 | −183.15 |
| Radius | 4,516 | 5,444.12 | +928.12 | 4,526.79 | +10.79 |
| Lower point bound | 3,452 | 2,659.61 | −792.39 | 3,239.06 | −212.94 |
| Upper point bound | 12,460 | 13,547.85 | +1,087.85 | 12,251.32 | −208.68 |
| ATE SE | 1,245 | — | — | 1,201.40 | −43.60 |
| Radius SE | 336 | — | — | 419.81 | +83.81 |
| Short interval lower | 5,509 | — | — | 5,411.16 | −97.84 |
| Short interval upper | 10,388 | — | — | 10,120.55 | −267.45 |
| Outer lower limit | 1,383 | — | — | 1,113.09 | −269.91 |
| Outer upper limit | 14,630 | — | — | 14,336.43 | −293.57 |

All three point ranges lie above zero. The paper's and reference calculation's
short intervals and outer limits also exclude zero. No TMLE confidence limits
were evaluated. Each published endpoint is compared directly. Component
medians need not preserve addition, as the reference itself illustrates.
Adding its median ATE and median radius gives $12,292.64, while the median
upper bound is $12,251.32.

## Checks and interpretation

**[Public fit](runs/G-worked/pension-fixed.jsonl).** Seed 62019 gave one
Gaussian fit with `cross_fit=False` and no declared outcome bounds. The
library reported `influence_curve` and classified row `T01.continuous` as
`experimental` because the adaptive forest learners were trained and evaluated
in sample. Its internal scaling supplies no evidence of population support.

Reversing that scale on the two targeted predictions gave $8,103.728868753958
against $8,103.728868753941 reported. Three propensities were clipped to
[0.00545696, 0.99454304]. The fitted representer α = A/p − (1−A)/(1−p),
the mean squared observed-arm residual σ² = 2,421,511,521.251715, the doubly
robust ν² = mean(2/[p(1−p)] − α²) = 9.893725531963517 and the scale
√(σ² ν²) = 154,782.97827523513 agreed with the public elements. The
plug-in mutation mean(α²) gave 3.548125278002265 and failed the comparison.

All 12 checks passed at relative tolerance 1e−10 plus absolute tolerance
1e−8, including exact zero radii on either zero axis. Raising the outcome
share from .04 to .08 at fixed .03 increased the radius from $5,444.12 to
$7,699.15. Dropping the denominator instead gave $5,361.84 and $7,582.79.
The in-sample radius is larger than every reference radius. Its residual
moment is smaller, but its ν² exceeds every reference ν² by enough to
increase the product. The comparison changes both estimation and training
recipes, so it cannot identify a single cause for those fitted moments.

**[Independent reference](runs/G-worked/pension-npm.jsonl).** Following
[footnote 11](https://arxiv.org/pdf/2112.13398#page=28), five seeds
62020–62024 each supplied five folds of 1,983. Separate scikit-learn
regression forests predicted eligibility and the two arm means from
training rows. Every augmented arm difference agreed with the ATE score.
The arm sum and omitted denominator failed in all five partitions.
Propensity clipping at [.01, .99] affected 7, 8, 19, 18 and 10 rows.
Residual moments ranged from 3.009 to 3.077 billion dollars squared.
Raw ν² ranged from 4.46251 to 5.50477, always above the [R implementation's
floor](https://github.com/carloscinelli/dml.sensemakr/blob/3738a3a1fe4d75fff00f1ed57e4a8e8b104b621b/R/short-parameters.R#L265-L338)
of 4.28356. The floor changed no radius.

The radius SE differs by $83.81 despite the close median radius. Split
radius SEs ranged from $391.60 to $618.05. Removing the [between-split
adjustment](https://github.com/carloscinelli/dml.sensemakr/blob/3738a3a1fe4d75fff00f1ed57e4a8e8b104b621b/R/dml.R#L627-L636)
would reduce $419.81 to $418.50, leaving most of that gap. The reference
uses fixed forest settings, raw dollars and new folds. The [authors' R
defaults](https://github.com/carloscinelli/dml.sensemakr/blob/3738a3a1fe4d75fff00f1ed57e4a8e8b104b621b/R/dml.R#L103-L121)
use ranger with tuning and [within-training transformations](https://github.com/carloscinelli/dml.sensemakr/blob/3738a3a1fe4d75fff00f1ed57e4a8e8b104b621b/R/cross-fitting.R#L105-L167).
The historical folds and fitted predictions were unavailable to this check.
Five partitions reuse the same survey. Neither calculation establishes
coverage, validates the causal assumptions or reproduces the original fit.

## Report integration

The 401(k) cross-fitted TMLE declined an undeclared continuous outcome
scale before fitting. A distinct experimental in-sample fit matched all
four independently computed pairs of omitted-variable point bounds, with the
plug-in and denominator mutations detected. The radius was $5,444 versus
$4,516 published. An independent five-by-five cross-fitted calculation
gave $4,527 with a larger SE ($420 versus $336). These are fixed-example
arithmetic checks. Interval coverage remains untested. EFA-005 concerns
the separate benchmarking guide and stands.
