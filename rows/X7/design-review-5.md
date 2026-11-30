# X7 studies S1 and S2: design review 5 (narrow, before the declared runs)

Counts: 0 blockers, 0 majors, 0 minors, 2 nits.

**Verdict: run.** The declared runs may start at cf4e6f22 as `runner-brief-runs.md` describes.
Review 4's M1 and m1 are fixed. The re-piloted CSV rebuilds byte for byte from the raw lines.
The re-read numbers hold: c = 1.0692, R = 3,600, and no confirmations. Neither nit moves a number
or a step of the brief.

Reviewed: cleverly-tmle `claude/project-thread-w0dhq8` at cf4e6f22, commits 830913ae, 4a27973f
and cf4e6f22 only. I read design review 4, the new top section of `pilot-reading.md`,
`runner-brief-runs.md` (both uncommitted), and plans `origin/main` `guide/studies.md` ("Nuisances
in estimator studies", "Runner briefs"). For raw lines I used `claude/x7-pilots-A` to `-D` and
`claude/x7-cc-repilot` at ce57ad71. The worktree used the venv with `PYTHONPATH=<wt>/src:<wt>`,
and every thread variable was set to 1.

**Tests run (targeted).**

- 873 passed: `test_two_phase_tmle_design.py`, `test_case_control_known_prevalence_design.py`,
  `test_two_phase.py`, `test_study_provenance.py` and `test_harness_failures.py`.
- Separately, the design-test counts are **42** and **28**, with 0 skipped. Both match the brief.

## 1. M1 of review 4 (830913ae): fixed, ungated, moves nothing gated

**It meets "Nuisances in estimator studies".** That section asks an adaptive arm to "report its
nuisance error there ... so a learner miss can be told apart from an estimator defect". The
commit adds `law.nuisance_error` on the parametric and booster arms of both families. It records
`pi_rmse`, `pi_ratio_min` and `pi_ratio_max` against the frame's true `pi`, on the rows the
sampling model fits:

- **An augmented arm** reads the fit's own bounded out-of-fold `pi_n` (`nuisance.design.initial`)
  on the rows that are not certain. For case-cohort, those are the rows with `Y == 0`, the same
  rows as `certain="case"`.
- **A reweighted arm** reads `sampling_fit` on the phase-two rows that are not certain.
  - For both routes and both families, I checked that `1 / w` from the arm's own fit equals that
    `sampling_fit` exactly, so the reading measures the π the arm divided by.
  - `_booster(seed)` passes an integer `random_state`, so the refit draws on no global state.

The README, the module docstring and the declaration bullet all state that the reading is
reported and ungated. A red booster cell is to be read against it. That matches the clause.

**It is ungated.**

- No verdict, summary or pilot reader names the new columns. They reach only `harness.csv` (from
  `extra_artifacts`) and the property rows (from `ROW_COLUMNS`).
- `property_verdicts` and `replication` read no harness column.

**It moves nothing gated.**

- **Estimates.** On a shift draw and on a case-cohort draw (n = 1,500), I fitted all seven arms
  in order, once without `nuisance_error` and once with it after each fit. Every estimate and
  every `tilt_steps` was identical.
- **The pilot.** It calls `law.fit` only, so its output cannot move.
- **Cost.** At n = 4,000, the reading costs 0.07 s on a reweighted booster arm and under 0.01 s
  elsewhere. That compares with a shift draw's 29 s, so the brief's rates and budget stops stand.

**Both run paths carry the columns.**

- **The primary.** The 2-replicate smoke below writes `harness.csv.gz` with the three columns.
  They are filled on the parametric and booster cells and `nan` on the declared ones. Values:
  - parametric: `pi_rmse` 0.007 to 0.011;
  - booster: `pi_rmse` about 0.035.
- **The properties.** `generate_property_rows(cap=2)` returns 60 rows. The columns are filled on
  every parametric and booster cell, including the derived controls, and `nan` on every declared
  and complete-case cell. The tree stayed clean.

**The design tests are sound.**

- `test_the_fitted_routes_report_their_nuisance_error` reads the columns on all seven arms of
  both families. Its witness doubles the frame's `pi`, and every ratio halves, so the reading
  comes from the truth and not from the fit.
- `test_the_primary_rows_carry_the_nuisance_error` checks that the columns are filled on the
  fitted arms only.

## 2. m1 of review 4 (4a27973f): correct

**The change.**

- `at_lower = free & (current <= lower)` now runs before the raise, not after it.
  - It uses the same `current` and `lower`, so `bound_share` and `sampled_at_bound` cannot move.
  - The count in the message is the same quantity that `bound_share` reports.
- The causal sentence now appears only when `clipped > 0`, as "k of m rows not certain are at the
  lower sampling bound, which slows the iteration".

**The witnesses.**

- The T-A2 witness has no clipped rows. It now asserts that "lower sampling bound" is absent.
- The draw-743 witness at cap 25 asserts the counted form.
- Both pass.

**Nothing else depends on the old text.** No test, brief or doc matches the old sentence. The
remaining "Rows clipped" mentions are code comments, and they are accurate.

## 3. The re-piloted CSV (cf4e6f22) matches the raw lines

**The rebuild.** I built a fresh raw directory holding five files:

- the four shift files from runners A to D (500 lines each);
- the re-pilot's `pilot_case_cohort_0_1999.jsonl` from ce57ad71 (2,000 lines).

`--count` printed 4,000. `--summarize` on that directory gives a CSV that is **byte-identical** to
the committed `tests/studies/two_phase_tmle_pilot.csv`. I restored the tracked file afterwards.

**The shift rows are unchanged.** Every shift row of the committed CSV is byte-identical to its
row at cf4e6f22~1.

**My own check, with code outside the module.**

- On the re-pilot lines, the case-cohort SE ratios and coverages match the CSV.
- The share of draws at 200 steps is 0, 0.0005 and 0.0055, and the largest step count is 149, 200
  and 200.
- On every draw that did not reach 25 steps in the old pilot, each augmented arm's estimate, SE
  and `tilt_steps` match the old raw line exactly. Those draws are 1,386, 1,367 and 1,255. The
  only lines that moved are the capped fits (614, 633 and 745).
- The four untilted arms are bit-identical to the old pilot on all 2,000 draws, despite NumPy
  2.5.4 against 2.5.5.

**The re-read, recomputed from the rebuilt CSV with the study's own functions.**

- **The spread constant.** The largest implied c over the eight gated cells is 1.057448, from
  `augmented_booster_case_cohort` (it was 1.077655). So c = C_FIT = **1.0692**.
- **The count.** `calibration_count` declares **3,600**, at target 3,600.
- **Plug-ins at 3,600.**
  - augmented shift cells: 0.970, 0.971 and 0.983;
  - `reweighted_declared_shift`: 0.888;
  - case-cohort augmented cells: 0.997, 0.997 and 0.997;
  - `reweighted_declared_case_cohort`: 0.930.

  The product is 0.757, and the family pass at r = 1 is 0.977.
- **Confirmations.** `confirmed_departures` returns none on either leg. The largest |z| is 1.523.
- **Bias legs.** `bias_departures` flags none and confirms none. The largest |b| is 0.0127,
  against the bound of 0.128.
- **The booster rule.** Shift reads 0.959, so it is gated. Case-cohort reads 0.228, so it is
  reported. Both agree with `BOOSTER_BIAS_GATED`.
- **The `pilot-reading.md` table.** The SE-ratio deltas (+3e-6, +7e-6 and +3.85e-4) and the
  sampled-at-bound shares (0.2%, 0.25% and 1.75%) match.

## 4. The runs brief is mechanical, complete and pinned

**It points at the right commit.** It names `cf4e6f223448b1fdfc03bb251db8bc9d715c4bf1`, which is
the fetched branch head, and gives the clean-tree check. Its design counts are 42 and 28, which
match.

**It follows "Runner briefs".** It gives:

- the branch and the exact commit;
- the records and their exact `python -m` commands;
- `nproc --all` for `--jobs`;
- the five thread variables;
- checkpoints, the relaunch trap with logs and outputs named by `k`, and where results go;
- the keepalive rule;
- the `push_files` fallback with `reset --soft @{u}`.

No "PRIORITY: fix study" header is needed, since X7 is not a fix row.

**Review 4's nits are resolved in the brief.** N2 is fixed: only "Expect none, or very few"
remains. "Expected failures" matches the re-pilot (0 of 2,000).

**The smoke.** I ran it in the brief's command form, with `--replicates 2` added:
`python -m tests.canonical.two_phase_tmle.regenerate --replicates 2 --output <scratch> --jobs 4`.

- **It starts.** It prints its run scratch path, runs the primary of both families (2 × n = 4,000)
  in 30 s, and writes all 8 artefacts, including `harness.csv.gz` with the new columns.
- **It exits 1 on the performance gates.** That is expected at 2 draws. The coverage interval is
  [0.07, 1] and the SE ratio is taken over 2 draws.
- **It skips the property phase.** The driver skips it at a non-declared replicate count. The
  `generate_property_rows(cap=2)` check in section 1 covers that path instead.
- `git status -s` stayed empty.

## Nits

- **N1 (`pilot-reading.md`).** The text says "Only the case-cohort augmented rows moved".
  - The four untilted case-cohort rows also changed, in `mean_seconds` only. That is timing from
    a different runner. Their estimates are bit-identical on all 2,000 draws.
  - Say "only the case-cohort augmented rows moved, apart from `mean_seconds`".
- **N2 (`runner-brief-runs.md`, Keepalive).** The status line is set to "the count of files under
  `$O`".
  - "Runner briefs" asks for "done out of total", and the driver logs no progress counter.
  - Either name the file count as a stand-in, or drop it for the process-alive check and the
    last log line.
  - This does not block the run.

## Not re-reviewed

- Everything outside 830913ae, 4a27973f and cf4e6f22 and the inputs above.
- S2's design, and the shift pilot lines beyond the rebuild.
- The declared runs themselves.
