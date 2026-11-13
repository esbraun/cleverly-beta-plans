# Fix-6 plan: DR-TMLE bias when only one nuisance is correct

Rev 2.1, 2026-11-12: rev 1.1 (the coordinator's scope addition: D6, unit M) remediated for the plan
review in `plan-review.md` (findings 1-11), then for its second pass (findings R1-R5). cleverly-tmle base `1136744` (main). Plans base `83d5664`.

Owners: `RM18-one-sided-bias` (three cells) and `X8-drtmle-one-sided-bias` (four cells), fix
order 5 in `docs/roadmap.md:51`. TRACKER row 50 asks for a planning call first: should these
cells measure the shipped `reduced_crossfit="foldwise"` default instead of the pooled R parity
construction they fit?

## The planning call

**Decision D1. The seven owner cells are not re-declared. They stay published, with their
verdicts, as the standing record of the pooled construction. Fix-6 measures the shipped default
directly, in a new registered study, and closes each owner on that default's reading.**

Reasons, on the merits:

1. **A cell's verdict is a fact about the construction it fits.** All seven cells fit
   `reduced_crossfit="pooled"` (`tests/studies/canonical_drtmle.py:164-165`, `:381`;
   `canonical_multi_arm_drtmle.py:150`, `:269`; `canonical_stratified_drtmle.py:198`). Pointing
   them at the foldwise construction would replace a red reading of one estimator with a reading
   of another under the same cell name. That is relabelling under the red-cell rule
   (`guide/studies.md`, "Red cells"), and it would delete the only one-correct record of an
   option that still ships: `reduced_crossfit="pooled"` is the R `drtmle` `cvFolds` construction,
   and support rows `D01` to `D03` key on it (`src/cleverly/_support_rows.py:59-90`, `:1709-1749`).
2. **The canonical studies tie their property cells to their comparator configuration.** The
   RM18 readings (`tests/diagnostics/rm18_one_sided_bias/`: `shared`, `mixed`) and the X8
   package-versus-R comparison (`tests/diagnostics/x8_drtmle_treatment_correct/`) pair the pooled
   rows with R `drtmle` rows. A foldwise property cell has no R counterpart, so those
   attributions would lose their subject.
3. **The default's answer is mostly already registered, draw-paired, and gated.** The
   `drtmle-foldwise` study (X83, `tests/canonical/drtmle_foldwise/`) fits the default on the same
   laws: binary `treatment_correct` ATE 0.072 SD and `outcome_correct` 0.037 SD at n = 3,000
   (R = 6,000, coverage 0.948 and 0.947, `performance-tests.csv`); the leak pair's foldwise row
   0.156 SD at n = 1,000 (R = 4,400; pooled 0.400 SD on the same draws); the multi-arm
   `treatment_correct` cell 0.060 SD at n = 2,000 (R = 3,600, its first 600 replications are the
   RM18 multi-arm cell's draws). Every one passes the 0.25 SD margin. Re-running the canonical
   cells on foldwise would mostly duplicate that study. What it does not cover is listed in D3
   and D4, and only those gaps get new runs, with D6's support coverage.

The call does not make the pooled reds harmless. They describe an option a user can still
choose, so its docs and support rows keep the limit (the `LEAK` line, `_support_rows.py:1697`).

**D2. `RM18-one-sided-bias` closes as corrected on the default**, once the D3 binary cells pass.
The fix-tier rule prefers "a correction that improves the interval users get, with its own
registered study" (TRACKER, "Fixes first"). That correction is the foldwise construction (X83),
the default since #492, measured by `drtmle-foldwise`. The owner row stays in the Red-cell owners
table, because its three cells stay red, rewritten as a standing record of the pooled option with
the acceptance reading. It leaves fix order 5.

Context the closure rests on (review finding 4): `canonical-drtmle`'s own pooled contraction
ladder already reads the RM18 binary bias contracting, `rate_treatment_correct` slope -1.32
(99% interval -1.76 to -1.02) and `rate_outcome_correct` -0.92 (-1.53 to -0.48)
(`tests/canonical/drtmle/properties.csv`). Its rung `double_robust_contraction/treatment_correct_n1500`
is the same pooled effect at the same size; it is owned by `RM18-boundary`
(`tests/studies/evidence/red_cells.py:376-380`), stays there, and `D01`'s limit text names it.

**Why the standing record is not an unfixed defect** (red-cell rule, "An unfixed defect never ends
as an owner row"). The pooled bias is the fold leak of the R `drtmle` `cvFolds` construction: fold
`k`'s rows reach fold `k`'s reduced regressions through the other folds' designs. It is a property
of that published construction, shared with R on the binary law (RM18 reading `shared`), measured
by X83's leak control (0.400 against 0.156 SD on the same draws), contracting on its own ladder,
and removed by the default. The pooled construction ships only as an opt-in for R parity. So the
reds record a documented limit of an option, not a defect of the estimator users get.

The new `RM18-one-sided-bias` acceptance text, verbatim, to be written into the declaration and
then into the roadmap's owner row: "Standing record of `reduced_crossfit=\"pooled\"`, the R
`drtmle` `cvFolds` construction. Corrected on the default: the foldwise reduced regressions (X83)
pass on the binary law for `treatment_correct` at n = 1,000 and for both regimes at n = 3,000
(`drtmle-foldwise`), and on the multi-arm law at n = 2,000 on this cell's draws
(`drtmle-foldwise`). The owner closes when both cells of `drtmle-foldwise-n1500`, the default on
the binary cells' own draws at n = 1,500, pass; a red cell there is a defect suspect and the owner
does not close. The three cells keep their verdicts." The disposition moves the owner
from `FLAGGED_EXPERIMENTAL` to `LIMIT_OWNERS` (`tests/studies/evidence/support_dispositions.py:52-84`):
`D01` and `D02` keep `supported with a stated limit`, the limit being the measured leak.

**D3. The binary gap: the default at the red cells' own size.** The RM18 binary cells run at
n = 1,500 (`tests/studies/drtmle_properties.py:156-168`); the default is measured at 1,000 and
3,000 only. The bracket is strong for `treatment_correct` (0.156 at 1,000, 0.072 at 3,000) but
`outcome_correct` has no default row below 3,000. The cheapest exact answer is to refit the
default on the red cells' registered draws at n = 1,500, paired, which also gives the
pooled-minus-foldwise displacement at that size. About 1 CPU-hour.

**D4. `X8-drtmle-one-sided-bias` is not a pooled artefact, and the default carries it.** The
X83 sizing pilot (`pilot_b.csv`, 200 replications, one draw fitted both ways,
`tests/studies/drtmle_foldwise_properties.py:330-339`) read the default's stratified
`treatment_correct` rows at 0.29 (marginal), 0.04 (`v0`, about 1,000 rows), 0.30 (`v1`, about
600) and 0.18 SD (`v2`, about 400), against pooled 0.58, 0.29, 0.42 and 0.33. Foldwise roughly
halves the bias and leaves the marginal and `v1` outside the margin. The pilot's Monte Carlo SE is
about 0.07 SD, so the reading is not established. This is the live part of Fix-6, and §2 says
what it can be.

The roadmap's current `X8` acceptance ("a re-declared cell, with its law or size declared before
its run, passes, or ... `RM18-one-sided-bias` closes with a correction that also covers the
stratified fit") is replaced, before any run (review finding 5), by this text, written verbatim
into unit S's declaration and, after the run, into the roadmap: "The four cells fit
`reduced_crossfit=\"pooled\"` and keep their verdicts. The owner closes as a finite-sample limit of the default when, in
`stratified-drtmle-foldwise`, the 99% slope interval of log |bias| on log n has its upper
end below -1/2 for the marginal ATE and for `v1` (each read whatever its realised half-width; a
half-width above 0.25 for either reads `not resolved`, and the owner does not close), the
`both_wrong` control fails to contract,
and no rung's SE-ratio or coverage row is a defect suspect under the finite-sample rule. Otherwise
the red is a defect suspect and is diagnosed, and this owner does not close." `X8` stays in
`FLAGGED_EXPERIMENTAL` until then, and moves to `LIMIT_OWNERS` only if that acceptance holds.

**D6. Support rows for the multi-arm and stratified defaults, in this row.** A default
cross-fitted multi-arm or stratified `DRTMLE` fit reads `experimental` today, while the same fit
with `reduced_crossfit="pooled"` reads `supported` (checked at `1136744` on a 900-row toy fit:
binary `supported` both ways; three arms and three strata `experimental` foldwise, `supported`
pooled). X83 added a support row only for the binary default (`D11`,
`_support_rows.py:1880-1889`). The coordinator ruled on 2026-11-12 that Fix-6 owns this (fix
within the row; TRACKER fix table records it as found by and owned by Fix-6). So the new study
adds the truth and coverage rows a support row needs, on the multi-arm law (unit M) and the
stratified law (unit S's primary phase), and two support rows `D12` (three arms, stacked,
foldwise) and `D13` (strata, stacked, foldwise) ship with whatever reading the evidence earns:
their cells, and limit lines for any red row. `D12` also states that no foldwise multi-arm
`outcome_correct` cell exists.

**D5. No change to the stratified marginal's reduction.** The candidate correction is to target
the stratified fit's marginal ATE with full-sample reduced regressions on `g_n` alone, which cuts
its second-order term by about the number of strata (§2.3). It is rejected on theory: on a law
whose stratum shifts the intercepts, `(g_0, V)` and not `g_0` alone indexes the residual, so the
`g_n`-only reduction is non-H1 and adds the first-order linear remainder `R_3`
(`guide/linear-remainder-audit.md`, DR-TMLE row) to remove a second-order term. The current
`(g_n, V)` reduction (`src/cleverly/estimators/reduced.py:946-1003`) stays.

## 0. Sources read

| source | locator | gives |
| --- | --- | --- |
| Benkeser, Carone, van der Laan and Gilbert (2017), *Biometrika* 104(4), 863-880 | Theorem 1 and its remainder terms, as transcribed in `docs/technical-reference/dr-tmle/theorem.md:340-381` (read there, at `1136744`) | the DR-TMLE remainder: `R_{Q,n}, R_{g,n} = o_P(n^-1/2)` products plus `R_3`, `R̃_5`, linear in one nuisance's error unless H1 or H2 holds |
| `guide/linear-remainder-audit.md` | DR-TMLE complete-outcome row; "detecting cell" table | the H1 reading of the `drtmle` and `drtmle_stratified` laws (symmetry, per stratum), and why a `g_n`-only reduction across strata is not H1 |
| `tests/studies/drtmle_properties.py:28-60` | the contraction-ladder rationale | the log-bias-on-log-n test: slope near -1 for a second-order remainder, -1/2 for a first-order term, 0 for inconsistency |
| X83 plan and reviews, plans archive (`archive/INDEX.md`, X83 line) | sections 7.3-7.4 | the foldwise slab construction, the leak control, and the RM18 re-read the pairing serves |

No new external source is needed: the row asks no new theorem. The correction D5 rejects would
need none either; it is rejected on the existing theory.

## 1. Scope

**Ships.** (a) Four registered study records of the foldwise default (§5): the binary paper law
at n = 1,500 on the RM18 cells' draws (D3), the multi-arm primary (D6), the stratified primary
(D6), and the stratified paper law's `treatment_correct` regime on a size ladder (D4). (b) The owner rewrites: `RM18`
corrected on the default (D2), `X8` read on the default's ladder. (c) Docs that say which
construction each one-correct cell measures, on the evidence pages, the validation grid, the
roadmap and the support-row limits.

**Refused.** Nothing new is refused.

**Also ships (D6).** Support rows `D12` and `D13` for the default cross-fitted multi-arm and
stratified `DRTMLE`, from unit M and unit S's primary phase.

**Out of scope.** The pooled option's support rows `D01` to `D03` keep their keys; only their
limit text changes.

## 2. Theory

### 2.1 Estimand and estimator

The ATE `psi = E[Qbar_0(1, W) - Qbar_0(0, W)]` and, with baseline strata `V`, each
`psi_v = E[... | V = v]` and the marginal as the mixture `sum_v P_n(V = v) psi_v,n`
(`src/cleverly/estimators/_strata.py:1-10`). The estimator is the cross-fitted `DRTMLE` with the
univariate reduction, guard `("Q", "g")` and foldwise reduced regressions. With strata, every
reduced regression is fitted inside each stratum and conditions on `(g_n(W), V)`
(`reduced.py:946-1003`).

### 2.2 Remainder, and the linear-remainder verdict

Theorem 1: `psi_n - psi = P_n D* + R_{Q,n} + R_{g,n} + R_{3,n} + R̃_{5,n} + o_P(n^-1/2)`. `R_3`
(Q wrong) conditions the reduced outcome regression on `(g_n, g_0)`; `R̃_5` (g wrong) conditions
the reduced mechanism on `(Qbar_n, Qbar_0)`. **The remainder has the linear-remainder form**,
in both one-wrong branches. Intervals already ship under status `influence_curve`, and this row
changes neither the estimator nor its status. The binary paper law is H1 in both branches by
symmetry (`tests/unit/test_drtmle_h1_symmetry.py`) and the stratified law is H1 per stratum.
On those laws `R_3` and `R̃_5` vanish, and a one-correct cell measures only second-order terms.
**A red one-correct cell on them is therefore either a second-order term that has not decayed, or
an estimator defect.** The multi-arm law is not H1 (`guide/linear-remainder-audit.md:91`), so the
multi-arm RM18 cell closes on its empirical pass alone, and no theory claim is made for it.

What the ladder can and cannot read (review finding 6b). Under a regular `g_n`, a first-order
linear term such as `R_3` is mean-zero to first order: it shows as SE miscalibration, not as a
bias of slope -1/2. So the slope reads the bias rate only, and detection of a first-order term
rests on each rung's SE-ratio and coverage rows. X83 and `drtmle-one-wrong` own the non-H1
witnesses, and this row adds none.

### 2.3 Why the stratified marginal shows the bias most

The marginal is the mixture `sum_v p_v psi_v,n`, so its bias is `sum_v p_v b_v`. With equal
per-stratum spread, its standardized bias is the identity `z_marg ~ sum_v sqrt(p_v) z_v`, which
gives 0.27 from the pilot's stratum rows against 0.29 observed. This is mixture arithmetic and
holds whatever the rate; it explains why the marginal reads worst, and it is not evidence that the
term is second-order. If the stratum terms are second-order, `b_v ~ c_v / n_v` with
`n_v = p_v n`, the marginal's term is about K times the unstratified fit's `c / n` while its SD is
of the unstratified order, which is why stratifying costs a factor of about `sqrt(K)` in
standardized bias. Only the ladder can say whether the terms are second-order.

D5 records the alternative and why it is refused. A second alternative, one reduced regression
pooled over strata with `V` as an additive covariate, is a reduced-learner choice the user already
controls; a per-stratum linear reduction already equals a fully interacted pooled one, so pooling
gains nothing unless it drops interactions, which breaks H1 when the stratum changes the
residual's shape. It is not shipped either.

### 2.4 What the readings mean

| unit | reading | meaning | owner outcome |
| --- | --- | --- | --- |
| binary n = 1,500 | both cells pass | the default removes the RM18 bias at the red cells' own size | `RM18` closes as corrected (D2) |
| binary n = 1,500 | a cell is red | the default carries the bias at 1,500 | defect suspect: diagnose (gated reading, §5) |
| stratified ladder, marginal ATE and `v1` (always read) | 99% slope interval upper end below -1/2 (an interval faster than -1 counts), half-width at most 0.25 | consistent with second order | with the control failing to contract and calibration rows clean: the `X8` acceptance above holds |
| same rows | half-width above 0.25, or interval contains -1/2 with upper end below 0 | contracting or unresolved, rate not resolved | not shown: defect suspect, diagnose (paired arms on fresh seeds) before any owner text |
| same rows | upper end at or above 0 | not shown to contract | defect suspect, diagnose |
| `v0`, `v2` | slope published at the width it reaches | not read | read on coverage and SE ratio only, by the finite-sample rule |
| any rung, any row | SE-ratio or coverage row red outside the finite-sample rule | possible first-order term | defect suspect, diagnose |
| stratified primary (gated) | a red calibration row inside the finite-sample rule | finite-sample | `reporting` with an owner: `ey[1][V=2]` to `X8-drtmle-small-stratum` (Fix-3's), any other to a new owner named in the declaration |

## 3. Code

No library code changes. Everything is in `tests/`, `docs/` and `src/cleverly/_support_rows.py`
limit text.

- **New study modules**, one per record (§5): `tests/studies/drtmle_foldwise_n1500.py`,
  `tests/studies/multi_arm_drtmle_foldwise.py`, `tests/studies/stratified_drtmle_foldwise.py`
  and `tests/studies/stratified_drtmle_foldwise_ladder.py`. Reuse:
  `drtmle_foldwise.fit_cleverly(frame, scenario, Fit())` (`tests/studies/drtmle_foldwise.py:142-258`),
  which is the canonical binary configuration with foldwise, so `canonical_drtmle.fit_cleverly`
  is not touched; `canonical_stratified_drtmle`'s fit with `reduced_crossfit="foldwise"`
  (`:282-310`). The ladder needs its own verdict function: the shared
  `summarize_contraction_properties` publishes `passed = slope upper < 0` for one parameter
  (`tests/studies/evidence/property_verdicts.py:576-650`), while unit S reads §2.4 over four labels
  per fit. Each rung's level rows are read at a declared verdict budget (800, the X8 cells' budget),
  on the `CONTRACTION_VERDICT_REPLICATES` precedent (`drtmle_properties.py:96-130`); the extra
  outer-rung replications serve the slope only.
- **Pairing.** D3 draws each replication from the RM18 cell's stream:
  `stream_seed(canonical STUDY, "property", "double_robustness", scenario, str(r + offset))`
  with the offsets of `drtmle_properties.py:156-168`. D4's n = 2,000 rung draws from the X8 cells'
  stream (`stream_seed(STUDY, "property_sample", "treatment_correct", r)`,
  `stratified_drtmle_properties.py:115`) for its first 800 replications, and continues that stream
  past 800, as X83 did for the multi-arm cell; the other rungs take fresh named streams. A design test pins the paired rows equal,
  as `tests/unit/test_drtmle_foldwise_study_design.py` does for X83.
- **Registry and manifest**: register the study (`tests/studies/evidence/registry`), add its
  canonical directory and `regenerate.py`, as the other studies do; update the provenance module
  list.
- **Owners**: `tests/studies/evidence/red_cells.py:400-412` (`RM18-one-sided-bias` stays, its
  comment updated) and `:479-490` (`X8`); `tests/studies/evidence/support_dispositions.py:83-84`;
  any new red cell of the new study gets an owner only under its declared reading.
- **Support rows**: `D01` and `D02` limit text says the red one-correct cells read the pooled
  construction, and names the default's evidence (`D11`, the new study). `D03`'s pilot limit line
  (`_support_rows.py:1744-1747`) is replaced by the registered reading. New rows `D12`
  (`treatment=("arms3",)`, stacked, `options={"reduced_crossfit": "foldwise"}`, cells of
  `multi-arm-drtmle-foldwise` plus the X83 multi-arm cell) and `D13` (`qualifiers=["strata"]`,
  stacked, foldwise, cells of `stratified-drtmle-foldwise` plus the X83 stratified cells), keyed
  like `D11` (`_support_rows.py:1880-1889`). Each row's evidence list names `drtmle-foldwise`
  too, because the X83 cells it cites live there. `point_row` cells are free strings checked only
  for being non-empty (`tests/unit/test_support_rows.py:118`), so the real gate is a fast test that
  fits a toy default multi-arm and stratified `DRTMLE`, checks each resolves to its new row, and
  checks the row's key equals the key of unit M's and unit S's own configuration.

## 4. Tests

- Design test of the new study: every declared budget, seed, size and pairing recomputed; the
  D3 rows equal to the RM18 cells' draws (`canonical-drtmle` property stream) on two replicates
  per cell; the D4 first-rung rows equal to the X8 cells' draws.
- **Nonzero witness for the one setting that changes**: on one registered draw, the D3 fit with
  `reduced_crossfit="foldwise"` differs from the pooled refit by more than a named floor, and the
  pooled refit reproduces the committed RM18 estimate to `1e-10`. A study whose foldwise path were
  wired pooled fails both.
- **Mutation control for the ladder rule**: on synthetic rows with bias exactly `c / n`, the rule
  reads `consistent with second order`; with `c / sqrt(n)`, `contracting or unresolved`; with a
  constant, `not shown to contract`; with `c / n` but a half-width above 0.25 for `v1`,
  `not resolved` (the escape-hatch control). A reading that inverted a branch fails.
- The fast-tier red-cell ledger and support-disposition tests, updated for the owner text.

## 5. Studies

New registered studies, Python only, no comparator (R `drtmle` has no foldwise
construction; a zero-row equivalence artefact records the absence, as `drtmle-foldwise` does).
Every budget below is a planning value: the declaration commit fixes them by the arm-pooled
predictive rule (`guide/studies.md`, "Sizing") from the pilots named, and the design review
checks them before any run.

Four study records (Q1): `drtmle-foldwise-n1500` (unit B, gated), `multi-arm-drtmle-foldwise`
(unit M, gated), `stratified-drtmle-foldwise` (unit S's primary phase, gated) and
`stratified-drtmle-foldwise-ladder` (unit S's ladder, `reporting`). Each declares one policy and
one primary n. The support rows rest only on gated records, as `D11` does on `drtmle-foldwise`;
the one `reporting` precedent licenses a point estimate only (`G50`, `_support_rows.py:5118-5128`).

**The rule each primary row is judged by** (review finding 3): the shared `Margins()` of
`performance-tests.csv`: bias equivalence inside 0.25 empirical SD by the 99% interval, coverage
by its 99% exact interval above the 0.90 floor, and the SE ratio inside the 0.8 to 1.2 margin. Not
the per-cell `[0.93, 1.07]` calibration rule of `guide/studies.md`, which these primaries do not
carry. Each primary budget is the smallest multiple of 400, at least 1,000, whose family-wise
predictive pass over all of the record's estimands reaches 0.95 under the arm-pooled predictive
rule, with planning values from the registered pooled rows of the matching canonical study and
the X83 foldwise rows; the design test recomputes it and records the result.

**Unit B (binary, gated).** Paper law, n = 1,500, the RM18 cells' learners and folds,
`outcome_correct` and `treatment_correct`, foldwise, positive role, the shared 0.25 SD margin and
coverage floor. Planning values: `treatment_correct` about 0.12 SD (between 0.156 at 1,000 and
0.072 at 3,000), `outcome_correct` about 0.08 SD (pooled 0.19 minus a displacement of about 0.11,
scaled from 0.076 at 3,000). R = 800 is the paired floor; the rule may raise it. The paired
pooled-minus-foldwise displacement on those draws is published, not gated. Cost about 1 CPU-hour.
Red reading, declared: a red positive cell is a defect suspect, diagnosed and fixed under a fresh
declaration; no replication is added after a verdict.

**Unit M (multi-arm, gated).** The `canonical-multi-arm-drtmle` law and primary configuration
(its learners, five folds, `ALL_ESTIMANDS`: three arm means and the ATE, RR and OR contrasts
against `high`) at n = 2,000 with `reduced_crossfit="foldwise"`, as a primary phase with truth,
coverage and SE-ratio rows. Replications `r < 800` draw from that study's primary stream, so they
pair with its registered rows; later ones continue the stream. Budget: the rule above; planning
estimate 1,200 to 2,400.
One-correct evidence for `D12` is the registered X83 cell
`double_robustness/multi_arm_drtmle__treatment_correct` (passes, 0.060 SD), cited beside unit M,
so no new one-correct multi-arm cell runs. Cost about 2,400 x 1.6 s, about 1 to 2 CPU-hours with
bootstraps. Red reading as unit B, with the finite-sample rule for calibration rows.

**Unit S, primary (gated record `stratified-drtmle-foldwise`).** The
`canonical-stratified-drtmle` primary configuration (`stratified_both_correct`, its nine stratum
names) at n = 2,000 with `reduced_crossfit="foldwise"`, plus the marginal ATE as a new truth row
(the canonical study excludes it, `canonical_stratified_drtmle.py:214-218`, because it has no R
pair; here there is no comparator, and its exact truth is the law's mixture): truth, coverage and
SE-ratio rows for `D13`, `r < 800` paired with that study's primary draws, budget by the rule
above (planning 1,200 to 2,400, up to about 8 CPU-hours). The `ey[1][V=2]` row may read red as it does pooled; that cell's
interval belongs to Fix-3 (`X8-drtmle-small-stratum`), and a red row here is read under the same
finite-sample rule and named in `D13`'s limits. `D13`'s one-correct evidence: the X83 stratified
`outcome_correct` cells (pass). The ladder is a `reporting` record and is not in `D13`'s evidence
list; `D13` carries a limit line giving the default's stratified `treatment_correct` bias and
pointing to the ladder's reading.

**Unit S, ladder (`reporting` record `stratified-drtmle-foldwise-ladder`, with a control whose
failure is a design failure).** Stratified paper law,
`treatment_correct`, foldwise, rungs n = 2,000, 4,000, 8,000 (smallest stratum 400 to 1,600 rows).
Rows: the marginal ATE and the three stratum ATEs at every rung, with level (bias, coverage, SE
ratio) and the rate family (log |bias| on log n). Control: `both_wrong` on the same rungs, which
must fail to contract (slope interval upper end at or above -1/2). Its failure to fail is a design
failure. Resolution target, declared: the 99% slope interval half-width at most 0.25 for the
marginal and for `v1`, the rows the pilot puts outside the margin, so the reading separates -1 from
-1/2. With the pilot's 0.29 SD at n = 2,000 and a second-order 0.145 at 8,000, that needs about
3,300 replications at each outer rung and 800 at the middle one (the middle rung carries no slope
weight, `drtmle_properties.py:66-70`). `v0` and `v2` are read at the same budget and their slope
intervals are published at whatever width they reach. Planning cost, from X83's 11.8 s per fit at
2,000 on four busy cores and linear scaling: 3,300 x 12 s + 800 x 24 s + 3,300 x 47 s, about
60 CPU-hours, plus 400 per rung for the control (about 9), plus a sizing pilot (200 draws at 2,000
and at 8,000, about 4). Total about 75 CPU-hours for the ladder, plus about 8 for unit S's primary phase.

Declared reading for unit S, before the run: §2.4's table and the `X8` acceptance text of D4. A red level row with a second-order
slope is a finite-sample limit and goes to `X8-drtmle-one-sided-bias` with that reading. Any other
red row is a defect suspect. Calibration rows follow the finite-sample rule of
`guide/studies.md` (SE-ratio interval containing 1 and coverage consistent with 0.95).

**Where it runs.** Units B and M run in the cloud on one runner (about 3 CPU-hours). Unit S at
about 85 CPU-hours is about 21 hours on four cloud cores and about 5 on the 16-core local machine; it goes
to the local Study queue if that queue is empty when the declaration is ready, else to a cloud
runner (under 24 hours). The sizing pilot times an n = 8,000 foldwise fit first: at about 83
CPU-hours the ladder plus primary is about 21 hours on four cores against a 24-hour limit, and the
linear scaling is unverified. If the timed cost passes 20 hours on four cores, unit S runs locally
or is split over two cloud runners by rung. Both briefs carry "PRIORITY: fix study". No study is regenerated:
`canonical-drtmle`, `canonical-multi-arm-drtmle`, `canonical-stratified-drtmle` and
`drtmle-foldwise` keep their committed rows.

## 6. Docs

- `docs/roadmap.md`: fix order 5 lists `X8-drtmle-one-sided-bias` only once D2 holds; the
  `RM18-one-sided-bias` owner row becomes the standing record of the pooled option with the D2
  acceptance and the unit B numbers; the `X8` row takes the D4 verbatim acceptance and the ladder's reading; the X8 paragraph at
  `:500` keeps "standing record".
- `docs/technical-reference/method-evidence/canonical-dr-tmle.md`, `multi-arm-dr-tmle.md`,
  `stratified-dr-tmle.md`: one sentence each where the one-correct cells are discussed, saying
  they fit the pooled construction and linking the default's evidence. A new evidence page for the
  study, from `python -m tests.studies.evidence.document`.
- `validation-grid.md` and `red-cells.md`: regenerated.
- The prose procedure of `CLAUDE.md` for every doc change; `nox -s docs`.

## 7. Order of work

1. Plans PR: this plan, the review, TRACKER row 50 claimed.
2. Plan review (review model), remediation.
3. Implement the study modules, design test, witnesses; smoke on two replicates per group.
4. Sizing pilot for unit S (cloud, about 4 CPU-hours); fix budgets in the declaration commit.
5. Design review of the declaration; fix findings.
6. Runner briefs: units B and M (cloud), unit S primary and ladder (local queue or cloud).
7. Read results; owner rewrites, support-row limits, docs; implementation review.
8. PR, green CI, admin merge; close the row.

No dependency on another row. Fix-3 owns `X8-drtmle-small-stratum` (the `ey[1][V=2]` interval)
and must not be touched here; if its small-sample correction later changes stratified DR-TMLE
intervals, unit S is the study it re-reads.

## 8. Open questions

- **Q1. Records.** Resolved: four records (§5), because each has its own law, primary n and
  policy, and support rows rest only on gated records.
- **Q2. Should unit S include a paired unstratified fit of the marginal, as a published (ungated)
  comparison?** It would show users the bias they avoid by not stratifying when they want the
  marginal only. Recommendation: no. D5 rejects it as the estimator, and as a side row it invites
  reading a non-H1 estimator's level as the better one.
- **Q3. Support rows for the defaults.** Resolved by the coordinator (2026-11-12): in this row,
  for both the multi-arm and the stratified default (D6, units M and S).
- **Q5. Who rules the two acceptance rewrites?** They replace roadmap acceptance text before any
  run (D2, D4). Recommendation: the plan review rules on them now; they are declared verbatim in
  the declaration commit, and the design review checks the declaration carries them unchanged.
- **Q4. Does the pooled option's package-versus-R excess in stratum 2 (X8 owner text: 0.0080, SE
  0.0018) need work here?** Recommendation: no. It belongs to the pooled option, RM19's
  localization design read `no increment at the declared resolution` on the binary law, and D1
  keeps the reading published. It stays in the X8 standing record.

## Rev 2.2: structure rulings after phase 1 (2026-11-12)

Phase 1 (cleverly-tmle `bc902079`) found that every record needs a primary phase and that a gated
record with no property cells sits off the validation grid (`GATED_OFF_GRID`, which may only
shrink). The rulings, which supersede §5's record list where they differ:

- **Three records, all gated.**
  1. `drtmle-foldwise-n1500`: primary = binary paper law at n = 1,500, `outcome_correct` and
     `treatment_correct`, foldwise, on the record's own fresh seeds (gated truth, coverage and
     SE-ratio rows); property cells = the two paired cells on the RM18 draws (gated bias, with the
     paired displacement published). Fresh draws and the red cells' own draws both measure the
     default, so selection on the red cells' draws cannot carry the closure. The RM18 acceptance
     clause reads "when the primary rows and both paired cells of `drtmle-foldwise-n1500` pass".
  2. `multi-arm-drtmle-foldwise`: primary as unit M; property cell
     `double_robustness/outcome_correct`, foldwise, paired on the draws of
     `canonical-multi-arm-drtmle`'s `double_robustness/outcome_correct` cell. With the X83
     `treatment_correct` cell, both one-correct branches of the multi-arm default are measured,
     and `D12`'s "no foldwise multi-arm `outcome_correct` cell" limit is dropped.
  3. `stratified-drtmle-foldwise`: primary as unit S primary; the ladder becomes its contraction
     property cells (the `stratified-drtmle-foldwise-ladder` record is folded in). Rung rows are
     judged on coverage and SE ratio only, as `canonical-drtmle`'s ladder rungs are
     (`drtmle_properties.py:46-50`); each rung's bias is published, not gated. The rate rows of the
     marginal ATE and `v1` are gated by the §2.4 rule, and the `both_wrong` control by its
     failure to contract. So `D13` rests on a gated record that includes the one-correct ladder,
     and its `treatment_correct` limit line states the measured level bias.
- **The `ey[1][V=2]` primary row.** Its pooled coverage puts the stratified primary out of reach of
  any budget (the sizing rule leaves it unsized at 8,000). Buying replications cannot make a row
  pass whose truth fails the gate, so the budget is sized over the other rows, and `ey[1][V=2]` is
  declared before the run as an expected finite-sample row: if it is red and meets the
  finite-sample rule (SE-ratio interval containing 1, coverage consistent with the pooled reading,
  no defect), it goes to `X8-drtmle-small-stratum` (Fix-3's owner) and `D13` names it as a limit;
  otherwise it is a defect suspect.

## Rev 2.3: sizing rulings after the pilot (2026-11-12)

The 200-replication pilot (`pilot/`) left every unit unsized at the 8,000 ceiling under the
arm-pooled predictive rule (pass at 8,000: n1500 primary 0.45, n1500 cells 0.82, multi-arm primary
0.35, multi-arm cell 0.80, stratified primary 0.24, ladder 0.77). The causes are pilot
uncertainty (about 0.07 SD on bias, 0.015 on coverage, 0.045 on the SE ratio), rows drawn as
independent although one fit estimates them, and a design choice in rev 2.2. No margin moves.

- **R-a. The n1500 primary is the `both_correct` regime.** Rev 2.2 made the primary a second,
  fresh-draw copy of the `outcome_correct` and `treatment_correct` measurement, which doubled the
  one claim's exposure to a row that sits near the margin by design (`treatment_correct` 0.156 SD
  at n = 1,500, between X83's 0.156 at 1,000 and 0.072 at 3,000). The claim RM18 needs is the two
  paired cells on the red cells' own draws. The primary is now `both_correct` at n = 1,500 on fresh
  seeds (gated truth, coverage and SE-ratio rows), and the RM18 acceptance clause reads "when both
  paired cells of `drtmle-foldwise-n1500` pass, with the record's primary rows passing".
- **R-b. Planning values.** Each pilot group is extended to 1,000 replications (ladder rungs to
  600) on replicate indices that continue the pilot streams, disjoint from every declared stream.
  The rule draws the rows of one fit jointly, with the pilot's per-replication correlations of
  error, coverage indicator and SE (as X83's rule did for bias), and one planning draw serves
  every unit that reads the same configuration.
- **R-c. The ladder's slope gate reads the marginal ATE only.** Rev 2's acceptance named the
  marginal and `v1`. At the pilot's values `v1`'s slope cannot reach a half-width of 0.25 at any
  budget up to 8,000, because a second-order bias that halves in SD units per fourfold n has a
  log whose relative error grows (the multi-arm ladder needed 73,000 replications for the same
  reason, `multi_arm_drtmle_properties.py:73-80`). The marginal is the `P(V = v)`-weighted sum of
  the stratum biases, so when the stratum biases share a sign, a second-order marginal bias bounds
  each stratum's bias by `B_marg / p_v` at the same rate, which is what a stratum slope would
  show. The sign is checked, not assumed: at each outer rung, no stratum's 99% bias interval may
  lie wholly on the other side of zero from the marginal's (a gated clause). Every stratum slope
  is still published at the width it reaches, and every rung's stratum rows are read on coverage
  and the SE ratio. The X8 acceptance text of D4 is replaced, before any run, by: "The four cells
  fit `reduced_crossfit=\"pooled\"` and keep their verdicts. The owner closes as a finite-sample
  limit of the default when, in `stratified-drtmle-foldwise`, the 99% slope interval of log |bias|
  on log n for the marginal ATE has its upper end below -1/2 and a half-width at most 0.25 (a wider
  interval reads `not resolved`, and the owner does not close), no stratum's bias interval at
  either outer rung lies wholly on the other side of zero from the marginal's, the `both_wrong`
  control fails to contract, and no rung's SE-ratio or coverage row is a defect suspect under the
  finite-sample rule. Otherwise the red is a defect suspect and is diagnosed, and this owner does
  not close."
- **R-d. Rows whose planning value sits at or past a gate.** After R-b, a row whose planning
  interval puts it at or beyond its gate is not sized against; it is declared before the run as an
  expected finite-sample row with the `ey[1][V=2]` reading (finite-sample rule, else defect
  suspect) and named in the support row's limits if red. Budgets are never raised past the point
  where only such rows bind, and margins are never widened.

## Rev 2.4: the review's ruling on rev 2.3 (2026-11-12)

The review (`plan-review.md`, third pass) accepted R-a and R-b, and rejected R-c and an unbounded
R-d. Applied:

- **R-c withdrawn.** `v1` was dropped after the pilot showed it as the one stratum with an
  unfavourable slope (about -0.75 raw, against -1.2 for the marginal), and the "unsizable" claim
  was wrong: under second-order planning `v1` reaches a half-width of 0.25 at about 5,200
  replications per outer rung, under the 8,000 ceiling (the multi-arm 73,000 was for biases of
  0.02 to 0.06 SD, not comparable). The ladder gates the marginal and `v1` slopes as rev 2.1
  declared, the X8 acceptance text of D4 (rev 2.1) stands unchanged, and the sign clause is not
  added. The outer rungs are sized for both rows by the rule; planning cost about 45 CPU-hours for
  them at the pilot's 14 to 16 s per fit.
- **R-d bounded.** It applies only to coverage and SE-ratio rows, never to a bias row, and never to
  a row an acceptance text reads (the two paired n1500 cells, the marginal and `v1` slopes, the
  `both_wrong` control). Each such row is named in the declaration with its predictive pass at the
  8,000 ceiling, and is set aside only when that pass is below 0.80, a threshold the design test
  records.
- **Diagnosis item.** The stratified `both_correct` primary's marginal ATE read 0.19 SD in the
  200-draw pilot. In a both-correct fit the remainder is a product term, so if the 1,000-draw
  extension still reads it above about 0.12 SD, it is diagnosed before the declaration.
- The paired `treatment_correct` n1500 cell is sized by the rule (at 0.156 SD, R = 800 passes only
  about half the time).

## Rev 2.5: the ladder's planning values (2026-11-12)

On the merged pilot (1,000 draws per group, 600 per ladder rung) every unit sizes except the
ladder's outer rungs, which reach 0.894 at 8,000 when the slope rows are planned from the
n = 8,000 rung alone. The rule exists to give a high pass probability when nothing is wrong, and
for the ladder "nothing is wrong" is a second-order bias, under which the standardized bias halves
from n = 2,000 to 8,000. So the n = 8,000 planning value of each slope row is the
inverse-variance pool of the 8,000 rung's value and half the 2,000 rung's value (marginal 0.246,
`v1` 0.145; correlation from the pilot rows). That is the hypothesis the acceptance tests, not a
margin change, and the gate is unchanged. The outer rungs then size at 6,000 (predictive 0.962),
about 57 CPU-hours. The 200-draw pilot rows that the extension overwrote are kept in
`pilot/first200/` (gitignored `.gz`, local to the thread's container).

## Rev 2.6: design-review rulings (2026-11-13)

`design-review.md`: queue after fixes (1 blocker, 2 should-fix, 5 nits).

- **B1. Ladder rung rows gate the SE ratio only; coverage is published.** A Wald interval around an
  estimate with standardized bias `b` covers about `Phi(1.96 - b) + Phi(-1.96 - b)` (0.92 at
  `b = 0.5`), so a rung's under-coverage is the bias the slope gate already reads, and gating it
  again made the X8 acceptance fail about 89% of the time under the very second-order hypothesis it
  tests. First-order terms show as SE miscalibration (§2.2), which the SE-ratio rows still gate.
  Each rung's coverage is published beside the coverage its measured bias and SE ratio imply. The
  X8 acceptance's clause "no rung's SE-ratio or coverage row is a defect suspect under the
  finite-sample rule" becomes "no rung's SE-ratio row is red (each rung's coverage is published
  beside the coverage its measured bias and SE ratio imply)", declared before any run.
- **S1. `ey[1][V=2]`.** The declaration states its predictive pass at the ceiling (0.73) and the
  realistic reading: the foldwise pilot's SE ratio is 0.905 (99% interval 0.854 to 0.956), so a red
  row cannot meet the finite-sample rule. A red `ey[1][V=2]` is therefore a defect suspect whose
  fix is Fix-3's small-sample correction for strata of about 400 rows; it is held by
  `X8-drtmle-small-stratum` (Fix-3's owner) until Fix-3 re-reads it, and `D13` names it as a limit.
- **S2. Owners named before the run.** A red calibration row of the three records other than
  `ey[1][V=2]` that meets the finite-sample rule goes to a new owner `Fix6-finite-sample`; any
  other red row, including a red rung SE-ratio row, is a defect suspect and is diagnosed.
- **Nit 1.** Unit B's pooled-minus-foldwise displacement on the paired draws is computed and
  published (not gated). The other nits change nothing.
