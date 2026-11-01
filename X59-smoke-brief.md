# X59 smoke brief (Study queue row 50, local laptop)

Owner thread: "Add R comparators to X39 long-horizon studies" (X59). Results go back to that thread
through the coordinator. This row is the smoke only (plan `X59-plan.md` rev 2.1, section 4.1). The
main comparator run (row B) is queued separately after a design review and Eric's go on the budget.

**Cores and time.** Up to 12 cores (`--jobs 12`), about 25 to 35 CPU-h, about 3 to 4 h wall. Docker
memory: the VM has 24 GB; keep at least 4 GB free for the host. Run it beside nothing else heavy.

## 0. Set up

- Worktree of esbraun/cleverly-tmle at branch `claude/project-thread-70tw4k`, commit `ef037fd4`
  (clean tree), with its own venv: `uv venv --python 3.13 && uv pip install -e ".[dev,docs]"`.
  Check `python -c "import cleverly; print(cleverly.__file__)"` points into the worktree.
- `export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 BUILDX_NO_DEFAULT_ATTESTATIONS=1`
- `export PYTHONPATH=.` (from the worktree root). Docker Desktop running.
- Every step below writes under `runs/x59/` (untracked). Log each step's output to
  `runs/x59/logs/<step>.log` and record its exit code; never pipe a run into `tail` or `head`.

## 1. Pin the lmtp 9996b04 image (the only code edit this row makes)

The Dockerfile `tests/canonical/lmtp_9996b04/Dockerfile` carries two `TODO-at-first-build`
placeholders by design. This is a mechanical pin, authorized by the X59 owner thread:

1. Download `https://cran.r-project.org/src/contrib/Archive/origami/origami_1.0.7.tar.gz` and
   `https://github.com/nt-williams/lmtp/archive/9996b04dcbb3ae0b1ef8862097c36d95e9f2fcf9.tar.gz`
   and take each file's sha256.
2. In the Dockerfile, replace each `TODO-at-first-build-...` token with its sha256, and replace
   the URL `.../archive/9996b04.tar.gz` with the full 40-character commit above. Keep LF bytes.
   Change nothing else. (If origami 1.0.7 is not in the archive, stop and report.)
3. `python -m tests.canonical.x59_smoke declared-sources ltmle categorical sdr ltmle-parity lmtp-parity`
4. `python -m pytest -q tests/unit/test_study_provenance.py tests/unit/test_canonical_line_endings.py`
   must pass. Check `git ls-files --eol` on the Dockerfile and the manifests (LF).
5. Commit only the Dockerfile and the files step 3 rewrote, message
   `Pin the lmtp 9996b04 image archives (X59)`, and push the branch
   (`git push -u origin claude/project-thread-70tw4k`). Record the new commit; every later step
   runs at it (the run guard needs HEAD equal to the pushed upstream).

## 2. Gates and measurements, in this order

Each command prints PASS or FAIL. If step 2a fails, stop and report: the pin fallback is the owner
thread's decision. Otherwise run every step even if an earlier one fails, and report all of them.

| step | command |
| --- | --- |
| 2a G0 | `python -m tests.canonical.x59_smoke g0 --out runs/x59/g0` (builds the images) |
| 2b identity | `python -m tests.canonical.x59_smoke identity ltmle`, then `categorical`, then `sdr` |
| 2c Q bound | `python -m tests.canonical.x59_smoke qbound <s> --out runs/x59/qbound --jobs 12` for `<s>` in `ltmle categorical sdr ltmle-parity lmtp-parity` |
| 2d smoke run | `python -m tests.canonical.x59_smoke run <s> --out runs/x59/<s> --jobs 12`, same five |
| 2e mutations | `python -m tests.canonical.x59_smoke mutations <s> --out runs/x59/<s> --jobs 12`, same five |
| 2f subject mutation | `python -m tests.canonical.x59_smoke subject-mutation <s> --out runs/x59/<s> --jobs 12` for `ltmle ltmle-parity` |
| 2g memory | `python -m tests.canonical.x59_smoke memory <s> --container-mb 20000 --out runs/x59/memory --jobs 12` for `categorical sdr ltmle` |
| 2h timing | `python -m tests.canonical.x59_smoke timing <s> --out runs/x59/timing` for the five |

If a command errors (not FAIL but a traceback or an R error), save the log, skip that step and go
on. Do not edit code, thresholds, seeds or tests, and do not rerun a step to change its result.
Rerun only after an interruption (power, Docker restart), and say so.

## 3. Hand back

1. Zip `runs/x59/` (logs included) and push it to esbraun/cleverly-beta-plans branch `x59-smoke`
   as `_x59/smoke.zip` (`git add -f`). Do not open a PR.
2. Tell the coordinator, for the X59 thread: the pin commit, each step's PASS/FAIL, any errors,
   the memory step's per-worker peak and worker count, and the plans commit of the zip.
3. Mark Study queue row 50 done in TRACKER.md through a plans PR as usual.
