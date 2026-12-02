# X130 Part B: implementation and study design review B2

Re-review of cleverly-tmle `claude/project-thread-vt4nh2-b` at `8feea8319`, against
`impl-review-B1.md`. The fix commits run `c5e692423..8feea8319`; `c5e692423` merges main.

## Verdict

**Ready for a runner once the head is smoked.** Every B and M finding of review B1 is fixed. The
new code changes are correct:

- m3.4: a two-level factor reports one cell model;
- m4: `"all"` runs the checks that apply;
- m5: a fit that passes both groups and units is thinned by whole clusters;
- the h1 relaxation is justified and is not gaming.

Deferring registration matches Part A's precedent. Two minor items remain. The M3 confirmation is
not yet recorded in the plan or the design test (m1). The head must be smoked before the brief,
which is `guide/studies.md` step 3 in any case (m2). Neither changes code, a threshold or a seed.

Counts: **0 B, 0 M, 2 m, 3 N.**

### What was run (about 11 CPU-minutes)

- 401 tests passed in 314 s (9.3 CPU-minutes), `-n 2`, `OMP_NUM_THREADS=1`:
  - `tests/unit/test_learner_assessment_dose.py`;
  - `tests/unit/test_learner_assessment_dose_design.py`;
  - h1 (`test_point_vector_treatment.py::test_h1_...`);
  - `test_learner_assessment.py`;
  - `test_test_tiers.py`, now green after main's `97ac0d704`;
  - `test_docs_map.py`;
  - `test_study_provenance.py`;
  - `test_method_evidence.py::TestDeclaredRules`;
  - all of `test_method_evidence.py::TestPropertyDifferential`, including
    `test_the_differential_runs_every_perturbation` on the dose module.
- Probe `/tmp/claude-0/b-impl-review/probe_key.py`: one smoke-stream `dose_ladder/Q-ok-M` key
  through `properties._fit_key` at the head. It exercises the new `tool_seed` path and the B5
  extras. It writes exactly its declared cells in 24 CPU-seconds, which matches the design test's
  24 s.
- Read `b-pilot/m3-confirm/` (`confirm.py`, `rows.jsonl`, 160 rows):

  | pipeline | upward rejections | CPU-s per key |
  | --- | --- | --- |
  | Q-ok | 0 of 40 | 107 |
  | Q-ins | 11 of 20 | 26 |
  | Q-ok-C | 1 of 40 | 113 |
  | Q-ins-C | 11 of 20 | 28 |
  | Q-ok-M | 1 of 20 | 9 |
  | Q-ins-M | 16 of 20 | 24 |

  These recompute from the rows and match the implementer's summary. The rows use the declared
  pipelines (`cells.ladder_sample`, hence `laws.hazard_learner`) on a disjoint stream
  (`stream_seed(STUDY, "m3_confirmation", ...)`).

## Review B1's findings

| B1 finding | fixed by | check |
| --- | --- | --- |
| B1 differential listing | `eab5ef3e6`: `SYNTHETIC_MODULES` lists the module; `role_of` makes rows and `declared_cells` agree; C1, C2 and C4 are bound by `control_witness_rows` with a mutation control | The whole differential class passes. Fixed. |
| M1 T6c mutation | `e65b6a4bc`: an exact Thm. 1 witness. The PIT of `A \| W_g ~ N(mu_g, 1.25)` is read on the full basis, the default spline basis on `W_g` (the study's C2) and the intercept basis, on 80 seeds; the latter two are asserted inside the two-sided 99% range of 5%. A learned case (Q-drop's covariate-pairwise hazard, the full basis at least 0.9 of 40) is kept separately | Exact by Theorem 1 and the exact null; no ceiling is gamed. Fixed. |
| M2 dose + intermediate | `intermediate_dose_fit`: share-1 exactness at both levels, cross-fitted and in sample; the route invariant at both levels; T1 runs every default check at level 1; T8's movement on `intermediate` and `log density` | Fixed. |
| M3 pilots on another hazard | Confirmation run on the declared pipelines (above); no gate moved | The data support the gates: each in-sample pipeline's lower bound clears its valid pipeline's upper bound by a wide margin. The data are not yet recorded where the design reads them (m1). Fixed in substance. |
| M4 registration and budget | `descriptions.py` entries; `regenerate.py` states the deferral, the command, the budget of about 33 CPU-h and the two failure bounds; `test_the_measured_budget_is_about_33_cpu_hours` recomputes the budget from per-key rates | Deferral accepted. Part A registered in `ea4548fa1` after its run. `declared_run.run` takes the study module and does not read the registry. Registering before the artifacts would break the registry checks, which read the committed manifest. The confirmation's own timings (107 s and 113 s on the 0.7 rung only) agree with the design test's Q-ok 180 s for both rungs and Q-ok-C 108 s. Fixed. |
| m1 T4 witness | Pairs `seen[k]` with `seen[k+2]`, asserts that the hazard units are a strict subset, `atom_kept & hazard_units == hazard_kept`, and the smallest-k mutation on the same fold; the padding test checks both atom fits | Fixed. |
| m2 fitted MixedDensity | `test_t6d_a_fitted_mixed_density_reads_a_uniform_randomized_pit`: 10 fitted capped-dose fits with a 30% atom at the top edge, the pooled recorded PIT tested by chi-square, both mutations through `learners()` | Fixed. |
| m3 docs | Zhao read first-hand; "drift's share refits"; the cluster and classifier-route wording; two-level cells; the scope page | Fixed (checked against the code). |
| m4 `"all"` | `everything = DEFAULT + _dose_checks_apply + subsample`; tested on arm-coded, density and classifier fits | Fixed. Part A's `"all"` output is restored. |
| m5 clustered consistency | `_rows`: groups and units together call `_unit_rows(y, groups)` | See "New code" below. Fixed. |
| m6, m7, m8, m9 | Budget recorded; the ladder takes `tool_seed`; T6a at n = 300 asserts the spline basis; absolute continuity and the reduced-ratio analogue are restated | Fixed. |
| m10 Part A empty fit | A `ValueError` naming the empty fit, with a test in `test_learner_assessment.py` | Fixed. |
| N2, N4, N5, N6 | One cross moment per dose pair (rank-checked); one PIT per density; T1 `plan_only`; T9's comment | Fixed. |

## New code

**m5, whole-cluster thinning.** When both `groups` and `units` reach `_TrainingShare._rows`, the
Bernoulli keys are drawn on the cluster codes. Every check passed:

- **Codes are dense integers.** `CausalData` encodes clusters as dense codes 0 to G-1
  (`encode_clusters`, `causal_data.py:959`), and subsets re-derive them (`:1688`). So
  `keys[codes]` is well defined, and the key vector has length G.
- **Global indices.** Every dose fit passes global cluster codes: `groups[rows][source]` in the
  hazard fit, `groups` in the atom and cell fits.
- **Arm-coded fits are unchanged.** They pass `groups` without `units` and keep Part A's
  `ceil(f G)` draw, and the pinned digest test still passes.
- **The classifier route moves to Bernoulli thinning.** `classifier_ratio` passes
  `groups = units = arange(n)` (or the cluster codes on a clustered fit), so it now thins whole
  units, or whole clusters, by key instead of drawing `ceil(f m)` groups. That is a behaviour
  change on dose fits only. It is consistent with the plan's reason for thinning, and the docs
  now say so (`nuisance-learners.md`).
- **Witness.** `test_t4_a_clustered_dose_fit_thins_whole_clusters_by_their_keys` checks the kept
  set is exactly `{g : keys[g] < f}` on a fit and on a sub-fit. Its mutation (Part A's grouped
  draw keeps different clusters in the two) is a real code path (`_rows(y, clusters, None)`) and
  can fail.
- **Drift reading.** The padding record now counts clustered fits, and the drift detail says
  "whole clusters on a clustered fit".

**h1 relaxation.** The old assertions were `ours_fits >= their_fits` and
`(their_fits > 0) == (ratio == "density")`. The second encoded the old behaviour, under which the
classifier route recorded no unit-thinned fits because it passed `groups`. After m5 both routes
thin and record, so the equivalence must go. The new `ours_fits >= their_fits > 0` is stricter on
the classifier route, because it now requires thinned fits to be recorded there, and the same on
the density route. Every other drift value is still compared at 1e-10, `padded_share_fits`
included, as is every density and balance value. **Justified, not gaming.** It could be tighter
still (N2).

**m3.4.** `_cell_reports` drops index 0 only when there are exactly two cells. Three or more cells
keep every one-vs-rest report, because those are not complements. `test_t9_a_two_level_factor...`
pins `["treatment_cell[F=1]"]`, and h1's model comparison still passes.

**m4.** As above. R-B8 and R-B4 still fire when a check is requested by name (T1 tests).

**New finding (documented): the coverage test is conservative on learned binned densities.** The
measured fact is believable (the p-values of 30 data sets averaged 0.69). It does not touch the
gates: G1 and G7 read the exact Normal CDF, and G2's power side measured 40 of 40 learned in T6c.
It lowers Q-ok's printed rejection rate and makes C1 and C2 fail their rule more easily, which is
the required outcome. The docs overstate one point (N1).

## Findings

### m1. The M3 confirmation is not recorded where the design reads it

Evidence:

- `_learner_assessment_dose_rules.PILOTS` and the family test still compute G5, G6 and G9 from
  rev B3's pilots only. Those pilots were run with the plain logistic hazard, which was review
  B1's M3.
- `plan-B.md` has no mention of `m3-confirm`. Plans commit `dc5652e` added the data and nothing
  else.
- The confirmation is the evidence that the gates hold on the declared pipelines, but no test or
  plan line reads it.

Fix:

- Add `CONFIRMATION = {"G5": ((11, 20), (0, 40)), "G6": ((11, 20), (1, 40)), "G9": ((16, 20), (1, 20))}`
  to the rules module, with the file's path and stream label.
- Assert in the design test that the Jeffreys predictive pass probability from the confirmation
  alone is at least `PASSPROB_GATE` for each rule. This needs no code change and no change to the
  gate rule.
- Record the result in plan-B as rev B4 (section 5.3 "Pre-study result" and the family table),
  stating that the pilots used a plain logistic hazard and that the confirmation used the
  declared one.

### m2. Smoke the head before the brief

Evidence:

- The only property smoke (`/tmp/claude-0/lad-smoke/`, 05:26) predates the fix commits.
- The driver changed after it: `ladder_sample` gained `tool_seed`, the property rows gained
  `role_of`, the implementation name changed, and the classifier route's thinning changed.
- My single-key probe passes, but the guide requires a smoke of the shared driver with at least
  two replicates per group before a runner is briefed.

Fix:

- Run `python -m tests.canonical.learner_assessment_dose.regenerate --property-smoke 0.01 --output <scratch>`
  at the head and confirm that the injected failure is accounted.
- Put the smoke's per-group rates beside the design test's `MEASURED_KEY_SECONDS` in the brief.

### N1. "The level holds as an upper bound" is stated, not shown

`validation-methods.md` (coverage tests, "On a learned binned density the test is conservative")
says: "The level holds as an upper bound". It rests on one law, one learner and 30 data sets. For
a learned density the null is false anyway, and the argument (fixed marginal part) does not bound
the covariate part.

Rephrase as a measurement: "on this law the test read conservatively". Optionally add that the
logistic hazard's per-bin intercepts also pin the marginal bin masses.

### N2. h1 could compare the thinned-fit count exactly

`ours_fits >= their_fits > 0` could instead be the exact count:
`ours_fits == their_fits + <the vector's cell-model fits per refit × refits>`. That would make the
vector's extra fits a measured quantity rather than a bound.

### N3. The ladder's valid-side cells carry the diagnostic role while a rule reads them

`role_of` gives `Q-ok__top`, `Q-ok-C__top` and `Q-ok-M__top` the diagnostic role, although G5, G6
and G9 read them through the clause `reads`. Meanwhile `Q-ok__coverage` and `Q-ratio-ok__balance`,
the valid sides of G2 and G4, are `positive`. The accounting is correct either way, because the
clause names both cells. For consistency, make the valid sides of every separation rule the same
role.

## Can the declared study be handed to a runner at the head?

**Yes, once m2's smoke passes. Record m1 in the brief's declaration commit.** Nothing in the code,
the laws, the cells, the rules, the seeds or the thresholds needs to change.

- **Budget.** About 33 CPU-h, measured and recomputed in the design test: two or three cloud
  shards, or local.
- **Run command and failure bounds.** In `regenerate.py`.
- **Registration.** Follows the artifacts, as Part A's did.
- **Fast suite.** Green on every module this branch touches (above).
