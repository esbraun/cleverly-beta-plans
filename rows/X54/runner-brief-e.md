# X54 PR E runner brief: `few-cluster-adaptive-learners` (S-h), declared run

Row X54 part (h). The design review is `rows/X54/design-review-e.md`. Its confirmation (9a4a2ec)
and re-confirmation (9976a16, verdict "confirm") cover the declaration at `516cf0be`. The
declared readings are in `rows/X54/postpilot-e.md` and in the docstrings of
`tests/canonical/few_cluster_adaptive_learners/regenerate.py`.

This brief is mechanical. Do not change code, thresholds, seeds, tests or artifacts, and do not
rerun the study to change a result. Report every result, green or red, to the row thread
"Add few-cluster intervals for TMLE".

## Size and where it runs

The projected cost is about 279 CPU-h, against the 270 the plan declared. On the local 16-core
queue that is about 17.5 h wall. On a 4-core cloud runner it is about 70 h wall, carried across
restarts by the driver's checkpoints. The heaviest keys run first, so early progress
under-states the rate. The run goes back to the row thread when the measured per-fit time,
projected over the run, would take the total above 405 CPU-h.

## Local queue (2026-11-18)

This run goes on the local 16-core queue. A first cloud attempt on 2026-11-15 ran for 36 minutes
and was stopped. Its checkpoints were lost with that container, so start from scratch. Use the
queue's usual checkout, run guard (HEAD equal to the pushed upstream) and environment, and pass
`--jobs 16` or the machine's core count. The keep-alive section below applies only to a cloud
runner. Expect about 17.5 h wall. Send the row thread a one-line progress note every 3 to 4
hours, and a full report at the end.

## Checkout

- Repo `esbraun/cleverly-tmle`, branch `claude/x54-part-e`, declaration commit `516cf0be`.
  HEAD must equal the pushed upstream. If the branch has moved on, use its current HEAD only
  when the row thread has said so.
- Build a venv with `uv venv --python 3.13 && uv pip install -e ".[dev]"`. Check that
  `cleverly.__file__` points into the checkout. `git status -s` must be empty before the run.

## Environment and command

Run `nproc --all` and use its value for `--jobs`. From the repo root:

```text
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
    .venv/bin/python -m tests.canonical.few_cluster_adaptive_learners.regenerate --output <out> --jobs <nproc>
```

On the first launch `<out>` must not exist or must be empty. A declared run accepts only
`--output`, `--jobs` and `--fresh`. Run it in the background and redirect its output to a log
(`> <log> 2>&1; echo "exit $?" >> <log>`).

## Keep the session alive (cloud)

A cloud runner machine restarts when its session sits idle, and the restart kills background
jobs. Keep the session active for the whole run: run a foreground `sleep 240`, then check the
log, and repeat. Never end the turn mid-run. Check the exit status line, not only the tail.
After every 3 to 4 hours of wall time, send the row thread one line with the progress and the
projected total.

## Stops and relaunch

- If the machine restarts or the run dies, relaunch the same command with the same `--output`
  and without `--fresh`. The driver reuses its checkpoints, and `run.log` records what it
  reused. First move out of the tree any untracked files the run wrote under `tests/canonical/`.
- If the run fails with an error (not a red verdict), stop and report the traceback to the row
  thread. Do not retry with changed settings.

## Commit and report

After a clean exit, commit exactly the files the run wrote into the tree: the artifacts under
`tests/canonical/few_cluster_adaptive_learners/` and any generated pages it rewrites. Use the
message `X54: run few-cluster-adaptive-learners (declared run)` with the trailers the session
gives you, and push to `claude/x54-part-e`. If `git push` fails server-side ("commit_refs"), use
the GitHub `push_files` tool. Do not open a PR.

Report to the row thread:
- the start commit and the artifact commit;
- the wall time and CPU-h;
- the failed and lost replications;
- the verdict lines the run prints: the passed and failed cells, and each red row with its
  reading (shared, parametric row fails G1/G2, or default-library limit).

## Relaunch after the 405 CPU-h stop (2026-11-23)

On 2026-11-23 the queue stopped the run cleanly at `516cf0be`, on the 405 CPU-h projection rule.
By then it had finished all 1,200 primaries and 6,474 property keys, the heavy stacked and
cross-fitted keys first, in about 96 CPU-h (about 53 CPU-s per key). The checkpoints are under
`...\cleverly\runs\few-cluster-adaptive-learners\e2e1e6dc7ca9`.

Decision (row thread): raise the cap. Leave the design unchanged.

- The projection miss is a cost per fit, not a statistical finding. The declared R = 4,000 is
  sized by the predictive pass and by the 0.007 half-width of the paired GLM difference, and
  neither depends on CPU time.
- No fit has failed, and nothing in the readings so far is in question.
- The likely cause is the machine. CPU seconds on 16 hyperthreaded jobs on the local machine run
  about 1.8 times the 4-core cloud pilot's. Wall time is what the queue pays.
- The cheaper fixes are design changes, and they save little. Halving the reported-only
  in-sample cells would save about 35 CPU-h at the measured rate. Any such change needs a design
  review and costs usage during the pause.

Relaunch the same command, at the same commit, with a new `--output`. The driver resumes from the
checkpoints, and `run.log` must show the reuse. Do not use `--fresh`. Keep the queue's place and
priority: behind the fix runs, ahead of the lowest-priority X6 bootstrap.

- New stop: return to the row thread if the measured projection of the whole run, the 96 CPU-h
  already spent included, passes **700 CPU-h**. The present estimate is about 500 CPU-h, which is
  the pilot's 279 at 1.8 times, or about 26 h more wall on 16 jobs.
- The per-fit 1.5 times rule no longer applies on this machine. The total cap replaces it.
- Every 3 to 4 hours, send one line: keys done by class (heavy and cheap), CPU-h, and the
  projected total. The cheap keys' rate is not yet measured, so the first line after the heavy
  keys finish settles the estimate.
- Everything else in this brief stands: commit, push, the report, and no changes to code, seeds
  or thresholds.
