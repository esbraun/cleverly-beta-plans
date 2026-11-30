# Local runner brief: X6 part (f), the `concrete` comparator phase

Branch: `claude/x6-part-f` (local worktree branch `x6-part-f`). Push back to the same branch:
`git push origin HEAD:claude/x6-part-f`. Never force-push.

## What it runs

`tests/studies/continuous_survival_concrete.py` declares three paired cells against R
`concrete` 1.0.5 on the registered `continuous-time-survival` law, 500 draws each at n = 1,000:

| cell | cleverly | concrete |
| --- | --- | --- |
| `p1_parity` | `tilt="factual"`, `cross_fit=False`, `norm="euclidean"`, `tol = 1/(3 sqrt(n) log n)`, IC variance; Cox interactions (both causes), Cox main (censoring), built as concrete builds them; logistic alone for treatment | same models; `SL.glm` |
| `p2_correct` | registered default fit (cross-fitted, default libraries) | Cox treatment/main/interaction library for every hazard; `SL.glm` + `SL.glmnet` |
| `p3_hazard_wrong` | Cox on treatment alone for both causes; default targeting (`cleverly`) and P1 targeting (`cleverly-factual`) | Cox on treatment alone; `SL.glm` |

## Declared readings (`verdicts.csv`, gated) and reported quantities

Every gated reading needs at least **450 of the 500 draws** fitted by both sides
(`MIN_PAIRED`); with fewer it reads `fail` whatever its statistic. The `fits` and
`minimum_fits` columns of `verdicts.csv` show the count.

- **P1a, gated** (`p1_initial_plugins_agree`): the untargeted plug-in in concrete's own form,
  computed on the Python side from the mirrored hazards (`exp(-Lambda)` survival, risk
  accumulated with the survival after the jump, 0/1 columns uncentered), matches concrete's
  g-computation row on every paired draw and target to **1e-5**. The statistic is
  `max_abs_concrete_form_difference` in `parity.csv`.
- **P3, gated**: concrete's standardized bias on the treated risk of cause 1 at t = 1.12 is
  above 0.2 (lower one-sided 95% bound), and cleverly's default fit's is below 0.2 (upper
  bound).
- **P1b, reported only, no bound**: `agreement.csv` gives, over draws where both walks
  converged, the median of each draw's largest |difference|, the shares within 2e-3 and 1e-2,
  and the maximum, for the targeted estimates and for the plug-ins. No 2e-3 claim is made. The
  two walks do not share their numerical forms: concrete uses `exp(-Lambda)` survival where
  cleverly uses the product limit, takes the survival after the jump, weights by an exp-form
  censoring retention, tilts as `dLambda * exp(.)`, only halves its step (no regrowth), and its
  stopping check includes the all-cause survival rows. The design review measured the forms
  alone at up to 5.6e-3, and expects a targeted median near 4e-4 with a tail to 1e-2.
- **P2** and all other rows are reported only.

Nothing blocks a merge.

## Commands (repository root, Docker running, network for the image build)

```bash
git fetch origin && git checkout claude/x6-part-f   # or the local worktree
# 0. bring the branch to main of 2026-11-30 (a fast-forward; the merge passed the phase's 215 unit tests)
git merge --ff-only 9e9f99b9d && git push origin HEAD:claude/x6-part-f
# 1. smoke: 5 replicates, its own scratch directory; does not publish
python -m tests.canonical.continuous_survival_concrete.run_phase --output ~/scratch/concrete-smoke \
    --replicates 5 --jobs 8 --r-cores 8
# 2. the declared run, in a NEW directory; resumable: rerun the same command after any interruption
python -m tests.canonical.continuous_survival_concrete.run_phase --output ~/scratch/concrete-run \
    --jobs 8 --r-cores 8 --publish
pytest -q tests/unit/test_continuous_survival_concrete.py tests/unit/test_canonical_runner_parity.py tests/unit/test_harness_failures.py
```

- `--output` must be outside the repository.
- The first run in a scratch directory writes `run.json` (replicate count, digests of the seeds
  and of the declaration). A rerun with another configuration, or a non-empty directory without
  `run.json`, is refused, so the smoke and the full run need separate directories. Do not
  reuse the smoke directory for the full run.
- Before writing any artifact the driver checks coverage: every declared (implementation, cell,
  replicate) must have rows or a recorded failure, or it stops.
- `--publish` is refused unless `--replicates` is 500.
- The R side runs each cell's draw as its own harness group, so a failure in a P2 fit costs
  only that P2 draw, not the P1 and P3 fits of the same replicate.
- The first R step builds `cleverly-concrete:1.0.5` from `tests/canonical/concrete/Dockerfile`.
  The build downloads the CRAN archive tarball and checks SHA-256
  `4b7a67357bb0852d70322180f7be9e79a11c99321f73c01f34e720d8661c1416` (fetched through the proxy
  on 2026-11-19 from cran.r-project.org and cloud.r-project.org; the two copies are identical).
  If the build fails on that check, stop. Do not edit the digest without re-fetching and
  comparing against the copy in `cleverly-references\X6\concrete_1.0.5.tar.gz`.

## Budget

- **Python side:** about 28 s of one core per replicate (all three cells), so about 4 CPU-h.
- **R side:** this could not be measured here, because the cloud container has no R. The
  previous 20-25 CPU-h figure was too low.
  - concrete never regrows its step, so the factual walks take 26-30+ steps, with tails past 100.
  - Estimate 2-5 minutes per fit, which comes to roughly **40-90 CPU-h** for the 1,500 fits.
  - P2's 10-fold library is the most expensive cell.
  - On 8 cores, that is about 5-11 hours wall.
- **After the smoke:** read `mean_seconds` and `mean_steps` for `concrete` and `cleverly-factual`
  per cell in `~/scratch/concrete-smoke/artifacts/performance.csv`, and report them, in seconds
  and steps per cell, before the full run. Rescale the budget from them.
  - **If the projected R total exceeds about 60 CPU-h, hold and report;** do not start the full
    run. P2 is the cell to shrink.
- The smoke's verdicts read `fail` by construction, because 5 draws is below the 450 minimum.
  That is expected.

## What to commit

After `--publish`, `tests/canonical/continuous_survival_concrete/` holds:

- `replicates.parquet`
- `parity.csv`, `agreement.csv`, `performance.csv`, `paired.csv`, `verdicts.csv`
- `manifest.json`
- `failures.csv`, if any fit failed

Commit exactly those files, then run the pytest line above. The replay tests stop skipping once
`manifest.json` exists. They gate the Dockerfile, runner and harness hashes, rebuild the tables
from the rows, and refit P1 draw 0 at rtol 1e-6.

The commit message ends with the two trailer lines the coordinator gives. Report these back to
the thread:

- `verdicts.csv`
- `agreement.csv`
- the P1 columns `max_abs_concrete_form_difference` and `max_abs_initial_difference` of
  `parity.csv`
- the failure counts per cell

## Known points to watch

- **Baseline construction.** concrete 1.0.5 builds every hazard's baseline from the
  treatment-only Cox model, not from the selected model's Breslow baseline. P1 mirrors that on
  the cleverly side (`ConcreteCoxHazard`); P2 does not, so concrete may show bias in P2. That is
  a reading, not a failure.
- **If P1a fails,** the hazard mirror or the time alignment is off. For example, a `survival`
  version whose `coxph` centres 0/1 columns would do it. A failure of P1a is not a walk
  difference, so investigate before reporting anything about P1b.
- **`browser()`.** The `browser()` call at `doTmleUpdate.R:106` is unreachable: `getIC` stops on
  an NA first. That stop is recorded as a failure of that draw.
- **Docs.** `docs/technical-reference/method-evidence/continuous-time-survival.md` and the X6
  roadmap row (f) are written after the readings exist, in a follow-up commit that follows the
  prose procedure. The run itself need not touch them.
