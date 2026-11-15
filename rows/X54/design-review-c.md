Verdict: fix then run.

# X54 PR C, S-e `few-cluster-fold-variance`: pre-run design review

Branch `claude/x54-part-c` at `f29e51e6` (worktree `/home/user/x54-c`), diffed against the
merge-base `46af5337`. Plan rev 3.2, sections 2.4, 3.3, 4.3, 4.6, 5 (intro), 5.3, 5.8, 5.9 and 9.
Rules: `CLAUDE.md`, `docs/development/method-benchmarking.md`, `testing-strategy.md`.

Severity counts: 2 blocker, 3 major, 5 minor.

Scratch scripts behind the numbers below are in
`/tmp/claude-0/-home-user/e8737d77-e897-565f-886f-50c220be171d/scratchpad/`, run with
`PYTHONPATH=/home/user/x54-c/src:/home/user/x54-c`. They read the committed pilot
`tests/canonical/few_cluster_fold_variance/pilot.csv.gz`:
`defl.py` (deflated-control power by deflation factor), `pred.py` (predictive family figures),
`oldnew.py` (refit-lost audit), `repro.py` (pilot reproduction on the branch and on `origin/main`),
`known.py` (oracle learner against `treatment_probabilities=`), `sweep_pooled.py` and
`plot_pooled.py` (capability rows and plots on a pooled constant-fold fit), `smoke.py` (20-key
property smoke), `prim.py` (primary calibration probe, own seeds), `scan.py` (refusal text in
committed artifacts), and `mut1/` (mutation of the learned-rule conjunct).

## Verified, no finding

- **The src change is correct where it applies.** `cross_fit_companion` already returns
  `ConstantFit` for any cross-fitted binary outcome fold with one value (`_nuisance.py:1142-1158`,
  `outcome_constant` at `_nuisance.py:2650-2693`). For a pooled plain TMLE the preflight was the
  only gate. The change relaxes that gate and nothing else. It keeps the refusal of a sample with
  no unit in a class, where every complement is constant, and the refusal of a complement that
  lacks an arm. The nonzero witness checks that the stranded fold's initial predictions are
  exactly 0 on rows that are events. It covers the stacked and fold-evaluated paths. Its mutation
  (`constant_outcome=False`) turns the fit back into the refusal. Removing the `_assessment_method`
  conjunct fails three DR-TMLE tests (`mut2`).
- **No registered study moves.** Neither refusal text ("needs each outcome class in at least
  two", "training complement contains no observed outcome") appears in any string column of any
  committed parquet under `tests/canonical`, nor in any of its 785 CSV files (`scan.py`). Lost draws
  are recorded with their message (`failures.csv`, `property-failures.csv`). The bootstrap drops
  a raising replicate silently (`inference/bootstrap.py:862-867`), and replicates do run the
  preflight (`_repeat_draws`). But no registered study bootstraps a cross-fitted plain TMLE of a
  binary outcome: `known_mechanism_properties`, `full_refit_bootstrap_properties` and
  `support_cases` bootstrap in-sample fits, and the long-horizon studies are LTMLE, which has its
  own preflight. Learned-rule, C-TMLE, DR-TMLE, AdaptiveIPTW and dose studies keep the refusal.
- **The change belongs in this PR.** Plan 3.3 authorizes it, with a test and its mutation. The
  plan's premise ("as the stacked path does") was wrong: before this change the stacked pooled
  path refused too. Covering both paths is the consistent fix. Its wider reach, to iid stacked fits,
  is why M1 asks for sweep coverage.
- **The refitted pilot is committed, and the sizing reads it.** The old pilot (`7c8d319a`) lost 43
  draws: 33 in `equal10__v2_j4` and 10 in `cluster_covariate__v2_j4`. Thirty-nine were
  complement-level refusals and four were the sample minimum. Every non-lost row is unchanged
  (maximum absolute SE difference 0.0). Four refitted draws reproduce exactly from their seeds.
  The design test reads the committed refitted file through `pilot.read`, so every pass
  probability and predicted red comes from the refitted pilot. The pilot also reproduces bit for
  bit on 60 draws, on the branch and on `origin/main` with the branch's src patch (`repro.py`).
- **IID control.** Both arms take the same fold-centred curve, so the paired ratio isolates the
  aggregation (`draw_arms`, `cross_validated_variance(..., None)` against `cluster`). An inert
  aggregation, which falls back to `cluster=None`, gives a ratio of exactly 1. The exact
  order-statistic interval (deviation 3) is valid for i.i.d. continuous ratios and needs no
  resampling seed, so it is better than the bootstrap. The lost-draw fills are monotone and
  correct.
- **"Fail the whole positive rule" is a valid must-fail control** (deviation 2, the form). The
  control's job is to show that the instrument that certifies a cell can see an underestimated
  variance. With the upper side ungated, the plan's form (variance-ratio upper end below 0.8649)
  had no power wherever the positive tail lifts the ratio. The rule-level form is the right
  generalization. Its accounting (`_deflated_candidates`, each gate at its most passing fill) is
  conservative in the right direction. Its power at one cell is the problem (B1).
- **Seeds** are distinct named streams: `SEED`/`RESAMPLING_SEED` unused elsewhere; property
  `stream_seed(STUDY, "property_sample", ...)`, pilot `"pilot"`, verdict seeds labelled
  `variance_ratio`, `se_ratio` and the IID pair. **The command** takes `--output`, `--jobs` and
  `--fresh` only (`declared_run.run`), and the README's smoke uses the shared smoke form. **Every
  file the run writes** goes through `publish_run`'s copy, and `pilot.csv.gz` is not among the
  names it overwrites. **Clause bindings** list the five live clauses. The pooled clause has no
  cells, so it carries no binding.
- **R = 8,000 everywhere** (deviation 5): `PROPERTY_REPLICATES` and
  `test_the_declared_replicates_are_8000_everywhere`. The figure at 4,000 is 0.8465, inside the
  design test's tolerance of 0.005 around 0.850. Plug-in family products at 8,000 are 1.000
  (estimated, above 4) and 0.9972 (known, above 6), recomputed.
- **Rule tables in study files, mapping after the run** (deviation 4): as plan 3.3 says. Plan 5.8
  names the code each outcome needs.
- **Primary.** I ran 600 draws of `equal10`, V = 5, J = 20 on my own seeds (`prim.py`). SE ratios
  read 1.004, 1.048 and 1.020 for `ey0`, `ey1` and `ate`, with coverage 0.947 to 0.948, against the
  harness band of 0.8 to 1.2. No primary red is in prospect.
- **Pipeline smoke** (`smoke.py`, 20 keys per cell): rows, summary, the declared rule verdicts
  (equal to the module verdicts) and `training_floor` all run. The smoke costs 0.055 core-seconds
  per key, so the 96,000 keys need about 1.5 CPU-h.
- Fast checks: `test_few_cluster_fold_variance_design.py`, `test_fold_policy_rules.py`,
  `test_study_provenance.py` (275 passed), `test_documentation_prose.py` (25 passed).

## Findings

### B1 (blocker). The estimated floor is a coin flip on a control that R cannot repair

`deflated_control` of `equal10__v2_j12` fails the rule with probability 0.555
(`DEFLATED_PREDICTED_PASS`). Under `training_floor`, a pass there moves the estimated floor from
4 to 8. Plan 4.6 sizes a floor family with both control clauses included. That probability, for
the estimated configuration above its predicted floor, is about 1.000 × 0.555 × 1 ≈ 0.55,
against the required 0.95. `test_the_family_products_are_the_plan_s` multiplies the positive
gates only, so it does not show the shortfall.

More replications make it worse. The deflated arm's coverage there is 0.9275 on 1,600 pilot
draws. At 8,000 draws the exact lower end clears 0.92 from a true coverage of about 0.9275, so
the control's power tends to 0 as R grows. The answer to "should R change" is no.

The declared reading also does not follow. At that cell the positive is conservative (variance
ratio 1.31, shown coverage 0.955), so an interval 15% narrower still covers 0.927 and meets the
claim the rule certifies. The instrument is not blind there. The deflation is too small against a
conservative positive. Reading the floor above the cell turns a property of the control into a
property of the estimator.

Fix: size the deflation from the committed columns, which needs no refit. At 0.82² the deflated
coverage at `equal10__v2_j12` is 0.921 (estimated) and 0.915 (known), and the plug-in power is
1.000 in every cell of both configurations. At 0.80² it is 0.916 and 0.905 (`defl.py`). Choose
one (0.80² keeps more margin against pilot noise; SD about 0.0065 at 1,600 draws), and record it
in plan rev 3.4 as a control-power sizing made from the pilot before the run. The alternative it
targets, an SE 18 to 20% too small, sits outside the SE-ratio band. Add the control clauses to
the design test's family product and assert at least 0.95. Then either restore plan 5.8's reading
(a must-fail pass means nothing ships and the study is redesigned), or keep the cell-level
reading with the plan's sign-off (M2). Either way, `DEFLATED_PREDICTED_PASS` should be empty.

### B2 (blocker). The predicted reds have no owner the ledger accepts

Plan section 5 assigns a `finite-sample` red to F28 "in the Red-cell owners table". `F28` is not
a row of that table (`docs/roadmap.md:401-`, read by `red_cells.owner_ids`), and the branch adds
no other owner. A red row owned by F28 would therefore fail `test_red_cell_ledger` ("which the
roadmap's id column does not list"). The `reporting` policy publishes five predicted reds: both
2-training cells in each configuration, and known `equal10__v2_j8`. Any positive cell below a
floor the run reads is also red. None of them has a named owner, and `regenerate.py` names none.

Fix: follow PR B's precedent (`X54-supplement-width`). Add an owner row now, for example
`X54-training-floor`. Its acceptance text should name the cells and the legs it covers (G1 and the
coverage band of a positive cell below its configuration's `T*`). It should say that a red
variance-ratio lower end, a red control or a red at or above `T*` is a defect suspect, and when the
owner closes. Map `PREDICTED_RED` and below-floor cells to it in code. Assert in the design test
that the id is in `owner_ids()`. The `CLAIMS` entries land with the rows. Main already carries the
table edits of PR B (M3).

### M1 (major). The new behaviour has no capability-sweep kind

The change creates a new reachable state, a pooled cross-fitted plain TMLE with
`outcome_constant_folds` set, stacked and fold-evaluated. Before this change that state was
refused. `KINDS` has the per-arm, constant-arm and DR-TMLE-pair kinds only. I ran the sweep and
the plot matrix on both new fits (`sweep_pooled.py`, `plot_pooled.py`). `problems()` is empty.
Twelve rows answer, among them refute, benchmark, evalue, marginal bounds and truncation. Each plot
draws or refuses by name. The behaviour is supported, but nothing pins it.

Fix: add `constant_fold` (stacked, ATE) and `cv_evaluation+constant_fold` (fold-evaluated,
`ate`/`ey1`/`ey0`, since `rr`/`or` refuse under `cv_evaluation`) to `KINDS`, with the twelve
rows as `must_run`. `test_no_plot_crashes_on_a_capability_sweep_kind` then covers the plots.

### M2 (major). The plan and the declaration disagree, and one route is prose only

Plan 5.3 still declares the deflated control as "its variance ratio's 99% upper end below 0.8649.
Unchanged; power at least 0.987". The implementer's audit finds no power in 6 of 12 cells. The
plan does not list `known_deflated_control`. Plan 5.8 says a passing must-fail control means
nothing ships. `regenerate.py` instead lets that cell certify nothing, unless the control passes
at 16 or 24 training clusters or in more than two cells. Plan 5.9 says 20 CPU-h, against a measured
1.5. The "cannot license" condition is prose: no function reads it off a summary (S-i review m1
raised the same point).

Fix: write plan rev 3.4 (deflated form and factor, the known control, the 5.8 reading, the budget)
before the run. Add a function that maps a summary to its declared route (floors, licensing,
defect suspect), tested on constructed summaries with a mutation for each branch.

### M3 (major). The run must be on the code that merges

The branch is 191 commits behind `origin/main`. Main changed `estimators/tmle.py` (+164),
`_nuisance.py`, `inference/influence.py` and `inference/results.py` since `46af5337`. My check
found 60 pilot draws bit-identical on main with the branch patch, so the merge is probably
result-neutral. But a run on the unmerged branch records a manifest for code that never ships.
Rule R6 checks only that `HEAD` equals its upstream. Main also holds the Red-cell owners rows that
B2 builds on.

Fix: merge `origin/main`, rerun the fast suite and the design test (the pilot readings must not
move), then run.

### m1 (minor). The learned-rule conjunct has no test

Removing `and self.learned_rule is None` from `constant_outcome` leaves
`test_fold_policy_rules.py`, `test_learned_rule_refusals.py` and `test_constant_target_in_fold.py`
green (202 passed, `mut1`). Fix: add a learned-rule TMLE on the stranded draw of
`TestAPlainTMLETakesTheRule` that must still refuse with the learned-rule remedy. One C-TMLE or
AdaptiveIPTW case would pin those names too. They share the conjunct the DR-TMLE test covers.

### m2 (minor). A reader page is now false

`docs/user-guide/methods-learners.md:383-385` says each training complement must hold "both
observed outcome classes of a binary outcome". For a plain TMLE of a discrete treatment that is no
longer true. Fix: rewrite the sentence (plain TMLE: each class in one unit, and a complement with
one value predicts it). Link the owning section of `point-treatment-tmle.md`, and run the prose
procedure.

### m3 (minor). The predictive family figures are not reported

Plan section 5 says the design test "reports both figures". Integrating only the pilot coverage
(Jeffreys) gives predictive family figures of about 0.71 (estimated, above 4) and 0.63 (known,
above 6) (`pred.py`). The weakest cells are known `equal10__v5_j20` (0.86),
`cluster_covariate__v5_j10` (0.90 known, 0.91 estimated) and estimated `equal10__v2_j8` (0.93).
The rule still gates the plug-in figure. Fix: report the predictive figures in the design test and
`regenerate.py`, so a chance red at 16 or 24 is read against them.

### m4 (minor). The "known" configuration is an oracle learner, not a declared mechanism

`fit(known=...)` passes `OracleTreatment` as the treatment learner, so the package records
`treatment_mechanism="estimated"`. The planned `MINIMUM_FOLD_TRAINING_CLUSTERS["known"]` will
key on `treatment_probabilities=`. On 9 draws over three cells, psi, SE and status are
bit-identical between the two (`known.py`), so the evidence transfers. Fix: switch to
`treatment_probabilities=`, or add the identity as a design-test witness. Correct the docstrings
that say "declared known".

### m5 (minor). Stale figures

The budget is declared at 20 CPU-h against a measured 1.5 (keep 20 as the ceiling, but state
both). `PROPERTY_REPLICATES`' comment and the plan quote 0.850 at 4,000, where the computed value
is 0.847. Fix: update the text.

## Confirmation (redeclaration `e060c347`, on the main merge `567b5960`; plan rev 3.4 `d8de795`)

Verdict: fix then run. One declarative item remains (c-M1). It touches no estimator, law, R or
gate, and the implementer can close it without another review if it is done as written.

Each finding is fixed in code and tests:

| finding | checked |
| --- | --- |
| B1 | `DEFLATION = 0.80**2`. `derive_deflated` rebuilds both deflated arms from the committed positive columns. `test_the_deflated_controls_fail_the_rule_in_every_cell` asserts power at least 0.999 in all 12 cells of both configurations. The mutation at 0.85² reads a power between 0.4 and 0.7. `family_with_controls` multiplies every deflated and IID control into the plug-in family (1.000 estimated, 0.997 known) and asserts at least 0.95 |
| B2 | Roadmap row and paragraph `X54-training-floor`. `RED_OWNER` and `PREDICTED_RED_OWNERS` are in the study module. The design test asserts the id is in `owner_ids()` and that every predicted red sits below its predicted floor. A predicted red's variance-ratio lower end passes with probability 0.998 to 1.000 (known `cluster_covariate__v2_j4` is the lowest at 0.9977), so the owned route is the expected one |
| M1 | Kinds `constant_fold` and `cv_evaluation+constant_fold`, with the twelve rows as `must_run`. The sweep and the plot matrix pass on both (36 passed) |
| M2 | Plan 5.3, 5.8, 5.9 and rev 3.4 are updated. `declared_route` returns `unlicensed`, `calibrated`, `training floor` or `defect suspect`, with a test per branch and cross-configuration mutations. Plan 5.8's strict reading is restored: a control that fails its job in any cell withholds the configuration |
| M3 | `origin/main` is merged (merge-base equals `origin/main` at `619ce112`), and the pilot readings still reproduce in the design test |
| m1 | `test_a_learned_rule_fit_keeps_the_refusal`. Removing `self.learned_rule is None` now fails it (checked on a mutated copy) |
| m2 to m5 | The reader page is rewritten and the prose test passes. Predictive figures 0.718 and 0.646 are asserted. The known configuration uses `treatment_probabilities=`, with an oracle witness that also asserts `treatment_mechanism` is `known` against `estimated`. The figures are updated |

Nothing new is broken. `test_few_cluster_fold_variance_design`, `test_fold_policy_rules`,
`test_red_cell_ledger`, `test_documentation_prose`, `test_study_provenance`, `test_sweep_coverage`
and the plot matrix give 668 passed. The new sweep and plot cells give 36 passed.

### c-M1 (major). Declare the reading of a chance red at or above the predicted floor

The predictive family figures are 0.718 (estimated) and 0.646 (known). So there is roughly a
one-in-three chance (known) that a cell above the predicted floor reads red by chance. The weakest
are known `equal10__v5_j20` (0.87) and `cluster_covariate__v5_j10` (0.91). R is already at the
ceiling, and the plan gates on the plug-in figure by design (section 5), so neither R nor the gate
should change. But two of the routes such a red takes are not declared correctly.

1. **A chance red at 6, 8 or 16 training clusters.** It raises the floor (correct and
   conservative under plan 5). Its cell is then held by `X54-training-floor`. But the owner's
   reading says the cause is nuisances "fitted on 2 to 6 training clusters". At 8 or 16 that
   publishes a mechanism the run did not show.
2. **A chance red at 24.** It leaves no qualifying count, so `declared_route` says
   `defect suspect`. Diagnosis comes first, which is right. Nothing says what ships if the
   diagnosis finds no defect, and the red-cell rule forbids a rerun. The reading would then be
   decided after the verdict.

Fix, before the run, in code and in the roadmap row:

- Give the owner a second reading for a red cell at or above its configuration's
  `PREDICTED_FLOOR`, with a passing variance-ratio lower end. Call it `finite-sample (plug-in
  sizing)`. Its row text cites the predictive figure and does not name the training-complement
  mechanism. `declared_route` returns that reading per owned cell (for example `owners[name] =
  (RED_OWNER, reading)`).
- Name a non-monotone pattern (a red count above a passing count of the same configuration) as
  that reading's signature, since the training-complement mechanism is monotone in the count.
- Declare the no-defect outcome of a red at 24. The configuration ships no
  `MINIMUM_FOLD_TRAINING_CLUSTERS` entry. Its estimates keep the existing cluster floor, from
  S-a and `CLUSTER_INTERVAL_FLOORS`. The evidence page and F28 record "no certified training
  count for {c}" with the cell's readings. The red cell is held by the same owner under the
  finite-sample reading. Add it as a fifth `declared_route` outcome (for example
  `no floor (finite-sample)`), reached only through a recorded diagnosis flag. Write a test and
  a mutation for it, as for the other branches.
