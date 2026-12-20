# G · Two distinct fixed 401(k) calculations

Retain the [converter failure](../runs/G-worked/pension.stderr) and the
[cross-fitting refusal](../runs/G-worked/pension-reader.stderr). The latter
stopped at preflight. Without known finite support a cross-fitted continuous
outcome would use a scale informed by held-out observations. Follow the
suggestion at `src/cleverly/estimators/tmle.py:6029–6089` once with a new
in-sample analysis. Keep `worked.py`, its attempted analysis, and its seeds
untouched. The [new probe](../probes/G/pension_fixed.py) also has a separate
forest calculation for comparing the example to the paper. No registered
study, coverage claim, resampling survey participants or causal recommendation.

## Fixed source and comparisons

Use [Chernozhukov et al., §§5.1–5.2 and footnote 11](https://arxiv.org/pdf/2112.13398#page=28),
[Tables 1–2](https://arxiv.org/pdf/2112.13398#page=36), the
[authors' vignette](https://github.com/carloscinelli/dml.sensemakr/blob/3738a3a1fe4d75fff00f1ed57e4a8e8b104b621b/vignettes/dml-401k.Rmd)
and [data dictionary](https://github.com/carloscinelli/dml.sensemakr/blob/3738a3a1fe4d75fff00f1ed57e4a8e8b104b621b/man/pension.Rd).
Read the authors' 1991 SIPP file after checking Git blob
`560067b247eab8000b3e4f895cc575a047eecafa`. Use the same isolated pyreadr and
pandas converter as the second attempt. Keep all rows in temporary storage,
transfer only aggregate outputs and logs. Require 9,915 complete cases, 6,233
ineligible and 3,682 eligible (`e401`, distinct from participation `p401`).
Use net financial assets (`net_tfa`) in dollars. Check the crude eligible
minus ineligible difference against $19,559 to within $1 to verify direction
and units. Use age, inc, educ, fsize, marr, twoearn, pira and hown. Both
calculations target the overall ATE. The additional income-quartile estimates
in Figure 2 and the partially linear analysis are outside this comparison.

Under §5.2.2 and Remark 3 the .04 input is an outcome partial R² given
treatment and covariates. In the nonparametric model .03 means
1 − R² between the long and short Riesz representers, a precision gain.
The corresponding squared multiplier for that axis is .03/.97. Use absolute
alignment one. The [authors' factor](https://github.com/carloscinelli/dml.sensemakr/blob/3738a3a1fe4d75fff00f1ed57e4a8e8b104b621b/R/bias-bounds.R#L3-L28)
resolves the approximate notation in Table 2.

The nonparametric dollar targets are ATE 7,949 (SE 1,245), bias radius
4,516 (SE 336), point endpoints 3,452 and 12,460, outer limits 1,383 and
14,630 and short interval 5,509 to 10,388. Keep each published number
separately. In particular, subtracting 4,516 from 7,949 gives 3,433.
Separate medians need not preserve subtraction. Record the signed gaps,
direction and inclusion of zero. No numerical agreement threshold applies
between different fitted procedures. A discrepancy there calls for inspecting
the two fitting and aggregation recipes.

## Public TMLE and sensitivity arithmetic

One fit at seed 62019 with `cross_fit=False`, no user-supplied outcome bounds,
one ATE and no simultaneous band. Use the original random forest regressor
for the outcome and classifier for treatment, each with 200 trees, leaf
minimum 10, half the features and one job. Record the support label, reason,
inference status and warnings. The internally resolved scale comes from
observed outcomes for this in-sample fit. It supplies no population support
information. In-sample adaptive learners can overfit, and this check cannot
establish valid inference. Do not access confidence limits on the fit.

Reconstruct in dollars from both targeted arm predictions and the affine
map in the nuisance record. Use the observed arm for each residual. Read
the raw propensity for eligibility, clipping it at 5/(√n log n) and its
complement per `src/cleverly/utils/bounds.py:123–179`. Check the resolved
bounds. For propensity p, observed treatment A and targeted predictions Q,
compute independently of the sensitivity helpers

    ψ = mean(Q₁ − Q₀)
    α = A/p − (1−A)/(1−p)
    σ² = mean((Y − Q_A)²)
    ν² = mean(2/[p(1−p)] − α²)
    B = √(σ² cf_y) √(ν² cf_d/(1−cf_d)).

Compare ψ, α, both moments and √(σ²ν²) to the public estimate and
`sensitivity_elements`. For `omitted_variable_bounds`, compare the center,
radius and both endpoints ψ ± B at (0,.03), (.04,0), (.04,.03) and
(.08,.03). Request the doubly robust moment throughout. Expect exact
zero radii on both axes followed by strict growth. Use relative tolerance
1e−10 plus absolute tolerance 1e−8 for numerical comparisons. Require
substituting mean(α²) and removing the denominator at each positive
strength to fail their respective checks. A control that fails to separate
is inconclusive. Preserve a nonpositive moment or refusal without fallback.
Relevant pinned code is `src/cleverly/sensitivity/omitted_variable.py:1993–2088,3476–3499,3654–3710`.

## Independent nonparametric reference

This process imports no library estimator. Use the same sample in five
balanced shuffled partitions at seeds 62020 through 62024, each with five
held-out folds of 1,983. Each fold fits three regression forests using
training rows alone, one predicting eligibility and one per arm predicting
dollars. Forest parameters as above, with seed 100 times the split seed
plus 3 times the zero-based fold plus 0, 1 or 2 for eligibility, control or
treated. Use raw dollars without global scaling. No tuning. The paper
specifies forests and splitting. Its original fitted predictions and splits
are not inputs. The [R implementation](https://github.com/carloscinelli/dml.sensemakr/blob/3738a3a1fe4d75fff00f1ed57e4a8e8b104b621b/R/dml.R#L103-L121)
uses ranger, with tuning enabled by default and
[training-set transformations](https://github.com/carloscinelli/dml.sensemakr/blob/3738a3a1fe4d75fff00f1ed57e4a8e8b104b621b/R/cross-fitting.R#L105-L167).
This Python calculation is a sanity check on scale and arithmetic.

Follow the [unconditional ATE score](https://github.com/carloscinelli/dml.sensemakr/blob/3738a3a1fe4d75fff00f1ed57e4a8e8b104b621b/R/short-parameters.R#L265-L338).
Clip p at .01 and .99. Average Q₁ − Q₀ + α(Y − Q_A). Compare with the
difference of augmented arm means, requiring the arm sum mutation to
separate. Compute σ² and raw ν² as above with held-out predictions.
The cited R code floors ν² at the reciprocal empirical treatment variance
after centering its score. Keep both moments, the count of clipped
predictions and both radii where defined. Apply that floor only to the
reference calculation. Check the dropped-denominator control per split.

Use the [bias and endpoint scores](https://github.com/carloscinelli/dml.sensemakr/blob/3738a3a1fe4d75fff00f1ed57e4a8e8b104b621b/R/bias-bounds.R#L29-L61).
The radius score is B/2 times the sum of the centered squared residual
divided by σ² and the centered raw ν² contribution divided by the floored
moment. Add and subtract it from the centered ATE score before computing
root mean squared score divided by √n. Use [component medians](https://github.com/carloscinelli/dml.sensemakr/blob/3738a3a1fe4d75fff00f1ed57e4a8e8b104b621b/R/dml.R#L627-L636)
and the square root of median split SE² plus squared distance to that
component's median, with both terms inside the median. Also display the SE
without split dispersion. Use 1.960 for the two-sided short interval and
[1.645 per side](https://github.com/carloscinelli/dml.sensemakr/blob/3738a3a1fe4d75fff00f1ed57e4a8e8b104b621b/R/bias-bounds.R#L212-L251)
for the outer limits, with full precision in code. These limits describe
the reference arithmetic only. Flag any active floor when reading its SE,
since the formula retains the original centered score. Five partitions
of one dataset provide no independent coverage evidence.

## Run once after independent review

Coordinator only, private one-hour GCP worker, Debian 12, eight vCPUs,
32 GiB, keep 3 GiB free. Locked Python 3.13 dev environment, native threads
one, library e42b72ba6b8aea7dde178f4c02ab8eb85654a62e. At the approved
clean plans revision from the audit directory run
`bash briefs/short.sh pension-fixed "$REV"`. Allow 600 seconds for
`probes/G/pension_fixed.py tmle` and 1,000 for the distinct
`probes/G/pension_fixed.py npm`. Expect minutes. Inspect each status,
stderr, timing and last event independently. Preserve each completed
packet under `runs/G-worked/pension-fixed.*` and `runs/G-worked/pension-npm.*`,
plus the wave environment. Keep the session active until completion with
foreground polling every few minutes. The coordinator verifies private
snapshot checksums and contents, pushes each checkpoint and partial to
`external/follow-up-audit-2026-12-19` and confirms worker and disk deletion.
After interruption inventory completed work before review of untouched
work only. No reruns, seed changes, extra fits or software changes.
