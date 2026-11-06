# Runner brief: learned-rule-ep study (P1 PR-c)

Plan rev 2.7: the calibration cells fit n = 16,000 at R = 7,200 each, and each calibration draw
also fits the limit-rule paired fit. The size pilot reads the `non_exceptional` SE ratio at 0.997
there, so the run can decide the `T49` rows.

## Setup
- Repo `esbraun/cleverly-tmle`, branch `claude/p1-prc`, head `d7874b62`
  (`d7874b624ed45ab08055ff74c7e23cc52d902b68`).
- **Dedicated clean checkout (R3).** Clone or `git worktree add` a fresh checkout of
  `claude/p1-prc` that tracks `origin/claude/p1-prc` and that no other agent touches. Do not run
  in `/home/user/cleverly-tmle-prc` or any shared worktree: a review script that rewrites `src/`
  on disk made an earlier smoke learn "treat nobody" while still exiting 0. The declared-run guard
  needs a clean tree with `HEAD` equal to its upstream.
- Before step 1 and after step 2, record `git rev-parse HEAD`, `git status --short` (must be
  empty), and a hash of `src/`:
  `find src -type f -name '*.py' | sort | xargs sha256sum | sha256sum`. They must match.
- Rule L7 of `tests/canonical/learned_rule_run.py` pins Python 3.13.7, numpy 2.4.6, scipy 1.18.0,
  pandas 3.0.5, scikit-learn 1.9.0, joblib 1.5.3, and the driver refuses any other runtime.
  Provision that stack in its own venv; this box's venv (3.13.18, numpy 2.5.4, scipy 1.18.1,
  pandas 3.1.1, scikit-learn 1.9.1) is refused.
- Export all five thread variables (R1):
  `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1`.
  Do not run the full suite.

## 1. Smoke (budget 2: if it fails twice, stop and report)
```
python -u -m tests.canonical.learned_rule_ep.regenerate --replicates 4 --jobs 4 --allow-failures --output <scratch outside repo> --property-harness-check 2
```
About 100 s of wall time on 3 to 4 jobs. Pass criteria (all must hold; R2):
- exit 0; every property cell prints rule agreement True and 0 solver warnings;
- no `__declared` or `__n1000` row has truth 0.512179 (the never-treat value; expected only on
  `exceptional__n2000`);
- every `optimal_known_g__declared` estimate lies within 4 SE of 0.577115;
- every `misspecified_limit` truth is above about 0.55;
- calibration rows carry finite `limit_estimate`, `limit_std_error`, `limit_truth`.

## 2. Declared run
```
python -u -m tests.canonical.learned_rule_ep.regenerate --jobs 4 --output <empty dir outside repo>
```
No other flags. About 114 CPU-h: about 29 h on 4 vCPU, about 7 h on 16 (prefer 16). One run.
Memory: about 240 MB per worker (R4).

- On a crash, re-run with a new empty `--output`; it resumes from the kept checkpoints.
- Do not re-run, re-size or edit any declaration, count, law, margin or seed.

**Expected reds the runner must not "fix" (R5).** Under a correct method:
- the primary phase's coverage floor is red with probability about 23% (assurance 0.77): reads
  as the finite-sample rule-learner deficit when the n = 16,000 cells are green;
- some gated n = 16,000 cell is red with probability about 16% (unpaired reading) or 6% (pooled
  limit-rule reading). The likely ones are `misspecified_limit` or the optimal cell above the SE
  band (compare its limit-rule fit's SE ratio, `limit_std_error` mean over the SD of
  `limit_estimate - limit_truth`), or `misspecified_limit` coverage.

For every red cell, quote the matching red-cell reading from `regenerate.py`'s docstring
verbatim, with the numbers it reads. If no reading matches, stop and report.

## 3. Commit
Only what the driver copies into `tests/canonical/learned_rule_ep/`. Do not open a PR.

## 4. Report
Commit hash, wall time, the before/after HEAD and `src/` hashes, verdict lines, red rows verbatim
with their readings, each calibration cell's limit-rule SE ratio, failure counts, and the
exceptional cell's `reading`.
