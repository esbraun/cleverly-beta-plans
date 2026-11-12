# Fix-6 plan: DR-TMLE bias when only one nuisance is correct

Rev 1.1, 2026-11-12 (rev 1 plus the coordinator's scope addition: D6, unit M, Q1 and Q3 resolved). cleverly-tmle base `1136744` (main). Plans base `83d5664`.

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
their cells, and limit lines for any red row.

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

**Ships.** (a) A new registered study of the foldwise default's one-correct behaviour, with two
units: the binary paper law at n = 1,500 on the RM18 cells' draws (D3), and the stratified paper
law's `treatment_correct` regime on a size ladder (D4, §5). (b) The owner rewrites: `RM18`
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
changes neither the estimator nor its status. The laws here are H1: the paper law in both
branches by symmetry (`tests/unit/test_drtmle_h1_symmetry.py`), the stratified law per stratum.
So `R_3` and `R̃_5` vanish, and a one-correct cell measures only second-order terms. **A red
one-correct cell on these laws is therefore either a second-order term that has not decayed, or an
estimator defect.** The ladder of §5 tells the two apart. A ladder cannot see `R_3` on an H1 law;
X83 and `drtmle-one-wrong` own the non-H1 witnesses, and this row adds none.

### 2.3 Why the stratified marginal shows the bias most

Write the stratum second-order terms as `b_v ~ c_v / n_v` with `n_v = p_v n`. The marginal's term
is `sum_v p_v b_v ~ sum_v c_v / n`, about K times the unstratified fit's `c / n` when the
`c_v` are alike, while its SD is the unstratified order `n^-1/2`. So the marginal's standardized
bias is about `sqrt(K)` times the typical stratum's. The pilot fits that: the stratum mean of 0.17
SD times `sqrt(3)` is 0.30, against 0.29 observed. This is arithmetic about a second-order term,
not a defect, provided the ladder shows the second-order rate.

D5 records the alternative and why it is refused. A second alternative, one reduced regression
pooled over strata with `V` as an additive covariate, is a reduced-learner choice the user already
controls and would be non-H1 when the stratum changes the residual's shape. It is not shipped
either.

### 2.4 What the readings mean

| unit | reading | meaning | owner outcome |
| --- | --- | --- | --- |
| binary n = 1,500 | both cells pass | the default removes the RM18 bias at the red cells' own size | `RM18` closes as corrected (D2) |
| binary n = 1,500 | a cell is red | the default carries the bias at 1,500 | defect suspect: diagnose (gated reading, §5) |
| stratified ladder | slope interval excludes -1/2 and includes -1, and the control fails to contract | second-order, contracting | `X8` is a standing record of a finite-sample limit, read on the default, and leaves the fix table |
| stratified ladder | slope interval includes -1/2, or contains 0 | not shown to be second-order on an H1 law | defect suspect: diagnose before any owner text |

## 3. Code

No library code changes. Everything is in `tests/`, `docs/` and `src/cleverly/_support_rows.py`
limit text.

- **New study modules**, one per record (§5): `tests/studies/drtmle_foldwise_n1500.py`,
  `tests/studies/multi_arm_drtmle_foldwise.py`, `tests/studies/stratified_drtmle_foldwise.py`
  and a properties module for the stratified ladder. Reuse:
  `canonical_drtmle.fit_cleverly` and `draw_from_seed` with `reduced_crossfit="foldwise"`
  (D3 must fit exactly the red cells' configuration except that one setting; the current
  `fit_cleverly` reads `CONFIGURATION["reduced_crossfit"]` at `canonical_drtmle.py:381`, so add
  a keyword the way `canonical_stratified_drtmle.py:282-310` already does);
  `canonical_stratified_drtmle` fitting with `reduced_crossfit="foldwise"`; the contraction
  summaries `summarize_contraction_properties` used by `drtmle_properties.py:306-308`.
- **Pairing.** D3 draws each replication from the RM18 cell's stream:
  `stream_seed(canonical STUDY, "property", "double_robustness", scenario, str(r + offset))`
  with the offsets of `drtmle_properties.py:156-168`. D4's n = 2,000 rung draws from the X8 cells'
  stream (`stratified_drtmle_properties.py:115`) for its first 800 replications; the other rungs,
  and replications past 800, take fresh named streams. A design test pins the paired rows equal,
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
  like `D11` (`_support_rows.py:1880-1889`). A fast test fits a toy default multi-arm and
  stratified `DRTMLE` and checks each now resolves to its new row.

## 4. Tests

- Design test of the new study: every declared budget, seed, size and pairing recomputed; the
  D3 rows equal to the RM18 cells' draws (`canonical-drtmle` property stream) on two replicates
  per cell; the D4 first-rung rows equal to the X8 cells' draws.
- **Nonzero witness for the one setting that changes**: on one registered draw, the D3 fit with
  `reduced_crossfit="foldwise"` differs from the pooled refit by more than a named floor, and the
  pooled refit reproduces the committed RM18 estimate to `1e-10`. A study whose foldwise path were
  wired pooled fails both.
- **Mutation control for the ladder rule**: on synthetic rows with bias exactly `c / n`, the slope
  rule reads second-order; with `c / sqrt(n)` it reads first-order; with a constant it reads
  non-contracting. A reading that inverted a branch fails.
- The fast-tier red-cell ledger and support-disposition tests, updated for the owner text.

## 5. Studies

One new registered study, two units, Python only, no comparator (R `drtmle` has no foldwise
construction; a zero-row equivalence artefact records the absence, as `drtmle-foldwise` does).
Every budget below is a planning value: the declaration commit fixes them by the arm-pooled
predictive rule (`guide/studies.md`, "Sizing") from the pilots named, and the design review
checks them before any run.

Three study records (Q1): `drtmle-foldwise-n1500` (unit B, gated), `multi-arm-drtmle-foldwise`
(unit M, gated) and `stratified-drtmle-foldwise` (unit S, `reporting`). Each declares one policy
and one primary n.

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
pair with its registered rows; later ones continue the stream. Budget: the arm-pooled predictive
rule over the estimands, planned from the registered pooled rows and the X83 multi-arm cell
(SE ratio 1.007); the SE-ratio rule's 0.95 pass under perfect calibration needs about 2,400.
One-correct evidence for `D12` is the registered X83 cell
`double_robustness/multi_arm_drtmle__treatment_correct` (passes, 0.060 SD), cited beside unit M,
so no new one-correct multi-arm cell runs. Cost about 2,400 x 1.6 s, about 1 to 2 CPU-hours with
bootstraps. Red reading as unit B.

**Unit S (stratified, `reporting`, with a gated control).** Its primary phase is the
`canonical-stratified-drtmle` primary configuration (`stratified_both_correct`, the nine stratum
names and the marginal ATE) at n = 2,000 with `reduced_crossfit="foldwise"`: truth, coverage and
SE-ratio rows for `D13`, `r < 800` paired with that study's primary draws, budget by the same rule
(about 2,400, about 8 CPU-hours). The `ey[1][V=2]` row may read red as it does pooled; that cell's
interval belongs to Fix-3 (`X8-drtmle-small-stratum`), and a red row here is read under the same
finite-sample rule and named in `D13`'s limits. `D13`'s one-correct evidence: the X83 stratified
`outcome_correct` cells (pass) and this unit's ladder. Its properties are the ladder: stratified paper law,
`treatment_correct`, foldwise, rungs n = 2,000, 4,000, 8,000 (smallest stratum 400 to 1,600 rows).
Rows: the marginal ATE and the three stratum ATEs at every rung, with level (bias, coverage, SE
ratio) and the rate family (log |bias| on log n). Control: `both_wrong` on the same rungs, which
must fail to contract (slope interval contains 0 or exceeds -1/2). Its failure to fail is a design
failure. Resolution target, declared: the 99% slope interval half-width at most 0.25 for the
marginal and for `v1`, the rows the pilot puts outside the margin, so the reading separates -1 from
-1/2. With the pilot's 0.29 SD at n = 2,000 and a second-order 0.145 at 8,000, that needs about
3,300 replications at each outer rung and 800 at the middle one (the middle rung carries no slope
weight, `drtmle_properties.py:66-70`). `v0` and `v2` are read at the same budget and their slope
intervals are published at whatever width they reach. Planning cost, from X83's 11.8 s per fit at
2,000 on four busy cores and linear scaling: 3,300 x 12 s + 800 x 24 s + 3,300 x 47 s, about
60 CPU-hours, plus 400 per rung for the control (about 9), plus a sizing pilot (200 draws at 2,000
and at 8,000, about 4). Total about 75 CPU-hours for the ladder, plus about 8 for unit S's primary phase.

Declared reading for unit S, before the run: §2.4's table. A red level row with a second-order
slope is a finite-sample limit and goes to `X8-drtmle-one-sided-bias` with that reading. Any other
red row is a defect suspect. Calibration rows follow the finite-sample rule of
`guide/studies.md` (SE-ratio interval containing 1 and coverage consistent with 0.95).

**Where it runs.** Units B and M run in the cloud on one runner (about 3 CPU-hours). Unit S at
about 85 CPU-hours is about 21 hours on four cloud cores and about 5 on the 16-core local machine; it goes
to the local Study queue if that queue is empty when the declaration is ready, else to a cloud
runner (under 24 hours). Both briefs carry "PRIORITY: fix study". No study is regenerated:
`canonical-drtmle`, `canonical-multi-arm-drtmle`, `canonical-stratified-drtmle` and
`drtmle-foldwise` keep their committed rows.

## 6. Docs

- `docs/roadmap.md`: fix order 5 lists `X8-drtmle-one-sided-bias` only once D2 holds; the
  `RM18-one-sided-bias` owner row becomes the standing record of the pooled option with the D2
  acceptance and the unit B numbers; the `X8` row reads the ladder (§2.4); the X8 paragraph at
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
6. Runner briefs: unit B (cloud), unit S (local queue or cloud).
7. Read results; owner rewrites, support-row limits, docs; implementation review.
8. PR, green CI, admin merge; close the row.

No dependency on another row. Fix-3 owns `X8-drtmle-small-stratum` (the `ey[1][V=2]` interval)
and must not be touched here; if its small-sample correction later changes stratified DR-TMLE
intervals, unit S is the study it re-reads.

## 8. Open questions

- **Q1. Records.** Resolved: three records (§5), because each has its own law, primary n and
  policy.
- **Q2. Should unit S include a paired unstratified fit of the marginal, as a published (ungated)
  comparison?** It would show users the bias they avoid by not stratifying when they want the
  marginal only. Recommendation: no. D5 rejects it as the estimator, and as a side row it invites
  reading a non-H1 estimator's level as the better one.
- **Q3. Support rows for the defaults.** Resolved by the coordinator (2026-11-12): in this row,
  for both the multi-arm and the stratified default (D6, units M and S).
- **Q4. Does the pooled option's package-versus-R excess in stratum 2 (X8 owner text: 0.0080, SE
  0.0018) need work here?** Recommendation: no. It belongs to the pooled option, RM19's
  localization design read `no increment at the declared resolution` on the binary law, and D1
  keeps the reading published. It stays in the X8 standing record.
