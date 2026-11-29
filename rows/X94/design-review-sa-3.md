# X94 S-a `torch-mlp-learners`: pre-queue design review 3

Declaration reviewed: head 232c9fbb9 on `claude/project-thread-uaoq5d` (worktree /home/user/x94,
read only; the tree is clean and HEAD equals its upstream). Changes since review 2:

- ddb8c41c0, the review-2 fixes;
- d3582cc4f and 230e07b67, the SiLU / `lr=3e-3` / `patience=40` defaults;
- 90d2db477, the mlp re-pilot and a fresh smoke;
- 232c9fbb9, the conservative-SE reading.

Guide read at plans `origin/main` b39927bd (#1037). Plan read at rev 2.4.

Checks run, one worker each:

- `pytest -n 0 tests/unit/test_torch_mlp_learners_design.py tests/unit/test_torch_mlp.py`:
  82 passed in 100 s.
- An independent recomputation of every pinned probability (`recompute.py`).
- A 400-run resampling Monte Carlo of the readings through the harness's own interval rule
  (`mc.py`).
- A bitwise refit of three pilot draws at the current `src/` (`refit.py`).
- One end-to-end call of `generate_property_rows(cap=2)` (`e2e.py`).

The scripts are in this session's scratchpad. No declared result was read.

## Verdict

**Queue after fixes.** The design is sound, and it is readable in every outcome it is likely to
produce.

- Every review-2 finding is fixed.
- The reading code matches the guide clause for clause.
- Every pinned number reproduces.
- The re-pilot ran at the current `src/`.
- The seed streams of the declared phases are disjoint.

One blocker remains, and it is mechanical: there is no runner entry point (B1). A runner cannot
start the declared run, and the shared driver has never been smoked on this study. One
should-fix: the manifest would not record the PyTorch version that produced the network fits
(S1). Neither fix changes the design. Once both land, the declaration can queue without a
fourth review. A driver smoke at the new head and a green design test are enough.

Counts: 1 blocker, 1 should-fix, 3 nits.

## 1. Review-2 findings

| finding | status | evidence |
| --- | --- | --- |
| B1 reading for a diagnosed conservative departure | fixed | The guide's conservative reading is in `mlp_reading` (`torch_mlp_learners_properties.py:428-460`), applied to both mlp cells (`:466-479`). The docstrings state its designed readings (`:48-92`, `:181-183`). Each branch has a constructed row and a mutation (`test_each_branch_of_the_mlp_reading`, `test_constructed_studies_read_by_their_se_ratio`, `test_torch_mlp_learners_design.py:848-892`). |
| S1 oracle dead end | fixed, option (a) | `ORACLE_REPLICATES = 4_800` (`:161`). The precondition holds with probability 0.9968 (recomputed: 0.9968; 0.9937 at 4,400; 0.9552 at 3,200). The test target is 0.995, half the failure bound (`test:679-715`). `SMOKE_START = 4_800` (`:238`). |
| S2 pilot dispersion | fixed | Sizing uses `dispersed_family` (`test:463-503`). R = 2,800 (`:151`). |
| N1 seed checks | fixed | `test_the_pilot_is_on_its_own_seeds_and_declared_size` (`test:506-529`) checks the pilot against the property and primary samples, folds and networks. `test_the_streams_are_distinct...` (`test:162-184`) checks the primary networks against the property streams, with a mutation control. |
| N2 paired rebuild, committed draws | fixed | `diagnosed_se_ratio` (`torch_mlp_learners_pilot.py:234-236`). The per-draw rows are committed, and `test_the_pilot_summary_is_recomputed_from_the_committed_draws` (`test:532-555`) rebuilds the summary from them. |
| N3 known-mechanism counterfactual | not done (it was optional) | Still optional. The re-pilot's swaps (q 61%, g 44%) now put more of the excess on the mechanisms, and that strengthens the projection argument of review 2, section 3. |
| N4 delta-method wording | fixed | `torch_mlp_learners_pilot.py:259-260` now says there is no covariance term. |

## 2. The reading against the guide

guide/studies.md "Red cells", origin/main, lines 118 to 136, against `mlp_reading`
(`torch_mlp_learners_properties.py:449-460`):

| guide clause | code | match |
| --- | --- | --- |
| finite-sample: 99% SE-ratio interval contains 1 | `low <= 1.0 <= high` | yes |
| finite-sample: coverage upper end at or above 0.95; over-coverage alone is no defect | `coverage_ci_upper >= 1 - alpha`, with alpha 0.05 | yes, one-sided |
| finite-sample: and the diagnosis finds no defect | returns `"finite-sample candidate"`, which still needs the post-run diagnosis (docstring `:57-63`) | yes |
| conservative: interval wholly above 1, lower end at or below 1.07 | `1.0 < low <= CONSERVATIVE_CEILING`, which is `margins.calibration_se_ratio[1]` = 1.07 | yes, including both boundaries: `low == 1` reads candidate by the order of the branches, and `low == 1.07` reads conservative, which `test:858-860` tests against 1.071 |
| conservative: exact 99% coverage lower end at or above the floor (0.92) | `coverage_ci_lower >= CONSERVATIVE_COVERAGE_FLOOR`, which is `margins.calibration_coverage[0]` = 0.92 | yes, and `floor` itself reads conservative (`test:865`) |
| conservative: publish as "conservative, by up to about 10%"; shortfall row with an owner; no green row | docstring `:64-71`, `CONSERVATIVE_OWNER = "X94"` | yes. Registration acts on this after the run |
| conservative: applied to every calibration cell of the arm alike | both `<law>__mlp` cells pass through `mlp_reading` | yes |
| conservative: pilot diagnosis on the conservative side, no defect | `PLUG_IN_DEPARTURES` comment (`:163-184`) and `test_the_diagnosis_names_the_outcome_network` | yes |
| defect suspect: wholly above 1.07, wholly below 1, conservative under the floor | the fall-through, plus a candidate interval that under-covers | yes. The guide's "any other red row" covers the last case |
| oracle first; a red oracle makes the mlp rows unreadable | `red_cell_readings` (`:467-479`) | yes |

`calibration_verdicts` (`tests/studies/evidence/property_verdicts.py:1276-1279`) reds a positive
row only on the SE-ratio band and the coverage band (`calibration_efficiency_ratio=False`). So no
other clause can make an mlp row red past the reading.

## 3. Numbers, recomputed

My grid implementation is independent of `reading_probabilities`. It integrates the observed
ratio on a 20,001-point grid and computes Clopper-Pearson intervals from `scipy.stats.beta`.

| quantity | pinned | recomputed |
| --- | --- | --- |
| dispersion factors (complete, missing, oracle c, oracle m) | 1.091, 1.074, 1.027, 0.998 | 1.0906, 1.0736, 1.0266, 0.9976 |
| missing__mlp at 1.032, R = 2,800, dispersed: green / candidate / conservative / defect suspect | 0.486 / 0.166 / 0.348 / < 1e-5 | 0.4862 / 0.1659 / 0.3479 / 0.0000 |
| same, house approximation | 0.560 / 0.031 / 0.409 / < 1e-5 | 0.5606 / 0.0307 / 0.4087 / 0.0000 |
| complete__mlp at 1.001, dispersed | 0.973 / 0.016 / 0.006 / 0.004 | 0.9733 / 0.0164 / 0.0061 / 0.0042 |
| true ratio 1.10 read conservative (missing, complete) | 0.750, 0.760 | 0.7502, 0.7595 |
| 1.12 defect suspect, 1.15 defect suspect | > 0.65, > 0.98 | 0.70 / 0.69; 0.988 / 0.986 |
| at-target family (dispersed): 2,400 / 2,800 | 0.889 / 0.953 | 0.8889 / 0.9532 |
| at-target family (house): 2,400 / 2,800 | 0.9539 / 0.9844 | 0.9540 / 0.9844 |
| missing__mlp at 3,200, green | 0.556 | 0.556 |
| heterogeneity bound τ | 0.085 | reproduced by the design test (passes) |
| CPU, property phase | 17.80 CPU-h | (9.79 + 0.04 + 12.84 + 0.05) × 2,800 + (0.04 + 0.06) × 4,800 = 64,096 s = 17.80 |
| CPU, primary | 3.26 CPU-h | 9.79 × 1,200 / 3,600 = 3.26 |

**Monte Carlo cross-check.** I ran 400 runs of R = 2,800, resampled from the committed pilot
draws of missing__mlp. Each run took a 2,000-replicate joint bootstrap of (estimate, SE), as
`performance.se_ratio_interval` does, and exact Clopper-Pearson intervals. They read green 0.45,
candidate 0.15, conservative 0.40 and defect suspect 0.00, each ± about 0.025. On complete__mlp
they read 0.97 / 0.02 / 0.005 / 0.01. The observed spread of the ratio was 1.066 and 1.078 times
the house approximation, close to the pinned factors. The analytic readings therefore hold up
under the harness's own interval rule and the pilot's real joint law. The Monte Carlo moves a
few points from green to conservative, which changes nothing that is declared.

**Designed chance of a state that needs a fix in a correct run.** This counts a defect suspect
on either mlp cell, an unreadable oracle, or a red primary. At the plug-ins it is about
1 − (1 − 0.0042)(1 − 0.0032) ≈ 0.007, plus less than 1e-4 for the primary. The derived and
main-terms controls fail with negligible probability (main terms at 4.45 and 4.51 SD).

## 4. The re-pilot, the smoke and the seeds

- **The re-pilot ran at the current `src/`.** `src/` last changed at 230e07b67. The diff from
  d3582cc4f to HEAD in `src/` is docstrings plus `_checked_parameters`. That is an extraction
  with identical checks, which also runs on the one-class classifier path that no pilot fit
  reaches. I refitted pilot draws mlp/complete/0, mlp/missing/0 and mlp/missing/933 at HEAD.
  The estimate, SE and `se_ic` equal the committed values to all 8 stored digits. The pilot is
  the current code's.
- **The smoke is valid.** `SMOKE_SECONDS` was pinned at 90d2db477, on the `src/` of 230e07b67,
  which HEAD still carries. It used replicates 4,800 to 4,802, past both declared ranges. Its
  per-fit means (9.79 s and 12.84 s) sit 7% above the pilot's 1,600-fit means (9.12 s and
  12.08 s), which is consistent. This was the declaration's own `smoke()`, not the shared
  driver (see B1).
- **Seeds.** The design test enumerates every 32-bit value:
  - the declared streams (property samples, folds and networks; primary samples, folds and
    networks) share none;
  - the smoke shares none with any declared or pilot stream;
  - the pilot shares exactly one, pinned in `PILOT_COINCIDENCES` (`test:135`): the sample seed
    of pilot mlp/complete/88 is the fold seed of oracle/missing/4,543, which the oracle count of
    4,800 brought in;
  - the pilot also repeats one of its own network seeds.

  About 10^5 values in a 2^32 space give about one expected collision, so these are expected.
  They couple no two reported fits, because the pilot is not evidence of the run. The guide's
  "distinct named seed streams" holds for every declared phase.

## 5. Ruling on the "Sizing" extension rule

guide/studies.md "Sizing" (line 151): "extend the pilot of any arm whose plug-in pass probability
is below 0.90, and diagnose a confirmed departure before the declaration". missing__mlp reads
0.56 at R = 2,800.

**Ruling: satisfied; no further extension is required.**

- **The extension was done.** At the earlier defaults this arm was extended from 400 to 1,600
  draws when it read below 0.90. The re-pilot reran the extended size, 1,600 per law, on the
  same streams. It did not start a fresh 400-draw pilot.
- **No departure is confirmed, and the diagnosis is done anyway.** The pilot ratio is 1.032 ±
  0.020, 1.65 SE above 1, and its 99% interval (0.982 to 1.083) contains 1. The diagnosis the
  guide asks for only of a confirmed departure was done on all 1,600 draws (rebuild, weights,
  swaps).
- **A longer pilot would change no declared decision.**
  - R is sized at target by the guide's fallback, not at the plug-in. The plug-in figure feeds
    only the trigger.
  - The point of the extension is to avoid running into a red whose route is undecided. The
    conservative reading now routes every likely outcome: defect suspect is below 1e-5 at 1.032,
    0.0006 at 1.06, 0.005 at 1.07 and 0.04 at 1.083, the pilot's 99% upper end.
  - Confirming a 0.032 departure at 2.576 SE needs an SE of 0.0124, about 4,000 draws per law.
    That is about 2,400 more missing-law fits at 12 s, about 8 CPU-h, close to half the declared
    property phase. The declared run measures the same ratio to ± 0.015 in any case.
- **This is not gaming.** The reading was declared before any run, the owner adopted it, the
  guide records it, and the anti-conservative side keeps the full band test.

To make the ruling self-contained, add one sentence to the `PLUG_IN_DEPARTURES` comment
(`torch_mlp_learners_properties.py:179-181`). It should say that no further extension is made
because the conservative reading routes every outcome in the pilot's 99% range. That is a
comment-only change, folded into N3.

## 6. Runner feasibility

- **Entry point.** None exists. See B1.
- **Phases.** One declared run runs the primary (1,200 complete-law mlp fits) and then the
  property phase:
  - 2,800 learner draws per law (mlp and main terms, with the derived controls);
  - 4,800 oracle draws per law.

  `generate_property_rows(cap=2)` ran end to end through `fit_properties` and
  `calibration_controls`. It wrote exactly the 12 declared cells with the declared roles. A
  capped summary then refuses as designed (`require_accounted`), which is the harness guarding
  against a partial cell, not a defect.
- **Threads.** The torch core runs each fit at `get_thread_limit()`, which defaults to 1
  (`src/cleverly/learners/torch/_core.py:113-136`). The declared-run guard requires all five
  BLAS variables to be 1 (`tests/diagnostics/rm18_shared.py:588-594`).
- **Sharding.** The shared driver has no `--shard`. One runner does all of it: 21.1 CPU-h is
  about 5.3 h of compute on 4 dedicated cores, about 6.5 h to a pushed result with setup. That is
  well under the guide's 24-hour exposure limit, so no sharding is needed.
- **Resume.** Checkpoints go to `~/.cache/cleverly/runs/torch-mlp-learners/<key>`. Fits are
  bitwise reproducible per seed at one thread (shown by the refit), so a resumed run reproduces
  the same rows.
- **Environment.** The runner needs the `torch` extra (`pyproject.toml:52-55`). It is not in
  `dev` or `all`. Without it the first mlp fit raises.

## Findings

### B1 (blocker): no runner entry point; the shared driver was never smoked on this study

**Evidence:**

- `tests/canonical/torch_mlp_learners/` does not exist, so there is no `regenerate.py` for a
  runner to call. Every declared run goes through `python -m
  tests.canonical.<study>.regenerate --output ... --jobs ...`, which reaches
  `tests.canonical.declared_run.run` (method-benchmarking.md; guide "The local Study queue",
  line 93).
- The precedent declaration 2ef16c5c2 (`point-shift-learned-density`) shipped
  `tests/canonical/point_shift_learned_density/{__init__.py,README.md,regenerate.py}` with the
  declaration.
- `test_the_record_is_declared_and_not_registered` asserts `not record.artifacts.exists()`
  (`tests/unit/test_torch_mlp_learners_design.py:49`), so adding the directory fails that test
  as written.
- Guide step 3 asks for a smoke of the shared driver before a brief. The declaration's
  `smoke()` (`torch_mlp_learners_properties.py:501-536`) times the fits but does not go through
  `regenerate.main`, its argument parsing, its run key, `draw_and_fit`, the primary gates or the
  manifest writer.

**Fix:**

1. Add `tests/canonical/torch_mlp_learners/__init__.py` (empty).
2. Add `tests/canonical/torch_mlp_learners/README.md`, a short stub in the precedent's form.
3. Add `tests/canonical/torch_mlp_learners/regenerate.py`:

   ```python
   from pathlib import Path

   from tests.canonical.declared_run import run
   from tests.studies import torch_mlp_learners, torch_mlp_learners_properties

   if __name__ == "__main__":
       run(
           torch_mlp_learners,
           torch_mlp_learners_properties,
           here=Path(__file__).resolve().parent,
       )
   ```

   Its docstring should carry the resume note and point to the declared reading in
   `torch_mlp_learners_properties`, as the precedent's does.
4. Change `test:49` to assert that none of `tests.canonical.regenerate.ARTIFACT_NAMES` and no
   `manifest.json` or `run.log` exist under `record.artifacts`, instead of asserting that the
   directory is absent.
5. Smoke the driver:

   ```
   python -m tests.canonical.torch_mlp_learners.regenerate --replicates 2 --output <empty scratch> --jobs 2
   ```

   This runs the primary through the shared driver and skips the property phase by design. Record
   the outcome and the wall time in the `torch_mlp_learners.py` docstring or in progress.md.
6. Rerun the design test.

### S1 (should-fix): the manifest does not record the PyTorch version that made the fits

**Evidence:**

- `tests/studies/evidence/manifest.py:186-214` (`provenance`) records Python, NumPy, SciPy,
  pandas, scikit-learn, joblib and the `uv.lock` digest, but not torch.
- The network fits are bitwise reproducible only within one PyTorch version
  (`src/cleverly/learners/torch/_core.py:17-22`).
- A runner that installs torch with pip, not from the lock, leaves no record of the version that
  ran. The lock digest then describes a stack that may not have run. This worktree has
  2.15.0+cpu.
- `CONFIGURATION` (`tests/studies/torch_mlp_learners.py:118-142`) goes into the manifest
  (`tests/canonical/regenerate.py:2627-2630`), but it names no version.

**Fix (smallest):** add `"torch": torch.__version__` to `CONFIGURATION`, read when the module is
imported. Guard it with `importlib.util.find_spec("torch")` so that the fast tier imports the
module without the extra. This is result-neutral and adds nothing to the design. The wider fix,
an optional `torch` key in `provenance()`, would serve S-b and S-c as well. It touches shared
harness code, so it belongs in PR A's scope.

### N1 (nit, plans repo): the plan does not yet carry the adopted reading or the at-target size

**Evidence:**

- `rows/X94/plan.md` section 5, "Common rules" (line 561), still states the two-sided "coverage
  consistent with 0.95" clause and no conservative branch.
- Section 5.1, "Size" (lines 585-587), says R comes from the arm-pooled rule, "about R = 3,200".

The declaration correctly follows the guide, which wins. But the plan, the declaration and the
guide disagree on paper, and S-b and S-c inherit the common rule. The conservative reading was
adopted "for X94 S-a" only.

**Fix:** plan rev 2.5.

- In "Common rules", point to guide/studies.md "Red cells" and state that only S-a declares the
  conservative reading.
- In 5.1 "Size", record the at-target fallback at the pilot dispersion, R = 2,800 and the oracle
  count of 4,800.

### N2 (nit): the paired-rebuild comment overstates one draw's share

**Evidence:** the comment at `tests/unit/test_torch_mlp_learners_design.py:907-909` says draw
933 "carries most of that mean". I recomputed from the committed draws: the missing-law mean of
`se_ic / std_error − 1` is 0.00586, and 0.00435 without draw 933. The draw therefore carries
about 26%. Eighteen draws exceed 5%.

The draw itself is worth one line. Its missingness network predicts π0 = 0.036 where the truth
is at least 0.52, and with ĝ = 0.95 (truth 0.81) that gives a clever covariate of −550 on one
observation. The reported SE (0.0356) is sane because the fluctuation absorbs the point. That is
a fact about the default networks, which the study exists to report. It is not a defect.

**Fix:** reword the comment to "about a quarter of that mean". Optionally add one sentence on
the extreme-weight draw to the `PLUG_IN_DEPARTURES` comment
(`torch_mlp_learners_properties.py:171-174`), which now attributes the whole 0.6% to "the
targeting step".

### N3 (nit): two wording points in the readings

- The docstring of `test_the_designed_readings_at_the_pilot_ratio` (`test:777-778`) says a
  larger count "would only trade candidate for green". At 3,200 the candidate share falls from
  0.166 to 0.039, while green rises from 0.486 to 0.556 and conservative from 0.348 to 0.405.
  Say "would trade the candidate share for green and conservative".
- Add the section-5 sentence on why the pilot is not extended further to the
  `PLUG_IN_DEPARTURES` comment.
- Optional, for information: integrated over the pilot's own uncertainty in the ratio rather
  than at the plug-in, the defect-suspect chance is 0.003 for missing__mlp and 0.062 for
  complete__mlp. For complete__mlp it comes almost wholly from true ratios near 0.96, where the
  anti-conservative side keeps the full band test, as the guide intends. The guide asks for the
  plug-in figure, which the declaration gives. Stating the predictive figure beside it would set
  expectations honestly.

## Runner brief inputs (provisional: valid at the head that lands B1 and S1)

The verdict is "queue after fixes", so these inputs are not yet a brief. They let the row thread
write one as soon as the fixes are pushed.

- **Placement.** Cloud, one runner. The run is Python only and has no R phase. The driver has
  no shard flag, and the job takes about 6.5 h, well under the 24-hour limit. The local queue
  also works if its machine has the `torch` extra.
- **Environment.**
  - Install the `dev` and `torch` extras with the CPU wheel.
  - Check that `python -c "import torch, cleverly; print(torch.__version__, cleverly.__file__)"`
    prints the tree's own `src`.
  - Set `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS`, `MKL_NUM_THREADS`,
    `VECLIB_MAXIMUM_THREADS` and `NUMEXPR_NUM_THREADS` to 1.
  - Use a clean tree, with HEAD equal to its pushed upstream.
- **Driver smoke** (B1, before the brief):

  ```
  python -m tests.canonical.torch_mlp_learners.regenerate --replicates 2 --output /tmp/x94-sa-smoke --jobs 2
  ```

- **Declared run**, one command, which runs the primary and then the properties:

  ```
  python -m tests.canonical.torch_mlp_learners.regenerate --output /tmp/x94-sa-run --jobs $(nproc --all)
  ```

- **Expected cost.**
  - 21.1 CPU-h at the smoke rate: properties 17.8 (mlp 17.6, main terms 0.07, oracle 0.13) and
    primary 3.3. Budget 25 CPU-h.
  - On 4 cores, about 5.3 h of fitting and about 6.5 h to a pushed result.
  - At the first checkpoint, flag the run if it is on track to take more than 8 h, which is 50%
    over the estimate.
- **Outputs.**
  - The scratch `--output` holds the run's files. The driver copies them into
    `tests/canonical/torch_mlp_learners/`: `replicates.parquet`, `summary.csv`,
    `performance-tests.csv`, `equivalence.csv` (empty, no comparator), `properties.csv`,
    `property-replicates.parquet`, `manifest.json` and `run.log`, plus any failure records.
  - The checkpoints stay under `~/.cache/cleverly/runs/torch-mlp-learners/<key>` until the PR
    merges.
- **Relaunch.** Before relaunching, move the untracked files under
  `tests/canonical/torch_mlp_learners/` out of the tree, check that `git status -s` is empty,
  and rerun the same command with a new empty `--output`. `run.log` records what it reused.
- **Reading** (for the row thread, not the runner).
  - Read `oracle_precondition`, then `red_cell_readings` and `primary_reading` in
    `tests/studies/torch_mlp_learners_properties.py`.
  - The declared chances at the plug-ins are 0.49 / 0.17 / 0.35 / < 1e-5 for missing__mlp
    (green / candidate / conservative / defect suspect) and 0.973 / 0.016 / 0.006 / 0.004 for
    complete__mlp.
  - A red gated cell makes the driver exit with an error after it has copied the record. That is
    expected, and the runner still commits and pushes.
