# X11 PR B study design: `learned-rule-split-mean`

Declared on cleverly-tmle worktree branch `x11-pr-b`, before any registered run (the declaring
commit is named after it is made). Modules: `tests/studies/learned_rule_split_mean.py`,
`tests/studies/learned_rule_split_mean_properties.py`,
`tests/studies/_learned_rule_split_mean_law.py` (plus the RM30 `_learned_rule_law.py`), run form
`tests/canonical/learned_rule_run.py` (RM30), driver
`tests/canonical/learned_rule_split_mean/regenerate.py`. Design constants are checked in
`tests/unit/test_learned_rule_split_mean_design.py`; the harness and controls in
`tests/unit/test_learned_rule_split_mean_harness.py`. The study is not registered: registration
needs results.

## Subject and cells

`TMLE(learned_rule=LearnedRule(), n_folds=10, cv_evaluation=True, targeting_scheme="pooled",
g_bounds="auto", repeats=5)`, RM30 learners (main-terms-plus-interactions logistic outcome
learner on (A, W1, W2), logistic treatment learner on (W1, W2)), rows only (no weights, no
clusters). The fit reports the mean of the 5 split estimates with variance
n^-2 sum_i phibar_i^2 (plan 2.2). `random_state` is the replication's fold seed; the engine draws
the 5 split seeds from it.

| scenario | law | n | primary replicates |
| --- | --- | --- | --- |
| `non_exceptional` | RM30 `non_exceptional` (correctly specified learner) | 2,000 | 2,000 |
| `misspecified_limit` | RM30 `misspecified_limit` (learner limit misses W1^2) | 2,000 | 2,000 |

Seeds: record seed 20263021, resampling seed 20263022 (no other study uses either). Fold seed
`stream_seed(record, "fold_partition", <family or "primary">, <label>, replicate)`; property
sample seed `stream_seed(record, "property_sample", family, label, replicate)`; rule L3 leaves
both labels unmoved on the declared record (pinned).

## Truth (rule L4 per split)

For each replication and each split r = 1..5: refit each fold's outcome learner on split r's
training rows through `fit_on_rows`, require split r's realized rule on every validation row
(`HarnessMismatch` otherwise, which stops the run), integrate each fold rule's value
E Qbar0(d(W), W) by the trapezoid rule on 4,001 points of W1 per W2, and average over the 10
folds: psi_tilde^(r). The truth is (1/5) sum_r psi_tilde^(r). `rule_rows_checked` is 5n on a
completed replication. Two further guards stop a replication whose reported point is not the mean
of the split points (rel 1e-12), or whose reported variance exceeds the mean of the split
variances (rel 1e-12; Jensen on n^-2 sum_i phibar_i^2, which holds on every draw; the SE against
the mean of the split SEs is not guarded because Jensen does not give it). `oracle_se` (descriptive) is the mean of the split oracle SEs;
`initial_estimate` is the mean over splits of each split's untargeted fold plug-in.

The harness view of split r is `(result.data, result.repeats[r].nuisance)`; unit witnesses
rebuild every split value from a `repeats=1` fit at that split's seed (W-i1 construction), and
the mutation that pairs split r's folds with split r+1's rule must raise `HarnessMismatch`.

## Families and replicates

| family | cell | replicates | role and rule |
| --- | --- | --- | --- |
| primary | both scenarios | 2,000 each | framework defaults (coverage floor 0.90, SE sanity 0.80-1.20, bias equivalence 0.25 SD), on the error |
| `interval_calibration` | `<law>__declared` | 6,400 each | positive: 99% SE-ratio interval in [0.93, 1.07], exact coverage interval in [0.92, 0.98] |
| | `<law>__shrunken_se_control` (SE x 0.70) | derived | must fall below the SE-ratio band (instrument check) |
| | `<law>__noise_control` (one bound unit of noise) | derived | must fall below the SE-ratio band (instrument check) |
| | `<law>__independent_splits_control` | same fits | invalid inference: the fit's estimate with SE = mean single-split SE / sqrt(5); must fall below the SE-ratio band (`SE_CONTROL_SIDES["independent_splits_control"] = "below"`) |

Every positive has three controls that must fail the same instrument. The independent-splits
control is required by the plan and shows the size of the independent-splits mistake, but it
fails by construction: its SE is about 0.45 of the reported SE on every pilot draw (0.449 to
0.465, maximum 0.520), so it can reach 0.93 only where the positive has already failed. It is a
sanity control, like the derived ones. The evidence that the reported variance accounts for the
correlation between splits is the positive passing its band while the error SD of the mean is
within 1.3% of one split's (correlation of the two errors 0.983 to 0.987). The median of the 5 split estimates
is descriptive only: each property row carries `median_estimate` and `split_se_mean`, and the
summary publishes `median_aggregate_bias` and `median_aggregate_empirical_se` (error
`median - truth`) on each positive cell. These median columns are what the refused median would
have reported against the mean target; the median estimates no defined parameter, and the page
must say so beside them. Every primary row and every positive property row also carries the
descriptive `first_split_estimate`, `first_split_truth` (the first split's own target from the
per-split harness) and `split_estimate_sd` (SD, ddof 1, of the 5 split estimates within the
draw), and the summary publishes `first_split_error_sd` beside `median_aggregate_empirical_se`.
They let the evidence page state the gain over one split from the registered rows rather than
from the pilot. No verdict or failure-accounting clause reads any of them.
`summarize_properties` passes `rate_labels=()` (one size). `_cells_of` names the positive, its
independent-splits control and both derived controls, so a lost fit costs all four (witnessed
end to end on `generate_property_rows(cap=3)` with an injected `LinAlgError`: stamp, reconcile,
summary and `property_accounting` all name exactly those four cells). The shared
`interval_calibration` rule reproduces the module's verdicts on the cap-3 rows.

## Efficiency bounds (noise-control scale only)

The SD of the row curve at the limit rule of the declared learner's population projection, by
the RM30 grid quadrature (`population_rule`, recomputed in the design test): `non_exceptional`
0.664438, `misspecified_limit` 0.666347. Under C3 every split's rules share that limit, so the
mean curve has the same limit SD. The limit thresholds match RM30's independent constants table
(d0 at W1 = -0.1; d1 at 0.005025 and 0.001387) to one grid step. `calibration_efficiency_ratio
=False`: no efficiency band is claimed. Pilot sqrt(n) x SD(error): 0.646 and 0.661.

## Sizing (pilot)

Throwaway pilot: 4,000 draws per positive at n = 2,000, `SeedSequence([20263199, cell, draw])`
(a label no declared stream reads), script `reviews/x11/scripts/X11-B-calibration-pilot.py`,
4 workers, one thread per library. Rows in the session scratchpad (`pilot/<law>.parquet`).
No failure, no rule-L4 mismatch in 2 x 4,000 x 5 split checks of 2,000 rows each (the
R x V refit compounding of plan section 3 produced no refusal), no solver warning.

| cell | SE ratio | coverage | bias | std. bias | indep.-splits SE ratio | indep. coverage | median bias | median SD / mean SD |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| non_exceptional | 1.0196 | 0.9555 | -0.00029 | -0.020 | 0.4617 | 0.6223 | -0.00024 | 0.014451 / 0.014452 |
| misspecified_limit | 0.9983 | 0.9478 | 0.00024 | 0.016 | 0.4535 | 0.6278 | 0.00030 | 0.014816 / 0.014779 |

For reference, split 1 alone (its own target): SE ratio 1.0193 and 1.0006, error SD 0.014638 and
0.014976, so the mean over 5 splits lowers the error SD by about 1.3%. The within-draw SD of the
5 split estimates averages 0.0025 and 0.0028 (about 17% to 19% of the SE).

Rule: `mtp_study_tools.per_arm_replicates` (deviation D1). R = 6,400 per positive: per cell
0.956 and 0.997, family-wise 0.954; 6,000 gives 0.946. Coverage is not binding (99% exact
half-width about 0.007 at 6,400). The independent-splits control's 99% upper end is below 0.5
at 6,400, and the derived controls land near 0.70.

What the band cannot separate: it is plus or minus 7%, and close alternatives sit inside it.
The average of the split variances (the Jensen upper bound) is 1.2% and 1.6% above the reported
variance's SE on the pilot; split 1's own SE gives ratios 1.019 and 1.001; and the per-split
truth differs from split 1's truth by an SD of 6.5e-5 and 1.2e-4 against an error SD of 0.0145,
so a harness that read one split for all five gives the same ratios to three decimals. The study
therefore validates the calibration of the mean-over-splits report. The exact variance formula
and the per-split truth rest on the unit witnesses (W-i1, the mutations M1 to M3, the per-split
harness test), and the evidence page claims no more.

Primary 2,000 per law: the 99% coverage lower end is about 0.944 and 0.935 against the floor
0.90, and bias equivalence power exceeds 0.999 at the pilot's standardized biases (pinned).

## Deviations

- D1 (plan section 3 names the arm-pooled predictive rule): the two positives are two laws, one
  correctly specified and one with a misspecified learner limit, not exchangeable arms. The
  pooled rule reads their spread (1.0196 against 0.9983, tau 0.058) as between-arm noise, marks
  it suspect and accepts no R up to 40,000 (family-wise 0.47). Each is sized from its own pilot,
  as PR A's D1 and design review finding 4 established.
- D2: the plan writes the control as "single-split SE / sqrt(R)"; the cell uses the mean of the
  5 single-split SEs (each the SE a `repeats=1` fit at that split's seed reports, pinned by a
  unit test) over sqrt(5).
- D3: the median is published as two descriptive summary columns on the positive rows and a row
  column, not as a cell, so no property family without a rule is added.
- D4: primary replicates are 2,000 per law (PR A used 4,000); the plan fixes no primary count
  and 2,000 resolves the framework defaults with wide margins at the pilot values.
- D5 (shared code): `SE_CONTROL_SIDES` gains `independent_splits_control: "below"`;
  `test_evidence_framework.py` and `test_method_evidence.py` now pin it, and also pin PR A's
  `row_variance_control`, which PR A's registration commit (badaa99) adds the same way (expect a
  trivial merge). The RM30 run form's `--property-harness-check` reads
  `RULE_CHECKS_PER_ROW` (5 here) because each row is checked once per split, and
  `declared_sample_seeds()` includes this study (the smoke-seed test count rises by 16,800).
- Seed notes (no effect on the declared run): one pilot fold seed (cell 0, draw 2427) equals the
  declared primary sample seed of `non_exceptional` replicate 392; and this study's fold seed of
  `non_exceptional__declared` replicate 4,780 equals the RM30 `n_8000` property sample seed of
  replicate 1,370. Both are 32-bit birthday coincidences across roles (about two expected); no
  dataset is shared (all 16,800 sample seeds are disjoint from every other learned-rule study's
  sample and fold seeds; pinned).
- Pilot runtime: Python 3.13.17, numpy 2.5.4, scipy 1.18.1, pandas 3.1.0, sklearn 1.9.1, not
  the rule-L7 runtime, so timings are indicative only.

## Run

Pinned runtime of rule L7 (Python 3.13.7, numpy 2.4.6, scipy 1.18.0, pandas 3.0.5, sklearn
1.9.0, joblib 1.5.3), one thread per library:

```text
python -u -m tests.canonical.learned_rule_split_mean.regenerate --jobs 4 --output <empty scratch>
```

Smoke first:
`python -u -m tests.canonical.learned_rule_split_mean.regenerate --replicates 4 --jobs 4 --allow-failures --output <scratch> --property-harness-check 3`.

Cost: 4,000 primary + 12,800 property = 16,800 fits, each 5 splits (about 1.03 CPU-s per fit
including the 50 truth refits; pilot wall 0.26 s per fit on 4 workers). About 4,400 s of fits
plus the summaries and bootstraps: about 1.3 hours on 4 cores.

## Registration scope

The support row at registration keys to unweighted, pooled targeting, no `id=`: the cells are
rows only, V = 10, R = 5. Weighted and fold-targeted R > 1 fits stay experimental. R = 5 was
studied; the linearity argument of plan 2.2 covers any fixed R, with the degrees-of-freedom loss
of about (2V - V/R - 1)/n (0.85% of the variance here) ignored.

## Design review

Opus review of 2026-10-30 (`X11-B-study-design-review.md`): APPROVE WITH CHANGES, applied before
any run.

| finding | disposition |
| --- | --- |
| 1 independent-splits control fails by construction | accepted. This record, the properties docstring and the README now call it a sanity control; the correlation claim is attributed to the positive passing. No run change |
| 2 band cannot separate the declared variance or per-split truth from close alternatives | accepted. Text added under Sizing; the formula and per-split truth rest on the unit witnesses. The optional guard is done in its Jensen-valid form: reported variance <= mean split variance (rel 1e-12), raised from `law.measured`, unit-tested. The SE-against-mean-SE form is not guarded because Jensen does not give it |
| 3 rows cannot show what the mean buys | accepted, columns added: `first_split_estimate`, `first_split_truth`, `split_estimate_sd` on every primary and positive property row (derived controls inherit them), summary `first_split_error_sd`. Descriptive; no verdict reads them. Unit tests recompute them from single-split fits |
| 4 support row scope | recorded under Registration scope |
| 5 median columns need a label | recorded: they are what the refused median would have reported against the mean target; no code change |
| 6 record and README details | declared commit reworded (declared on branch `x11-pr-b`, the commit named after it is made); README names `targeting_scheme="pooled"` |
