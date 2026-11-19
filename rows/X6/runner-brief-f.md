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

Declared readings (`verdicts.csv`): P1 every estimate within 2e-3 of concrete's; P3 concrete's
standardized bias on the treated risk of cause 1 at t = 1.12 above 0.2 (lower 95% one-sided
bound), cleverly's below 0.2 (upper bound). P2 is reported only. Nothing blocks a merge.

## Commands (repository root, Docker running, network for the image build)

```bash
git fetch origin && git checkout claude/x6-part-f   # or the local worktree
# optional smoke, 2 replicates, about 10 min; does not publish
python -m tests.canonical.continuous_survival_concrete.run_phase --output ~/scratch/concrete-smoke --replicates 2
# the declared run; resumable: rerun the same command after any interruption
python -m tests.canonical.continuous_survival_concrete.run_phase --output ~/scratch/concrete-run \
    --jobs 8 --r-cores 8 --publish
pytest -q tests/unit/test_continuous_survival_concrete.py tests/unit/test_canonical_runner_parity.py tests/unit/test_harness_failures.py
```

`--output` must be outside the repository. The first R step builds `cleverly-concrete:1.0.5`
from `tests/canonical/concrete/Dockerfile`; the build downloads the CRAN archive tarball and
checks SHA-256 `4b7a67357bb0852d70322180f7be9e79a11c99321f73c01f34e720d8661c1416` (obtained
through the proxy on 2026-11-19 from cran.r-project.org and cloud.r-project.org, identical).
If the build fails on that check, stop: do not edit the digest without re-fetching and comparing
against the copy in `cleverly-references\X6\concrete_1.0.5.tar.gz`.

## Budget

- Python side: about 28 s of one core per replicate (all three cells), so about 4 CPU-h.
- R side: concrete's time per fit was not measurable here (no R in the cloud container).
  Estimate 30-60 s per single-model fit (P1, P3) and 60-90 s for P2's 10-fold library, so
  about 20-25 CPU-h. Total about 25-30 CPU-h; on 8 cores about 4 hours wall.
- Before the full run, read `mean_seconds` for `concrete` in the smoke's
  `artifacts/performance.csv` and rescale.

## What to commit

After `--publish`, `tests/canonical/continuous_survival_concrete/` holds `replicates.parquet`,
`parity.csv`, `performance.csv`, `paired.csv`, `verdicts.csv`, `manifest.json`, and
`failures.csv` if any fit failed. Commit exactly those files, then run the pytest line above
(the replay tests stop skipping once `manifest.json` exists; they gate the Dockerfile, runner
and harness hashes and refit draw 0 of each cell). Commit message ends with the two trailer
lines the coordinator gives. Report `verdicts.csv` and the P1 `max_abs_initial_difference`
column of `parity.csv` back to the thread.

## Known points to watch

- concrete 1.0.5 builds every hazard's baseline from the treatment-only Cox model (not the
  selected model's Breslow baseline). P1 mirrors that on the cleverly side
  (`ConcreteCoxHazard`); P2 does not, so concrete may show bias in P2. That is a reading, not a
  failure.
- If P1 fails, look first at `max_abs_initial_difference`: a large initial gap means the hazard
  mirror is off (for example a `survival` version whose `coxph` centres 0/1 columns), not the
  walk.
- The docs (`docs/technical-reference/method-evidence/continuous-time-survival.md`, the X6
  roadmap row (f)) are written after the readings exist, in a follow-up commit with the prose
  procedure; the run itself need not touch them.
