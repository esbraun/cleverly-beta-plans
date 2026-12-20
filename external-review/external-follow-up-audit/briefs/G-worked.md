# Published sensitivity examples · fixed checks

Two analyses in a single private one-hour assignment. Pin e42b72ba6b8aea7dde178f4c02ab8eb85654a62e. Use the clean approved plans revision and `bash briefs/short.sh worked-check "$REV"`. Single-threaded dev environment. For the pension example only, convert the public authors' file with pyreadr in a separate temporary uv environment. Verify the Git object before opening. Do not upload individual data. Preserve logs and aggregate outputs. Keep Sol active in the foreground throughout, check every few minutes, transfer and commit each completed snapshot, and resume only unstarted work after verifying any partials. No registered study, repeated sampling or confidence assessment. Check both returns and warnings separately.

The same lease starts with two separate transcript readers, [F variance](F-core-variance.md) and [R longitudinal](../R-long-sampling-results.md). They have 60 and 180 seconds respectively. Preserve all four outputs separately and verify all four statuses.

## Binary marginal sensitivity

[Dorn, Guo and Kallus, §7.1 and Eq. (9)](https://arxiv.org/pdf/2112.11449#page=11) give a five-covariate binary illustration at n=1,000. Use one fixed input from that law at seed 61907. The displayed logits have a positive exponential in the denominator. The conditional outcome law is the same in both arms. Check the published operator with actual fitted nuisances. The upper expectation of a binary variable with mean b is the smaller of two affine functions of b, with slopes gamma and 1/gamma. Use the active slope for residual correction. For the lower bound reflect the outcome and complement the resulting mean. Contrast opposite endpoints and deliberately contrast same-side endpoints as a negative control. Check all seven values with absolute error at most 1e-10. At gamma 1 compare the common endpoint with the initial-regression augmented score, which need not equal the targeted estimate. Inspect empirical nesting. A single fit does not test population monotonicity. The paper uses out-of-bag grf and 1,000 replicates. Here the nuisance predictions use five-fold forests. No comparison to the paper's coverage rates.

## Conversion recovery

The [initial archive](../runs/G-worked/pension.stderr) verified the public
data blob and stopped while importing pyreadr in an isolated environment
with no dataframe package. No model ran. Keep the failed record. Include
pandas in that converter and leave the estimation environment and all five
seeds unchanged. On a fresh one-hour worker use
`bash briefs/short.sh pension-reader "$REV"` for the pension example alone.
Preserve the separate pension-reader records. Do not repeat the DVDS,
variance or longitudinal checks.

## Eligibility for a retirement savings plan

[Chernozhukov et al., §5.2, footnote 11 and Tables 1–2](https://arxiv.org/pdf/2112.13398#page=28) use a 1991 survey. The [authors' code](https://github.com/carloscinelli/dml.sensemakr/blob/3738a3a1fe4d75fff00f1ed57e4a8e8b104b621b/vignettes/dml-401k.Rmd) gives the columns and partial R-squared values .04 and .03. Use their pension data, eight covariates, the nonparametric ATE target and forests for both nuisances. Repeat five-fold splitting five times with seeds 61907–61911. Those splits reuse the same sample and do not constitute a Monte Carlo study. Report the medians of the separate outputs as descriptive comparisons. The reported endpoint limits are component medians, without a between-split correction. They do not reproduce the paper's DML uncertainty calculation.

Compare each bound radius with the product of the short-model scales and sqrt(cf_y cf_d / (1 − cf_d)) for absolute alignment one. Check zero on either axis, growth in cf_y and the dropped-denominator mutation at nonzero strength. Use relative 1e-10 or absolute 1e-8 for this arithmetic comparison. Record the difference from the paper's reported nonparametric result, without treating differences between fitted TMLE and DML or between forests as a defect. Do not select seeds, refit to narrow discrepancies or report an empirical replication as an independent confirmation of identification.
