Verdict: fix then run pilots.

# X54 PR D, S-a `few-cluster-floor-tmle` and S-b `few-cluster-floor-cross-fitted-ltmle`: pre-pilot design review

Branch `claude/x54-part-d` at `a072d75b` (worktree `/home/user/x54-d`), commits `cd07fce5..a072d75b`
on base `2e8de89e`. Plan rev 3.5, sections 1, 2.1 to 2.3, 2.6, 3.4, 3.6, 4.4, 4.4b, 5 (intro), 5.1,
5.2, 5.7 to 5.9, 8 and 9; `sources.md`. Rules: `CLAUDE.md`, `docs/development/method-benchmarking.md`,
`testing-strategy.md`, `docs/architecture-invariants.md`. No study or pilot was run.

Severity counts: 4 blocker, 5 major, 9 minor.

Scratch scripts behind the numbers below are in
`/tmp/claude-0/-home-user/e8737d77-e897-565f-886f-50c220be171d/scratchpad/d/`, run with
`PYTHONPATH=/home/user/x54-d/src:/home/user/x54-d` on a `"review"` stream label that no study reads:
`withheld.py` and `ltmle_raise.py` (LTMLE withheld estimates at J = 4), `mini.py` and `why.py`
(`fit_rows` at J = 4, lost-key causes), `sb.py` (S-b `fit_rows` at J = 4 and 10), `synth.py` (S-b
synthetic rows and summary time).

## Verified, no finding

- **The jackknife is Fang et al. Section 3.3.** `jackknife_covariance` is
  $\frac{J-1}{J}\sum_g(\hat\theta^{-g}-\bar\theta)(\hat\theta^{-g}-\bar\theta)^\top$, centred at the
  mean of the leave-one-out values, as in `sources.md` 1(1). `TMLE._jackknife` and `LTMLE._jackknife`
  call `refit` on `data.subset(keep)` with `frozen_folds=(refit_folds(folds, keep),)` and the full fit's
  seed. So every nuisance is refitted and the targeting is redone, and the split is the drawn split
  less the removed cluster, with no redraw. The interval keeps the fit's `reference_df` ($t_{J-2}$
  below 40), as Fang's $t(M-2)$. Derived estimates take $\lambda^\top\hat\Sigma_J\lambda$ on the
  inference scale. A refit that raises is caught and recorded with its error. A refit whose estimate
  takes a parameter status (not `out_of_range_plugin`) makes that estimate's jackknife undefined. A
  refit's own cluster-count status is ignored, which is correct: it says nothing about the point.
- **Witnesses and mutations for part (c)** (`tests/unit/test_cluster_jackknife.py`). The $(J-1)/J$
  factor is pinned against a linear statistic, with a $1/J$ mutation. The in-sample refits equal
  independent fits to `1e-10`, and a fixed-nuisance mutation moves them by more than `1e-4`. Cross-fitted
  refits keep the split less the cluster, and a redraw differs. The LTMLE refits equal independent
  refits. The nuisance-term witness compares with a stacked-equation sandwich on 100 clusters. Its
  precondition (IC variance off by more than 15%) holds, and the efficient-curve-only mutation fails.
  There is a fold rule that reads the split (stratified case, with a $J < 2V$ mutation), the 5/10
  and 9/10 cluster pairs, an empty-fold mutation, a withheld refit, a raising refit, the contrast's
  quadratic form, a round trip and the band refusal. The tests pass with the floor and design tests
  (90 passed).
- **The R5 refusals and their reasons are right.** The learner rule admits `LogisticRegression`,
  `LinearRegression`, `GLM`, a Super Learner of those, and classes declaring
  `cleverly_learner_family = "parametric"`. It refuses the default library and adaptive learners
  before any learner runs. Configuration refusals cover DR-TMLE, C-TMLE and AdaptiveIPTW (estimated
  index or data-chosen covariates), `cv_evaluation`, fold targeting, repeats, a learned rule, an
  incremental intervention, effect modification, `n_bootstrap` ("choose one variance"), SDR and IPSI.
  Data refusals cover no `id=` and a continuous treatment. Each is a well-posed composition with no
  linearization argument, refused with that argument stated (CLAUDE.md, scientific changes).
- **`jackknife_refit_plugin`** is a parameter status that withholds the interval and keeps the point
  and the plug-in diagnostic. Its record names the clusters and causes. Withholding is the honest
  choice: dropping failed refits would make the jackknife of a selected subsample.
- **No floor is lowered.** Every entry of `CLUSTER_INTERVAL_FLOORS` equals
  `DEFAULT_POINT_INTERVAL_CLUSTERS` (10) or `DEFAULT_LONGITUDINAL_INTERVAL_CLUSTERS` (20). The family
  hooks (`point_floor_family`, `longitudinal_floor_family`, `_support.interval_floor`) are tested
  with a lowered-floor fixture. The tests cover each family at and below its floor, the
  single-floor mutation, a DR-TMLE floor that needs a declared mechanism (with an
  ignored-declaration mutation), and C-TMLE0, SDR and a repeated split keeping the default.
- **Deviation 3** (`family_floor`: a failure at or above the anchor keeps the current floor) is
  sound on merit. A failure at a shipped count cannot coexist with a lowered floor. Moving the floor
  above the anchor needs a defect diagnosis first (plan 5.8). The M5 family product includes the
  cells above the anchor, so a chance red there is sized. M3 asks for the defect-suspect route to
  be returned, not implied.
- **Deviation 4** ((B) withheld at $J \le p$) is plan 2.6 ("where $J - p < 1$ the candidate gives no
  interval"). A reference that gives no interval loses availability, and scoring it as a miss in
  the paired comparison is the honest reading.
- **Deviation 6** ((C) is a second fit of the same draw) is sound statistically. The second fit is
  deterministic given the draw, and `candidate_c` asserts its point equals (A)'s. The defect is in
  how its failures propagate (B1).
- **Deviation 10** (docs deferred): acceptable before the run. The option docstring and
  `inference.md` already state the experimental label and the refusals.
- **Seeds**: S-a uses `SEED` 20265411 and `RESAMPLING_SEED` 20265412, S-b uses 20265421 and
  20265422, and no other module uses these values. Each draw uses
  `stream_seed(STUDY, stream, "{law}/J{J}", replicate)` with the `"property"` and `"pilot"` labels.
  The noise columns come from a child stream of the draw seed, and the length bootstrap uses
  `stream_seed(STUDY, "length", cell)`. `test_the_two_studies_draw_distinct_streams` pins them.
- **Commands**: both `regenerate.py` call `declared_run.run`, which accepts `--output`, `--jobs` and
  `--fresh` only. The README smoke uses the shared `--replicates` smoke form. The pilot command
  (`study`, `--output`, `--jobs`) is not a declared run.
- **Plot and assessment coverage (Eric's requirement)**: the KINDS `tmle_jackknife`,
  `tmle_jackknife_stacked`, `ltmle_jackknife` and `ltmle_jackknife_cross_fitted` are added, and the
  plot matrix has two jackknife families. The truncation curve, marginal bounds and
  omitted-variable limits refuse with `inference_gap` and F28. The E-value, refute and benchmark
  run. The influence plot says the curve is not the reported variance. The floors add no kind,
  because no floor moved. A withheld-refit kind is missing (m3). I did not finish a run of
  `test_sweep_coverage`, `test_capability_row_sweep` and the plot matrix on the branch. On the shared
  machine it passed 12 CPU-minutes per worker, and I stopped it. M5 asks for that run after the main
  merge.
- **Budget**: the measured S-a property phase (33.6 CPU-h at R = 4,000, jackknife 10.9, DR-TMLE
  about 20) matches my arithmetic for the jackknife ($\sum J$ = 153, 114, 114 and 273 refits per
  draw at 0.005 to 0.03 s). The 60 CPU-h declaration has a margin of 1.33 over R = 6,000 everywhere.
  S-b: 14.2 measured and 22 declared. My `fit_rows` timings agree in order (`mini.py`: 180 J = 4 keys
  in 13 s, (C) included). The pilot must re-measure (M4).

## Answers on the listed deviations

| # | deviation | judgement |
| --- | --- | --- |
| 1 | `FAILURE_BOUND` 0.05 | Right for the **property** bound: the plan's 0.10 exceeds `MAXIMUM_BOUND`, and G1 reads lost fits as misses either way. Wrong for the **primary** bound: both records set `failure_bound={"cleverly": 0.05}`, and `TestPrimaryBound` needs 0.01 for every registered study (B2) |
| 2 | registered two-clause rule for the gates, part (c) and floors as functions | The G1, G2 and control verdicts are recomputed by the fast tier: `_few_cluster_rule` is a FamilyRule with a shared function, so `test_method_evidence`, the failure accounting and the ledger read them. Part (c) is not: (B) and (C) rows are diagnostics, so no verdict, accounting row, binding or red cell exists for them, and nothing recomputes the floors or the decision (M1, M3) |
| 3 | failure above the anchor keeps the floor | Sound; return the defect-suspect route explicitly (M3) |
| 4 | (B) withheld at $J \le p$ | Sound |
| 5 | lost draws are lost keys; package GLM as columns | The key design is right for the main fit. Coupling (C) and the package-GLM refit to the (A) key is the defect: their failures delete (A)'s row (B1) |
| 6 | (C) as a second fit | Sound; see B1 for its failure path |
| 7 | parametric marker subclasses; d5 estimated loses about 12% | The markers change no fit and the learners are IRLS GLMs, so admitting them is right. The d5 losses are conservative for G1 (misses), not an upward bias, but they exceed the bound and have no declared reading, and d5 is treated as a floor family that does not exist in `src` (M2). (C) on separated study-GLM draws is outside the 2.6 argument (m7) |
| 8 | pilot not run | See M4 for what it must produce |
| 9 | excluded from the property differential | Not allowed as done. The documented job perturbs synthetic rows of uncommitted modules, and after the run the committed 4-million-row artifact enters the job by slug anyway (B4) |
| 10 | docs deferred | Acceptable before the run |

## Findings

### B1 (blocker). A failure of (C), of the package-GLM refit, or of a withheld LTMLE estimate deletes (A)'s row

`fit_rows` computes every arm inside one key, so any exception loses every arm of that fit and draw,
including `t_reference` and `iid_t_control`. Three paths raise on draws where the main fit
succeeded:

1. **(C) with a failed refit.** `candidate_c` calls `fit_estimate(..., cluster_variance="jackknife")`.
   When a refit fails, the estimate takes `jackknife_refit_plugin`, `with_jackknife` sets
   `reference_df=None`, and `fit_estimate`'s check raises `AssertionError`. `candidate_c` catches only
   `CapabilityError` and `DataError`.
2. **(C) on a withheld main estimate.** A constant-arm estimate supplies no inference, so
   `jackknife_estimates` attaches no record. `jackknife_reading` then raises "the (C) arm's estimate
   carries no jackknife record".
3. **Any withheld LTMLE estimate.** `fit_estimate` asserts `reference_df == J - 2` before reading the
   status. A withheld LTMLE estimate has `reference_df=None`. `few_cluster_floor_ltmle.fit_estimate`
   has the same check.

Measured on the `"review"` stream:

| fit, law, J | draws | keys lost | cause |
| --- | --- | --- | --- |
| `tmle_in_sample_known`, `equal10`, 4 | 60 | 21 (35%) | 17 path 1, 4 path 2 (`why.py`, `mini.py`) |
| `tmle_in_sample_estimated`, `unequal_informative`, 4 | 60 | 11 | 10 path 1, 1 path 2 |
| `ltmle_in_sample`, `equal10`, 4 | 400 | 29 (7.25%) | path 3, all `out_of_range_plugin` (`withheld.py`) |

The (C) share falls as J rises, but every in-sample count from 4 up is exposed.

The consequences reach the declared readings:

- (A)'s G1 and both controls are scored with (C)'s refit failures as (A)'s misses.
- The cell exceeds its 0.05 bound, so it reads `bound exceeded`, not a G1 verdict.
- G2 is computed on the draws that survived, a selected set. Plan 2.2 says a withheld point counts
  in the bias.
- The withheld-by-cause publication is wrong.
- `paired_counts` gives (C) misses on draws where (A) also has no row, which hides the asymmetry.

The floors of the in-sample families would be raised by the candidate's failures. The 3-draw cost
measurement did not reach these paths.

`package_glm_columns` catches only `DataError`. Any other exception from the package-GLM refit loses
the LTMLE (A) row too. S-b at J = 4 lost one key in 60 to the study learner's own `RuntimeError`
("quasibinomial IRLS did not converge"). That one is a genuine lost main fit (`sb.py`).

Fix:

- Check `reference_df` only when `estimate.supplies_inference`.
- Give (C) its own key (fit name `<fit>__jackknife`), so a (C) failure costs only (C)'s cell and
  reads as a (C) miss in `paired_counts`. That is what the module docstring already promises ("it
  costs that fit's cells one replicate and no other fit's"). Do the same for the package-GLM refit.
  Failing that, catch every exception in both, record class and message (`jackknife_error`,
  `package_glm_error`), and never re-raise.
- Read (C) as withheld with (A)'s trigger when the main estimate withholds.
- Add a unit test on three frames: the constant-arm draw, a failed-refit draw, and an LTMLE
  `out_of_range` draw. On each, `fit_rows` must return every (A) and control row with the status
  the main fit reports. Mutation: re-raising in `candidate_c` loses the key and fails the test.
- The pilot then audits that (A)'s lost keys are exactly the main-fit failures (M4).

### B2 (blocker). The primary failure bound must be 0.01

`STUDY.failure_bound = {"cleverly": floor.FAILURE_BOUND}` (0.05) in both records is the **primary**
bound. `tests/unit/test_failure_accounting.py::TestPrimaryBound::test_every_registered_study_declares_each_side_s_bound`
requires `dict.fromkeys(sides, 0.01)` for every registered study. It is silent now only because the
records are not in `registered()`. PR B hit this after merge. A bound also cannot be changed after
a run that lost replicates (`test_a_bound_is_never_raised_after_a_run_that_lost_replicates`).

The **property** bound (`FAILURE_BOUND` in each properties module) at 0.05 is right. It is the
cap `MAXIMUM_BOUND`, the plan's 0.10 is not admissible, and G1 reads lost fits as misses whatever
the bound. The primary phases (in-sample LTMLE at 10 clusters of `unequal_informative`, and 10 of
`equal40`) call the fit directly, not `fit_estimate`. So a withheld estimate there is a row, not a
loss, and 0.01 is attainable.

Fix: `failure_bound={"cleverly": 0.01}` in both `StudyRecord`s, with the properties modules' 0.05
unchanged. The design test asserts both values, and the comment above `FAILURE_BOUND` says which
bound is which.

### B3 (blocker). The declared red-cell owner is not in the owner table, and three red routes have no reading

Both `regenerate.py` give a `finite-sample` red to "F28". `red_cells.owner_ids()` lists 44 ids, and
neither `F28` nor any floor owner is among them. Only `X54-supplement-width` is, on the branch and
on `origin/main`. So `test_red_cell_ledger` will fail at registration ("an owner that the id column
does not list"). This is design-review-c B2 again.

Under `reporting`, every count below a family's floor holds red positive cells. At J = 4 that
covers most families: constant-arm and constant-node withholding alone is 5 to 7% on `equal10`, plan
2.2. Three kinds of red have no declared reading at all:

- **Lost-share reds.** The d5 estimated configuration loses 12 to 20% at J = 4 to `GLM`
  singularity or separation (M2), so its cells read `bound exceeded`. The declared text makes that
  a defect suspect.
- **Control reds.** An IID control without power at 4 clusters is a predicted red (plan 5.1) with
  no owner.
- **Chance reds** at or above the expected floor (design-review-c, c-M1).

Fix: add a roadmap owner row and paragraph, for example `X54-cluster-floor`, as PR B and PR C did.
Its readings:

- `below floor (availability)`: G1 red with a withheld-and-lost share above about 3%, shown-only
  coverage consistent with 0.95, and the SE-ratio interval containing 1.
- `below floor (finite-sample)`: the declared text.
- `control power`.
- `finite-sample (plug-in sizing)`: a red at or above the expected floor whose diagnosis finds no
  defect, cited against the predictive figure.

Map them in code (`RED_OWNER`, `declared_route`). Assert in the design test that the id is in
`owner_ids()`. Any other red stays a defect suspect.

### B4 (blocker). The studies cannot leave the property differential, and the job needs a declared size

`fffd3361` removes both modules from `SYNTHETIC_MODULES`, deletes their eight `clause-bindings.csv`
rows and empties `UNCOMMITTED_MODULES`. `method-benchmarking.md` ("The property differential") says
the job perturbs synthetic rows of the uncommitted modules, and that each clause a subject uses must
bind on that subject. Removing the modules means nothing checks before the run that the module's
summary and the registered rule agree on these rows.

The timeout reason is real, but it does not go away at registration. The job perturbs "the property
rows of every committed study", so the committed artifact (3,976,000 rows over 1,050 cells for S-a;
812,000 over 216 for S-b) enters by slug. `synth.py` builds S-b's synthetic rows in 16 s and
summarizes them once in 113 s. S-a is about five times larger. Dozens of perturbations per subject
would take hours, against a job of about 7,600 CPU-seconds and a 180-minute timeout.

Fix (a reviewed harness change, in this PR):

- Let a module declare a differential budget, for example `DIFFERENTIAL_BUDGET = 200`.
  `synthetic_rows` passes it to `generate_property_rows(budget=...)`. Both modules already accept
  `budget`, so the cells keep their shape and `requested_replicates` follows the budget.
- For the committed subject, apply the same declaration as a replicate cap or as a declared subset of
  groups (one group per fit and law at J = 4, the anchor and 39). The rule is one shared rule over
  every cell, so a subset binds every clause.
- Restore the eight binding rows and the `UNCOMMITTED_MODULES` entries. Measure the job's time with
  both subjects, and record it in `method-benchmarking.md`.
- Correct `regenerate.py`, which still says the module "is an uncommitted subject of the property
  differential".

### M1 (major). Part (c) has no verdict rows, so the fast tier recomputes none of it

The (B) and (C) arms are `diagnostic` rows of `few_cluster_reference`, so they get no verdict,
accounting row, binding or red cell. `admissibility` and `reference_decision` are module functions
that no committed-artifact test reads. If (C) is admissible, plan 5.8 ships it as an option with
support rows from $F_f(C)$ to 39. Those rows would cite evidence that the validation grid shows with
no passing verdict, and that the fast suite never recomputes. Plan 3.6 placed
`paired_noninferiority` in `property_verdicts.py` as a rule.

Fix: publish the candidates as a verdict family, for example `few_cluster_candidate` (roles
`candidate` and `reference`, grouped per fit, law and count on the first 2,000 draws).

- Per cell, use the harness's S7 `coverage_gain_clause` with `floor=-0.03`. Its aligned fill reads a
  candidate's lost draw as uncovered and (A)'s as covered, the worst case for the candidate. It
  replaces the module's normal interval with the paired bootstrap; declare that change.
- Add one pooled row per family with the $-0.01$ clause, as S-e's pooled clause.
- Keep calibration and length as reported columns.
- Declare now a fast-tier test that, once the artifact is committed, recomputes `family_floors`,
  `decisions` and the M3 outcome from the committed rows. It asserts them equal to
  `CLUSTER_INTERVAL_FLOORS` and to the shipped (C) status (default, option or refused).

### M2 (major). `tmle_stacked_d5` is scored as a floor family that `src` does not have

`ANCHORS` and `CANDIDATE_FAMILIES` treat `tmle_stacked_d5` as its own family, with its own floor and
its own part (c) decision. `CLUSTER_INTERVAL_FLOORS` has no such key, and a stacked fit with five
covariates reads `tmle_stacked`. So the shipped stacked floor would be set without the d5 cells. A
d5 floor would have no consumer, and a "(C) wins for d5" outcome has no meaning in the package.

The estimated d5 configuration also loses 12 of 60 draws at J = 4 on my stream. The causes are the
treatment `GLM`'s "information matrix is singular" (11) and "a fitted probability within 1e-13 of 0
or 1" (1). That is six parameters on as few as 8 to 70 rows (`why.py`), against the implementer's
12%. As lost fits these are misses. That is conservative for G1, not an upward bias. The published
shown-only coverage is conditional on the GLM running, which the plan accepts. But the cells exceed
the 0.05 bound and read `bound exceeded`, an availability failure that the readings do not name.

Fix:

- Remove `tmle_stacked_d5` from `ANCHORS` and from the floor rule.
- Treat its cells as configurations of `tmle_stacked` in the part (c) decision, as plan 5.7 frames
  them ("to give (B) a cell where $p > 2$"). Rule 3 then reads (B) on d5 inside the stacked family.
  (B) undefined at J = 4 and 5 counts as misses, which is (B)'s honest price.
- Publish the d5 (A) verdicts and their floor reading as reported evidence. The docs state that the
  stacked floor was measured at two covariates, and quote the d5 reading.
- Hold the d5 lost-share reds under B3's `below floor (availability)` reading.
- Record the choice in a plan revision.

### M3 (major). The floor and part (c) consequences are prose

Several outcomes have no function and no test:

- Plan 5.7 rule 3: (B) is adopted only if it wins every compared family across S-a and S-b.
- Rules 4 to 6: (C) becomes a default or an option, or is refused with the measured reason, and the
  floor is recomputed under the default.
- Plan 5.8 "anchor fails, diagnose as defect suspect".

`family_floor` returns the anchor on a failure at or above it and does not say why, so a defect
suspect and an honest "no lower count passes" look the same. Design-review-c M2 asked the same of
S-e.

Fix: add `declared_outcome(summary_a, rows_a, summary_b, rows_b)`. It returns, per family, the
floor, the route (`lowered`, `kept: {count} fails`, or `defect suspect: {counts above or at the
anchor}`), the (C) status, and whether (B) is adopted. Test it on constructed summaries, with a
mutation per branch: a red at 15, a red at the anchor, (B) losing one family of four, and (C)
inadmissible in one family.

### M4 (major). The pilot must produce more than `pilot.csv.gz` before the redeclaration

The pilot writes the rows and prints `sizing(summary)`. It does not persist lost keys or their
causes, the summary, the predicted reds or their owners, (C)'s predicted admissibility, or timings.
Before the redeclaration (after B1 to B4), the pilot (400 draws per cell, `"pilot"` stream) must
commit these under each study's `tests/canonical/` directory:

1. `pilot.csv.gz` (rows) and `pilot-failures.csv`, one row per lost key with fit, law, J, replicate,
   exception class and message. The audit of B1: every lost (A) key is a main-fit failure.
2. Per cell: withheld share by trigger (after m1), lost share by cause, shown-only and all-draw
   coverage, SE ratio and the control's paired ratio, the package-GLM raised share, and (C)'s
   failed-refit share.
3. Per floor family (after M2): the expected floor $\hat F_f$, the R that the M5 rule picks
   (steps of 400 from 4,000 to 6,000), the plug-in family figure with every control clause, the
   predictive figure, and the predicted reds, each mapped to a B3 reading. Control cells where
   clause 1 cannot reach 0.90 power are listed as predicted reds.
4. Per part (c) family: the pilot's discordance between (C) and (A), and the family-wise probability
   that a (C) as good as (A) passes clause (i) (plan 5.7, `admissibility_probability`). A value
   below 0.95 is recorded as a predicted shortfall.
5. Measured CPU-seconds per key by fit and J (main fit, (C), package GLM). If the measured total
   exceeds 1.25 times the declared 60 (S-a) or 22 (S-b) CPU-h, the plan's rule sends it back to the
   row thread.

The design test then reads the committed pilot. It asserts `PROPERTY_REPLICATES` per family, the
family figure at least 0.95 or the cap with the shortfall recorded, the predicted reds and their
owners, and the (C) shortfall list. `README.md` and `regenerate.py` record the same. The pilot
changes no rule, margin, law or ladder.

### M5 (major). Merge `origin/main` before the pilot

The base is 20 commits behind `origin/main` (`57ed060e`). Main merged #674 (the 12
`time_to_event_boundary_node` plot-matrix rows), #676 (continuous-survival crossings) and #677
(boundary-node multi-node). They touch `_inference_status.py`, `longitudinal/estimator.py`,
`sequential.py`, `sensitivity/marginal.py`, `positivity.py`, `_capability_sweep_support.py` and
`test_plotting_result_matrix.py`, all of which this branch also edits. `git merge-tree` reports no
textual conflict.

The `src` changes are hazard-path and boundary-node reach changes. S-a and S-b run the
iterated-mean path, so the pilot numbers probably do not move. But the pilot, the redeclaration and
the run must all be on the code that merges. The plot-matrix meta-test and `test_sweep_coverage`
gates on main must also pass with the four new kinds and the two plot families.

Fix: merge main, rerun the fast suite, the sweep, the plot matrix and the design test, then run
the pilots.

### m1 (minor). The commonest withheld cause is published as `other`

`trigger_of` looks for the substring `"constant_cell"`, but the status is
`"constant_arm_cell_plugin"`. A constant-arm row is labelled `other` (seen in `mini.py`). Fix: match
`"constant_arm_cell"` and test every status in `TRIGGERS`, with a mutation.

### m2 (minor). `sizing_inputs` reads draws from rows, not from requests

`hits = all_draw_coverage * replicates` and `pilot_draws = replicates` use the summary's row count,
which excludes lost draws. So `hits` is understated, and the predictive figure and the SE scaling
read a smaller pilot. Fix: use `requested_replicates`, and test on a cell with lost draws.

### m3 (minor). No sweep kind reaches `jackknife_refit_plugin`

The four KINDS are clean fits. A withheld refit is a reachable state, and the plan says each new
state must support or refuse every plot and operation. Fix: add `tmle_jackknife_refit_withheld`,
the 4-cluster frame of `TestAWithheldRefit`, to KINDS with its `must_run` rows, and a plot-matrix
family.

### m4 (minor). User-facing refusal wording

`JACKKNIFE_LEARNER_REFUSAL` says "no result read here shows". That is the row's internal
vocabulary. Fix: "no published result shows that leave-one-cluster-out refits of {what}
linearize".

### m5 (minor). The lost half of the 4.4 accounting test is missing

`test_g1_counts_withheld_rows_as_misses` covers withheld rows. Plan 4.4 also asks for 2 lost
draws filled as misses by the accounting. Fix: add it through `property_failures` (it binds once B4
restores the subject).

### m6 (minor). (C) on separated study-GLM draws is outside the 2.6 argument

The jackknife expansion needs smooth estimating equations with a nonsingular derivative. A
separated last iterate of `QuasiBinomialGLM` is neither, so its leave-one-out values can jump. Fix:
publish (C)'s shown-only coverage split by `package_glm_raised` for both LTMLE families, as Q15 does
for (A), and state the split in the (C) docs if it ships.

### m7 (minor). Family names differ between study and package

The study's `drtmle_known` is `drtmle_cross_fitted_known_mechanism` in `CLUSTER_INTERVAL_FLOORS`.
Fix: add a study-to-package mapping constant, tested against `FLOOR_FAMILY_NAMES`, and use it when the
floors are written.

### m8 (minor). Budget provenance

The 60 CPU-h figure comes from 3 serial draws per cell, against the plan's 250. Fix: record the
change and its measurement in a plan revision. Re-measure from the pilot (M4 item 5).

### m9 (minor). The plan contradicts itself on pooling the two mechanisms

Plan 5.7 says a candidate's result for a point family is "the worse of the two" configurations.
Clause (ii) pools "counts, laws and configurations". `admissibility` follows clause (ii), so a
one-point loss in one configuration can be diluted by the other. The per-cell clause still binds
in each, and calibration counts take the conjunction. Fix: choose one in plan rev 3.6. Running the
pooled clause per configuration and taking the conjunction matches "the worse of the two" and B4.

## Order of work

1. Merge main (M5).
2. Fix B1 to B4, M1 to M3 and m1 to m9.
3. Fast suite, sweep and plot matrix, and the property differential with both subjects (timed).
4. Pilots (M4).
5. Redeclaration commit with plan rev 3.6.
6. Confirmation review.
7. Runs.

No finding asks for a change to a law, ladder, margin, R rule or gate threshold.

## Confirmation (branch `f8cb2665`: `38c9a867`, `f349ecd7`, `bf884f27`, `40b2cd06`, then the main merge; plan rev 3.6 `675914d`, `fc5d29c`)

Verdict: run pilots. No blocker or major remains. Five minors below can be closed in the
redeclaration commit after the pilot. None of them changes a rule, a law, R or a gate.

Checks run for this confirmation, at `-n 2`. The scratch scripts are in
`/tmp/claude-0/-home-user/e8737d77-e897-565f-886f-50c220be171d/scratchpad/d/`.

- `test_few_cluster_floor_design`, `test_cluster_jackknife`, `test_failure_accounting` and
  `test_red_cell_ledger`: 199 passed.
- The S-b property differential with both subjects present: 71 passed in 171 CPU-seconds.
- A mutation of that differential (`mut/`): `candidate_verdicts` passing a pair at a gain lower
  end of `PER_CELL_MARGIN - 0.05`. It fails 16 cases. These include the binding-witness tests of
  both candidate clauses, per cell and pooled.
- A smoke of `few_cluster_floor_pilot ltmle` at 4 draws per cell (`pilotsmoke.py`). It writes all
  seven files.
- A synthetic (C) row with a NaN point (`nanrow.py`). It summarizes, and only its cell's bias is
  NaN.

| finding | checked |
| --- | --- |
| B1 | `fit_estimate` checks `reference_df` only when an interval is shown. (C) is its own key, `<fit>__jackknife`, whose `_cells_of` is its candidate cell alone. `candidate_c` never raises: a refusal reads `jackknife_refused`, any other error reads `jackknife_error` with its class and message, and a withheld main estimate reads its trigger. The package-GLM refit catches every exception into its columns. Tests use the constant-arm, failed-refit and LTMLE out-of-range frames. The mutation that restores the old catch re-raises and fails |
| B2 | `failure_bound == {"cleverly": 0.01}` in both records, with the property bound at 0.05 (`MAXIMUM_BOUND`). The design test asserts both |
| B3 | The roadmap has an `X54-cluster-floor` row and paragraph with five readings. `declared_route` and `candidate_owners` assign them. The test asserts the id is in `owner_ids()` and each reading appears in the roadmap. A red at or above an anchor is held only through `NO_DEFECT_DIAGNOSES`, which is empty |
| B4 | A module may now declare `DIFFERENTIAL_BUDGET` and `differential_cells()`. `declared_subset` applies them to synthetic and committed rows alike. Both modules are back in `SYNTHETIC_MODULES` and `UNCOMMITTED_MODULES`, with 12 binding rows. A test checks that the subset consists of whole groups and keeps each cell's shape |
| M1 | The `few_cluster_candidate` family (S7 `coverage_gain_clause`, floor −0.03) and `few_cluster_candidate_pooled` (−0.01 per configuration, S7 fill) are FamilyRule clauses. `test_the_committed_runs_reproduce_the_shipped_floors` recomputes `declared_outcome` against `CLUSTER_INTERVAL_FLOORS` and `SHIPPED_JACKKNIFE` |
| M2 | `tmle_stacked_d5` has left `ANCHORS`. The d5 fits are configurations of `tmle_stacked` in part (c), and their floor reading is reported under `D5_REPORTED`. `test_study_families_map_to_the_package_floors` pins this |
| M3 | `declared_route` returns the routes `lowered`, `kept: {count} fails` and `defect suspect: {counts}`. `outcomes` and `declared_outcome` apply rules 3 to 6. Tests cover a red above the anchor, a red at the anchor with and without a diagnosis, (B) losing one family, and the (C) status per family |
| M4 | The pilot writes `pilot.csv.gz`, `pilot-failures.csv` (main or jackknife key, class, call, message), `pilot-summary.csv`, `pilot-cells.csv`, `pilot-sizing.csv` (M5 sizing plus predicted reds with readings, controls below 0.90 power included), `pilot-candidates.csv` ((C) discordance and clause (i) probability) and `pilot-timing.csv` (main, (C) and package GLM CPU-seconds, projected against 1.25 times the budget). `test_the_declaration_reads_the_committed_pilot` reads them once they are committed |
| M5 | `origin/main` is merged at `ace81996`. Main has since added #679 (`7e884473`, balance-over-time refusal codes, tests only). It does not touch S-a or S-b |
| m1 to m9 | `STATUS_TRIGGERS` gives an exact map of statuses to triggers, with a test and a substring mutation. `sizing_inputs` reads requested draws. The kind `tmle_jackknife_refit_withheld` and its plot family are added. The refusal wording is changed. A lost-draw accounting test is added. (C) is split by the package-GLM result. `PACKAGE_FAMILIES` maps study families to package families. The budget is recorded in plan rev 3.6. The pooled clause runs per configuration |

### The flagged decisions

1. **Budget 250 → 60 CPU-h.** Accepted. The 4-draw S-b smoke projects 16.0 CPU-h against the
   declared 22. The pilot's `pilot-timing.csv` makes the binding measurement (m-c3).
2. **The (C) key reruns the main fit to check the point, and every (C) failure is a withheld
   miss.** Sound. The rerun is deterministic, so the equality check guards that the jackknife
   changes only the variance, and it costs one extra fit per (C) key. Reading every failure as
   a (C) miss is the conservative choice for a candidate judged by non-inferiority to (A).
   When the main fit itself raises, (A)'s key is lost and (C) reads a withheld miss. The S7
   aligned fill then counts (A) covered, which is the worst case for (C). Two consequences are
   cosmetic: such a row's point is NaN, which only blanks its cell's bias, and a main-fit
   `DataError` is labelled `jackknife_refused` (m-c1). Keeping the package-GLM refit as
   columns behind a catch-all is fine, because it never reaches a verdict.
3. **B4 on one group per family and construction.** Sound, and it binds. The differential
   checks that the rule and the module's shared function agree on code paths, not on
   data-dependent cells. Every clause has a binding row, and my mutation was caught by both
   candidate clauses' witnesses. S-b's subset gives its pooled rows three pairs (10, 20 and 39),
   so the concatenation and start filter run there. The pooled functions are shared, so S-a
   needs no second count. The S-a comment says "the smallest count, the anchor and 39", but its
   groups sit at one count each; fix the comment (m-c2). On CI limits: about 300 + 190
   CPU-seconds (my S-b run: 171) on a job of about 7,600 CPU-seconds with a 180-minute timeout
   is under 7% more, and no shard holds both subjects. One limit stays: synthetic rows are
   all shown, so before the run no withheld row reaches the differential. After the run, the
   committed J = 4 groups in the subset will carry them.
4. **Clause (i) on the S7 percentile bootstrap with `>=`.** Sound. Under a lost draw the S7
   aligned fill is the harness's worst case for the candidate. The bootstrap of the mean paired
   difference is no less valid than the normal form at 2,000 draws. Moving from `>` to `>=` at
   −0.03 has measure zero for a continuous interval end. The design-test admissibility figures
   still use the normal approximation, which is close at these sizes.
5. **The pooled clause per configuration, bootstrapping the concatenated pairs.** Sound and
   conservative. Resampling across cells ignores the strata, so the spread between cell means
   enters the variance. That widens the interval and makes clause (ii) harder to pass, the safe
   direction for a candidate. The per-configuration conjunction is "the worse of the two" of
   plan 5.7 (m9).
6. **(C) moved into `few_cluster_candidate`, with reds owned by `X54-cluster-floor`.** Sound.
   A red candidate row is exactly what rule 5 reads as "not admissible there". It is a declared
   consequence, not a defect, so the `candidate not non-inferior` reading is right.
   `candidate_owners` holds every red candidate row, not only those below the admissibility
   count. That is consistent with rule 5 and needs no change.

### Remaining minors (close in the redeclaration commit; none blocks the pilots)

- **m-c1.** When the main fit raised a `DataError`, `candidate_c` labels the (C) row
  `jackknife_refused`. Label it `jackknife_error` (the main-fit failure) when `estimate is None`,
  so the withheld-by-cause table does not count a GLM singularity as an R5 refusal.
- **m-c2.** The comment on S-a's `DIFFERENTIAL_GROUPS` says three counts per group; the groups sit
  at one count each. Correct the comment.
- **m-c3.** `timing_table` projects at `PROPERTY_REPLICATES`, which is 4,000 before the
  redeclaration. Project at the R that `pilot-sizing.csv` picks, and also at 6,000, so the 1.25
  rule is read at the declared size.
- **m-c4.** `pilot-sizing.csv` lists predicted reds for the floor families only, not for the
  reported `tmle_stacked_d5` reading. Its cells are published verdict rows, so its predicted reds
  (lost share at J = 4 and 5) should be listed with their readings too.
- **m-c5.** `test_the_committed_runs_reproduce_the_shipped_floors` re-summarizes both committed
  artifacts in the fast tier: about 4.8 million rows, and about 10 minutes for S-a at the S-b
  rate I measured. Read the committed `property-summary` instead of re-summarizing, or keep the
  recomputation in the differential job. Fix this before the runs are registered; the pilots do
  not depend on it.

The pilots may run as written: `python -m tests.studies.few_cluster_floor_pilot {tmle|ltmle}
--jobs N`. With no `--output`, they write beside each declaration, as intended. Merge main again
(the #679 test-only change) when the redeclaration is committed.

## Confirmation (post-pilot, c141ba8f)

Verdict: **fix, then run.** Four blockers. None asks for a floor, threshold, margin, law,
ladder or R to move, and none needs a new pilot fit: B1 is regenerated from the committed raw
rows (`--from-raw`, then `--resize`), and B2 to B4 are code, plan and merge work.

Inputs read: `git diff 03ba966a..c141ba8f`, `7c52c1a3`, the committed pilot tables and
`pilot.csv.gz` of both studies, plan 5 / 5.1 / 5.2 / 5.8 / rev 3.6, `postpilot-d.md`, and
`docs/roadmap.md:465,547` on the branch. Checks run: `test_few_cluster_floor_design` and
`test_few_cluster_control`, 63 passed. I also ran a recomputation of the gate on the committed
pilot rows with withheld rows' SEs masked (`scratchpad/pp/shown.py`; it uses no new fits), and
`git diff HEAD...origin/main -- src/`.

### Blocking

**B1. The gate's "shown" draws include withheld draws, and decision 5 pairs two different sets.**
`property_verdicts.py:2157-2166` selects `np.isfinite(se) & (se > 0)` under `shown_only`. But
`few_cluster_floor.py:253-256` keeps the computed SE on a withheld row (`constant_arm_cell`,
`out_of_range`). On the gated arms of the pilot, almost every withheld row carries a finite SE:
in S-a only 1 of the withheld `t_reference`/`iid_t_control` rows has a NaN SE, and S-b has 50
`out_of_range` rows with finite SEs. So the gate reads withheld draws in both SE ratios. The
declaration text in both `regenerate.py` files, both property docstrings and postpilot item 9
calls these "the shown draws". Decision 5 then moved the sizing point to `shown_se_ratio`, which
is computed over `withheld == 0` (`few_cluster_floor.py:510`, read at `:1558`). The SD still comes
from the gate's interval over the finite-SE set. The author's own example shows the mismatch:
`drtmle_known` `equal10` J5 has a gate-centred ratio of 1.088, and 1.182 is the
`withheld == 0` point the sizing now reads. In the pilot this changes two control verdicts:
`tmle_stacked_known__equal10__j6__iid_t_control` goes from pass to fail (paired upper end
0.7996 to 0.8001), and `tmle_stacked_estimated__equal10__j7__iid_t_control` goes from fail to
pass (positive upper end 1.2018 to 1.1994). Both are at counts where a floor could be lowered.
The rows sit at J4 to J8 only, so no R or family figure moves.
*Fix:*
- Under `shown_only`, select `withheld == 0` together with a finite positive SE, so the shown
  set is the plan's shown-only set and matches `shown_coverage` and `shown_se_ratio`.
- Add a witness to `TestShownOnly` where withheld rows keep finite SEs and are excluded. The
  present filter fails it.
- Regenerate both `pilot-summary.csv` files with `--from-raw`, then run `--resize`, and update
  `PILOT_PREDICTED_REDS` from the result.
- Rewrite decision 5 and the J7 example (the shown point is 1.153, not 1.134).

**B2. The failure accounting reads a different statistic from the verdict, and it can raise.**
The shared `_few_cluster_rule` (`property_verdicts.py:2889`) has no shown-only form. On a cell
with a lost replicate, its S9m candidates (`property_failures.py:1667-1678`) and S5 candidates
(`:1741-1755`, through `se_ratio_sets` at `:808`) fill the lost ids and resample every
surviving row, NaN SEs included. `paired_se_ratio_interval` raises "finite and positive" on a
NaN SE (`TestShownOnly`'s first assertion shows this). After B1 the verdict reads the shown
subset and the worst case reads all rows, so they judge different statistics. S-a lost 105
keys at J4 to J7 in the pilot, and `regenerate.py:2169` runs the accounting before
`properties.csv` is written. Rows are saved first, so a raise costs the summary, not the run.
*Fix:*
- Give both floor modules a `PROPERTY_RULES` entry for `few_cluster_reference`, or a
  `shown_only` flag on the shared rule. Its S9m and S5 candidates take `k` from the unfiltered
  cell (lost only) and then drop withheld rows before `_completed_se` and `se_ratio_sets`.
- Test it on a pair with one lost replicate, one withheld NaN-SE row and one withheld
  finite-SE row. The present code raises. A mutation that keeps the withheld rows must disagree
  with the verdict's interval.

**B3. A red at the anchor needs a coded precondition and a declared consequence before the run.**
`declared_route` (`few_cluster_floor.py:1300-1301`) holds a red at or above the anchor under
`finite-sample (plug-in sizing)` once any string sits in `NO_DEFECT_DIAGNOSES`. At R = 6,000 a G1
red at the anchor has a point coverage below about 0.91. Plan 5's general rule needs shown
coverage consistent with 0.95, which such a red can never meet, so the general rule cannot
be what licenses this reading. The anchors exist "so a change there is visible" (5.1), and
the pilot already shows two visible changes:
- `tmle_in_sample_known` `equal10` J10 covers 0.900, against the committed 0.930 at 4,000 draws
  (z about 1.9);
- the fold-evaluated J10 paired ratio is 0.804 (99% CI 0.775 to 0.836), against the committed
  `tmle_cv_evaluation` 0.758 (upper end 0.767) at the same J and V = 5. The intervals do not
  overlap.

Plan 5.8 has no row for "the anchor is red and no code defect is found". A diagnosis written
after the run would then decide alone whether the shipped floor of 10 stands.
*Fix:*
- In `declared_route`, hold an anchor red under the chance reading only when a diagnosis is
  recorded **and** the cell agrees with its committed counterpart: the two-sample 99% interval
  of the difference holds 0. The counterpart is the cell of `clustered-few-cluster-tmle` or
  `few-cluster-cross-fitted-ltmle` at the same family, law and J. Compare coverage for a
  positive and the paired ratio for a control. An estimated configuration reads the committed
  oracle cell.
- Commit the counterparts' hits, draws and intervals as a constant read from those artifacts.
  Test it with a red that agrees (held) and one that does not (defect suspect), plus the
  mutation that skips the check.
- Add a plan 5.8 row (rev 3.7): an anchor red that disagrees with the committed anchor, with
  no code defect found, means the shipped floor is not supported for that family by the code
  that ships. `CLUSTER_INTERVAL_FLOORS[f]` keeps its value only under a new roadmap item that
  owns the re-measurement. The method-evidence page and F28 state the measured coverage at the
  anchor, and no page says the family is certified from 10.

**B4. Merge main before the run. It is no longer the test-only #679.**
`origin/main` now carries result-determining changes to code that S-a fits:
- `estimators/tmle.py` adds the plain-TMLE constant-outcome rule. A training complement with
  one binary outcome value now fits a `ConstantFit` instead of refusing. That moves the 31
  training-support refusals of stacked and fold-evaluated fits at J4 to J7.
- `_inference_status.py` and `inference/cluster.py` add `MINIMUM_FOLD_TRAINING_CLUSTERS`
  (4 for both mechanisms, X54 part (e)) on fold-evaluated fits whose status would be
  `influence_curve`.

Both must merge with the branch's `CLUSTER_INTERVAL_FLOORS`. On main, S-b's LTMLE changes are
hazard-only, which S-b does not use.
*Fix:*
- Merge, rerun the narrow design tests and a two-draw smoke of every key, and confirm that no
  J ≥ 10 cell's fit changes. The J10 fold-evaluated training complement holds 8 clusters, and a
  complement with one outcome class does not occur there.
- Record in `postpilot-d.md` that the J4 to J7 loss and withheld shares were measured before
  the merge. The predicted reds there stay records, and `red_cells.CLAIMS` follow the run.
- No re-pilot: every cell at or above an expected floor lost and withheld nothing.

### Minor

- **m1.** `control_pass_probability` (`few_cluster_floor.py:1436-1459`) multiplies the two
  clauses as if they were independent. Both read the positive's cluster SE, and an inflated
  cluster SE helps clause 1 while it hurts clause 2. The pass events are therefore negatively
  dependent, and the product overstates joint power. It only feeds the predicted-red list and
  the M5 plug-in, never a gate. *Fix:* say so in the docstring and postpilot, or take the joint
  rate from a paired bootstrap of the pilot rows.
- **m2.** `tmle_fold_evaluated` at J10 is a structural red, not a chance one. Its paired ratio
  is 0.80 to 0.81 whenever every validation fold holds exactly 2 clusters (J6 0.81, J8 0.78 to
  0.80, J10 0.80 to 0.81), against 0.75 to 0.76 at J9 and 0.73 at J15. *Fix:*
  - State in `regenerate.py` and postpilot now that the declared outcome for this family is
    F = 10 (`defect suspect: 10` until diagnosed).
  - Make the 0.804 against 0.758 comparison the first item of its diagnosis.
  - Better, run that comparison before S-a: about 400 draws of the committed and S-a
    constructions on shared seeds at `equal10` J10. A defect in the fold-evaluated SE path
    would otherwise force those cells to rerun.
- **m3.** Plan 5.1 still says "a cell where clause 1 cannot reach 0.90 power" and "pilot-based
  power at R = 4,000". *Fix:* in rev 3.7, say "both clauses, at the R the family's sizing
  picks".
- **m4.** `--resize` (`few_cluster_floor_pilot.py:435`) is correct only after a sizing-code
  change. After a verdict-code change such as B1, the summary itself is stale. *Fix:* say in
  the docstring and `--help` that a change to verdict code needs `--from-raw`.
- **m5.** The four J10 anchor reds in S-a share one set of 400 `equal10` draws (one draw serves
  every fit of a (law, J)). Every family reads low there together: in-sample known 0.900,
  stacked known 0.918, fold-evaluated known 0.913 and in-sample estimated 0.920, with J9 at
  0.93 to 0.945. *Fix:* say in postpilot that they are one event, not four, and that the run's
  `property` stream draws new samples.

### Rulings

**1. The four design changes.**
- *A control's predicted red reads both clauses.* Confirmed. Plan 5's general rule governs: a
  cell whose pass probability under the declared reading is below 0.90 is a predicted red. The
  control's declared reading has both clauses, and the M5 plug-in already used both. The one
  added row (stacked estimated `unequal_informative` J7) is right. Update the 5.1 wording (m3).
- *Sizing reads the shown-only SE ratio.* Right in intent, wrong as committed (B1). After B1,
  the gate, the sizing point and the SD read one set.
- *`--resize`.* Confirmed, with the m4 caveat. The design test rebuilds the sizing from the
  summary, which closes the loop.
- *The widened `control power` reading.* Confirmed. It covers clause 1, clause 2 and fewer than
  two shown draws. The last is an availability cause, so the roadmap sentence must say it.

**2. The `shown_only` rule.** Sound once B1 and B2 are fixed. Coverage stays all-draw (withheld
and lost draws are misses), so withholding cannot hide under-coverage. The SE ratios then
describe the interval a user sees. Selection on shown draws can only lower the empirical SD of
the shown estimates, which pushes clause 2 toward failure, the conservative direction. Both
arms of a fit share one trigger, so the paired ratio's intersection is that fit's shown draws.
At the pilot's withheld shares (at most 4.3%, at J4 and J5) the conditioning is small. Failing a
control with fewer than two shown draws is right: a control that cannot be read cannot license
a count. Such a cell's positive also fails G1 at that share.

**3. The three families short at the cap.** Confirmed as declared. M5 sets R at 6,000, records
the shortfall and moves nothing, and the plug-in and predictive figures are reported.
The defect-suspect route is right, subject to B3:
- `tmle_in_sample` is driven by its anchor;
- `tmle_fold_evaluated` is settled at F = 10 (m2);
- `drtmle_known` falls short only through the product. A lone red at J30 keeps its floor at 10,
  which is the stated price of "every count at or above passes".

**4. The open questions.**
- *Anchor reds with no owner until diagnosed.* Accepted. A defect suspect blocks registration
  until it is diagnosed, which is the declared process. B3 decides what a diagnosis may
  conclude, and m5 makes the four reds one event.
- *Can the fold-evaluated floor go below 10?* Not in this design. The J10 control cannot show an
  upper end below 0.80, and `family_floor` keeps the anchor when the anchor fails. Separately,
  main's training floor of 4 (B4) labels fold-evaluated fits at J4 and J5. With
  V = min(5, ⌊J/2⌋), their smallest training complement holds 2 clusters, so 6 is the lowest
  count this design could ever ship.
- *If in-sample J10 coverage near 0.90 is confirmed.* With 6,000 draws at 0.90 against the
  committed 0.930 at 4,000, z is about 5.4. That is a measured change at the anchor, not
  sizing noise. Under B3 the chance reading cannot hold it. The family's shipped floor of 10
  then loses its support in the code that ships, and the B3 row of 5.8 applies: diagnose what
  changed since `f4e0c604` (the PR A fixes, the declared-known path), and stop claiming
  certification at 10 until a new declaration measures it.

**5. The usual checks.**
- Every predicted red is a published row, keyed
  `RedKey(slug, "property", "few_cluster_reference/<cell>")` with owner `X54-cluster-floor`
  (in `owner_ids()`), by `test_every_predicted_red_has_a_reading_and_an_owner`.
- Each primary's `failure_bound` is `{"cleverly": 0.01}` (`few_cluster_floor_tmle.py:424`,
  `few_cluster_floor_ltmle.py:203`), asserted by the design test.
- Every gate is read by code, and both property modules pass `shown_only=True`. B2's
  accounting gap is the exception.
- No floor, threshold or margin moved in `03ba966a..c141ba8f`.
- The red readings are coded (`declared_route`, `red_reading`, `candidate_owners`), except
  B3's precondition.
- Budgets: S-a projects 42.9 CPU-h (43.2 at 6,000 everywhere) against 60 (limit 75), and S-b
  13.3 (14.9) against 22 (limit 27.5). They stand. B4's merge can add a few fits at J4 to J7,
  which is negligible.

**6. Main merge and the roadmap paragraph.** The merge is required before the run (B4). Before
registration, the `X54-cluster-floor` paragraph (`docs/roadmap.md:547`, with the lead sentence
at `:465`) must say:
- `control power` covers clause 1, a clause-2 joint red (the positive's shown-only SE-ratio
  upper end above 1.20), and a cell with fewer than two shown draws;
- "shown-only" means draws whose interval is shown (`withheld == 0`), as B1 makes it;
- the chance reading needs a recorded diagnosis **and** agreement with the committed anchor
  cell (B3); otherwise the red is a defect suspect;
- `tmle_fold_evaluated` is declared to keep F = 10 (m2);
- the d5 lost share at 4 clusters is the measured figure (pilot 11.8% for the estimated
  treatment GLM; the run's figure once it exists), in place of "12% to 20%".

Make this edit through the prose procedure in the same commit as the rev 3.7 text.

### Order

1. B1, regenerating the pilot summaries from raw.
2. B2.
3. B3 code and plan rev 3.7 (B3, m3).
4. Merge main (B4), then the narrow tests and the smoke.
5. Close m1, m2, m4 and m5.
6. A short check of the B1 to B4 diffs by this reviewer.
7. The runs.

## Re-confirmation (5d9688b3)

Verdict: **confirm. The runs may start.** B1 to B4 and m1 to m5 are closed. Three non-blocking
notes follow; none of them changes a gate, R, a floor or a threshold.

I read `c141ba8f..9739a674` and `07cdc073..5d9688b3`, and checked how the merge combines
`tmle.py` and `_inference_status.py`. On the plans side I read `2e88586` and `60797d4`, and on
the branch the roadmap paragraph (`docs/roadmap.md:563`). Checks run:
`test_few_cluster_floor_design` and `test_few_cluster_control`, 68 passed.

| finding | checked |
| --- | --- |
| B1 | `shown_mask` (`withheld == 0` and a finite positive SE) is the verdict's selection, and a witness covers withheld rows that keep an SE. The rebuilt `pilot-summary.csv` matches my own masked recomputation exactly: `tmle_stacked_known equal10 J6` control fails (paired upper end 0.8001), `tmle_stacked_estimated equal10 J7` control passes (positive upper end 1.1994), and `drtmle_known equal10 J5` reads [1.008, 1.441]. R and every family figure are unchanged, and there are still 65 predicted reds in S-a. Four J4/J5 known-configuration reds (stacked and fold-evaluated) now read availability, which their shares support |
| B2 | Both modules declare `few_cluster_rule(shown_only=True)` in `PROPERTY_RULES`. S9m and S5 take the lost count from the unfiltered arm and then drop withheld rows, and S9m pairs on the replicates both arms keep. `TestShownOnlyAccounting` covers a lost replicate together with NaN-SE and finite-SE withheld rows |
| B3 | `COMMITTED_CELLS` is checked against both committed `properties.csv`. `agrees_with_committed` is wired into `declared_route`, and a test covers both directions with the skip mutation. The pilot's fold-evaluated J10 control disagrees (tested). Plan 5.8 has the rev 3.7 row. The roadmap paragraph covers clause 2, fewer than two shown draws, `withheld == 0`, the agreement precondition, fold-evaluated F = 10 and the 11.8% |
| B4 | Merged. The fold training floor (`tmle.py:5712-5725`) applies only to the `influence_curve` status, so it composes with the per-family floors. A refit of every key at J ≥ 10 reproduces the pilot rows. Recording the J4 to J7 shares as pre-merge is right |
| m1 to m5 | Stated in the docstrings, `regenerate.py`, the `--help` text and postpilot |

One consequence of B3, intended and worth stating: at R = 6,000 a G1 red at the anchor has a point
coverage below about 0.91. Every committed anchor positive covers 0.924 or more, so the
two-sample interval excludes 0. A positive red at the anchor is therefore a measured change, not
a chance red, and the rev 3.7 row of 5.8 governs it.

### Notes (not blocking)

- **n1. An arm with no shown draws and a lost replicate makes the accounting raise.** At
  `property_failures.py:1708,1711`, the fill is the max or min of an empty shown arm, which is
  NaN, and `paired_se_ratio_interval` raises. The verdict already fails such a control. It
  cannot happen at the pilot's withheld shares (at most 4.3%). *Fix when convenient:* with fewer
  than two shown draws, return the complete-case leg as the worst case.
- **n2. Reds at J15, J39 and in d5 have no committed counterpart, so they are always defect
  suspects.** Accepted as the conservative default. A count with no comparison has nothing to
  agree with, and the plug-in risk is low. The lowest J15/J39 coverage at or above an anchor in
  the pilot is 0.9275 (in-sample known J15), and every such control sits far below 0.80.
  Declare the consequence in postpilot before registration, so that a red there is not left
  without one: such a red sends the family to a redeclaration, with its floor kept at the anchor
  meanwhile. If a counterpart is preferred instead, it must be declared before the run:
  - J15 agrees when it agrees with either of the committed J10 and J20 cells;
  - J39 compares with J30;
  - d5 uses the run's own `tmle_stacked` cell of the same configuration and count, through a
    paired difference on the shared draws (the independent two-sample form is too lenient
    there).

  Either choice is acceptable. Choosing after the run is not.
- **n3. The 400-draw fold-evaluated J10 comparison (m2) was not run before S-a.** Accepted. F = 10
  is declared whatever the comparison finds. Fold-evaluated fits are separate keys, so if the
  comparison finds a code defect, only those keys rerun under the defect exception, without
  disturbing other families. Run the comparison before registration as the first item of the
  diagnosis, as rev 3.7 declares.

The runs may proceed: S-a at about 43 CPU-h and S-b at about 13 CPU-h on the local queue.

## Post-run ruling

Inputs: `postrun-d.md` (`ec143911`), the committed S-a `properties.csv` at `d4fbd52e`, and plan
rev 3.7 section 5.8. I re-read the d5 J10 to J20 cells and every red at J ≥ 10 from the committed
summary. The only red at J ≥ 10 is
`tmle_stacked_d5_estimated__unequal_informative__j10__iid_t_control`.

Verdict: **the proposal is consistent with the declaration and statistically sound. Register the
five families, with four conditions (P1 to P4).**

### Consistency with the declaration

- The rev 3.7 row of 5.8 for a red at or above the anchor with no committed counterpart applies
  per family. It says the family's floor stays at the anchor, the family goes to a
  redeclaration, and no floor below the anchor ships *for it*. A d5 red folds into
  `tmle_stacked` alone. `declared_outcome` gives the other five families `lowered` (6 / 8 / 8 /
  6 / 4) whatever happens to `tmle_stacked`. Registering them now is the declared outcome, not a
  departure. The runner brief's "registration stops here" was an operational hold, and it does
  not reach beyond the family under redeclaration.
- Holding `tmle_stacked` at its shipped 10 is the declared consequence. The two-covariate cells
  alone would reach 7, and 7 must not ship.
- The other routes read as declared:
  - in-sample TMLE: (C) refused with its measured reason (clause (i) fails at `equal10` J6);
  - in-sample LTMLE and cross-fitted LTMLE: (C) an option from 6 and from 10;
  - (B) is not adopted, because it loses `tmle_stacked` (calibrated counts A 5, B 2, C 5).
  
  Every red below a floor carries its declared reading under `X54-cluster-floor`.
- **Deferring the stacked jackknife option is a departure,** because 5.8 says an admissible (C)
  ships as an option. It is a conservative departure: it withholds a construction and does not
  widen a claim. It is right while the family's (A) reading is under redeclaration, since the
  (C) admissibility was read against that (A) on the same configurations, d5 included. It must
  be recorded as a departure (P2).

### Statistical soundness

The red is genuine, not chance. The positive's SE-ratio interval [1.062, 1.390] lies wholly
above 1, so the estimated d5 cluster SE is conservative at 10 clusters. That is exactly what
clause 2 exists to catch: an inflated cluster SE can fake clause 1. The d5 estimated positive's
SE ratio stays significantly above 1 at J15 (1.048 [1.023, 1.076]) and J20 (1.048 [1.024, 1.074]).
This is the projection slack that plan 2.6 remark 1 predicts for an estimated mechanism with a
misspecified outcome regression. At J10 a heavy upper tail is added on top. Coverage is not at
risk (0.956, lower end 0.949). What fails is that the control cannot be licensed at that cell.
No reading would honestly call it `finite-sample (plug-in sizing)`, so leaving it unowned until
a redeclaration owner exists is correct.

### Conditions

- **P1. The owner of the d5 J10 red.** A new owner such as `X54-stacked-d5-redeclaration` is the
  right ledger form of "the family goes to a redeclaration". It needs:
  - a row in the roadmap's Red-cell owners table and a paragraph, through the prose procedure,
    whose reading is `redeclaration`, never finite-sample or chance;
  - `NO_DEFECT_DIAGNOSES` to stay empty.
  
  In code, name exactly this one row, for example in a one-entry `REDECLARED_REDS` map read by
  the post-run test and the ledger. Add a test that any other unowned red still fails. Do not
  edit `declared_route`'s result.

  The follow-up row's diagnosis should cover the SE tail (largest SEs, median or trimmed SE
  ratio, near-separation of the five-covariate treatment GLM) and the slack seen at J15 and J20.
- **P2. Record the stacked (C) deferral as a departure.**
  - Plan rev 3.8 and the method-evidence page record it. `SHIPPED_JACKKNIFE` carries the
    deferral explicitly, and the post-run test compares the shipped map with `declared_outcome`
    plus that one named departure.
  - The redeclaration decides the stacked (C) status.
- **P3. Fix the scope of the redeclaration now.** Rule 3 reads every compared family jointly.
  - If the redeclaration reruns `tmle_stacked`'s part (c) comparison and (B) then won there,
    (B) would win every compared family. Rule 3 would then adopt it and recompute the five
    floors just registered.
  - Declare before the redeclaration either:
    - (a) the stacked part (c) result stands as measured (A wins), and the redeclaration covers
      only the floor and control reading; or
    - (b) the five registrations are conditional on rule 3, with the recomputation declared as
      the consequence.
  - I recommend (a). (B) lost stacked 2 to 5, and the d5 red does not bear on part (c).
- **P4. Docs and status text.**
  - Stacked TMLE's page states that its floor stays 10 pending the redeclaration. It also states
    the d5 estimated reading at 10 clusters: SE ratio 1.158 [1.062, 1.390], conservative, with
    the control unlicensed.
  - F28 records the red.
  - The roadmap paragraph's pilot 11.8% becomes the run's 13.4% at J4.
  - `SHIPPED_JACKKNIFE` changes in-sample TMLE to refused, with the measured reason.

### What else waits

Nothing beyond P1 to P4.
- The m2 fold-evaluated comparison is no longer needed. Its trigger (a red fold-evaluated J10
  control) did not occur, and the run's J10 paired ratios (0.761 known, 0.772 estimated) sit at
  the committed 0.758. The pilot's 0.804 was the shared-draw event noted in m5. Record that in
  the method-evidence page.
- Both J10 anchor reds the pilot predicted passed (in-sample known covers 0.934, committed 0.930).
- S-b has no red and registers with the five.

## Post-run ruling 2

Inputs: `postrun-d.md`, "Registration under the post-run ruling" (`441f3d43`); S-a's
`performance-tests.csv` at `d4fbd52e`; S-b's at `3a64ef44`; the committed primaries of
`clustered-few-cluster-tmle` and `few-cluster-cross-fitted-ltmle`; and the study targets
(`TARGET = "ate"`, `LTMLE_TARGET = "ate_regimen[always vs never]"`, S-b `CONTRAST_NAMES[0]`).

Ruling: **(b). The X54 floors are certified for the measured contrast only. Arm means and every
other estimand keep their pre-X54 floor until cells measure them.** Under that scope, the J10
`ey_regimen[never]` red sits below the arm-mean floor of 20. It reads `below floor
(finite-sample)` under `X54-cluster-floor`, an existing reading whose definition it meets.
Reject (a). Use (c) only as the fallback described below.

### Why not (a)

No reading for a primary red was declared before the run, and adding one after seeing the red
is what B3 exists to prevent. The section 5 general rule also excludes a finite-sample reading
at or above a floor. That rule needs the shown coverage to be consistent with 0.95 and the
SE-ratio interval to hold 1. Here coverage is 0.914 [0.889, 0.935], which excludes 0.95, and the
SE ratio is 0.887 [0.834, 0.947], which excludes 1. A sizing story is plausible: a true coverage
of 0.925 fails this gate at R = 1,000 about one time in three. But "plausible" is not a declared
reading.

### Why (b)

Every property cell of both studies reads one contrast: the ATE for point TMLE, and
`ate_regimen[always vs never]` for both LTMLE families. A floor certifies "every count from F
passes", and only the contrast was measured at every count. The package floor applies to every
estimate of a fit. Lowering it on contrast evidence alone would extend a claim the data do not
support. Here the one arm-mean measurement below the old floor fails, and its SE understatement
(0.887) is larger than the ATE's at the same count (0.908 on the primary, 0.917 in the property
cell). That is the expected direction: a cluster effect partly cancels in a contrast and enters
an arm mean in full.

The shipped LTMLE floor of 20 had arm-mean support. The committed primaries pass
`ey_regimen[always]` and `[never]` at J20 (0.931 to 0.947). So keeping 20 for arm means takes
back no claim.

This is not a defect signal: the bias is null (−0.0055 [−0.0140, 0.0030]), `ey[always]` and the
ATE pass on the same draws, and the SE trend is monotone toward fewer clusters.

### What it requires

- **R1. The floor is per estimand.** `CLUSTER_INTERVAL_FLOORS` applies to the contrast an X54
  study measured. Every other estimate of the fit keeps its pre-X54 floor:
  - 10 for point TMLE;
  - 20 for LTMLE;
  - DR-TMLE: the pre-X54 floor for the known mechanism.
  
  Below that floor, such an estimate keeps `"few_cluster_plugin"`, an experimental label on the
  shown interval. That is the existing behaviour for counts no study measured, not a new
  approximation.
  
  This is a status and label change only. Labelled intervals stay shown, `trigger_of` does not
  read that status, and no study row or verdict moves. No rerun is needed.
- **R2. Status text and docs.** The status text, inference.md and the family pages state each
  floor with its estimand: "from 6 clusters for the ATE contrast; arm means from 20". F28's
  table gains: "in-sample LTMLE arm means at 10 clusters: measured coverage 0.914 [0.889, 0.935],
  SE ratio 0.887 (`few-cluster-floor-tmle` primary)".
- **R3. The owner text.** Extend the `X54-cluster-floor` roadmap paragraph so that its
  below-floor readings also hold the primary's truth rows below the estimand's floor. That is a
  scope sentence, not a new reading.
  
  In code, the ledger claim reads the row's estimand floor. Add a test that an arm-mean primary
  row at or above its floor, red, stays unowned. The mutation that reads the contrast floor must
  hold it, and the test must fail on that mutation.
- **R4. A follow-up roadmap item for arm-mean cells.** It must name the estimands and counts.
  Until it exists, no page claims arm means below the old floors.
- **Fallback (c).** If per-estimand floors cannot land in this PR, hold `ltmle_in_sample` at 20
  for every estimate, with the red under the same reading. The arm-mean floor is then 20 for
  all. Apply the same choice to `ltmle_cross_fitted` and the point families (next section), so
  that no family claims a non-contrast estimate below its old floor.

### The rule that should have existed

Yes, two rules were missing.
1. Section 5.8 says what a passing count certifies, but it never named the estimand. It should
   have read "certifies the measured contrast". Other estimands must be measured or keep the
   old floor. This is the substantive gap, and it touches every family, not only in-sample
   LTMLE.
2. Every gated row of a study needs a declared red reading. The primary was gated with none.
   Add both rules to plan rev 3.8 as declared corrections of omissions, made after the run. Mark
   them as such. Neither one moves a gate, threshold, R or measured verdict.

### S-b

S-b's primary passes all five estimands at J10 `equal40`. Its lowest is `ey_regimen[always]` at
0.926 [0.902, 0.946]. So there is no red, but the same gap exists. The cross-fitted LTMLE floor of
4 rests on contrast cells alone. Arm means were measured only at J10 (here) and J20 (committed),
never at 4 to 9 or 11 to 19, so they cannot take 4. Under R1, the floor of 4 holds for
`ate_regimen[always vs never]`, and every other estimate keeps 20. That includes the second
contrast, `ate_regimen[treat then continue if l2 positive vs never]`, which no property cell
measured. The same holds for the point families: 6 / 8 / 8 for the ATE, 10 for ATT, ATC, arm means
and ratios. Register on that basis.

After R1 to R4 (or the fallback), the five families register as ruled in "Post-run ruling".
`tmle_stacked` is unchanged: 10, redeclared.
