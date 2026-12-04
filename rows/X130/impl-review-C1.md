# X130 Part C: implementation review C1

- **Reviews:** cleverly-tmle branch `claude/project-thread-vt4nh2-c`, worktree `/home/user/tmle-c`, commits 9d10fc537, 3037e71b8, b545160ba, 8b77db7a4, 588adc2a9 and e698f1a5c, on top of main ba0dfeb9.
- **Checked against:** plan-C rev C4 (eb5b2876, merged as b0e41a7c) and plan reviews C1 to C3.
- **Scope:** implementation review and study design review. Review only: no cleverly-tmle file was changed.

## Verdict: remediate

The fix is small, and the study design is sound for the pilot. The verdict is "remediate", not "ready for pilot", because of I-M1: on several fits that plan 1.2 lists as supported, the default `learners()` call raises IndexError. That has to be fixed and covered by tests before the pilot, because the pilot runs the same code path.

I-M3 does not block the pilot. It does block the declared run.

## Evidence

- **Targeted tests:** `OMP_NUM_THREADS=1 .venv/bin/python -m pytest -q -n 2 tests/unit/test_learner_assessment_longitudinal*.py` gave 114 passed in 41.72 s. The suite does not cover the crash in I-M1.
- **Crash probe:** `c-impl-review1/probe_kinds.py` runs `learner_assessment(fit, ("calibration", "history", "drift", "overfit_gap", "swaps"))` on each `_capability_sweep_support.KINDS` entry named on the command line. Run it with `PYTHONPATH=/home/user/tmle-c`.
- **IPSI probe:** `c-impl-review1/ipsi.py` runs P-ok-IPSI on 40 fresh data sets and computes a Monte Carlo truth from 2e6 draws.

## Major

### I-M1. The default `learners()` crashes on fits with a held node

**Where:** `_learner_longitudinal.py:527-532`, `predictions()`.

When a node is categorical, the code indexes `mechanism.treatment_observed[t - 1][np.arange(n), codes]`. A held node stores `np.zeros((n, 0))`, so `codes` is clipped to `shape[1] - 1 = -1` and the lookup raises:

```
IndexError: index -1 is out of bounds for axis 1 with size 0
```

The call comes from drift's `_predictions` (`_learner_assessment.py:1140`, base predictions), so the default check set fails as a whole.

**Probe results:**

| kind | result |
| --- | --- |
| `survival_drtmle` | raises |
| `ltmle_restricted` | raises |
| `ltmle_hazard_ratio_trim` | raises |
| `survival_ctmle` | calibration runs, history is refused with RC8 as planned, drift raises |

A user calling `fit.learners()` on any of these fits gets a traceback, not readings and refusals.

**Fix:**

- Skip nodes whose `treatment_observed` entry has zero columns, or skip held nodes outright.
- Add these kinds to the T1 run test and the T8 refusal test, and to T2 where the share-1 exactness test applies.

### I-M2. The supported fits are not tested on real fits

Plan 1.2 and the T2 list name these fits, but no test runs a real fit of any of them through `learners()` or through the T2 share-1 exactness test:

- SurvivalCTMLE and SurvivalDRTMLE;
- RieszLTMLE;
- clustered fits;
- held treatment;
- `markov_order`;
- repeated outcomes.

`SHARE_ONE_KINDS` holds only ltmle, sdr, ipsi, ltmle_hazard and the stochastic and categorical kinds. R-C4 and R-C8 are tested only by monkeypatching `strategy` and `variant` on an LTMLE fit. That is the gap that let I-M1 through.

`KINDS` already has `survival_ctmle`, `survival_drtmle` and `repeated` (the `repeated` kind runs cleanly in the probe). A clustered kind and a held kind can be built from existing fixtures.

**Fix:**

- Add the real kinds to T1, T2 and T8.
- Keep the monkeypatch tests only where no real fit reaches the branch.

### I-M3. The study is not on the registry harness

**Where:** `tests/studies/learner_assessment_longitudinal.py`.

The study is a custom driver. It has no `StudyRecord`, no `properties_module` and no `regenerate.py` or `tests/canonical/sharded_run.py` integration.

- **The plan says otherwise:** plan C section 5 runs the study through `regenerate.py --shard`, the pattern Part B follows (`learner_assessment_dose.py` and `continuous_time_longitudinal.py` both declare `StudyRecord(..., runner_module=..., properties_module=...)`).
- **The cost:** without that harness the declared run does not pass through `declared_run`, the run guard, the manifest checks in `test_study_provenance.py` or the grid's verdict recomputation. Its artifacts would not register, and the run would have to be repeated.

The driver itself is well built:

- task output is written per task as jsonl and fsync'd, and a cut last line is repaired;
- the manifest provenance must match on resume;
- `combine` refuses missing and duplicate keys;
- `shard_plan` assigns the largest tasks first;
- the `PILOT_RECORD is None` guard refuses the declared stage.

Porting it is therefore mostly wiring.

**Fix:** register a `StudyRecord` with runner and properties modules, then route shards through `sharded_run`, before the declared run. The pilot may run on the custom driver, since its record feeds `PILOT_RECORD` and is not registered.

## Minor

### I-m1. A G4s switch at the pilot leaves the family short of 0.95

`_rules.g4s_pipeline` moves G4s to P-ok-SDR-SL when the pilot reads SDR at 0 of 40 and SDR-SL at 1 or more of 40.

With the cap at 243 of 4,000, the betabinomial predictive probability that P-ok-SDR-SL passes is:

| pilot reading | pass probability |
| --- | --- |
| 1 of 40 | 0.83 |
| 2 of 40 | 0.58 |
| 3 of 40 | 0.32 |

After the switch, the family pass probability falls below the 0.95 the plan budgets for. `pilot_stops` covers only the separation gates, so the declared response to this case is unspecified.

**Fix:** extend that pilot cell to about 400 data sets (about 0.26 CPU-h) before switching, or keep P-ok-SDR-SL printed and leave G4s on P-ok-SDR.

### I-m2. The IPSI smoke bias does not reproduce, and a pipeline label is wrong

**The bias.** I could not reproduce the 0.45 SD figure:

- P-ok-IPSI on 40 fresh draws gave a mean of 0.31706;
- the Monte Carlo truth contrast is 0.31844 (2e6 draws: tilted 1.4459, natural 1.1275);
- the SD is 0.0231, so the bias is -0.06 SD.

The smoke driver does not compute bias, so the 0.45 figure must come from an ad hoc comparison. Find that comparison, and check that it uses the contrast and not the tilted arm alone. This is not a defect to diagnose before the pilot, because the pilot's R = 400 direct simulation is the declared check.

**The label.** Under the odds-x2 tilt the outcome regressions `m_t` are nonlinear, because the tilted propensity is logistic in the tilt. P-ok-IPSI's GLM regressions are therefore misspecified. The estimate stays consistent through the correct propensity (Kennedy Theorem 3). The label "as P-ok (correct)" should read "propensity correct, regressions misspecified". Otherwise a reader takes the G-level gate as a both-correct check.

### I-m3. Docs wording

- **`methods-learners.md:635` and `:652`:** "calibrated given the history it was fitted on" is wrong. The test reads the declared history window, not the learner's own inputs. Say "given the declared history window".
- **`roadmap.md:1546`:** "the subsample ladder thins units across every node" is wrong. The ladder subsamples; it is drift that thins units across nodes. Say "the ladder and drift draw the same units at every node".
- **`roadmap.md:1547`:** "the `history` test of a treatment's fit" undersells the test, which also covers censoring and competing-event models. Say "of each yes-or-no or categorical mechanism".
- **`roadmap.md:1551-1552`:** "the checks print readings until it registers" is unclear. Say what changes on registration (nothing: the checks still show only a confident fail or nothing), or drop the clause.

### I-m4. T3 skips IPSI and the categorical kinds

T3 (`_consistent`, which returns False for any fit without units) is a strong check, but it covers only ltmle, ltmle_hazard, ltmle_mtp_censored and sdr.

- IPSI has its own regression path.
- The categorical node path (`_categorical_node`) gained `units` in this change.

**Fix:** add `ipsi` and `stochastic_categorical`.

## Nits

- **n1.** `_learner_longitudinal.py:136` uses pass vocabulary: "A mechanism can pass and still be wrong ...". The decision forbids it. Say "A mechanism can go unflagged".
- **n2.** The links point to `#refutation-operations` and not to the `####` heading. That is acceptable if the MyST heading-anchor depth does not reach `####`, which the `-W` docs build would show. Otherwise link the subsection.
- **n3.** `shared_estimator` resolves the pseudo learner with `own(None)`, which means `random_state=None`. Confirm that a stochastic pseudo learner (a forest, for example) still gives share-1 exactness. If not, pass the fit's seed. T2 does not include a stochastic pseudo learner.

## Deviations from the plan

| deviation | verdict |
| --- | --- |
| T4e reads node 2, not node 1 | Accept. Node 2 is where the carry-over from node 3 lands directly; node 1 would dilute it. |
| R-C11 extended to survival IPSI | Accept. The unit test checks row by row that `phi` equals the event indicator, which is the witness the claim needs. |
| Categorical mechanisms checked one-vs-rest only | Accept. Consistent with plan 2.3: the history test sums over levels. |
| A mixed node's categorical factor is history-tested on the density route, with an explicit omission on the classifier route | Accept. Tested, and the omission is stated, not silent. |
| `node_ratio` fix for the mixed-node density numerator | Accept. A real fix, with a test. |
| Mixed-node balance per component | Accept. |
| Direct simulations at 2,000 draws for 16 pipelines, P-slow at 4,000 | Accept. The tolerance arithmetic in the plan holds at these counts. |
| Links to `#refutation-operations` | Accept, subject to n2. |
| P-gSL at 21.4 s per fit (4.5 planned) | Accept. Already inside the measured budget below. |
| Full-seed witnesses moved into the study as a `witness` kind with a properties column | Accept. Better than separate scripts, once I-M3 gives it a properties module. |
| IPSI smoke bias of 0.45 SD on 60 draws | Not a defect before the pilot; see I-m2. |
| Measured budget: pilot 8.4 CPU-h, study about 49 CPU-h | Accept. Statistical merit decides the counts, and cost is not a reason to cut them. |

## Study design checks

- **Fail-only state:** nothing in the src diff returns `passed=True` or reads `flagged=False` as a pass.
  - History returns `flagged` True or False.
  - The ladder returns `passed=None`.
  - Refusals return None, with a reason.
- **Refusal texts:** the RC3 to RC11 constants name what is missing and why, as the decision requires.
  - RC8 (SurvivalCTMLE history) and RC11 (IPSI at one) are explicit.
  - `ipsi_delta_one` reads `no_censoring_nodes` and `no_competing_nodes`, so known censoring correctly still counts as leaving, matching plan review C3.
- **Witnesses and mutations:**
  - The `stop_on_ties` mutation flag guards `sequential_pvalue`.
  - The R-C11 censored witness has nonzero drift.
  - K1 to K6 are gated to fail.
  - The mixed-factor witness was added in e698f1a5c.
- **Shared test edits** are correct:
  - `test_learner_assessment.py` drops "ltmle" from the gap-refusal parametrize;
  - `test_learner_assessment_dose.py` excludes `HISTORY_CHECK` from a point dose fit's "all";
  - `tiers.py` and `docs_map.py` gain entries.
- **Engine changes:** `units=np.arange(data.n)` is passed at every node-fitting site:
  - `sequential.py` (three sites), `_prefix.py`, `hazard.py` (two sites), `hazard_backward.py` and `pooled_hazards.py`;
  - in `estimator.py`, `_fits_pseudo_regression` gates correctly on `survival_model == "hazard"` and `later_covariates`.
- **History test:**
  - the threshold is `0.05/k`, and `family_draws` gives `M + 1 = max(200, ceil(20k/0.05))`;
  - the Besag-Clifford stop is at 20 strict exceedances, reporting `(20 + E_L)/L`;
  - ties use `np.isclose` with rtol 1e-10, and the rng draws the tie-break uniform first;
  - fits with fewer than 100 clusters, weighted fits and a direct representer are refused.
- **Runner:** crash-safe, sharded and manifest-checked (see I-M3).
  - Seeds are hashed per stream from SEED 20271331, with a probe floor of 100,000.
  - The `PILOT_RECORD` gate refuses the declared stage.
- **Gates:**
  - G1 and G6 use `[33, 69]` of 1,000.
  - G8 and G4s use 243 of 4,000.
  - G3a and G4a use Jeffreys predictive caps at 0.995.
  - G10 is pilot-gated at 0.99.
  - The pilot stops are a floor of 32 of 40 for the drop and overfit pipelines and an oracle range of [7, 36] of 400.
  - No pilot result can demote a level gate. Everything matches rev C4, apart from I-m1.
- **Docs** quote no rates, which is correct while the study has not run.

## Before the pilot

1. Fix I-M1.
2. Add the real kinds from I-M2, and the T3 kinds from I-m4.
3. Settle the I-m1 switch rule.

Then run the pilot. Fix I-M3 before the declared run. I-m2, I-m3 and the nits can go in with the I-M1 fix.
