# X131 follow-up: rerun the kept bootstrap fits the screen flagged

Rev 2, 2026-12-03. Rev 1 was reviewed in `plan-bootstrap-rerun-review.md`, verdict NOT READY with
six findings. Each section below names the finding it answers. Owner: the X131 thread.

## What the screen found

The screen ran 4,200 fits at fc869eb7d, under one set of versions, and covered every fit once
(`brief-bootstrap-screen.md`; results on cleverly-tmle `claude/x131-bootstrap-screen` 8a592f579d).

- 120 refits underflowed, in 52 fits: 33 in `continuous-survival-bootstrap` (b1) and 19 in
  `continuous-survival-bootstrap-cross-fitted` (b2).
- The withheld fits are exactly the four known ones. The validation rows read b1:27 0/9,
  b1:2894 34/0, b2:171 0/6 and b2:543 7/0.

What this leaves to fix:

- **50 kept fits** (32 b1, 18 b2) have `other_refusals = 0` and lost 1 to 5 refits to the old
  refusal. Their committed intervals and standard errors are not what the current code computes.
- #986 replaced b1:2894 and b2:543 at 04f068f2. This rerun refits them too, so that all 52 keys
  have one producer (finding 5).
- b1:27 and b2:171 lost only no-cause-2 refusals. They stay withheld.
- Out of scope: the 200-refit pilot (`continuous_survival_bootstrap_pilot.csv.gz`). It is a
  declaration-time input that only `regenerate.pilot_refusals` reads, not validation evidence.

## Step 0: drift gate, before anything else (finding 1)

Main gained #992 (Cox information and the whole-step Newton rule), X6's t-based risk Wald
intervals and the hazard-learner cloning change after every producer of these records.

**The probe.** At the run HEAD, refit #986's two witnesses (b1:2893, b2:542) and its two
replacements (b1:2894, b2:543), whose post-#986 rows are in the record. These fields must match:

- within 1e-9: `estimate`, `inference_estimate`, `initial_estimate`, `std_error`, `ci_lower`,
  `ci_upper`, and the BCa limits;
- exactly: `covered`, `truth`, `n`, `failed_refits` and `jump_bounded_refits`.

`wald_*` is excluded, because X6 moves it by design.

**Declared rule.** Any miss stops this row. The question goes to X139 or X6, because a miss means
the 4,148 inherited fits no longer match main either, and a targeted rerun is then the wrong
instrument. Nothing is tuned around a miss.

**Status.** The probe ran on main 325bad182e. The witnesses replayed within 3e-16. The replacements kept their point fits, but 5 of b1:2894's 500 refits moved, by up to 0.32. X139 traced this to a held-pair retry stall in `_chunked._Walker.trial`: the old walks stalled at 0 steps and 24 halvings, and main converges. The fix is cleverly-tmle #996. Its equivalence slices over the 12 continuous-survival studies show no regeneration and no flips (worst 4.9e-15), and it leaves main's values for these refits unchanged. The run waits for #996 to merge and then runs on main. Re-review fixes 1, 2 and 5 apply here.

- **Drift gate.** The six witnesses (the probe's two and the four new ones) are the drift gate. They must match within 1e-9, with exact counts. A miss stops the run.
- **Replacements.** b1:2894 and b2:543 are refit and replaced regardless. Their old-versus-new comparison is recorded as information only.
- **Required commit.** `run.json` refuses a HEAD that does not contain #996.
- **Inherited fits.** The old stall could sit in refits of any of the 4,148 inherited fits, not only flagged ones. Neither this rerun nor #996's equivalence check (which compares #996 with main) bounds that. That question is X139's. Until it is answered, `REASONS`, the PR and the docs do not claim that the records match main beyond the replaced keys.
- **Jump-bounded correction.** The exact correction assumes the non-flagged refits of a replaced fit are unchanged. Step 3c's per-refit capture checks that assumption: if any non-flagged refit's `bounded` differs from the old fit, carry those two columns instead.

## Change (one cleverly-tmle PR, branch `claude/x131-bootstrap-rerun` off main)

### 1. Keys and screen results (finding 6)

- Commit the merged screen results (`fits.csv`, `flagged-refits.csv`, `merge.json`,
  `merged.stdout.log`) under `tests/studies/continuous_survival_bootstrap_screen_results/`. The
  module is already on main.
- The per-fit JSONs stay on `claude/x131-bootstrap-screen-ckpt`. The leg reads the flagged refits
  from `flagged-refits.csv`.
- `BOOTSTRAP_KEYS` is read from the committed `fits.csv`: every fit with `underflow_refits > 0`.
  That is 52 keys, each tagged `withheld` or `kept`.
- Add a fast test in `test_underflow_rerun.py` (already `ONCE`). It checks that the set holds
  33 b1 and 19 b2 keys, includes b1:2894 and b2:543, and excludes b1:27 and b2:171.

### 2. Bootstrap leg (findings 3 and 5)

New subcommands `fit-bootstrap --write DIR --jobs N` and `merge-bootstrap DIR`.

Each task runs one key through its study's own `_draw` and `_replicate`, at the committed seed with
`N_BOOTSTRAP = 500`. `engine._drawn_replicate` is wrapped as a pass-through that records, for every
refit:

- its seed and the sha256 of its row index;
- its refusal reason, if any;
- `bounded`.

The witnesses replay with the wrapper on, which shows that the wrapper changes nothing.

**Queue.** The drift probe's four fits run first. Then the four new witnesses run: for each study,
the fits after the first and the last key that the screen read 0/0. Then the keys run, longest
first (b2 before b1). Each key writes `boot_{which}_{replicate}.csv` and `refits_{…}.json` as a
`.part` file, then renames it. A key resumes when both files exist.

**Run checks.** `run.json` holds the resume key: HEAD, versions and the OMP, MKL and OpenBLAS
thread counts. A run refuses a dirty tree, a different key, or more than one thread. Per-key seconds
and peak RSS are recorded.

### 3. Per-key controls, declared before any fit (finding 3)

**a. Index identity.** For every flagged refit, the captured seed and index sha256 must equal the
screen's. For all 500 refits, the seeds and `index_sha256` must equal the screen's per-fit JSON. Any miss stops the
install.

**b. Refusal dispositions.**

- A message from the old refusal must not appear.
- A refit refused for memory reruns that key alone, at `--jobs 1`.
- A flagged refit refused by a current rule (the narrowed refusal or a targeting refusal) is
  installed and reported per refit.
- A refusal at a non-flagged refit is pre-existing, because the screen stopped at targeting. It is
  installed and reported.
- If a key crosses `WITHHELD_ABOVE = 5` failures, the run stops and is replanned. Install has no
  path from kept to withheld.

**c. Point fit unchanged.** `estimate`, `inference_estimate`, `initial_estimate`, `truth` and `n`
match the committed rows within 1e-9. The point fit is built before `_bootstrap`, and a fit with an
original-sample deep pair was a recorded failure under the old code, not a kept fit. This check also
catches drift.

**d. Witness replay.** The comparison is widened to `estimate`, `std_error`, `ci_lower` and
`ci_upper` (1e-9), plus `covered` (exact). `wald_*` is excluded.

### 4. Analyse and install for kept fits (finding 2)

- `analyse`: accumulate all of a study's keys, then compute one `_primary` per study.
  `failed_refits` becomes a per-key map.
- `_primary` and `_rebuild_primary` gain a replace path for kept keys. That path:
  - drops the key's committed rows;
  - requires exactly 12 (b1) or 18 (b2) of them;
  - inserts the new rows.
  Withheld keys keep the existing "recorded failure" path.
- Targeting readings: `merge_readings` must not add `fits` for kept keys.
  - `mean_jump_bounded_refits` and `fits_with_jump_bounded_refits` are corrected exactly. A kept
    fit's old count is its new count minus the `bounded` flags on its flagged refits, which the
    wrapper captures.
  - `mean_seconds` keeps the baseline value. It is a runtime reading, declared as carried.
- Install sequence:
  1. `git checkout BASELINE -- <six records>`, the path `_clean_head` allows.
  2. `install-plan`.
  3. `install-check`.
  4. `install`.
- The PR states two side effects:
  - all six composites re-stamp `operation_plan` and `record`, the four non-bootstrap studies
    included, with their rows unchanged;
  - `baseline_key_rows` becomes 384 (b1) and 324 (b2).
- Per-section producers: the record's `environment` becomes `producers` by section (`primary`
  from 04f068f2, `bootstrap` from the new HEAD). `install` and `validate_composite_manifest` read
  them.
- Fix `_silent_producer` in `test_underflow_rerun.py`: its mutation sets
  `cleverly_worktree_clean` to False with no note, because a clean producer has no `worktree_note`.

### 5. Carried tables, attributed honestly (finding 4)

`calibration.csv`, `early-time.csv` and `paired-wald.csv` (B1) and `calibration.csv` (B2) read
every fit's bootstrap readings, and the other fits' readings are not committed. For the 52 keys,
those tables keep the declared run's readings. This deviates from "recompute all affected
intervals", and it is declared:

- in `REASONS`;
- in the manifest's attribution;
- in each method-evidence page.

None of these tables carries a verdict. `REASONS` drops the "has not yet identified" clause and
says the selection is every fit the screen found with an underflow refit.

### 6. Gates and docs (finding 6)

- **Gates.** B1's `performance-tests.csv` after failure accounting, and `summary.csv`, recompute
  from the composite. B2 is reported only. If a verdict moves, the PR says so and the row
  interprets it before merging. No threshold, seed or tolerance changes.
- **Docs.** Update these to say the accounting now covers every fit the change moved:
  - `docs/technical-reference/continuous-time-survival.md` ("Survivals that underflow");
  - `method-evidence/continuous-survival-bootstrap.md` and
    `method-evidence/continuous-survival-bootstrap-cross-fitted.md` ("replaced only the withheld
    fit", "3,198 fits");
  - the rerun module's docstring.
- **Provenance.** No `provenance-revisions.md` entry is expected.

## Cost and where it runs (finding 5)

The 52 keys come to 33 × 500 + 19 × 1,400 ≈ 43,000 s single-threaded, plus about 7,700 s for
eight witnesses and probe fits. Contention can triple that per fit (the declared run read 1,915 s
per b1 fit). Plan 2 to 3 h wall time on a 16-core cloud runner at `--jobs 14`, with memory headroom.
The run uses one Sonnet-medium runner thread and pushes a checkpoint to
`claude/x131-bootstrap-rerun-ckpt` every few keys. The leg needs no R.

## Order

1. The drift gate.
2. A plan re-review.
3. Implementation and its review.
4. Runner brief, then design re-check of the brief, then the run.
5. Analysis, install and the PR.

PR #991 merges independently. The X131 plans PR merges once the runner has read its brief.
