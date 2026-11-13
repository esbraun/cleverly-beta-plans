# Fix-8 runner brief: option-ratio-trim rerun at its new seed (Part E, second run)

PRIORITY: fix study.

Follow `rows/Fix-8/runner-brief.md` for the rules, the environment, the keepalive, the steps before
and after a study, resume and the report, with these differences:

- Why: `option-ratio-trim` was declared with the same `SEED`/`RESAMPLING_SEED` as
  `option-treatment-adjustment` (20267641/20267642), so all their named streams collided. Commit
  `fb7b598` gives it 20267661/20267662. The committed artifacts in
  `tests/canonical/option_ratio_trim/` still record the old seed; this run replaces them. You do
  not judge or change anything about that; you run the declared study once.
- Declaration commit: `fb7b598` on `claude/project-thread-vd8dst` (or a later commit on that
  branch that only adds registration or results files from the row thread; the run guard needs a
  clean tree with HEAD equal to its pushed upstream). Confirm `git log --oneline -1` shows it, and
  confirm `grep -n "^SEED\|^RESAMPLING_SEED" tests/studies/canonical_option_ratio_trim.py` prints
  `20267661` and `20267662`.
- Set `PYTHONPATH=.` (repo root) as well as the thread variables; `regenerate.py` imports `tests`:
  `export PYTHONPATH=. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1`
  and `J=$(nproc --all)`.
- Keepalive as in the main brief: start the study in the background with output redirected to a
  log outside the repo, then poll in the foreground (each check under 10 minutes) until it exits.
  Never end your turn while it runs.
- Before the run: `git status -s` prints nothing, `git rev-parse HEAD` equals
  `git rev-parse origin/claude/project-thread-vd8dst`, and `OUT=$(mktemp -d /tmp/fix8-option-ratio-trim-XXXX)`
  is a new empty directory outside the repo.
- One study:

| study | command | budget (4 vCPU) |
| --- | --- | --- |
| `option-ratio-trim` | `.venv/bin/python tests/canonical/option_ratio_trim/regenerate.py --output $OUT --jobs $J > /tmp/fix8-option-ratio-trim.log 2>&1 &` | under 1 CPU-h (about 0.2 CPU-h of fits; under an hour wall with the harness) |

  No comparator, no container, no R. A declared run refuses `--cache` and `--replicates`; do not
  pass them. Do not pass `--fresh` either: the new seed changes the run key, so nothing from the
  first run is reused.
- After the run: check the exit status (nonzero: stop and report the last 50 log lines; no retry
  with changes). The run overwrites the committed files in `tests/canonical/option_ratio_trim/`
  (`replicates.parquet`, `summary.csv`, `equivalence.csv`, `performance-tests.csv`,
  `properties.csv`, `property-replicates.parquet`, `manifest.json`, `run.log`). The harness
  itself removes failure records it does not write, so commit exactly what the run leaves; do not
  delete or edit anything by hand. `git status -s` should list only files under
  `tests/canonical/option_ratio_trim/`, with `manifest.json` showing `"seed": 20267661`. Check line
  endings are LF. Commit as `Run the option-ratio-trim study at fb7b598` with the harness
  trailers, then `git pull --rebase origin claude/project-thread-vd8dst && git push origin claude/project-thread-vd8dst`
  (server-side "commit_refs" failure: push the files with the GitHub `push_files` tool).
- Tests afterwards:
  `.venv/bin/python -m pytest -q tests/unit/test_option_ratio_trim_design.py` (its
  `gating_findings` test reads the committed tables over the 8 gated cells), and
  `.venv/bin/python -m pytest -q -n auto tests/unit/test_method_evidence.py -k "ratio-trim or ratio_trim"`.
  Before the run the second command fails one test,
  `TestArtifacts::test_the_manifest_hashes_every_published_result[option-ratio-trim]`
  (`assert 20267641 == 20267661`); after the run it must pass. Report every failure verbatim; do
  not act on it.
- Resume: as in the main brief (checkpoints under `~/.cache/cleverly/runs/option-ratio-trim/`,
  rerun the same command with a new empty `--output` from the same commit and clean tree; move
  untracked primary artifacts out of `tests/canonical/option_ratio_trim/` and restore the
  committed ones with `git checkout -- tests/canonical/option_ratio_trim/` before a relaunch, so
  `git status -s` is empty; confirm the log reuses the cached phase).
- Report: commit SHA of the results, wall time, exit status, the design-test result with the
  `gating_findings` lines if any, and the `test_method_evidence.py` result. Do not interpret red
  cells; the row thread reads them.
