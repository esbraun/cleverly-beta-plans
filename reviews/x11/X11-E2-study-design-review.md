# X11 PR E2 study design review: `learned-rule-strata`

Reviewed: `X11-E2-study-design.md` against `X11-plan.md` rev 2.1 sections 2.5 and 3, the E2
implementation review ("Study design inputs"), and the E1 study design review as precedent. Code:
worktree `/home/user/x11-pr-e2`, branch `x11-pr-e2` at a3d9b55 (declaration) on 9b95076 and
b47dcdd: `tests/studies/_learned_rule_strata_law.py`, `learned_rule_strata.py`,
`learned_rule_strata_properties.py`, `tests/canonical/learned_rule_strata/`, and the design and
harness tests. E1's `_fold_evaluated_strata_law.py` and RM30's `_learned_rule_law.py` are read,
not edited (checked: a3d9b55 touches neither). Rules: `CLAUDE.md`, `method-benchmarking.md` (red
cells, "never game a test"), `testing-strategy.md`, roadmap F27 and the
`learned-rule-cvtmle-boundary` artifacts. Reviewer: Opus, 2026-10-31.

No study was run. I ran the design and harness tests (77 passed), recomputed every pilot table
from the pilot's parquet rows (`scratchpad/e2pilot2/`, `scratchpad/e2pilot3/`; the record's
numbers reproduce to the last digit), reproduced the sizing and the necessity power, checked the
noise-control power, and ran one throwaway review pilot (label 20267331, read by no declared
stream) to test the record's claim that the weak-margin shortfall is not the stratum
construction. Its script and rows are in the session scratchpad under `e2review/`. The worktree
is unmodified.

## Verdict: APPROVE WITH CHANGES

**D1 is a legitimate pre-run choice of law, not gaming, on two conditions**: the weak-margin
regime it leaves must be published as a measured artifact of this study (finding 1), and the
registration limits must carry the text in the D1 ruling below. Findings 1 and 2 change what
the run writes, so they land before the run. Finding 3 is a re-pilot of the necessity cell
before the run (cheap). Findings 4 to 8 are record wording, registration items or nits.

## D1 ruling

The question is whether moving the binary blip from E1's `0.1 - 0.3 W1` through
`-0.6 + 1.5 W1` to `-1.2 + 3.0 W1` is "weakening the law" (`method-benchmarking.md`, Red cells).
My ruling is that it is a choice of law inside the method's stated conditions, made before any
registered run and fully disclosed, for these reasons.

1. **E1's binary blip is a weak-blip law across the whole support, not a boundary effect.**
   `|0.1 - 0.3 W1| <= 0.4` on `W1 in [-1, 1]`, against RM30's published-red `weak_blip`
   (`|0.15 W1| <= 0.15`, n = 2,000, coverage 0.895, SE ratio 0.83 in
   `learned_rule_cvtmle_boundary/summary.csv`). At n = 1,000 the fold rules flip whole strata:
   the truth SD is 0.018 in stratum 0 (0.0000 at the declared law), and *every* cell, not only
   the boundary stratum, reads SE ratio 0.88 to 0.97. A gated positive at that law would be a
   cell the project already knows to be red at a larger n (F27 owns it). Declaring it gated would
   test F27's known limit again, not E2's construction.

2. **The declared binary law is still the harder of the study's two rule-learning regimes.** What
   sets the rule noise is the blip slope relative to the outcome noise. The bounded law has slope
   1.5 with a thirteenth of the Bernoulli residual variance, an effective slope of about
   `1.5 x sqrt(13) = 5.4` on the binary scale. The declared binary slope is 3.0. The fold-rule
   disagreement in the boundary stratum confirms the order: 7.7% / 7.9% bounded (E1's law,
   unmoved), 13.9% / 14.6% at the declared binary blip, 25.5% / 26.3% at slope 1.5 and 44.8% /
   44.9% at E1's. So D1 does not make the binary cells easier than cells the design already
   held fixed; it puts them between the bounded law and the weak regime.

3. **The shortfall is the rule-learning term, which the method's own theory omits only once the
   rules settle.** The oracle SE at each replicate's own fold rules reads the same deficit as the
   reported SE (oracle over empirical SD 0.867 to 0.957 at E1's blip, against 0.96 to 1.01 at
   the declared one), so the reported curve is the right curve at the learned rules. The missing
   variance is the cross-fold dependence between `d_u` and fold `v`'s validation rows, a
   second-order term under C3 with a margin (van der Laan and Luedtke 2015, Theorem 6). My review
   pilot (below) shows that the *unstratified* learned-rule fit on the same draws has the same
   marginal shortfall, so the deficit is not the stratum construction E2 adds.

4. **It is pre-run, moves no margin, band, n, V or replicate count, and every superseded reading
   is in the record.** The bounded settings, the controls and the sizing rule are unchanged.

What would make D1 gaming is a registration that licenses binary learned-rule strata fits with
no statement of the margin, or one whose disclosure rests on pilot numbers that no artifact
holds. The intermediate blip is the sharpest point: under the declared rule its weighted boundary
cell (pilot SE ratio 0.936) fails the per-arm screen (|ratio - 1| = 0.064 against the half-width
0.041) and would pass at R = 14,800 with probability 0.23; the unweighted one (0.954) with 0.72.
So the record must say plainly that slope 1.5 on the binary outcome would have been predicted
red in the boundary stratum, not only that it "still read" lower ratios. Finding 1 turns the
superseded laws into a published diagnostic, which is the route RM30 took (gated
`non_exceptional`, reporting `weak_blip`).

### Limits text registration must carry

On the binary support row and the binary weighted row (the numbers in brackets are quoted through
`claims.py` from the finding-1 diagnostic artifact, not from the pilot):

> Measured at n = 1,000 with 5 folds and three strata whose smallest share is 0.2, on laws whose
> blip has a nonzero slope at the rule boundary: 1.5 on a bounded outcome and 3.0 on the logit
> scale on a binary outcome. The boundary fell in a stratum of share 0.35 (bounded) or 0.45
> (binary), and the five fold rules disagreed on about [8%] and [14%] of that stratum's rows.
> With a weaker margin the fold rules disagree on more of the sample, the target moves with
> them, and the interval under-covers because the variance of learning the rule is not yet
> negligible. At the binary blip `0.1 - 0.3 W1` the study's diagnostic cell reads coverage
> [0.91 to 0.93] in every stratum and marginally, with the fold rules disagreeing on [45%] of the
> boundary stratum. At `-0.6 + 1.5 W1` the boundary stratum reads an SE ratio of [0.94 to 0.95]
> while the other strata are calibrated. The unstratified learned-rule fit under-covers alike on
> the same draws, so this is the finite-sample weak-margin limit of the learned-rule value
> (roadmap F27, the `weak_blip` row of the learned-rule boundary study), not of the stratified
> construction.

On every E2 row:

> The target is data-adaptive: the boundary stratum's value varies with the learned rules, and a
> stratum the rules treat alike has a fixed target. Intervals are pointwise
> (`simultaneous=False`); the band and `repeats > 1` are not measured. The rule boundary was
> never placed in the smallest stratum.

The page links F27 and the boundary study's method-evidence page. The F27 roadmap row should name
this study's diagnostic cell as a second measurement of the `weak_blip` row (no new owner row:
the diagnostic has no verdict, so nothing is red).

## What I checked and found correct

**Truth (rule L4).** `fold_rule` refits each fold's outcome learner through the package's
`fit_on_rows` on `(A, W1, W2, S)` with the fit's weights, scaled outcome and task
(`regression` on the proportion, `classification` on the binary outcome), and reads the rule from
the clipped mean, which is the right reading on a proportion (RM30's class-label reading would
learn another rule; the harness mutation test stops on it). The harness requires the refit rule
on every validation row and the stored fold rule on every row, which is stronger than L4. The
grid carries the stratum's own value of `S` (raw values 0, 1, 2 are the learner's covariate, so
E1's first-appearance code ordering does not enter), and the right end-point exclusion is argued
and tested. The stratum truth is the fold mean, the marginal is the share mixture with population
shares (W2 independent of S, so the weight leaves the shares unchanged). The quadrature error at a
rule jump (2e-5) is about 0.002 of the smallest estimate SD. The oracle SE formula is right for
the fold-average target. Both implementation-review inputs (refit on a design that includes `S`;
the necessity truth refit with its own learner) are met.

**Controls fail and are powered.** At the pilot: `unnormalised_curve_control` 0.185 to 0.453
(fails by construction, correctly described); `share_dropped_control` 0.779 / 0.769, whose 99%
upper end at 14,800 is about 0.80, far below 0.93; the binary share-term ratios 0.983 / 0.982 are
pinned above 0.93, so omitting that control there is right. Shrunken SE (0.70) reads about 0.70.
The noise control (one bound unit) reads 0.703 to 0.722 in all 16 cells, because the empirical SD
is 0.99 to 1.04 times the bound everywhere. Targeting necessity: untargeted biases 8.9 to 13.8
own SDs (10.4 to 26.3 positive-arm SDs) against the 0.25 margin.

**Sizing.** `per_arm_replicates` on the 16 pilot ratios at 4,000 draws gives 14,800 (family-wise
0.9525, smallest cell 0.978), and 14,400 misses. The pilot is at the declared n = 1,000 and V = 5,
every arm passes the per-arm screen (largest |ratio - 1| 0.026 against 0.041), and the 1.0258
that drives R belongs to the bounded stratum 0, which D1 did not touch. This is the declared rule
on the pilot of the declared law, not a size search.

**PROPERTY_RULES** equals E1's: the shared calibration rule without an efficiency band and the
necessity rules. The two construction controls are in `SE_CONTROL_SIDES` (E1), and the design
test checks that every family has a rule.

**No double claim on E1.** E2 has its own record seeds and streams, reads E1's law module
without edits, and reports only `ey_learned_rule[learned rule]` parameters. In a stratum the
limit rule treats alike the target equals an E1 arm mean, but on other draws, a different fit
path and a different estimand name, so no E1 cell is reused or re-licensed.

**Seeds.** The record seeds are unused, the named streams distinct, rule L3's two binary retries
are pinned. The one in-study coincidence (primary `weighted` 642 = calibration `unweighted`
4,245, a 32-bit chance coincidence that L3 misses because it judges a primary scenario by name)
costs one shared sample in 2,000 and 14,800 and no joint verdict; acceptable. The two cross-study
W1 prefixes match E1's precedent.

**Runtime.** 75,200 draws at 0.10 / 0.22 core-s is 11,550 core-s; "under an hour on 4 cores,
allow three" is sane. Findings 1 and 3 add about 2,000 to 3,000 core-s.

**Pilot health.** 0 fit failures, 0 DataErrors, 0 harness mismatches, 0 solver warnings in 34,000
draws; standardized biases within ±0.034 in every calibration cell; errors symmetric (low and
high misses 0.019 to 0.032 at the declared laws).

## Review pilot (label 20267331)

2,000 draws of E1's binary rows-only law at E1's blip `0.1 - 0.3 W1`, n = 1,000, V = 5
(`e2review/pair.py`, rows in `e2review/pair_binary_unweighted_2000.parquet`). Each draw fits
the declared stratified learned-rule fit and the same estimator without `strata=` on the same
sample and fold seed (folds identical in every draw), and runs the E2 harness on both. Both fits
learn the same fold rules, so their marginal truths are equal in every draw. 0 errors.

| fit | parameter | SE ratio | coverage | standardized bias |
| --- | --- | --- | --- | --- |
| stratified (E2) | marginal | 0.893 | 0.920 | +0.020 |
| unstratified learned rule | marginal | 0.892 | 0.916 | +0.019 |
| stratified (E2) | boundary stratum `S = 2` | 0.888 | 0.919 | |

The stratified marginal SE is 1.005 times the unstratified one on average, and the point
estimates differ by at most 0.0097. So the shortfall at E1's blip belongs to the learned-rule
value at a weak margin, which the unstratified fit shows alike. The stratified construction adds
none of it. This is the evidence for point 3 of the D1 ruling and for the last sentence of the
limits text, and finding 1 asks the study to write it as an artifact.

## Findings

### 1. MAJOR, before the run: publish the weak-margin regime as a diagnostic cell of this study

- **Location:** properties module, record D3 ("a weak-margin diagnostic cell" omitted), README.
- **Problem:** the limits text needs measured numbers for the margin it discloses, and the
  project rule is that documentation quotes measured values through `claims.py` from artifacts.
  The pilot rows are not an artifact, and F27's boundary study measures the unstratified fit at
  n = 2,000, not this composition. D3's reason for omitting the cell ("the pilot rows are its
  evidence; F27's boundary study owns the regime") does not hold for either half.
- **Fix:** add a `weak_margin_diagnostic` family on E1's precedent (`sparse_event_diagnostic`,
  role `diagnostic`, no margin read, no verdict, `passed` written true):
  1. `binary_weak`: E1's binary rows-only law with the blip `0.1 - 0.3 W1`, drawn through E1's
     `draw("binary_unweighted", ...)`, 4,000 draws, four parameter cells.
  2. Recommended: `binary_moderate`, the blip `-0.6 + 1.5 W1`, 4,000 draws. This is the cell
     that shows the boundary stratum leaving calibration while the others hold, and it is the
     bounded law's slope, so the page can say why the outcome kind matters.
  3. Each row carries the boundary-stratum fold-rule disagreement and the oracle SE, and each
     draw also fits the unstratified learned-rule estimator on the same sample and folds (the
     review pilot's `pair.py` pattern: `strata=None`, same learner, same fold seed) and writes its
     marginal estimate, SE and truth, so the page can state that the shortfall is shared.
  4. Name the stream labels so that rule L3 judges them, pin their seeds against the union, and
     add the family to the cell count, the lost-fit cost and `PROPERTY_RULES` (a diagnostic
     reporter, as E1 declares).
  Cost: about 8,000 draws x 0.45 core-s with the paired fit, roughly 1 core-hour, 15 minutes on
  4 cores. Rewrite D3 and the README "why this binary blip" row to point at the cell.

### 2. MINOR, before the run: write the margin measures into the declared rows

- **Location:** `_learned_rule_strata_law.HARNESS_COLUMNS` (RM30's three columns),
  `primary_rows`, `_harness_columns`.
- **Problem:** the limits text describes the measured margin by the fold-rule disagreement
  (8% and 14%) and the record by the treated share of the boundary stratum. Neither is a column,
  so after the run no artifact holds them, and they cannot be added without a rerun.
- **Fix:** add `boundary_disagreement` (share of the boundary stratum's rows on which the five
  stored fold rules disagree, as the pilot script computes it) and `boundary_treated_share` to
  the primary and property rows of this study (an E2-local column tuple, not RM30's), and to
  `strata-harness.csv.gz`. Descriptive only.

### 3. MINOR, before the run: the necessity cell sits closer to its margin than the record says

- **Location:** record "Sizing" (necessity), `test_the_necessity_count_covers_the_pilots_largest_bias`.
- **Problem:** the targeted stratum-0 bias is 0.177 own SD against the 0.25 equivalence margin,
  from 2,000 draws (pilot SE 0.022). At R = 8,000 the power is 0.977 at +1 pilot SE (0.199) but
  0.47 at +2 SE (0.222). I split the pilot by the fit's treated share: the bias is 0.20 SD in the
  85% of replicates whose W2-only rule treats everyone, so it is a finite-sample bias of a
  stratum-blind initial fit in the smallest stratum (about 40 rows per fold), not rule flips.
  It is larger than E1's static 0.125. The test also pins `equivalence_power(0.177, 6_000) < 0.9995`,
  which does not check the record's "6,000 would give 0.915" claim.
- **Fix:** run 4,000 more necessity draws under a fresh throwaway label (about 400 core-s),
  pool them with the 2,000, and re-apply the same rule (product above 0.95 at the pooled biases
  and at +1 pooled SE). Pin the result. This is the declared rule on more pilot data, before any
  run, as in the E1 review's finding 2. Change the weak pin to
  `equivalence_power(0.199, 6_000) < 0.95`. Add one sentence to the record: about 15% of
  replicates learn a rule that leaves one `W2` level untreated in some fold, so the necessity
  target also varies by replication (truth SD 0.019 in stratum 0).

### 4. MINOR, record wording: state D1 as ruled above

- **Location:** record D1, `_learned_rule_strata_law` module docstring and `BINARY_SLOPE`
  comment, README.
- **Fix:** (a) say that E1's binary blip is weak across the whole support (`|b| <= 0.4`) and
  that every cell under-covers for that reason, not only the boundary stratum. (b) Give the
  effective-margin comparison (bounded about 5.4 against binary 3.0, disagreement 8% against
  14%): the declared binary law is still the harder regime. (c) Say that the intermediate blip
  would have failed the per-arm screen in the weighted boundary cell and passed with
  probability 0.23 at the declared R. (d) The docstring's "The stratum construction is not what
  it measures" should cite the oracle-SE reading and this review's paired unstratified fit. (e)
  The docstring sentence "The binary outcome's larger residual variance needs the steeper blip
  for the same rule noise" overstates: the declared binary law has more rule noise than the
  bounded one. Say "for rule noise of the same order".

### 5. MINOR, before registration: support rows and claims

- Register `rows_over` the outcome (`binary` to `BINARY`, `continuous` to `BOUNDED`), each with a
  `weighting="fixed"` row, as the record says. Carry the limits text of the D1 ruling. Report the
  two construction controls apart from the derived controls in any passing count, and describe
  the necessity cell as stratum-blind with its truth refit with its own learner (the record and
  README already say so). Add the `clause-bindings.csv` rows for the controls, `index.md` row
  27, and the roadmap F27 and X11 (m) updates.

### 6. NIT: D2 must be closed before registration, not after

- `learned_rule_run.declared_sample_seeds()` does not list this study (E1's file is frozen).
  After E1's run, add the study there and to `test_learned_rule_study_harness`'s count in the same
  change that registers E2, so a later X11 smoke cannot draw an E2 seed. Put it on the
  registration checklist.

### 7. NIT: the binary steep weighted boundary cell is the tightest positive

- `binary_steep_weighted_s2` reads 0.9731 at 4,000 draws (pass probability about 0.98 at
  14,800). If it is red after the run, the diagnosis route is already laid out by D1: it is the
  cell with the most rule disagreement. Declare now that a red there is diagnosed against the
  finding-1 diagnostic and the oracle SE before it is routed, and that the law is not moved
  again after a verdict.

### 8. NIT: the boundary never falls in the smallest stratum

- Both laws put the boundary in a stratum of share 0.35 or 0.45. That is a fair design choice;
  it is a limit, which the D1 text above states. No cell is needed.

## Plan items

| item | status |
| --- | --- |
| learned rule with 3 strata, one rule per fold, read stratum by stratum | present |
| law family of `_learned_rule_law.py` with per-replication refit truth (L4) | yes, through E1's law; refit on a design with `S` |
| untargeted stratum plug-in with `drop_w1_learner()` | present, stratum-blind, truth refit with its learner; re-size (finding 3) |
| stratum curve without `1/P_{n,v}(S=s)` | present, fails by construction |
| global-share mutation as a unit witness only | yes |
| marginal curve without the share term | present on the bounded outcome; omitted on binary, pinned |
| sized by the per-arm rule from pilots at declared size | yes, R = 14,800 reproduced |
| primary n >= 1,000 | n = 1,000 |
| distinct seed streams, rule L3 | present, pinned; D2 open (finding 6) |
| separate study or a cell of E1's | separate, correctly: E1 is frozen and running |
| Opus design review before the run | this review |
