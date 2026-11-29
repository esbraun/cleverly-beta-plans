# Exact-endpoint rows below 0.96: S7 optimal_upper and S10 optimal_lower

This is a diagnosis only. It reads the committed artifacts of the declared run read-only
(`tests/canonical/learned_rule_ovb_limits/property-replicates.parquet` at 80da1a41 on
`claude/x11-n2-study`), with no new fit and no new draw. Scripts:
`/tmp/claude-0/-home-user/29cbd1d7-040c-5eb2-854c-e5b7734d535d/scratchpad/exdiag/a1.py` and `a2.py`.

## Verdict

- **Neither row points at code.** On both rows the shortfall below 0.975 has three parts, and the
  committed columns measure each one: an inward bias of the end, a small SE-ratio deficit (S7
  only), and the range-logit interval rule. The bias is the known second-order term in each case.
  S7's upper side carries the regret $\theta_s - \theta_n$. S10's in-sample lower side carries the
  in-sample fit's optimism.
- **The rule fires on these two rows because the exact endpoint is the declared target.** S7's
  upper end targets $\theta_s + S\sigma_0\nu_{\sup}$ in both families. S10's lower end is in
  sample, where $\bar\nu = \nu$. On both rows, every draw of `__exact` equals `__declared` in
  truth, limit and `limit_covers`. Most other learned-rule rows' exact endpoints lie inward of
  their targets ($\nu_n \le \bar\nu_n$), so their exact coverage sits near 0.98. These two have no
  such cushion, and their exact coverage is the one-sided coverage of the reported limit itself.
  S4_s0 (fold-norm gap 0 on every draw, exact coverage 0.9795) and S4_s2 (truths within 2.5e-4,
  0.9730) have none either, and clear 0.96 because their declared coverage is higher. So
  "exact = declared" explains why the exact row equals the declared one, not why these two fall
  below 0.96: the decomposition below does that, and an exact row equal to its declared row is no
  red flag by itself.
- **That one-sided coverage is within the range the gated rows already read.** S7 upper's 0.9612
  is a gated positive's published `one_sided_coverage`. The main gate passed it (coverage 0.9407,
  SE ratio 0.978 [0.951, 1.007], standardized bias -0.098). The page's own reading says that the
  main gate accepts one-sided coverage of about 0.956. Of the other gated upper ends, S5 z0 reads
  0.9639 and S2 0.9685.

## Decomposition

The reported one-sided limit is the shipped interval's: range logit about the end's center
(`end_reading`, `bound_limits(..., sided="one")`). On these rows it sits at $k \cdot \mathrm{SE}$
from the center, with mean $k$ = 1.874 (S7 upper, center 0.770) and 1.933 (S10 lower, center
0.399), against 1.960 on an identity scale. That gap is the tangent-scale part: the reported
limit's coverage minus the coverage of center $\pm 1.96\,\mathrm{SE}$ on the same draws.

| row | SE ratio | inward std. bias | normal model $\Phi(1.96r - b)$ | identity limit, empirical | reported limit | tangent part |
| --- | --- | --- | --- | --- | --- | --- |
| S7 optimal_upper | 0.978 ± 0.011 | 0.098 ± 0.016 | 0.9656 | 0.9685 | 0.9612 | -0.0072 ± 0.0013 |
| S10 optimal_lower | 1.011 ± 0.011 | 0.170 ± 0.016 | 0.9650 | 0.9655 | 0.9638 | -0.0018 ± 0.0006 |

The ± values are bootstrap SEs over the 4,000 draws.

- **S7, shortfall 0.0138:**
  - the SE ratio costs 0.0026 (0.975 to 0.9724 at $r$ = 0.978);
  - the inward bias costs 0.0068 (to 0.9656);
  - the empirical tails give back 0.0029;
  - range logit costs 0.0072.
- **S10, shortfall 0.0112:**
  - the bias accounts for all of it on the identity scale, and the SE ratio is slightly
    conservative;
  - range logit costs 0.0018.

## The bias split into point and scale

**S7 (identified).** S7's draws are shared across families (equal `min_fold_t` per replicate).
So each draw carries $U = \hat\theta + a\hat\sigma\hat\nu_{\sup}$,
$U' = \hat\theta + b\hat\sigma\hat\nu_{\sup}$ and the `upper_scale` control
$C = \hat\theta + b\hat\sigma\hat{\bar\nu}$, with $a = 0.2739$ and $b = 0.7071$. These give
$\hat\theta$, $\hat\sigma\hat\nu_{\sup}$ and $\hat\sigma\hat{\bar\nu}$ per draw. The rebuilt
lower end $\hat\theta - a\hat\sigma\hat{\bar\nu}$ reproduces the reported one to $4\times10^{-16}$.
The truths give $\theta_s = 0.57711$ and $\sigma_0\nu_{\sup} = 0.70899$.

| part of the upper end's error | mean, end SDs | share of the error variance |
| --- | --- | --- |
| point, $\hat\theta - \theta_s$ | -0.123 | 1.05 |
| sup scale, $a(\hat\sigma\hat\nu_{\sup} - \sigma_0\nu_{\sup})$ | +0.025 | 0.008 |
| total | -0.098 | 1 (correlation -0.32) |

- **The sup scale is calibrated and slightly outward.** So the inward bias is the point estimate
  read against $\theta_s$.
- **That bias is mostly regret.** The point estimate centers on the learned rule's value
  $\theta_n$, which is below $\theta_s$ by the regret. With the estimated fold-norm scale standing
  in for $\sigma_0\bar\nu_n$, the mean of $\theta_n - \theta_s$ is -0.0012, or -0.080 end SDs.
  learned-rule-optimal-compositions publishes a mean regret of 0.0012 to 0.0028 on the same RM30
  law at n = 2,000.
- **The rest is the point estimate's own lean.** It is about -0.04 SDs, which S7's lower end also
  reads (-0.040).

**S10 (total identified; split inferred).** The S10 family has no necessity pair, so the committed
columns do not split its bias into point and scale. Two readings place it in the point estimate:

- **The value matches the published in-sample optimism.** The total, +0.170 ± 0.016 SDs against
  $\theta_n - S\sigma_0\nu_n$, matches learned-rule-optimal-compositions' in-sample lean: +0.179
  SDs against the value of the rule the fit learned, there also on RM30 at n = 2,000. That fit had a known $g$, and S10 estimates $g$, so the match is close but not like for like.
- **The cross-fitted fit of the same law does not read it.** S9's lower end reads +0.015.

A scale-only cause would need $\hat\sigma\hat\nu$ about 1.4% below $\sigma_0\nu_n$. No other row
shows that.

## Reading

- **Both rows: no defect.** The shortfall is the known second-order inward bias, plus the range
  logit's narrowing above a center near 0.77 (S7) and below one near 0.40 (S10).
- **Neither row carries a verdict.** S7 upper's gated positive passed. S10 is a reporting cell
  whose limits print unlicensed.
- **Suggested page sentence.** "Two exact-endpoint rows read below 0.96 at their 99% lower bound,
  S7's upper end (0.961) and S10's lower end (0.964). On both, the exact endpoint is the declared
  target, and the shortfall is the inward second-order bias (S7: the regret, S10: the in-sample
  optimism) plus the range-logit interval's narrowing on that side."
- **What would settle S10's point/scale split.** A paired refit of S10 draws reading
  $\hat\theta$ and $\hat\sigma\hat\nu$ separately. It is not needed for the reading above.
