# Brief: declared runs of the two continuous-survival bootstrap records (local, idle priority), v2

This replaces `runner-brief-bootstrap-full.md` (thread "Shorten long study runs", 2026-11-21).
Two changes only: start from the cleverly-tmle `main` commit that merged the bit-for-bit
bootstrap speedup (PR named below), and the budgets below. The records, seeds, cells and
readings are unchanged (`study-shortening.md`).

Kind: **two declared runs**, local only, at the **lowest priority**: behind every other local job
(Fix runners, Fix-9, and R comparators included), as the owner decided on 2026-11-19. Pause or
yield whenever other local work needs the cores; the drivers checkpoint every fit.

| record | driver | fits | CPU-h (pilot's median seconds) |
| --- | --- | --- | --- |
| `continuous-survival-bootstrap` (gated) | `python -m tests.canonical.continuous_survival_bootstrap.regenerate` | 3,200 x 501 | about 470 |
| `continuous-survival-bootstrap-cross-fitted` (reported) | `python -m tests.canonical.continuous_survival_bootstrap_cross_fitted.regenerate` | 1,000 x 501 | about 445 |

Run the in-sample record first. On 16 cores, about 1.2 days for it and 1.2 days for the
cross-fitted one, if nothing else runs.

## Where and how to run

1. Start from `main` at the merge commit of esbraun/cleverly-tmle **#746** (the bit-for-bit
   replicate speedup; the thread "Shorten long study runs" fills in the SHA when it merges) or later. The declaration is
   #744 (a8e83edd); any
   later main is fine if `pilot_refusals()` of both regeneration scripts still returns `[]`). Create a branch `claude/x6-bootstrap-runs` at that commit and push it, so `HEAD` equals its
   upstream (the run guard refuses otherwise). Keep the tree clean; edit nothing during the run.
2. Import `cleverly` from this tree (`pip install -e .` in the run's environment, or
   `PYTHONPATH=<tree>/src;<tree>` on Windows). The driver checks this and refuses otherwise.
3. Set every thread variable to 1 and run each driver into its own empty scratch directory outside
   the repository:

   ```bash
   OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
   VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
   python -m tests.canonical.continuous_survival_bootstrap.regenerate \
       --output <empty scratch dir> --jobs N
   ```

   Only `--output`, `--jobs` and `--fresh` are accepted. A run resumes from its checkpoints when
   restarted with a new empty `--output` and the same `HEAD`. `--jobs` may change between restarts.
4. No container and no R: neither record has a comparator.

## Outcomes

- **Pass.** The driver copies the artifacts into `tests/canonical/continuous_survival_bootstrap/`
  (or `..._cross_fitted/`). Commit only those files and push to `claude/x6-bootstrap-runs`.
- **The in-sample record stops on a gate.** The driver still copies the artifacts and the
  manifest, then exits with the gate table. Commit the copied files anyway, push, and report the
  table. Do not rerun, re-draw or change anything. The X6 thread reads the red rows against
  `paired-wald.csv` as declared.
- **A crash or a refusal before any fit.** Report it with the message; change nothing.

The cross-fitted record is `reporting`: it never stops on a reading.

## Report to the X6 thread

The commit, wall time, cores, fits lost per record, and the scratch and checkpoint paths (keep them
until the registration PR merges). Open no PR; the X6 thread registers the records.
