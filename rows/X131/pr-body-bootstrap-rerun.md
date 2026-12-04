<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_01SGEzGjUnRawkmyRzYxJfL9?thread=cmsg_01SGEzGjUnRawkmyRzYxJfL9Pf6VZTcRz1RuYVdsS9fkNr)_

<!-- Guides: docs/development/contributing.md and docs/development/pull-requests.md -->

## What this changes

The underflow refusal used to take bootstrap refits. When a refit's initial survival fell below
`SURVIVAL_UNDERFLOW` at the grid's end, the refit was refused. #986 replaced the two fits whose
bootstraps were withheld for that reason, b1 2894 and b2 543. A fit the records kept could also have
lost 1 to 5 of its 500 refits the same way, and its committed rows did not show it. This PR refits
every bootstrap fit that lost such a refit, with all 500 refits, at one commit that contains #996.
It installs them into the two bootstrap records, so the records' accounting covers every fit the
change moved.

Read first: `tests/studies/continuous_survival_underflow_rerun.py`. Its docstring gives the bounded
change, the bootstrap leg, the controls, the install and the runner's exact command sequence.

- **Keys.** `BOOTSTRAP_KEYS` is read from the committed screen results. It holds every fit with an
  underflow refit: 33 b1 and 19 b2. Each key is tagged `withheld` (b1 2894, b2 543) or `kept`
  (32 b1, 18 b2).
- **Bootstrap leg.** `fit-bootstrap` refits each key through its study's own `_draw` and
  `_replicate`, at the committed seed with `N_BOOTSTRAP = 500`.
  - `engine._drawn_replicate` is wrapped as a pass-through. For each refit it records the seed, the
    row-index sha256, the refusal reason and whether the jump bound acted.
  - The six drift-gate witnesses are queued first, then the keys, longest first (b2 before b1).
  - Each fit is written through a `.part` file, and the run resumes from finished fits.
  - `run.json` holds HEAD, versions and thread variables. It refuses a dirty tree, a thread variable
    other than 1, or a HEAD that does not contain #996 (5947e94d4d).
  - Peak RSS and seconds are recorded per fit.
- **Merge and controls.** `merge-bootstrap` runs the controls declared before any fit and stops on
  a miss. `analyse` runs them again.
- **Analysis and install.** `analyse` splices each bootstrap study's keys in together, against the
  records restored to the baseline. `record` writes the leg into the committed record.
  - A withheld key replaces its recorded failure. A kept key replaces exactly its 12 (b1) or
    18 (b2) committed rows (`splice_primary`). Each key's path must match its screen tag.
  - A kept fit adds no fit to `targeting-readings.csv`. Only its jump-bound readings move,
    corrected by the bounded flags of the refits it had lost (`correct_readings`).
- **Per-section producers.** The record's `environment` became `producers` by section: `primary`
  is 04f068f2 (the four other studies' replacements) and `bootstrap` is 6e4c3ee061 (this leg).
  `install` and `validate_composite_manifest` read both.
- **install-check.** The check now tolerates last-digit rounding in two tables only; see
  [Rounding gaps](#install-check-rounding-gaps).
- **Side effects.** All six composites re-stamp `operation_plan` and `record`. That includes the four
  non-bootstrap studies, whose rows did not change. `baseline_key_rows` is now 384 (b1) and
  324 (b2).

### The screen

The bootstrap screen (`tests/studies/continuous_survival_bootstrap_screen.py`) ran at fc869eb7d. It
covered all 4,200 fits once and ran every refit's initial pass, which is where the old refusal was
raised. Its merged results are committed in
`tests/studies/continuous_survival_bootstrap_screen_results/`: `fits.csv`, `flagged-refits.csv`,
`merge.json` and the merge log. The per-fit JSONs stay on `claude/x131-bootstrap-screen-ckpt`.

- The screen found 120 underflow refits in 52 fits: 33 in b1 and 19 in b2.
- The withheld fits are exactly the four known ones. b1 27 and b2 171 lost only no-cause-2 refusals
  and stay withheld.
- The 50 kept fits had `other_refusals = 0` and lost 1 to 5 refits each: 51 refits in b1 and 28 in
  b2.

### The drift gate and #996

After the records' producers, main gained the following changes in the fit path:

- #992: Cox information and the whole-step Newton rule;
- X6's t-based risk Wald intervals;
- the hazard-learner cloning change.

A probe on main 325bad182e replayed #986's witnesses within 3e-16. b1 2894 kept its point fit, but
5 of its 500 refits moved, by up to 0.32. X139 traced this to a held-pair retry stall in
`_chunked._Walker.trial`, which #996 fixes. The leg therefore requires #996.

- **Gate.** The six witnesses were #986's b2 542 and b1 2893, plus the first clean fit after each
  study's first and last key: b2 86, b2 989, b1 19 and b1 3020.
  - Fitted values must match within 1e-9: `estimate`, `inference_estimate`, `initial_estimate`,
    `std_error`, `ci_lower`, `ci_upper`, and the BCa limits where the reference holds them.
  - `truth` must also match within 1e-9. It is the law's numerical integral, and one witness read
    it 1e-17 off, so Eric approved the tolerance (6e4c3ee061).
  - `covered`, `n`, `failed_refits` and `jump_bounded_refits` must match exactly.
  - `wald_*` is excluded, because X6 moves it by design.
  - The committed rows of the four new witnesses hold no BCa limits or counts. Only b1 2893 and
    b2 542 compared those.
- **Result.** All six witnesses matched, with no drift miss.
- **Information only.** b1 2894 and b2 543 were refit and replaced regardless. Their `std_error`
  moved from #986's rows by up to 1.6e-4 (b1) and 1.2e-4 (b2). The percentile and BCa limits moved
  by up to 2.9e-3 (b1, BCa) and 1.1e-3 (b2, BCa). The record keeps the full comparison under
  `bootstrap_against_986`.

### Controls and their results

| control | what it checks | result |
| --- | --- | --- |
| a. index identity | every one of the 500 refits drew the screen's seed and `index_sha256`; the flagged refits are checked again against `flagged-refits.csv` | no miss (58 fits) |
| b. refusal dispositions | no old-refusal message; a memory refusal reruns its key with `--alone`; more than 5 failed refits stops for a new plan; the captured refusals equal the fit's `failed_refits`; every other refusal is reported with its disposition | no refusal at any refit of the 58 fits |
| c. point fit | `estimate`, `inference_estimate`, `initial_estimate`, `truth` and `n` match the committed rows within 1e-9 (#986's rows for 2894 and 543) | no miss |
| d. witness replay | the drift gate above | no miss |
| readings mode | no kept fit's implied old jump-bound count is negative, and b1 2894 and b2 543 count as many bounded refits as #986's record | `corrected` |

The 120 flagged refits all fitted, and the jump bound acted in each of them. The leg ran
23,488 s wall at `--jobs 14`. A b1 fit took 421 to 674 s and a b2 fit 1,111 to 1,517 s. Peak RSS was
at most 469 MB per fit. The results are on `claude/x131-bootstrap-rerun-ckpt` b5f3e1af5c, under
`run2/`.

### Verdicts before and after

No verdict moved. The table compares the composites on main, which hold #986's rows for 2894 and 543,
with this PR.

| record | `performance-tests.csv` passed | coverage | SE ratio | largest \|standardized bias\| |
| --- | --- | --- | --- | --- |
| B1 (3,199 fits) | 12/12, then 12/12 | 0.9415 to 0.9522, no cell moved | 0.9750 to 1.0061; largest move 2.0e-5 | 0.0278, unchanged (moved by 1e-17) |
| B2 (999 fits) | 18/18, then 18/18 | 0.9269 to 0.9600, no cell moved | 0.9650 to 1.0438, then 0.9650 to 1.0439; largest move 4.3e-5 | 0.0741, unchanged (moved by 6e-17) |

Against the baseline 249ed4ce, which predates #986, the fit count rises by one per study. Coverage
moves by at most 3.0e-4 (B1) and 7.3e-5 (B2). The SE ratio moves by at most 3.7e-4 (B1) and 2.2e-3
(B2). `summary.csv` moves in the same columns, by the same amounts. No `passed`, `coverage_valid`,
`se_calibrated`, `bias_equivalent` or `over_covered` flag changes.

`targeting-readings.csv`:

| record | `fits_with_jump_bounded_refits` | `mean_jump_bounded_refits` |
| --- | --- | --- |
| B1 | 573, then 576 | 0.733, then 0.749 |
| B2 | 339, then 339 | 1.649, then 1.677 |

`mean_seconds` is carried for kept fits.

### install-check rounding gaps

On the rerun's machine, the baseline's Clopper-Pearson coverage bounds rebuild one ulp away from the
committed bytes, and so do the failure accounting's worst cases built on them.

- The gap is the same with the code of be3c4095, 438dfd81 and 21c40225 (#995).
- It is the same with numpy 2.5.4 or 2.5.5, under SciPy 1.18.1.
- `scipy.stats.beta.ppf` alone reproduces it, so no commit moves these cells.

`install-check` therefore compares `performance-tests.csv` and `failure-accounting.csv` cell by cell.
Non-float cells must match exactly, and float cells within a relative 1e-12 (absolute 1e-15 near
zero). Every other rebuilt artifact stays byte-exact, and every artifact that is not rebuilt must
hash as its manifest says. The install still writes the freshly rebuilt bytes. The gaps printed at
the baseline before install:

```
continuous-survival-bootstrap performance-tests.csv: largest relative difference 1.2e-16
continuous-survival-bootstrap failure-accounting.csv: largest relative difference 1.5e-16
continuous-survival-bootstrap-cross-fitted performance-tests.csv: largest relative difference 1.2e-16
```

The four other studies matched byte for byte.

### Carried tables

`calibration.csv`, `early-time.csv` and `paired-wald.csv` (B1) and `calibration.csv` (B2) read every
fit's per-fit intervals, and the other fits' intervals are not committed. These tables therefore
keep the baseline's bytes. For the 52 keys they read the declared run's bootstraps, and the added fit
is not in them. This is a declared deviation from "recompute every affected interval". None of these
tables carries a verdict.

The deviation is stated in three places:

- `REASONS`;
- the manifest's attribution (`baseline`);
- both method-evidence pages.

The jump-bound correction assumes that a kept fit's other refits are unchanged. Nothing committed
holds a kept fit's old bounded flags, so the correction checks only what the readings mode lists.

### Inherited stall

`REASONS` and the pages say the following. Records fit before #996 may contain rare stalled bootstrap
refits. The slice checks found none in about 2,500 refits per bootstrap study (X139's comparison of
628f4134 against ed99e875). The inherited fits are not claimed to match main exactly.

## Evidence

- `tests/unit/test_underflow_rerun.py`: 34 passed. Tests added:
  - key selection on the committed and on synthetic screens;
  - the witness and queue rule;
  - each control failing on a mutated input;
  - the replace path and its five refusal shapes on a tiny frame;
  - the readings correction and its fallback;
  - the tag check;
  - the install check: 1e-16 agrees, while 1e-9, a name, an integer, NaN, 1e-14 at zero, a dropped column and one ulp outside the two tolerated tables fail,
    and one ulp in any table outside the two Clopper-Pearson tables fails.
- `tests/unit/test_method_evidence.py -k "composite or continuous-survival or
  continuous-time-survival or refuter-calibration-continuous"`: 695 passed, 137 skipped.
- `test_continuous_survival_bootstrap.py`, `test_continuous_survival_bootstrap_design.py`,
  `test_refuter_calibration_continuous_survival_registry.py`, `test_study_provenance.py`,
  `test_red_cell_ledger.py`, documentation prose and links: 7,361 passed.
- Regenerated: none. Six composites were reinstalled by
  `python -m tests.studies.continuous_survival_underflow_rerun install`. Rows moved only in the two
  bootstrap records. The other four kept their rows byte-identical and re-stamped only their
  manifests.

## Docs

- `docs/technical-reference/continuous-time-survival.md` ("Survivals that underflow").
- `docs/technical-reference/method-evidence/continuous-survival-bootstrap.md`.
- `docs/technical-reference/method-evidence/continuous-survival-bootstrap-cross-fitted.md`.
- The rerun module's docstring.

`python -m tests.docs_impact --worktree` passes. `nox -s docs` (sphinx `-W`) passes.

### Shared-test edits

Only `tests/unit/test_underflow_rerun.py` changed among the shared tests. `_silent_producer` now sets
`cleverly_worktree_clean` to False and drops the note, on each section's producer, so the control
still refuses a clean producer. `_missing_section` is a new control. No assertion was loosened. The
only relaxed control is `install-check`, scoped as described above.

## Checks

- [x] `ruff check .` and `ruff format --check .` pass (changed files)
- [ ] `mypy` passes (no `src/` change)
- [ ] `pytest -q -n auto --dist loadgroup`: not run in the cloud session (project rule); the targeted suites above pass and CI runs the full suite
- [x] `python -m tests.docs_impact` passes: every affected page is updated, or waived above with a reason
- [x] `python -m tests.prose` findings are fixed, or carry `accepted: <reason>` in `tests/prose-report.md`
- [x] `nox -s docs` passes, if a document or a docstring changed
- [ ] `python -m build`, strict Twine validation, archive checks, and clean install checks pass
- [x] regenerated artifacts carry matching manifest hashes and line-feed endings
- [ ] `docs/roadmap.md` is updated: a delivered item leaves it with a row in `docs/roadmap-delivered.md`, and a new item takes a topic row and a tier

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_015s36Cjgw2fWw4kBSEtCUVq
