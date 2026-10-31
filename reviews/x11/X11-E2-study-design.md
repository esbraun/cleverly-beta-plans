# X11 PR E2 study design: `learned-rule-strata`

Declared on cleverly-tmle worktree branch `x11-pr-e2` in the commit "Declare the learned-rule-strata
study" (on b47dcdd), before any registered run, and amended by "Fix design review findings on
learned-rule-strata" for `X11-E2-study-design-review.md` (disposition at the end). Modules: `tests/studies/learned_rule_strata.py`,
`tests/studies/learned_rule_strata_properties.py`, `tests/studies/_learned_rule_strata_law.py`,
which reads E1's `tests/studies/_fold_evaluated_strata_law.py` and RM30's
`tests/studies/_learned_rule_law.py` without editing either. Run form
`tests/canonical/learned_rule_run.py` (unchanged), driver
`tests/canonical/learned_rule_strata/regenerate.py`, README beside it. Design constants are
checked in `tests/unit/test_learned_rule_strata_design.py`; the fit, the truth harness, the
controls and the property path in `tests/unit/test_learned_rule_strata_harness.py`. Not
registered: registration needs results. Pilot: `scripts/X11-E2-calibration-pilot.py`, throwaway
label 20266011 (read by no declared stream). Inputs: the proposed cell in `X11-E2-impl-notes.md`
and the study design inputs of `X11-E2-impl-review.md` (refit the truth with the declared
learner on a design that includes `S`; the targeting control's truth is refit with its own
learner, so it is a repair-of-a-stratum-blind-fit control).

## Subject and cells

`TMLE(learned_rule=LearnedRule(), cross_fit=True, n_folds=5, cv_evaluation=True,
targeting_scheme="pooled", g_bounds="auto", simultaneous=False)` with `strata=["S"]`,
`repeats=1`, rows as the unit, complete data; `q_bounds=(0, 1)` on the proportion outcome, none
on the binary one. Fold `v`'s plug-in rule `d_v` is learned from its training rows. Each stratum
estimate is `V^-1 sum_v psi*_{s,v}` at `d_v`, each fold's curve `I(S=s) D_{s,v} / P_{n,v}(S=s)`,
and the marginal is the share mixture with the share term. Four parameters per fit:
`ey_learned_rule[learned rule]` in S = 0, 1, 2 and marginally.

| scenario | outcome, blip, learner | rule boundary | weights | primary n, R | calibration n, R | other |
| --- | --- | --- | --- | --- | --- | --- |
| `unweighted` | beta, `0.1 + 1.5 W1`, quasibinomial | `W1 = -1/15`, stratum 1 | none | 1,000, 2,000 | 1,000, 14,800 | necessity 1,000, 3,600 (`drop_w1_learner()`) |
| `weighted` | as above | stratum 1 | `w = 1 + 1.5 W2` | 1,000, 2,000 | 1,000, 14,800 | |
| `binary_steep` | Bernoulli, `-1.2 + 3.0 W1`, RM30 logistic | `W1 = 0.4`, stratum 2 | none | 1,000, 2,000 | 1,000, 14,800 | |
| `binary_steep_weighted` | as above | stratum 2 | `w = 1 + 1.5 W2` | 1,000, 2,000 | 1,000, 14,800 | |
| `binary_weak` (diagnostic) | Bernoulli, `0.1 - 0.3 W1` (E1's), RM30 logistic | `W1 = 1/3`, stratum 2 | none | | | diagnostic 1,000, 4,000, paired unstratified fit |
| `binary_moderate` (diagnostic) | Bernoulli, `-0.6 + 1.5 W1`, RM30 logistic | `W1 = 0.4`, stratum 2 | none | | | diagnostic 1,000, 4,000, paired unstratified fit |

Learners: every pairwise product of `(A, W1, W2, S)`, E1's quasibinomial GLM on the proportion
and RM30's logistic classifier (C = 1e6) on the binary outcome, both correctly specified (the
stratum terms are zero at the truth), so the plug-in rule tends to `d0 = I(b(W1) > 0)`. Treatment
learner: RM30 logistic on `(W1, W2, S)`. In the bounded settings stratum 0 is asymptotically
treat-no-one and stratum 2 treat-everyone; in the binary ones strata 0 and 1 are treat-no-one.

## Law and deviation D1 (the binary blip)

The bounded settings are E1's settings, drawn by E1's `draw` (pinned bit for bit). The binary
settings are E1's Bernoulli outcome law with this study's blip, drawn by
`_learned_rule_strata_law.draw`: E1's draw order, the same `W1`, `W2`, `A` and uniform stream,
so the sample differs from E1's binary one only in treated rows' outcomes (pinned). E1's module is
not edited; the new blip is a `strata.Setting` built in the E2 module.

**D1.** The design note proposed E1's own binary blip `0.1 - 0.3 W1` (root `1/3`, stratum 2)
and asked the pilot to confirm that the boundary stratum is not depressed by weak-margin
behaviour. The design review ruled the move a legitimate pre-run choice of law inside the
method's stated conditions, on two conditions that this record now meets: the weak-margin regime
is a measured artifact of the study (`weak_margin_diagnostic`, below) and registration carries
the review's limits text. The ruling's reasons:

- (a) E1's binary blip is weak across the whole support, `|0.1 - 0.3 W1| <= 0.4` on `[-1, 1]`
  (RM30's published-red `weak_blip` has `|b| <= 0.15`). At n = 1,000 the fold rules flip whole
  strata (truth SD 0.018 in stratum 0, against 0.0000 at the declared law), and every cell
  under-covers for that reason, not only the boundary stratum. At that blip (pilot cells 2 and 3, 4,000
  draws each) the fold rules disagreed on 45% of the boundary stratum's rows, and the cells read
  SE ratios 0.949 / 0.945 / 0.891 / 0.890 (s0, s1, s2, all; rows only) and 0.937 / 0.967 / 0.878
  / 0.898 weighted, coverage 0.911 to 0.933. A gated positive there would test F27's known limit
  again, not E2's construction.
- (b) The declared binary law is still the harder of the study's two rule-learning regimes. What
  sets rule noise is the blip slope against the outcome noise: the bounded slope 1.5 with a
  thirteenth of the Bernoulli residual variance is an effective slope of about `1.5 x sqrt(13) =
  5.4` on the binary scale, against the declared binary 3.0. The boundary-stratum disagreement
  orders the laws alike: 7.7% / 7.9% bounded (E1's law, unmoved), 13.9% / 14.6% at the declared
  binary blip, 25.5% / 26.3% at slope 1.5 and 44.8% / 44.9% at E1's.
- (c) The intermediate blip `-0.6 + 1.5 W1` (cells 5 and 6) read the boundary stratum at 0.954
  and 0.936 (coverage 0.938 and 0.932). Under the declared rule the weighted cell fails the
  per-arm screen (`|0.936 - 1| = 0.064` against the half-width 0.041) and would pass at R =
  14,800 with probability 0.23 (the unweighted one 0.72): slope 1.5 on the binary outcome is
  predicted red in the boundary stratum. The declared blip `-1.2 + 3.0 W1` (cells 7 and 8) reads
  0.973 to 1.016.
- (d) The shortfall is the rule-learning term, not the stratum construction. The oracle SE at
  each replicate's own fold rules reads the same deficit (0.867 to 0.957 of the empirical SD at
  E1's blip, 0.96 to 1.01 at the declared one), so the reported curve is the right curve at the
  learned rules; the missing variance is the cross-fold dependence between `d_u` and fold `v`'s
  validation rows, second order only once the rules settle (van der Laan and Luedtke 2015,
  Theorem 6). The review's paired pilot (label 20267331, 2,000 draws at E1's blip) fit the same
  estimator without `strata=` on the same sample and folds: marginal SE ratio 0.892 and coverage
  0.916 unstratified against 0.893 and 0.920 stratified. That is RM30's `weak_blip` limit (F27).
- (e) It is pre-run and moves no margin, band, n, V or replicate count; the bounded settings, the
  controls and the sizing rule are unchanged, and every superseded reading is above.

The change keeps the boundary inside stratum 2 (root 0.4, 0.3 inside each edge). Under the
declared binary law every point of every stratum-arm the limit rule reads has a mean between 0.35
and 0.93 (pinned), so the binary positives test the construction, not sparse events. Both laws
put the boundary in a stratum of share 0.35 (bounded) or 0.45 (binary), never the smallest
(share 0.2); that is a limit registration states (review finding 8), not a cell.

## Truth

Per replication (`truth_varies_by_replicate=True`). For each fold, `_learned_rule_strata_law.
fold_rule` refits the fold's outcome learner on the fold's training rows through the package's
`fit_on_rows`, with the fit's weights, scaled outcome and task (`regression` for the proportion,
`classification` for the binary outcome), and reads the rule as `Qbar_v(1, W) - Qbar_v(0, W) > 0`
of the clipped mean. RM30's `fold_rule` reads the outcome as a class label, which on a
proportion learns another rule (the harness test's deliberate mutation: a refit with the
classification task on a bounded fit stops the replication). The harness requires the refit
rule on every validation row (rule L4, `rule_rows_checked = n`) and the stored fold rule
(`fold_rules`) on every row, and integrates `Qbar0(d_v(W), W)` over each stratum's interval of
`W1` by the trapezoid rule on 4,001 points for each `W2`, weighted by `w(W2)`, with `S` set to
the stratum's code on its grid (the interval's right end is the next stratum's first point, of
measure zero; reading its own code there would move a rule that reads `S` by about 1e-5). Each
stratum truth is the fold mean; the marginal truth is the share mixture with the population
shares, `sum_s P0(S=s) psi_s = V^-1 sum_v Psi_{d_v}(P0)`. A descriptive oracle SE
`sqrt(V^-2 sum_v Var D_{s,v} / n_v)` rides along. Quadrature checks: the limit-rule values
against an adaptive integral split at the root (to 2e-5); in a stratum the limit rule treats
alike the value equals E1's arm truth and the bound E1's arm bound (to 1e-12 and 1e-6); a known
`S`-reading rule integrates to the arm means (to 1e-8).

Limit-rule values (s0, s1, s2, all): unweighted 0.41392 / 0.48876 / 0.76396 / 0.59763;
weighted 0.39837 / 0.47281 / 0.75293 / 0.58398; binary_steep 0.41392 / 0.48141 / 0.69328 /
0.56325; binary_steep_weighted 0.39837 / 0.46543 / 0.68082 / 0.54894. Efficiency bounds at the
limit rule (16, pinned) size the noise controls only.

## Families and controls

`interval_calibration`: 16 positives (`<setting>_<s0|s1|s2|all>__declared`), each with the
framework's shrunken-SE (0.70) and noise controls, plus

- `unnormalised_curve_control` on the 12 stratum labels: E1's control, the stratum curve times
  each row's fold share. Below-band; ratio about the share (pilot 0.199 to 0.453). Fails by
  construction; the fold-local against the global share is unit-witnessed only.
- `share_dropped_control` on `unweighted_all` and `weighted_all`: the marginal curve without its
  share term. Asymptotic ratio at the limit rule 0.778 / 0.773 (pilot 0.779 / 0.769, coverage
  0.87). Below-band. No binary label carries it: ratio 0.983 / 0.982 (pilot 0.985 / 0.979),
  above 0.93 (pinned).

`weak_margin_diagnostic` (E1's `sparse_event_diagnostic` precedent: role `diagnostic`, no margin
read, no verdict, `passed` written true; 8 cells `<binary_weak|binary_moderate>_<s0|s1|s2|all>__
diagnostic`, 4,000 draws each law): `binary_weak` is E1's binary rows-only law at its blip, drawn
by E1's `draw("binary_unweighted", ...)` (pinned bit for bit); `binary_moderate` is the blip
`-0.6 + 1.5 W1` by this study's draw. Each draw fits the declared fit and the same estimator
without `strata=` (same learner and fold seed; a draw whose folds differ stops, unit-tested) and
writes the unstratified marginal estimate, SE and truth beside the stratified row. The summary
reports, per cell, the coverage and SE ratio with intervals, the unstratified coverage and SE
ratio with intervals, the oracle SE and the mean boundary-stratum disagreement and treated share.
These are the numbers the registration limits text quotes.

Margin measures (descriptive, review finding 2): every property row and every primary harness row
(`strata-harness.csv.gz`) carry `boundary_disagreement`, the share of the boundary stratum's rows
on which the five stored fold rules disagree, and `boundary_treated_share`, the share of those
rows the fit's rule treats.

`targeting_necessity` (bounded rows only, 3 stratum cells): the fit with E1's
`drop_w1_learner()` (A and W2 only) against its untargeted fold-averaged initial plug-in at the
fit's own rule. The learner's rule is a function of W2 alone (pinned on a fit), so each row's
truth is the harness refit with that learner. Stratum-blind: its stratum plug-ins agree within
0.03 while the truths spread by more than 0.2. It shows repair of a stratum-blind initial fit at a
learned rule. About 16% of replicates learn a rule that leaves one `W2` level untreated in some
fold, so the necessity target also varies by replication (truth SD 0.021 in stratum 0).

Verdicts: `apply_shared_verdicts(rate_labels=())`, `calibration_verdicts`, `necessity_verdicts`;
`PROPERTY_RULES` declares the shared calibration rule and the necessity rules; the diagnostic
family has no rule, as E1's has none. Cells: 16 x 3 + 12 + 2 = 62 calibration, 6 necessity and
8 diagnostic, 76 in all. A lost fit costs 4 x 3 + 3 + 1 cells in a bounded setting, 4 x 3 + 3 in
a binary one, 6 in necessity and 4 in a diagnostic law (pinned).

A red calibration cell (review finding 7). The tightest positive is `binary_steep_weighted_s2`
(pilot 0.9731, the most fold-rule disagreement; pass probability about 0.98 at 14,800). A red
there, or in any boundary stratum, is diagnosed against `weak_margin_diagnostic` and the oracle SE
before it is routed, and the law is not moved again after a verdict.

## Pilot (label 20266011, n = 1,000, V = 5)

4,000 draws per setting (cells 0, 1 bounded; 7, 8 declared binary; 2, 3, 5, 6 superseded binary
blips), 2,000 necessity draws (cell 4). 0 fit failures, 0 DataErrors, 0 solver warnings, 0
harness mismatches in 34,000 draws.

| label | unweighted | weighted | binary_steep | binary_steep_weighted |
| --- | --- | --- | --- | --- |
| SE ratio s0 / s1 / s2 / all | 1.0258 / 1.0052 / 0.9916 / 0.9976 | 1.0044 / 0.9894 / 1.0076 / 0.9924 | 1.0164 / 1.0146 / 1.0035 / 1.0017 | 1.0123 / 1.0077 / 0.9731 / 0.9962 |
| coverage s0 / s1 / s2 / all | 0.952 / 0.948 / 0.946 / 0.953 | 0.947 / 0.949 / 0.952 / 0.948 | 0.949 / 0.949 / 0.948 / 0.950 | 0.946 / 0.948 / 0.946 / 0.950 |
| boundary-stratum fold-rule disagreement | 7.7% | 7.9% | 13.9% | 14.6% |
| treated share in the boundary stratum | 0.235 | 0.233 | 0.673 | 0.678 |

Standardized biases -0.014 to +0.034. SE ratio range 0.973 to 1.026, coverage 0.946 to 0.953.
Oracle SE over empirical SD 0.96 to 1.01. The truth of a stratum the rules treat alike is fixed
(SD at most 0.0006); the boundary stratum's varies (SD 0.0005 bounded, 0.005 binary).

Necessity, first pilot (2,000 draws): targeted standardized bias +0.177 (s0), +0.032 (s1),
-0.073 (s2), coverage 0.943 to 0.963; untargeted bias 13.6, 8.9, -13.8 own SDs (26.3, 10.4,
-21.6 positive-arm SDs); marginal untargeted 1.9 own SDs (not declared).

Necessity re-pilot (review finding 3; fresh throwaway label 20267401, mode `necessity2` of the
pilot script, 4,000 draws, 0 errors, 140 s on 4 cores), pooled with the 2,000 to 6,000 draws:
targeted standardized bias +0.164 (s0), +0.024 (s1), -0.055 (s2); untargeted 12.76, 8.58, -12.90
own SDs. In stratum 0 the bias is 0.193 own SD in the 84% of replicates whose W2-only rule treats
everyone and 0.009 in the rest: a finite-sample bias of a stratum-blind initial fit in the
smallest stratum (about 40 rows per fold), not rule flips. 16% of replicates leave one `W2` level
untreated in some fold, and the stratum-0 truth SD is 0.021.

## Sizing

`mtp_study_tools.per_arm_replicates` on the 16 SE ratios at 4,000 draws, multiples of 400,
family-wise >= 0.95: **R = 14,800** per calibration setting, family-wise 0.9525, smallest cell
0.978; 14,400 gives 0.9497 (pinned). The largest ratio, 1.0258 (bounded stratum 0, the
treat-no-one stratum, whose E1 counterpart read 1.0058), drives it: without it the rule gives
12,000. This is the declared rule applied to the pilot at the declared size, not a size search.
Screen half-width at 4,000 draws is 0.0408 and every arm passes (largest |ratio - 1| 0.0269).

Necessity: the declared rule (multiples of 400, product of `equivalence_power` over the three
cells above 0.95 at the pooled biases and at each bias moved one pooled SE, `1/sqrt(6000)`,
toward the margin) on the pooled 6,000 draws gives **R = 3,600**: product 0.9953 at the pooled
biases and 0.966 at +1 SE; 3,200 misses (pinned). The first declaration, R = 8,000, came from
the 2,000-draw pilot at +1 SE of that pilot (0.199); the same rule on more pilot data gives the
smaller count, before any run. The review's pin is in the test:
`equivalence_power(0.199, 6_000) < 0.95`. Every control is established outside the margin
surely (`necessity_power` > 0.9999). The calibration R is unchanged: no new calibration pilot
data, so the declared rule gives the same 14,800.

## Seeds

Record seed 20263061, resampling seed 20263062 (unused by every registered study and by E1,
split-mean and learners; the named streams are distinct from every registered study's and
E1's). Rule L3 moves the two binary calibration labels to ("retry", 1): bare `binary_steep`
replicate 10,426 repeats its own replicate 5,152, and then bare `binary_steep_weighted` replicate
13,742 repeats the moved `binary_steep` replicate 4,555 (pinned); the other labels keep theirs.
Of the 78,800 sample seeds, one pair coincides inside the study: rule L3 judges a primary
scenario by its name, and primary `weighted` draws the rows-only law, so its replicate 642 is
the sample of calibration `unweighted` replicate 4,245 (fitted weighted and rows only; one draw of
2,000 and of 14,800; pinned). The diagnostic labels `binary_weak` and `binary_moderate` keep their bare seeds under rule L3
(pinned). With necessity at 3,600 draws, no sample seed equals another X11 study's (pinned; the
two cross-study W1 prefixes of the first declaration were necessity replicates 6,959 and 6,067,
now undrawn). About 78,800 against 200,000 32-bit seeds expect three or four; none occurs. The smoke record draws no declared seed of this study or any other.

## Runtime and run

Declared runtime (rule L7) as for every X11 study. Draws: primary 8,000, calibration 59,200,
necessity 3,600, diagnostic 8,000: 78,800, each one fit and its harness, and each diagnostic draw a
second, unstratified fit. Timed on a shared machine at about 0.10 core-s per bounded draw, 0.22 per
binary draw and 0.44 per diagnostic pair: about 14,700 core-s, about an hour on 4 cores; allow
three hours with the summaries and bootstraps. The pilot ran on Python 3.13.17 / numpy 2.5.4 with
another job on the machine, so timing is indicative.

```bash
python -u -m tests.canonical.learned_rule_strata.regenerate --jobs 4 --output <empty scratch>
```

Smoke after the review fixes (4 replicates, `--property-harness-check 3`, into the scratchpad):
exit 0, wall 17 s, all four primary scenarios written (64 rows, `strata-harness.csv.gz` with both
margin columns), 228 property rows over all 76 cells, `rule_rows_checked = 1,000` on every row,
0 failed fits, 0 solver warnings, the unstratified columns filled on the 24 diagnostic rows (the
unstratified truth equals the stratified marginal truth on each draw), 16 manifest modules.

## What registration must state

- Support rows over the outcome kind, `binary` and `continuous` (bounded), each with
  `weighting="fixed"` rows.
- On the binary rows, the limits text of the review's D1 ruling verbatim, its bracketed numbers
  quoted through `claims.py` from the `weak_margin_diagnostic` artifact and the margin columns,
  not from the pilot; the page links F27 and the learned-rule boundary study's evidence page, and
  the F27 roadmap row names the diagnostic as a second measurement of `weak_blip` (no new owner
  row: the diagnostic has no verdict).
- On every E2 row: the target is data-adaptive (the boundary stratum's value varies with the
  learned rules; a stratum the rules treat alike has a fixed target); intervals are pointwise
  (`simultaneous=False`), and the band and `repeats > 1`, shipped experimental for this
  composition, are not measured; the rule boundary was never placed in the smallest stratum.
- The two construction controls are counted separately; the targeting control is described as
  stratum-blind and its truth as refit with its own learner.
- Review findings 5 and 6 (`clause-bindings.csv` rows, `index.md` row 27, the roadmap F27 and X11
  (m) updates, and closing D2 in the registering change) are registration items.

## Deviations and notes

- **D1** the binary blip, above.
- **D2** `learned_rule_run.declared_sample_seeds()` does not yet include this study, because
  `tests/canonical/learned_rule_run.py` is an E1 file frozen while E1 runs. The design test
  checks this study's seeds against that union and the smoke record against both. Adding the
  study there (and to `test_learned_rule_study_harness`'s count) must land in the change that
  registers E2, not after it (review finding 6); it is result-neutral for every study.
- **D3** omitted: an E1-style sparse-event diagnostic (the binary stratum-arms the rule reads are
  not sparse), a V = 10 cell, a band or `repeats > 1` cell, and a share-dropped control on a
  binary label (cannot fail). The weak-margin diagnostic cell the first declaration omitted is
  now `weak_margin_diagnostic` (review finding 1): the pilot rows were not an artifact, and F27's
  boundary study measures the unstratified fit at n = 2,000, not this composition.
- The harness artifact is `strata-harness.csv.gz`, keyed by scenario, replicate and estimand,
  not RM30's `harness.csv.gz`, whose claims read one oracle SE per scenario and would average
  four parameters.
- No comparator: none reports a fold-averaged stratified learned-rule value.

## Design review disposition

| finding | disposition |
| --- | --- |
| D1 ruling | legitimate on its conditions; D1 reworded as ruled (finding 4), conditions met by finding 1 and the registration section |
| 1 weak-margin diagnostic | done: `weak_margin_diagnostic`, `binary_weak` (E1's draw) and `binary_moderate`, 4,000 draws each with the paired unstratified fit, role `diagnostic`, no verdict |
| 2 margin measures | done: `boundary_disagreement` and `boundary_treated_share` on property rows and `strata-harness.csv.gz` |
| 3 necessity re-pilot | done: 4,000 draws (label 20267401) pooled to 6,000; the declared rule gives R = 3,600 (was 8,000); weak pin replaced by `equivalence_power(0.199, 6_000) < 0.95`; the varying-target sentence added |
| 4 D1 wording | done here, in the law module docstring and `BINARY_SLOPE` comment, and in the README |
| 5 support rows and claims | registration item |
| 6 D2 before registration | registration item; D2 reworded |
| 7 red-cell route | declared (Families and controls; README) |
| 8 smallest stratum | stated (D1; registration section; README) |
