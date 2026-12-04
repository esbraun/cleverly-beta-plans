# Study design review: targeted family regeneration (X132 Parts A/B slope flags)

Branch `claude/project-thread-nzzhpp`, commit `7b07136cdb`. Reviewed:
`tests/studies/evidence/family_regen.py`, `tests/canonical/family-regen-plan.json`,
`tests/unit/test_family_regen.py`, the `test_method_evidence.py` branch, both studies' cells,
properties and rules modules. Checked against testing-strategy "Targeted reruns" and
method-benchmarking "Targeted regeneration record". Precedents skimmed: `band_rerun.py`,
`seed_repair.py`, `continuous_survival_underflow_rerun.py`, `learner_assessment_dose_supplement.py`.

## Verdict

**The design is sound and its scope is right. Fix one blocking item before the run.** The
selection is complete. The printed.csv split is correct. No gate is at risk: every gated rule
that reads a slope cell passes with probability about 1 under the larger family. The blocking
item is that the moved cells, which are the only rows the rerun publishes as new, have no replay
check. That check is cheap, and it is the direct test of the claim "only the critical value
moved".

## Probes run (a few keys each, `OMP_NUM_THREADS=1` and so on, HEAD clean)

| key | family | slopes | critical (old -> new) | finding |
| --- | --- | --- | --- | --- |
| families history/P-ok-M #0 | 10 | 10 | unchanged | law S has no new members |
| families history/P-ok-CS #0 | 1 | 1 | unchanged | law CS has no new members |
| families history/P-ok-L1 #0 | 4 | 2 | 2.241 -> 2.498 | L1 grew, as the plan says |
| longitudinal history and slope (all 7 pipelines) #0 | 23 | 12 | 2.865 -> 3.065 | every selected pipeline grew |

- **Families, history/P-gdrop-L1 #0-5.** The flag recomputed from the refit's slopes and SEs at
  the old family (`len(slopes)`) equals the committed flag 6/6. Key 5 moves 1 -> 0
  (z = 2.36).
- **Longitudinal, history/P-gdrop #0-3.** The old-family recompute equals the committed flag 4/4.
- **Longitudinal, slope/P-overfit #0-19.** Every regression max-z lies between 9.9 and 15.2, far
  above 3.065: `P-overfit__slope` stays 20/20, as committed. `P-overfit__K3` moves 1 -> 0 on 3/20
  (#3, #18, #19), never 0 -> 1.

## Findings

### Blocking

**B1. The moved cells have no replay check.** `replay_misses` frees `covered`, `rejected` and
`estimate` on every moved cell, and nothing else ties those rows to the baseline. The slopes and
SEs behind them come from a changed code path:

- Part A's point calibration check, and Part B's `_calibration_check`, now read the cached
  `result.diagnostics.nuisance_models()`.
- On longitudinal fits that path goes through `attach_longitudinal_weights` and
  `calibration_reports(result, cached)`.

Two kinds of slope are compared to nothing at all:

- the longitudinal mechanism slopes (`per_node` keeps only the regression slopes, so `c2_*` never
  sees them)
- law L1's `propensity` slope from the check (`c_p1_errors` reads the error rows, not the check)

**Fix.** In `analyse`, for every selected key, recompute each moved flag from the refit sample at
the old family and require exact agreement with the committed row:

- Old critical value: `_critical_value(len(slopes))`, which is what the pre-cea98f0ecb harness
  computed.
- Longitudinal: `regression_flagged`, and `k3_flagged` with `critical` replaced.
- Families: `SLOPE_TARGET[law] in flagged`.
- Also recompute `mechanism_flagged`, which feeds `c1_gdrop_slope_flag_rate` and
  `c1_gsl_mechanism_slope_rate`, and check it against the committed printed counts.

Also assert that every moved flag goes `to_covered` only. A larger family can only raise the
critical value, so a 0 -> 1 move means that a slope or SE changed.

This is an exact discrete replay of all 5,400 + 600 keys at no extra fitting cost. It is a
deliberate-mutation-style witness of the claim "only the critical value moved", as CLAUDE.md
asks. The probes above show that it holds on the keys tried.

### Should-fix

**S1. The unchanged-path audit is scoped to X132 only. It must cover the whole source range.**
The baseline fits ran at branch commits `b31ed81962` (longitudinal) and `f203d7a3c8` (families).
Neither is an ancestor of HEAD, because the PRs were squash-merged.

| range | src files | lines |
| --- | --- | --- |
| `b31ed81962..7b07136cdb` | 73 | ~19k |
| `f203d7a3c8..7b07136cdb` | 56 | ~14k |

These ranges include:

- the continuous-survival engine: `survival/cox.py`, `engine.py`, `_targeting.py`, `result.py`,
  the streaming walk and the underflow fixes. This is law CS.
- mediation targeting and nuisance (#983). This is law S.
- 146 lines of `validation/_learner_assessment.py` outside X132
- 361 lines of `_interpretation.py` and the summary vocabulary

The witnesses do test this: history CS and M error rows are continuous at 1e-9, and the direct
rows hold psi and SE. The smoke had zero misses at one key per cell. But the module docstring,
the plan `reason` and the record say only "X132 Part A/B ... and nothing else does".

Do three things:

1. State the audit range (generating commit -> replacement commit) in the record and the PR.
2. List the src paths reviewed.
3. Say that the flag-only witness cells test only systematic changes: density, balance, ladder,
   drift and the oracles have `estimate = float(flag)` and `std_error = 1`. A rare flag flip
   there is invisible at 1 to 10 keys.

Consider more witnesses for the CS and S flag-only cells: oracle-CS/M, drift/P-ok-CS,
ladder/P-ok-CS.

**S2. `analyse` does not guard its provenance.**
- It never checks that the current `run_key()` equals the `run.json` marker, or that the tree
  is clean.
- `_module_hashes(spec)` hashes the files at analysis time. The record presents these hashes as
  `replacement.module_sha256`, but they may not be the bytes that fitted.
- A `fit --smoke` on a dirty tree writes a marker with `cleverly_worktree_clean: false`, and
  `analyse --install` accepts it.

Fix:

- Record the module hashes in `run.json` at fit time.
- Refuse `--install` unless the marker is clean, and unless it equals the analysis runtime, or
  record the difference.

**S3. The record must expose the runtime difference.** The baseline's `generated_with.subject`
has numpy 2.5.5 and pandas 3.1.2. This container has numpy 2.5.4 and pandas 3.1.1, with the same
`dependency_lock_sha256`. The baseline shards also record BLAS and CPU, and `run_key()` records
neither.

Fix:

- Match the original runtime, or write an explicit `runtime_difference` block (baseline vs
  replacement, per package, plus BLAS and CPU) into the record.
- Run in the environment the smoke passed in. 1e-9 on direct psi and SE across a numpy patch or
  BLAS change is tight, though the smoke passed here.

**S4. `validate()` is much weaker than `band_rerun.validate_composite_manifest`.** It checks the
plan digest, the record and sidecar digests, the composite rows digest and the carried digest.
It does not check:

- that historical manifest fields are not restamped (`generated_with`, `study_module_sha256`,
  `configuration`, `study`, `slug`, `schema_version` must equal the baseline manifest's)
- that every `sha256` entry other than the three replaced artifacts equals the plan baseline's
  `artifact_sha256`
- that `record.selection == plan.selection`
- that `record.replay.misses == 0` and the replay counts equal the plan's key counts

Add these checks. Embedding the baseline manifest text, as band_rerun does, would make the
record self-contained. That part is optional, because git holds it.

**S5. `test_a_study_is_its_plan_baseline_or_its_validated_composite` blocks any future complete
rerun.** A later full regeneration writes a manifest that is neither the baseline nor a
composite, so the test fails. X132 Part C is expected to need one for families' laws S and CS.
Make it conditional, as `test_method_evidence` does for seed_repair: apply it only while
`generated_with` equals the plan baseline's. Alternatively, document that the plan and test are
deleted with the next full run. A full run would also leave stale `family_regen/record.json` and
the sidecar in the canonical directory, because nothing removes them.

**S6. No shipped command can run a smoke analysis.**
- `fit --smoke` exists, but `analyse` loads every selected key and refuses on the first missing
  one.
- With partial samples, `printed()` would also report the non-moving sample-based columns as
  misses, because their means are over 2 keys instead of 200: `c2_se_against_spread`,
  `c2_*_slopes` and `c1_pit_alternative_rates`.

So the stated end-to-end smoke cannot have run through the shipped `analyse` path. Add
`analyse --smoke`, which skips the missing-key refusal and the printed comparison and refuses
`--install`. Otherwise, say how the smoke exercised `printed()` and the install branch.

**S7. The module docstring overclaims the baseline check.** It says the analysis "refuses unless
it reproduces the committed `properties.csv` and `printed.csv`". The code reproduces only
`properties.csv` from the committed rows. It cannot rebuild printed.csv without every kind's
samples. `printed.csv` gets only a round-trip check and a post-splice comparison of the
non-moving recomputed columns. Correct the docstring and the PR text.

**S8. The families `moving` list is looser than it needs to be.** No families rule reads a
`__slope` cell: DETECTIONS read `__history`, GUARDS read `__family`, and the controls read
`target_flagged`. So families' `rules` cannot move. Drop `rules` from families' `moving`, which
leaves `("c_p1_slope_rate_gdrop",)`, so that it is held to the committed value as a replay check.

**S9. The docs will be stale after install.** The longitudinal method-evidence page quotes
K3 = 107 and a flag rate of 0.5350 in its generated table (line 131) and in hand-written prose
(line 162: "the recalibrated P-overfit fit flagged 107 (K3)"). The probes predict roughly 15%
of K3 flags move. Check the families page and the methods-learners guide for P-gdrop-L1 and
P-ok-L1 slope rates too. Put regenerating the pages and fixing the prose in the run plan, and in
the `tests.docs_impact` pass.

### Notes

**N1. Q1, selection completeness: yes.**

What the X130 cells read:

- In both studies, only `_slope_reading` reads the critical value.
- Longitudinal: the `history` cells `P-*__slope` (regression) and the `slope` cells
  `*__slope` and `P-overfit__K3` (`k3_flagged` reads `calibration["critical"]`). No other
  `flags()` branch reads the calibration check.
- Families: only the history `__slope` cell reads it. `__history`, `__family`, the controls,
  the error rows and `history_small` read the history test.

Other studies:

- `balance`, `density` and `node_balance` call `learners(checks=("ratio_balance" | "density"))`
  and their own `dc.balance_test`, not `covariate_balance`. Part B's `_learner_assessment.py`
  diff touches only the calibration check.
- The T4c witness reads slope and SE values, not a flag.
- Laws S and CS are confirmed unchanged until Part C (probe above).
- `calibration_slope_warning` and `inverse_weight_calibration` (point fits) were regenerated in
  #998, and Part B is longitudinal or blip only.
- The point study's "slope rule" is a different statistic (tool vs study code).
- The dose study reads `ratio_balance` and `density`, not calibration.
- `score_assessment_compositions` reads slope values only.

No other uncovered study reads the slope rule.

**N2. Q2, witnesses.**

- The witnesses cover every unselected `(kind, pipeline)`. They are the first indices, so they
  were chosen before fitting. The 1e-9 tolerance is declared in the plan.
- Gating on every non-moved row of a replaced key is right. It turns 5,400 + 600 refits into a
  large exact replay: the history, K1, K2 and control flags, and families' continuous error and
  calslope rows. It is consistent with "exact agreement for discrete decisions".
- Splicing keeps the committed bytes of the non-moved rows, as the rules require.
- The `c2_*` and `c1_pit_alternative_rates` comparisons add a continuous replay of the
  regression slopes and SEs.
- Extra witness to consider: the per-pipeline part of `c1_ratio_quantiles`. All three history
  pipelines' samples are in hand. Only the oracle sub-key needs unselected samples.

**N3. Q3, printed.csv.**

`Spec.recomputed` and `Spec.moving` are correct and complete for both studies.

Longitudinal:

- Every column that reads moved rows or slope flags is recomputed and allowed to move:
  `c1_gdrop_slope_flag_rate`, `c1_gsl_mechanism_slope_rate`, `c2_ok_count` (= `P-ok__slope`),
  `c2_sdr_sl_count` and `rules`.
- Every carried column needs unselected samples: `c1_ratio_quantiles` and `c1_oracle_family`
  (oracle), `c1_ipsi_bias`, `c3_valid_rates`, `c3_hill_rates`, `c3_local_tests`, `c4_rates`,
  `c4_log_rho`, `c4_se_ratio`, `c4_ok`, `c5_*`, `status` and `witnesses`. None of them reads a
  moved row.
- `c2_sdr_sl_count` is 0/200 and cannot move under a monotone critical value. Listing it as
  moving is harmless.

Families:

- The carried columns read laws S and CS, or direct samples.
- `pipelines` is static.

A recomputed column missing from the committed printed.csv is skipped silently. A one-line
assert would close that.

**N4. Q5, gates.**

| rule | committed | under family 23 | pass probability |
| --- | --- | --- | --- |
| G4a | P-ok-SL 1/200 against cap 32 | counts can only fall | ~1 |
| G4s | P-ok-SDR 0/4000 against 243 | counts can only fall | ~1 |
| G5 | P-overfit 200/200 | min z 9.9 against 3.065 on the probed keys; floor 172 | ~1 |
| K3 (control, must fail G5) | 107/200 | about 85-95, still far below 172 | ~1 |

`P-overfit-last` (200/200) is not gated. Families has no gated rule on a slope cell. No
`passed` flip is expected.

Fixed-design caveat for the record: the pilot record was derived at the old family. It holds the
caps `c4 = 32` from pilot P-ok-SL 1/40, `c3`, the G4s switch, and the family-table separations.
At the new family the pilot count could be 0/40, which gives a cap of 20, still above 1. Keeping
the old record is what "fixed design" requires, but the record should say that the pilot
evidence predates the larger family.

**N5. Q4, the canonical layout.**

- The `family_regen/` subdirectory is acceptable. There is already a `pilot/` subdirectory, and
  `test_canonical_line_endings` globs only `*/*.csv`, `*/*.csv.gz` and `*/manifest.json`. No
  test enumerates undeclared files.
- `CARRIED_MANIFEST_KEYS` matters only for reference-only runs. These studies have
  `reference_sha256 = {}`.
- Appending to `run.log` keeps the original log and ends with the manifest hash, as required.
- The fit's own `run.log` and `run.json` (start and finish lines, resumes, jobs) are not
  committed or summarised. Copy them into the record so that the committed log can be checked
  against the execution record.
- `fit_failures: 0` is true by construction: any exception aborts `pool.map`, and the seed is
  fixed, so a resume refits the same failing key. Say so in the record.

**N6. Q6, other code observations.**

- `_load` does not check that the pickled `entry["key"]` equals the requested key. Add an
  equality assert and a uniqueness assert on `_key_file` names. There is no collision today:
  key[3] and key[4] are constant within the declared stage, and no pipeline has `_`.
- `--install` copies per study inside the loop. A replay stop on the second study leaves the
  first one installed. That is acceptable because the two studies are independent, but say so.
- The sidecar `slope-readings.parquet` holds slopes and SEs only. A later family change that
  needs K3 also needs the companion `b`, which the sidecar lacks. Laws S and CS (Part C) are not
  in it at all.
- `write_rows` handles a full-size sidecar (~65k rows, 1.2 MB) as a single file. Checked.
- Resume works: the marker compares the full `run_key()` (commit, clean flag and versions), and
  `.partial` files are renamed atomically. Smoke key files are declared-stream keys, so a clean
  smoke at the same HEAD is legitimately reused.
- The plan `baseline.commit` is the artifact-landing commit (`3e438c7860`, `0a2939433a`). The
  generating commits are only inside `generated_with`. Name both in the record.
