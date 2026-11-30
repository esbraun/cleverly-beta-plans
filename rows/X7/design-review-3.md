# X7 studies S1 and S2: design review 3 (pre-run)

Counts: 0 blockers, 2 majors, 2 minors, 4 nits. Two decisions are settled: the `DataError`
reclassification is correct library behaviour (keep it), and the design-I `ey0` `iid_rows` controls
stay gated as declared (option (a)).

**Verdict: fix then re-review.** M1 is a library finding: the tilt's non-solves are a step-cap
artefact, not a property of the sample, so the declared small record would publish a false finding.
M2 is a brief command that fails on its first line. The re-review is narrow. It checks the M1 fix,
the re-read of the case-cohort pilot, and the brief's diff.

Reviewed: cleverly-tmle `claude/project-thread-w0dhq8` at 4b64d6ba, commits 675ca165, c56b23e6,
2f2ef490 and 4b64d6ba only. I read `pilot-reading.md`, `runner-brief-runs.md`, design reviews 1 and
2 and `guide/studies.md`. The worktree used the venv with `PYTHONPATH=<wt>/src:<wt>`.

**Tests run.**

- The design tests pass: `test_two_phase_tmle_design.py` 37 and
  `test_case_control_known_prevalence_design.py` 28, with no skips. Those are the brief's counts.
- `test_two_phase.py`, `test_case_control.py`, `test_harness_failures.py`,
  `test_data_dependent_fit_failures.py` and `test_python_phase_failures.py` pass: 675 passed.
- The old txshift `study_stage` failure is gone at 4b64d6ba.

## 1. The `DataError` reclassification (c56b23e6)

**It is correct library behaviour, not a study convenience.**

- The non-solve depends on the sample. The same declaration solves on 1,999 of 2,000 pilot draws,
  so it is not a refusal of a declaration (`CapabilityError`, `invalid_declaration`).
- It is a fit that does not converge within an iteration cap. `learners/parametric.py:198-203`
  raises `DataError` for a Newton fit that hits its cap, so the two cases now match.
- `DataError` is in `RECORDED` (`validation/_failures.py`), so a study records it.
- No library caller depends on the old class:
  - nothing in `src/` catches the tilt's `CapabilityError`;
  - no page in `docs/` states this refusal;
  - `scope-and-refusals.md` has no two-phase rows.

**Can it hide a real defect?** The harness has three nets:

- the systematic prefix (`replication.py`, 20 leading failures in a cell stop the run);
- the per-cell bound, `floor(0.01 R)`, which is 36 at 3,600 and 12 at 1,200;
- the imputation of failed values at their least favourable value in every verdict leg
  (`failures.py`).

A constant cause still stops the run, and at about 1 in 2,000 the imputation cannot move a gated
verdict. So the reclassification does not hide a defect in the gated record. **It did expose one
in the tilt itself, though: see M1.** The defect is that the cap is binding, not that a non-solve
is recorded.

**Does it move a study number?** It moves no pilot number. The pilot's `one()` caught every
exception per arm, and the CSV keeps `failure_errors = CapabilityError` as recorded at 385d0baf,
which is correct history and should not be rewritten. In the declared run it changes what happens
on the draw: the run records the replicate instead of stopping, which it would have done with
probability about 0.91. No threshold, seed, law or count changes.

**Mutation control of the new tests: adequate.**

- I restored `two_phase.py` from c56b23e6^. Both new tests then fail:
  - `test_an_unsolved_tilt_is_a_recordable_data_error`;
  - `test_an_unsolved_tilt_costs_its_replicate_and_the_run_goes_on[False]`.
- The `[True]` branch also shows that the witness draw really reaches the tilt's raise. If draw
  743 solved, `pytest.raises` would fail.
- Under the M1 fix, draw 743 solves, so that witness has to change (M1, step 4).

## 2. The S2 design-I `ey0` `iid_rows` controls: keep as declared, option (a)

### The 1.120 against 1.144 gap is not a signal

Each control's estimate and empirical SD are its positive's. Only the reported SE differs, by a
fixed multiple.

| target | control / positive, measured | exact multiple |
| --- | --- | --- |
| J = 3 `ey0` | 1.119937 / 0.979021 = 1.14393 | 1.144200 |
| J = 1 `ey0` | 1.128469 / 0.993795 = 1.13552 | 1.135051 |

Both agree to within 0.04%. So the whole gap is the J = 3 positive's own reading.

That reading is z = −1.39. It is not confirmed against 3.53, and it is about 0.16 even
unadjusted. The four J = 3 targets lean together (0.979 to 0.989) because they share draws.
Their coverage intervals all contain 0.95.

I recomputed the powers at R = 3,600 with c = 1.0717:

| control | at the exact ratio | at the measured ratio |
| --- | --- | --- |
| J = 1 | 0.975 | **0.933** (the reading says 0.94; nit N1) |
| J = 3 | 0.995 | 0.834 |

The control reads past the band (fails) exactly when its J = 3 positive reads above about 0.967.
Its positive passes its own lower edge above about 0.961.

### Why (a)

1. **Design review 2 already priced this dependence in, before the pilot.** Its N7 kept both
   `ey0` controls gated, "acceptable at this margin", knowing each is "a fixed multiple of its
   positive's ratio". The docstring states 0.89 at a primary of 0.99. The same review made the
   design-II witness reported-only *before the pilot, "so that no pilot reading informs it"*. It
   also noted that once the run is declared, relabelling the cell is the gaming that
   `studies.md` names. The pilot reading of 0.979 is a value inside the range the declaration
   priced. It is not new information about the design.
2. **(b) relabels cells, and (c) is a rule written to a known result.**
   - (b) demotes two gated controls because the pilot suggests one may not fail. That is
     "dropping or relabelling cells", and its only effect is to make S2 easier to pass in the
     very scenario the pilot points to.
   - (c) is a pilot-stage rule declared after the pilot, with its outcome known (demote J = 3,
     keep J = 1). The declared pilot-stage rules may be applied after the pilot because they
     were written before it. This one would not be.
3. **The 25% mixes two bases.**
   - It puts the positives at r = 1 (family 0.965) and the controls at their pilot plug-ins.
   - On the declared basis, r = 1 for all, S2's designed chance of a red or a non-failing
     control is 6% (`test_the_controls_have_power`).
   - On a consistent plug-in basis it is about 1 − 0.19 × 0.93 × 0.83 ≈ 0.85. The design-II
     ate and rr positives dominate that, and they already have a declared route.
   - Either way, these two controls do not decide S2's risk. Changing only them is selective.
4. **Being choosy about reruns costs little here.** If the J = 3 control does not fail, the
   declared reading applies: a design defect, diagnosed. The diagnosis is mechanical: the
   control-to-positive multiple against the exact one, and the positive's own reading. S2 costs
   under 1 CPU-h, so a fresh declaration would be cheap.

**Why this is not gaming.** It changes nothing. Every gate, law and count stays as declared before
the pilot, and the risk is accepted at its stated size. The X7 reading must not invent a softer
route after the run either: a non-failing control reads as declared.

## 3. The pilot reading against the CSVs (spot-check): agrees

I recomputed each item with `mtp_study_tools` from the committed CSVs.

- **Plug-ins.** Every cell's `cell_pass(r, 3600, c)` matches the tables to 3 decimals. The
  products are 0.742 (S1) and 0.192 (S2). The family passes at r = 1 are 0.974 and 0.964.
- **The spread constant c.** c = 1.077655 (S1, `augmented_booster_case_cohort`) and 1.071659 (S2),
  the maxima of `implied_c` over the gated cells.
- **R = 3,600.** `at_target(c, cells)` gives 3,600 for both studies. At 3,200 the family pass would
  be 0.932 and 0.907, both below 0.95.
- **Confirmations.** None, as `test_no_pilot_cell_is_a_confirmed_departure` reads: the largest
  |z| is 1.52 (S1) and 2.43 (S2).
- **`BOOSTER_BIAS_GATED`.**

  | family | standardized bias | `booster_bias_gated(·, 3600)` | power |
  | --- | --- | --- | --- |
  | shift | 0.959133 | True | 1.0 |
  | case-cohort | 0.227980 | False | 4.9e-5 |

  This matches 675ca165, and the docstring edit is accurate.
- **Other values.** These match too:
  - the booster on case-cohort has 1,999 draws plus 1 failure;
  - the complete-case bias is 9.12 and 3.43 SD;
  - the shift reweighted booster has SE ratio 1.616 and coverage 0.985;
  - the largest gated bias is 0.0128 (S1) and 0.0935 (S2).

## 4. The runner brief

**Placement is right.** One cloud runner, the records in sequence, cheap records first and S1
gated last.

- `declared_run` accepts only `--output`, `--jobs` and `--fresh`. It has no `--shard`.
- The rates check out:
  - S1 shift is 1,200 × 24 s plus 3,600 × 29 s, which is 37 CPU-h, about 9.5 to 10 h on 4 cores;
  - the pilot ran 430 to 525 shift draws an hour;
  - the total is about 11.5 h, under 24 h.
- The stop on fewer than 4 cores is right. The one-runner push-race argument holds.

**Completeness against "Runner briefs".**

- These items are present:
  - the exact commit, with the clean-tree and upstream check;
  - `nproc --all`;
  - the five thread variables;
  - the checkpoints, the relaunch and where results go;
  - keepalive with a one-line status;
  - the relaunch trap;
  - the push fallback, with `reset --soft @{u}`.
- No PRIORITY header is needed, since X7 is not a fix row.
- M2, m1 and m2 below are the gaps.

## Findings

### M1 (major): the tilt's non-solve is a step-cap artefact, not a property of the sample

I refit the pilot's draw 743 (case-cohort, booster) through the declared primary loop with
`MAX_TILT_STEPS` patched:

| cap | result |
| --- | --- |
| 25 | `DataError`, 1.79 times tolerance |
| 50 | **solves** (0.45 of tolerance) |
| 200 | solves (5e-5 of tolerance) |

On the small record (n = 1,000), I ran its first 400 case-cohort primary draws in-process:

| cap | draws with a non-solve |
| --- | --- |
| 25 | 7 (1.75%) |
| 50 | 2 |
| 100 | 0 |
| 200 | 0 |

So the iteration converges, slowly: the clipped rows slow the Newton steps, as design review 2
described. The 25-step cap stops it early. The pilot shows the cap binding on a third of
case-cohort draws (`step_cap_share` 0.31 to 0.37). Those draws mostly end "solved but not
settled".

**This contradicts four statements:**

- the new `DataError` message: "the fitted sampling probability sits at its lower bound on too
  many rows for the tilt to move it";
- the c56b23e6 comment;
- `two_phase_tmle_small`'s declared expectation that the default bound makes the tilt fail, and
  that "the evidence page states them as a finding about the default bound at this n";
- design review 2's "floor under the scores" reading.

**Why it matters:**

- The declared small record would publish a false finding.
- The shipped method fails samples it can fit: 1.75% at n = 1,000, above the 1% bound.
- The message sends users to `sampling_bounds` for a cap problem.

The gated record loses only about 2 replicates, so its verdicts are not at risk.

**Fix (recommended), before the declared runs.**

1. Raise `MAX_TILT_STEPS`, to 200 for example. 100 already cleared all 400 probe draws. Keep
   `DataError` for a true non-solve.
2. Reword the message and the comment: the iteration did not converge within N steps, and
   clipped rows slow it.
3. Add a T-A2 witness: draw 743, or a constructed slow case, solves at the new cap and fails at
   25.
4. Re-point the design test's recorded-failure witness. Use the tolerance squeeze or a patched
   cap through the primary loop, and keep its `CapabilityError` mutation branch.
5. The change moves case-cohort fits on the draws that reach the cap, at tolerance scale. The
   shift family never reaches the cap (`step_cap_share` 0), so it is unaffected. Rerun the
   case-cohort pilot family on its declared streams (2,000 × 0.54 s, about 20 CPU-min). Recommit
   its rows, and re-read c, the plug-ins, the confirmations, the booster rule and R. All are
   expected unchanged.

   This is a diagnosed code defect fixed before any declared run, with the change recorded. That
   is permitted, not gaming.
6. Rewrite the small record's "Fit failures are expected" paragraph to the measured rate at the
   new cap. Restate its declared finding, if any, as one about the cap.
7. Update the brief's "Expected failures".

An acceptable fallback is to keep 25 and correct the attribution everywhere: the message, the
comment, the small-record docstring and its evidence finding, and the pilot reading. That leaves
an avoidable 1.75% failure rate at n = 1,000 in a shipped method, so I do not recommend it.

### M2 (major): the brief's run command fails at import

`python tests/canonical/$D/regenerate.py` puts the script's directory on `sys.path`, not the repo
root. It fails with `ModuleNotFoundError: No module named 'tests'`. I reproduced this in the
worktree without `PYTHONPATH`. The editable install's `.pth` adds only `src`.

Use the form in the record README and in the design-review-2 smoke:

```bash
nohup python -m tests.canonical.$D.regenerate --output $O --jobs $L > $HOME/x7-$D-run-$k.log 2>&1 &
```

### m1 (minor): the relaunch overwrites the first log

The command writes `$HOME/x7-$D-run-1.log` for every launch, so a relaunch truncates the log of
the stopped run. Name the log and the output by `k`, as the M2 line above does.

### m2 (minor): the brief's status, commit and counts

After M1:

- drop "a reviewer is still to decide the S2 control-power question", which is settled as (a);
- replace the commit;
- update the design-test counts, which change with M1's tests;
- give a wall-clock equivalent for each CPU-h budget stop (CPU-h divided by `nproc`), since a
  runner reads wall time.

### Nits

- **N1.** In `pilot-reading.md`, the J = 1 power at the measured ratio is 0.933, not 0.94. The
  25% becomes 0.249.
- **N2.** The c56b23e6 comment says "no declaration the user could change would fix it", while
  the message tells the user to check `sampling_bounds`. Reword them with M1.
- **N3.** In `pilot-reading.md`, update the "Failures" and "Blocker" sections to the step-cap
  diagnosis.
- **N4.** 4b64d6ba is correct. Its `study_stage(label, expr)` matches `study_harness.R:88`, and
  `scenario` and `replicate` are in scope. The runner stays a placeholder until S3, and no
  declared-sources digest is gated while the comparator is pending.

## Not re-reviewed

Everything outside the four commits and the inputs above. S2 is untouched by M1, since the
case-control path has no sampling tilt.

## Remediation

Branch `claude/project-thread-w0dhq8`, new commits with no force-push. The decisions stand: the
`DataError` class stays, and S2's `ey0` controls stay as declared (option (a)). S2 is untouched.

| finding | fix | where |
| --- | --- | --- |
| M1 | `MAX_TILT_STEPS` goes from 25 to 200. Measured at 200: draw 743 solves at 5e-5 of its tolerance (it uses all 200 steps, solved but not settled). The first 400 case-cohort draws of the small record give 0 failures, against 7 at 25, and 2.5% to 5% of them use every step. A tilt that still does not solve raises the same recorded `DataError`. | cleverly-tmle 0bbdd182 |
| M1, message and comments | The message now says the iteration did not converge in N steps and that clipped rows slow it. It no longer blames lower-bound rows or points at `sampling_bounds`. The `MAX_TILT_STEPS` comment gives the evidence. The settle comment drops the "floor under the scores" reading. | 0bbdd182 |
| M1, witness | New `test_the_pilots_unsolved_tilt_solves_at_the_cap[25/None]`. Draw 743 at the pilot's seeds raises at cap 25 (1.79 times tolerance) and solves at 200, after more than 25 steps. | 0bbdd182 |
| M1, re-pointed test | `test_an_unsolved_tilt_costs_its_replicate_and_the_run_goes_on` holds the tilt at the old cap, so draw 743 still reaches the raise through the primary loop. It keeps its `CapabilityError` mutation branch. The T-A2 tolerance-squeeze test now names 200 steps. | 0bbdd182 |
| M1, small record | The "Fit failures" paragraph gives the measured rates at 25 and 200. It removes the claimed finding about the default bound: "the record states no finding about the default bound". | 0bbdd182 |
| M1, shift family | Unaffected. It never reached the cap. Shift pilot draws 0 to 3 refit at 0bbdd182 bit-identically against the raw pilot lines, every arm and every field but timing. | checked in scratch |
| M1, case-cohort effect | First 40 case-cohort pilot draws at 0bbdd182: the augmented estimates move by at most 7e-4 of an SE (booster), 6e-5 (declared) and 2e-5 (parametric). Cost per fit is unchanged (0.21 s booster, 0.08 s others). The non-augmented arms are identical. | checked in scratch |
| M1, re-pilot | Case-cohort family, 2,000 draws on its declared stream, about 18 CPU-min. It goes to a runner thread and is not run here. The X7 thread then summarizes it, re-reads c, the plug-ins, the confirmations, the booster rule and R, and commits the CSV. | `rows/X7/runner-brief-cc-repilot.md` |
| M2 | The run command is now `python -m tests.canonical.$D.regenerate --output $O --jobs $L`, with the reason. | `runner-brief-runs.md` |
| m1 | Each launch's output and log are named by `k` (`$HOME/x7-$D-run-$k` and `.log`). A relaunch sets the next `k`. | `runner-brief-runs.md` |
| m2 | The status now waits on the re-pilot. The S2 question is marked settled. The commit is the one holding the re-piloted CSV, after 0bbdd182. Design-test counts: 39 and 28. Each CPU-h budget stop has a wall-clock equivalent (CPU-h / L; on 4 cores 23 min, 23 min, 1 h and 14.3 h). "Expected failures" is restated at the new cap. | `runner-brief-runs.md` |

| nit | fix |
| --- | --- |
| N1 | J = 1 power at the measured ratio is 0.933. The rise is now 1 − 0.965 × 0.933 × 0.834 = 0.249, in both places in `pilot-reading.md`. |
| N2 | The comment and the message are reworded together (0bbdd182). Neither claims the sample is at fault or points at `sampling_bounds`. |
| N3 | `pilot-reading.md` "Failures" gains a "step cap" item with the M1 diagnosis and the re-pilot. "Blocker" opens with the revised diagnosis. The S2 section records decision (a). |
| N4 | No change needed. |

**Checks at 0bbdd182.**

- Targeted tests passed: 1,644. They cover:
  - `test_two_phase`, `test_case_control` and both design tests;
  - `test_harness_failures`, `test_failure_accounting`, `test_data_dependent_fit_failures` and `test_python_phase_failures`;
  - `test_refusal_codes`, `test_study_provenance` and `test_support_rows`.
- The design tests count 39 and 28.
- ruff format and ruff check are clean.
- mypy is clean on `two_phase.py`.

**Also on the branch, before 0bbdd182.** 001b5fff8 applies the X129 nuisance-learner policy:

- the S1 support rows are keyed on family and sampling route (declared or fitted), with no learner class;
- `point_key` reads `options["sampling"]` and no longer reads the sampling or phase-one learner;
- the booster line is in the reading and in the limits.
