# X11 PR E1 study design: `fold-evaluated-strata`

Declared on cleverly-tmle worktree branch `x11-pr-e1` in commit 8a2d33c (on 9da25f1), the commit "Declare the
fold-evaluated-strata study", and revised after the Opus design review
(`X11-E1-study-design-review.md`) in the commit "Fix design review findings on
fold-evaluated-strata", and revised again at the coordinator's request (binary blip, below),
before any registered run. Modules:
`tests/studies/fold_evaluated_strata.py`, `tests/studies/fold_evaluated_strata_properties.py`,
`tests/studies/_fold_evaluated_strata_law.py` (plus the RM30 `_learned_rule_law.py` and
`tests/studies/fractional_glm.py`), run form `tests/canonical/learned_rule_run.py` (RM30),
driver `tests/canonical/fold_evaluated_strata/regenerate.py`. Design constants are checked in
`tests/unit/test_fold_evaluated_strata_design.py`; the fit, the stratum-code mapping, the
controls and the sparse-event pairing in `tests/unit/test_fold_evaluated_strata_harness.py`. Not
registered: registration needs results. Pilots: `scripts/X11-E1-calibration-pilot.py` (throwaway
labels 20264099 and, for the binary settings, 20265013; the superseded first binary pilot used
20264907). Inputs: the study design inputs of
`X11-E1-impl-review.md` (unequal shares, heterogeneous effects, a weighted cell with the weight on
W2, three controls, DataError rate by n and V, R = 1).

## Subject and cells

`TMLE(cross_fit=True, n_folds=5, cv_evaluation=True, targeting_scheme="pooled",
g_bounds="auto", estimands=("ate", "ey"), simultaneous=False)` fitted with `strata=["S"]`,
`repeats=1`, rows as the unit, complete data; `q_bounds=(0, 1)` on the proportion outcome and no
`q_bounds` on the binary one (the package refuses `q_bounds` on a binary outcome). Each stratum
estimate is the 1/V fold average of stratum plug-ins; each fold's stratum curve is
`I(S=s) D / P_{n,v}(S=s)`; the marginal is the share mixture with the share term
`(w_i / w̄)(psi_{S_i} - psi)`. SE is `sqrt(sum phi^2) / n` on the stored curves. Each fit reports
12 parameters (`ate`, `ey[0]`, `ey[1]` in S = 0, 1, 2 and marginally).

| scenario | outcome, learner | weights | primary n, replicates | calibration n, replicates | other |
| --- | --- | --- | --- | --- | --- |
| `unweighted` | beta, quasibinomial | none | 1,000, 2,000 | 1,000, 8,800 | necessity 1,000, 2,800 (drop_w1 learner) |
| `weighted` | beta, quasibinomial | `w = 1 + 1.5 W2` (varies inside every stratum) | 1,000, 2,000 | 1,000, 8,800 | |
| `binary_unweighted` | Bernoulli at blip `0.1 - 0.3 W1`, RM30 logistic | none | 1,000, 2,000 | 1,000, 8,800 | |
| `binary_weighted` | Bernoulli at blip `0.1 - 0.3 W1`, RM30 logistic | `w = 1 + 1.5 W2` | 1,000, 2,000 | 1,000, 8,800 | |
| `binary_sparse` | Bernoulli at blip `0.1 + 3.0 W1`, RM30 logistic | none | none | none | `sparse_event_diagnostic` 1,000, 2,000, no verdict |

Learners: every pairwise product of (A, W1, W2, S) with the quasibinomial GLM (`outcome_learner()`)
on the proportion and RM30's logistic classifier (`_learned_rule_law.outcome_learner()`, C = 1e6)
on the binary outcome, both correctly specified on the logit scale up to the stratum indicator,
which they ignore harmlessly; the RM30 logistic treatment learner on (W1, W2, S).

## Law and deviation D1 (two outcome laws)

RM30 family: `W1 ~ U(-1, 1)`, `W2 ~ Bernoulli(0.5)`, `logit g0 = 0.3 W1 - 0.2 W2`,
`logit Qbar0 = 0.2 + 0.5 W1 - 0.3 W2 + a b(W1)`, and two outcome laws with mean `m = Qbar0`:
`Y ~ Beta(12 m, 12 (1 - m))` with `b = 0.1 + 1.5 W1` in the bounded settings, and
`Y ~ Bernoulli(m)` with `b = 0.1 - 0.3 W1` in the binary ones (revised; see "Binary blip" below).
`S = digitize(W1, (-0.6, 0.1))`, shares 0.2 / 0.35 / 0.45. Minimum beta shape 1.093 > RM30's
0.70; `PHI == CONCENTRATION`, bounds equal RM30's `Q_BOUNDS` (pinned). The two binary settings
draw the same sample law, as do the two bounded ones; the `ey[0]` truths of all four agree,
because the control arm does not read the blip.

**D1 (rewritten after design review finding 1).** The review implied the RM30 binary outcome,
and the study keeps it: the two binary settings carry the same 12 positives and the derived and
unnormalised controls as the bounded ones. The bounded (beta) outcome is added for one reason,
the power of the share-dropped control. Under a Bernoulli outcome the residual variance
`m (1 - m)` swamps the share term: at the bounded blip the SE ratio of a fit that dropped it is
0.985, 0.995 and 0.943 for `ate`, `ey[0]` and `ey[1]` (the design review's pilot read 0.974 and
0.941), and at the declared binary blip 0.999, 0.995 and 0.999 (pilot 1.012 / 1.015 / 0.999 rows
only and 1.003 / 1.005 / 1.013 weighted), all above the band floor 0.93, so a binary fit without
its share term would still pass the band. Under the beta
outcome, with conditional variance `m (1 - m) / 13`, the share term is 27% of the marginal `ate`
variance and the ratio without it is 0.854 (`ate`) and 0.656 (`ey[1]`), which the band resolves.
The share term's formula does not read the outcome type, so the bounded settings test it for
both. A Gaussian outcome is refused (cross-fitting needs `q_bounds`).

Binary coverage is not a reason for the beta law. At the bounded law's mean model the binary
outcome covered 0.932 to 0.954 per cell in the first binary pilot below, and 0.942 to 0.952 in the
design review's pilot (label 20264731, 4,000 rows-only draws, rows
`scratchpad/e1rev/binary_slope1.5_n1000.parquet`). The record's first binary pilot ran at the
steeper blip `0.1 + 3.0 W1` (and scans of (1.0, 3.0), (0.8, 2.5)): `ey[1]` in S = 0 has mean
0.071 there and covered 0.912 rows only and 0.894 weighted. That is a pilot observation, not a
reason: the design review's paired pilot (`binary_slope3.0_n1000.parquet`, 4,000 draws) shows
the stacked stratified fit (`cv_evaluation=False`, same folds and learners) covering the same
cell at 0.919 against the fold-evaluated fit's 0.918, with 7.5% of intervals wholly below the
truth. It is the generic behaviour of a Wald interval for a mean near 0.07 with about six events
(5th percentile two): a draw with few events has a low estimate and a small SE. The deficit
tracks the event count: at n = 3,000 (18 events) the cell covers 0.941, and at the declared mean
model and n = 1,000 (16 events) 0.940 to 0.942. The fold-evaluated fit averages five fold
plug-ins with about one event each and still does no worse than the stacked fit. The
`binary_sparse` diagnostic (below) publishes this from an artifact. Not a threshold change.

**Binary blip (revised before the run, at the coordinator's request).** The first revision gave
the binary settings the bounded law's blip `0.1 + 1.5 W1`. There `ey[1]` in stratum 0 has mean
0.19, and its treated rows (about 83 at n = 1,000) hold about 16 events (5th percentile 10). The
first binary pilot (label 20264907, 8,000 draws per setting, pooled rows only with the review's
4,000) read every binary cell at 0.940 to 0.954 except `binary_weighted` `ey1_s0` at **0.932**
(5.7% of intervals wholly below the truth). A paired pilot (label 20264907 cell 2, 4,000 draws)
read the stacked fit on the same draws at 0.931: generic sparse-event Wald behaviour, not the
construction, with a coverage-band pass probability of only about 0.84 to 0.92 at the R then
declared. The binary positives exist to test the fold-evaluated construction on a binary
outcome; the sparse-event regime is measured by `binary_sparse`, which stays as declared. So the
binary blip moved to `0.1 - 0.3 W1`: the treated arm's logit is `0.3 + 0.2 W1 - 0.3 W2`, every
stratum-arm's mean lies between 0.38 and 0.62, and the smallest stratum-arm (the same treated
rows of stratum 0) holds about 38 rows of the rarer outcome value (5th percentile 30). That is
close to the most it can hold under RM30's `g0` and the declared shares (about 83 rows, so at
most about 41.5 less the binomial spread); reaching 40 would need a change to `g0` or to the
shares, which the revision does not make. The stratum effects still change sign (0.084, 0.043,
-0.016) and the `ey[1]` stratum means differ (0.498, 0.525, 0.564), so a stratum mix-up stays
visible on every target. The change is pre-run, separates the purposes of the cells, and moves
no band or threshold. The first binary pilot's rows are not read by the sizing.

## Truth

Fixed, by quadrature: each stratum mean by the trapezoid rule on 4,001 points of W1 per stratum
for each W2, weighted by `w(W2)` in a weighted setting; the marginal is the share mixture of the
stratum truths (weight-mass shares when weighted). Checked against adaptive `scipy` quad to
1e-8, for every setting and the sparse law. Stratum ATEs (unweighted) -0.2203, -0.064, 0.184
(spread > 0.4, pinned); binary 0.0836, 0.0434, -0.0155 (pinned); at the sparse blip -0.343,
-0.138, 0.277 and `ey[1]` in S = 0 0.0710.
Efficiency bounds per label are computed from the same parts with each outcome law's conditional
variance (48 constants, marginals by a second route). Asymptotic share-dropped SE ratios:
unweighted ate 0.8542, ey0 0.9476, ey1 0.6560; weighted 0.8537, 0.9452, 0.6600;
binary_unweighted 0.9992, 0.9954, 0.9993; binary_weighted 0.9992, 0.9953, 0.9994 (all pinned).

## Families and controls

`interval_calibration` (48 positive cells, setting x {ate, ey0, ey1} x {s0, s1, s2, all}):
each with the framework's shrunken-SE (0.70) and noise controls, plus

- `unnormalised_curve_control` on all 36 stratum cells: the stratum SE from the curve without
  its `1 / P_{n,v}(S=s)` (curve x fold share). Asymptotic ratio = share (0.2-0.45). Below-band.
  It fails by construction and shows that the instrument resolves a gross normalisation error,
  not that the fold-local share is right; the fold-local against the global share (about 1/n in
  the curve mean) is unit-witnessed only (review finding 5).
- `share_dropped_control` on marginal `ate` and `ey[1]` of the two bounded settings (4 cells):
  the marginal SE from `sum_s P_n(s) phi_s` without the share term. Asymptotic ratios 0.854 and
  0.656-0.660. Below-band. `ey[0]` (0.95) is omitted, and so is every binary label (ratios above
  0.93, pinned in `test_no_binary_label_carries_a_share_dropped_control`): a control that cannot
  fail is not a control. Its power comes from the beta law.

The two kinds are reported separately in any count of passing controls. Both join
`SE_CONTROL_SIDES` as `"below"` (deviation D2).

`targeting_necessity` (bounded rows only, 9 stratum cells): the fit with RM30 `drop_w1_learner()`
(A and W2 only, quasibinomial) against its untargeted fold-averaged weighted initial plug-in. The
control learner is stratum-blind: it sees neither W1 nor S, its plug-in is nearly constant
across strata, and the untargeted stratum biases (up to 27.8 SE) mostly measure that. The cell
shows that targeting repairs a stratum-blind initial fit, a strong test of the fluctuation's
stratum blocks, not repair of a subtle within-stratum misspecification (review finding 6).

`sparse_event_diagnostic` (12 cells `binary_sparse_<label>__diagnostic`, role `diagnostic`,
no verdict; review finding 3, option a): 2,000 draws of the binary rows-only law at blip
`0.1 + 3.0 W1`, n = 1,000. Each draw fits the declared fit and the stacked stratified fit
(`cv_evaluation=False`, same learners, same fold seed; `law.paired` stops the draw if the folds
differ). Each row carries `stacked_estimate`, `stacked_std_error` and `stratum_arm_events`, the
fewest rows with the rarer outcome value in any stratum-arm the parameter reads. The summary
publishes, for both fits, the coverage with its exact interval and the SE ratio with its
bootstrap interval, and the mean and 5th percentile of the event count. Its verdict columns are
written `True` meaning "computed"; the module declares `PROPERTY_RULES` (the shared calibration
rule named explicitly, plus the necessity rules), and the diagnostic family resolves to no rule,
so its rows get no accounting.

Verdicts: the framework defaults through `apply_shared_verdicts(rate_labels=())`,
`calibration_verdicts`, `necessity_verdicts`, and `report_sparse_events` for the diagnostic.
Cells: 48 x 3 + 36 + 4 = 184 calibration cells, 18 necessity cells, 12 diagnostic cells. A lost
fit costs 12 x 3 + 9 + 2 calibration cells in a bounded setting, 12 x 3 + 9 in a binary one, and
12 diagnostic cells for a lost sparse pair (pinned in the harness test).

## Pilots (n = 1,000, V = 5)

Declared pilot, label 20264099, 8,000 draws per bounded setting: 0 fit failures, 0 solver
warnings, about 0.052 s per fit, pooled with the design review's 2,000 bounded rows-only draws of
the identical configuration (label 20264731). Binary pilot of the declared binary blip, label
20265013 (read by no declared stream and no earlier pilot), 8,000 draws per binary setting: 0 fit
failures, 0 solver warnings, about 0.105 s per fit. The first binary pilot (label 20264907, the
superseded blip) is reported in D1 and not read here.

SE ratios (the sizing inputs):

| label | unweighted (10,000) | weighted (8,000) | binary_unweighted (8,000) | binary_weighted (8,000) |
| --- | --- | --- | --- | --- |
| ate s0 / s1 / s2 / all | 1.0085 / 0.9956 / 0.9994 / 0.9983 | 1.0159 / 1.0065 / 1.0167 / 1.0046 | 1.0126 / 1.0069 / 1.0208 / 1.0136 | 1.0103 / 1.0008 / 1.0068 / 1.0050 |
| ey0 s0 / s1 / s2 / all | 1.0058 / 1.0037 / 1.0024 / 1.0005 | 1.0043 / 1.0139 / 1.0072 / 1.0099 | 1.0025 / 1.0091 / 1.0188 / 1.0201 | 1.0110 / 1.0009 / 1.0195 / 1.0112 |
| ey1 s0 / s1 / s2 / all | 1.0050 / 0.9853 / 1.0037 / 1.0027 | 1.0103 / 1.0003 / 1.0082 / 0.9897 | 1.0133 / 1.0086 / 1.0115 / 1.0008 | 1.0101 / 0.9939 / 1.0144 / 1.0150 |

Coverage 0.9443-0.9507 (unweighted), 0.9461-0.9525 (weighted), 0.9456-0.9544
(binary_unweighted) and 0.9440-0.9526 (binary_weighted). Binary smallest stratum-arm, rarer
outcome value: mean 37.5 (`ate`) and 38.0 (`ey[1]`) in stratum 0, 5th percentile 30; `ey[0]` in
stratum 0 48.1 (5th percentile 37); every other stratum-arm above 73. Every cell's coverage-band
pass probability at R = 8,800 is above 0.999.

Controls (bounded pilot): unnormalised ratios 0.197-0.456 (about the shares), coverage 0.30-0.62;
share-dropped ate 0.856 / 0.860 (coverage 0.903 / 0.911), ey1 0.662 / 0.657 (0.80), ey0 0.949 /
0.955 (not declared). Binary share-dropped ratios 1.012 / 1.015 / 0.999 rows only and
1.003 / 1.005 / 1.013 weighted (not declared).

Necessity pilot (2,000 draws, drop_w1): positive standardized biases -0.085 to +0.125, coverage
0.941-0.968; untargeted stratum biases 2.38-27.8 positive-arm SEs (minimum displacement 2.34 vs
the declared 0.5); marginal untargeted ate 2.69, ey0 -0.90, ey1 2.25 SE (marginal not declared).

Stacked versus fold-evaluated (bounded rows only, 1,000 draws, descriptive): mean gap 1e-5 to
6e-5, gap SD 0.06-0.13 of the SE, SEs nearly equal.

## Sizing

`mtp_study_tools.per_arm_replicates` on the 48 SE ratios, every cell read at the smallest pilot
size (8,000 draws), multiples of 400, family-wise >= 0.95 and each cell >= 0.90: R = 8,800 per
calibration setting gives family-wise 0.9570 and minimum cell 0.9926; 8,400 gives 0.948 (pinned
in the design test). Reading each cell at its own pilot size passes at 8,800 too. The bounded
settings alone give 6,800 (the review's reading); with the first binary law the 48 positives gave
7,600, and the revised binary pilot's ratios (up to 1.021) move it to **8,800**. This is the
declared rule applied before any run, not a size search. Screen half-width at 8,000 draws is
0.0318 and every arm passes (largest |ratio - 1| 0.0208). Control upper ends at R = 8,800
(half-width 0.0208): 0.876 (share-dropped ate), 0.881, 0.683 (ey1), all below 0.93, so each
control fails honestly. Primary n = 1,000 meets the >= 1,000 input.

Necessity: R = 2,800 gives power product > 0.999 on the 9 displacement cells and
`equivalence_power` > 0.95 for a positive-arm bias up to 0.17 SD (pilot max 0.125).
Diagnostic: 2,000 draws read the coverage to about +-0.016 (99% exact) and the SE ratio to about
0.02, as PR C's n = 1,000 diagnostic.

## Empty stratum-fold-arm DataError rate (frame plus `make_folds`, 20,000 draws each)

| n | V | unweighted | weighted |
| --- | --- | --- | --- |
| 500 | 5 | 12 (0.06%) | 14 (0.07%) |
| 500 | 10 | 2,816 (14.1%) | 2,809 (14.0%) |
| 1,000 | 5 | 0 | 0 |
| 1,000 | 10 | 25 (0.13%) | 36 (0.18%) |
| 2,000 | 5 | 0 | 0 |
| 2,000 | 10 | 0 | 0 |

The condition reads the treatment and the strata only, not the outcome, so the rate holds for
both outcome laws. 0 DataErrors in the 18,000 bounded and 40,000 binary pilot fits. At the
declared n = 1,000, V = 5 the refusal is not reached; it binds for small strata at V = 10 and
n <= 1,000, which the docs must say.

## What registration must state (review findings 4 to 6)

Written down now; it lands at registration with the results. None of these quantities is on the
support key, so each is a `limits` sentence or a row choice:

- Rows over the outcome kind, as T03 (`fold-evaluated-cvtmle`) does: `binary` to `BINARY` from
  the binary cells and `continuous` to `BOUNDED` from the beta cells. `weighting="fixed"` rows
  for both, since each outcome has a weighted cell. The neighbouring rows T02, T03, T05, T14 all
  cover binary.
- "Measured at n = 1,000 with 5 folds and three strata whose smallest share is 0.2 (about 200
  rows, about 17 treated rows per stratum-fold). With 10 folds at n = 500 the fit refuses about
  14% of samples for an empty stratum-fold arm. The refusal is an error, never a silent
  estimate. More folds or smaller strata leave fewer rows per fold plug-in and were not
  measured." (`n_folds` is not on the key, so without this sentence V = 10 is licensed.)
- "On a binary outcome the smallest stratum-arm had about 38 rows of the rarer outcome value on
  average (5th percentile 30)", and the sparse-event sentence with its numbers from `properties.csv`: few outcome events
  in one stratum-arm, a Wald interval that misses on the side of the rarer outcome, and the
  stacked fit alike.
- "The share term of the marginal curve is tested on the bounded outcome, where it carries 27% of
  the marginal `ate` variance. It is not separately resolvable on the binary outcome, and the
  formula does not read the outcome type."
- "Intervals are pointwise (`simultaneous=False`). The simultaneous band is not measured." No
  `band` kind is listed.
- "`repeats=1` only. With `repeats > 1` the marginal estimate is the median of the draws'
  mixtures", so a repeated fit is outside the row (the `splitting` axis enforces it).
- The page and `clause-bindings.csv` report the two construction controls separately and say what
  each shows (finding 5); `clause-bindings.csv` gains the rows for the two new control kinds from
  the `property_differential` search.
- The page describes the targeting control as stratum-blind (finding 6).

## Seeds

Record seed 20263051, resampling seed 20263052 (unused by every other study; named streams
distinct, `test_every_named_stream_of_every_study_is_distinct` passes). A weighted setting draws
the same sample law as its rows-only twin, so its calibration label's `PropertyDraw.law` is the
twin's (`SAMPLE_LAW`) and rule L3 judges it against the twin's seeds. Rule L3 moves two labels:
calibration `unweighted` replicate 4,935 collides with primary `unweighted` replicate 665, and
calibration `binary_weighted` replicate 7,863 with primary `binary_unweighted` replicate 1,689, so
both labels take suffix ("retry", 1) (pinned); the other labels keep theirs. The study's 48,000
sample seeds are distinct. Two equal a seed of another X11 study: primary `binary_weighted`
replicate 541 (learned-rule-split-mean primary `misspecified_limit` 1,507) and calibration
`weighted` replicate 8,646 (learned-rule-cvtmle calibration `non_exceptional__correctly_specified`
8,206). Each pair draws 1,000 rows here against 2,000 there, so the samples share their first
1,000 values of W1 and nothing else, the kind of coincidence `learned-rule-learners` already
declares; about 48,000 against 152,000 32-bit seeds expect one or two. Pinned in
`test_no_sample_seed_is_another_x11_studys_but_two_w1_prefixes`. The smoke record draws no
declared seed. Pilot labels 20264099, 20264731, 20264907 and 20265013 are read by no declared
stream.

## Runtime and run

Declared runtime (rule L7): Python 3.13.7, numpy 2.4.6, scipy 1.18.0, pandas 3.0.5, sklearn 1.9.0,
joblib 1.5.3, one thread per numerical library. Fits: primary 8,000, calibration 35,200,
necessity 2,800, sparse diagnostic 4,000 (2,000 pairs): 50,000. At about 0.06 core-s per bounded
fit and 0.11 to 0.13 per binary fit, about 4,300 core-s, about 20 minutes on 4 cores; allow two hours on
4 cores with summaries and bootstraps. The pilots ran on Python 3.13.17 / numpy 2.5.4, so timing
is indicative.

```bash
python -u -m tests.canonical.fold_evaluated_strata.regenerate --jobs 4 --output <empty scratch>
```

Smoke after the binary-blip revision (4 replicates, `--property-harness-check 3`): exit 0, 15 s, all four
primary scenarios written, 642 property rows over all 214 cells, 0 solver warnings, no rule
agreement printed (`LEARNED_RULE = False`), 13 manifest modules:

```bash
python -u -m tests.canonical.fold_evaluated_strata.regenerate --replicates 4 --jobs 4 --allow-failures --output <scratch> --property-harness-check 3
```

## Deviations and notes

- **D1** a bounded (beta) outcome beside the binary one, for the share-dropped control's power
  only, above.
- **D2** shared edits: `SE_CONTROL_SIDES` gains the two below-band kinds (with the framework and
  method-evidence pins updated); `learned_rule_run.py` lists the new driver, includes this
  study in `declared_sample_seeds()` (whose docstring now says it covers every X11 study under
  the run form), and prints rule agreement unless the property module declares
  `LEARNED_RULE = False`; a learned-rule study whose rows lack `rule_rows_checked` now stops the
  harness check (tested). Result-neutral for registered X11 studies.
- **D3** omitted on purpose: an `ey[0]` share-dropped control (ratio 0.95 cannot fail), any
  binary share-dropped control (ratios above 0.93), a V = 10 cell (at n = 2,000 if wanted, where
  the refusal rate is zero), and a regime cell.
- **Stratum-code finding.** `result.data.strata` codes follow first appearance, not S value;
  `data.strata_levels[code]` gives the value. The first controls used codes as values and gave
  share-dropped ratios above 1. The study maps through `strata_levels`; a harness test fails
  when the mapping is reverted (mutation-checked). The estimator is correct; the
  `CausalData.strata` attribute comment now says the codes follow first appearance and
  `strata_levels` maps code to value. No encoding change here (review finding 8): sorted codes
  would change every stratified path's block order and need their own review.
- Necessity uses only the stratum labels; the marginal untargeted displacement (ey0 -0.90 SE)
  is too small to declare.
- No comparator: none reports a fold-averaged stratified estimate.

## Design review

Opus design review `X11-E1-study-design-review.md` (2026-10-31): APPROVE WITH CHANGES.

| finding | severity | disposition |
| --- | --- | --- |
| 1. D1 rationale conflates two changes; a beta-only study licenses no binary fit | major, before the run | fixed: D1 rewritten (control power is the reason; the blip-3.0 binary deficit is generic Wald behaviour, stacked fit equal, cited from the review's label 20264731); `binary_unweighted` and `binary_weighted` added with the RM30 logistic learner and no `q_bounds`, 12 positives each with derived and unnormalised controls, no share-dropped control (ratios above 0.93, pinned), in the primary family too at n = 1,000 and 2,000 replications; binary efficiency bounds with the Bernoulli variance. Their blip was first the bounded one and then, before the run, `0.1 - 0.3 W1` (see "Binary blip" in D1) |
| 2. R = 6,400 on the family-wise edge; binary cells need a re-size | major, before the run | fixed: binary pilot of the declared binary blip (label 20265013, 8,000 draws per setting) with the pooled bounded pilot; the declared per-arm rule over all 48 positives gives R = 8,800 (family-wise 0.957), pinned. The first binary law gave 7,600 |
| 3. one descriptive sparse-event cell | minor, decide before the run | option (a): `sparse_event_diagnostic`, 12 diagnostic cells at blip 3.0, n = 1,000, 2,000 draws, with the paired stacked fit and the stratum-arm event count; summary gives both fits' coverage and SE ratio with intervals and the event-count mean and 5th percentile; `PROPERTY_RULES` declares the calibration and necessity rules |
| 4. what the support rows and page may claim | major, before registration | recorded above ("What registration must state") and in the README; lands at registration |
| 5. say what each construction control shows | minor | worded in the properties docstring, README and this record; the two kinds reported separately; `clause-bindings.csv` rows at registration |
| 6. describe the targeting control as stratum-blind | minor | worded in the properties docstring, README and this record |
| 7. D2 loose ends | nit | fixed: `declared_sample_seeds()` docstring; the rule-agreement skip keyed on the module flag `LEARNED_RULE = False`, and a learned-rule study missing `rule_rows_checked` fails (tested) |
| 8. stratum-code ordering hazard | nit | fixed as advised: the `CausalData.strata` comment says codes follow first appearance and `strata_levels` maps code to value; no encoding change |

New after the review: the first binary pilot found `binary_weighted` `ey1_s0` coverage at 0.932
(paired stacked 0.931), a sparse-event cell whose coverage verdict was not near-certain (pass
probability about 0.84 to 0.92 at R = 7,600). Before the run the binary blip moved to
`0.1 - 0.3 W1` so the binary positives test the construction, not sparse events, which
`binary_sparse` measures (D1, "Binary blip"). Re-piloted and re-sized (R = 8,800); no band or
threshold changes.
