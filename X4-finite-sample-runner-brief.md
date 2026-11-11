# X4-finite-sample runner brief: regenerate `longitudinal-sdr` once

For a Sonnet run-only thread on a cloud machine with about 4 cores. You run one declared study
regeneration, commit what it writes, push, and report. You change nothing else.

## What you run

- Repository: `esbraun/cleverly-tmle`, branch `claude/project-thread-8qp0iz`.
- Declaration commit: `58bba782da98bcdd72b6e8163ddd0eab9023789d` (the branch head when this brief was written). The run must be
  made at exactly this commit.
- Plan: `X4-finite-sample-plan.md` rev 2 in the plans repo (read section 6 if you want context;
  you need nothing from it to run).

## Setup

```bash
# fresh clone, or an existing clone brought to the branch
git clone https://github.com/esbraun/cleverly-tmle.git && cd cleverly-tmle   # or: cd <clone>
git fetch origin claude/project-thread-8qp0iz
git checkout claude/project-thread-8qp0iz
git reset --hard origin/claude/project-thread-8qp0iz   # only if the local branch has no work of yours
uv venv --python 3.13 && uv pip install -e ".[dev,docs]"
source .venv/bin/activate
python -c "import cleverly, pathlib; print(pathlib.Path(cleverly.__file__).resolve())"  # must be under this clone
```

## Run guard (check before you start, and again before any resume)

```bash
git fetch origin claude/project-thread-8qp0iz
test "$(git rev-parse HEAD)" = "58bba782da98bcdd72b6e8163ddd0eab9023789d"
test "$(git rev-parse HEAD)" = "$(git rev-parse origin/claude/project-thread-8qp0iz)"
test -z "$(git status --porcelain --untracked-files=all)"
```

If any check fails, stop and report. Do not run on a dirty tree: the manifest records the git
state, and a dirty run is not a declared run. If the branch head has moved past `58bba782da98bcdd72b6e8163ddd0eab9023789d`, stop
and ask the row thread which commit to run.

## The command

```bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
JOBS=$(nproc --all)
mkdir -p "$HOME/x4-run"
nohup python tests/canonical/longitudinal_sdr/regenerate.py \
    --skip-reference --jobs "$JOBS" \
    --cache "$HOME/x4-run/scratch" --keep-cache \
    > "$HOME/x4-run/regenerate.log" 2>&1 &
echo $! > "$HOME/x4-run/pid"
```

- `--skip-reference` reuses the committed `lmtp` rows. No R and no Docker run. That is the
  declared scope (plan 6.4 and 6.5).
- `--cache` puts the scratch and the per-replicate checkpoints in `$HOME/x4-run/scratch`, and
  `--keep-cache` keeps them after the run for audit. Do not pass `--fresh`.
- Do not pass `--replicates`, `--n`, `--skip-properties` or `--primary-only`. Each makes the run
  not the declared one.
- Library warnings in the log (for example `SparseInfluenceWarning`) are expected. They change
  nothing.

## Keep the session alive while it runs

Never end your turn while the run is going: the session must stay active until the run exits.
Poll in the foreground every few minutes with a sleep-and-check loop (a single tool call that
sleeps a few minutes and then checks), for example:

```bash
for i in $(seq 1 9); do sleep 60; kill -0 "$(cat $HOME/x4-run/pid)" 2>/dev/null || break; done
tail -n 5 "$HOME/x4-run/regenerate.log"; kill -0 "$(cat $HOME/x4-run/pid)" 2>/dev/null && echo RUNNING || echo EXITED
```

Repeat that call until it prints `EXITED`. If your tool refuses foreground sleep, use a
background command with an `until` loop that exits when the process ends, and wait for its
completion notice without ending your turn early. Then read the end of the log for the exit
status.

## Expected cost

About 5.9 CPU-h: the committed property fit sets and the band 5.5 (of which `mtp_up` 3.5 and
the overfitting pair 0.6), the three new fit sets 0.18, and the five primary scenarios 0.21.
On 4 cores with the harness's memory-capped pools that is about 2 h of wall time; allow 3 h.
Memory stays well inside 16 GB.

## If the machine restarts

The Python phase checkpoints each replicate under `$HOME/x4-run/scratch/checkpoints`, and a
rerun with the same resume key fits only the replicates it had not finished. After a restart:

1. Rebuild the venv if it is gone (same commands as Setup), and `source .venv/bin/activate`.
2. Rerun the run guard. The tree must still be clean and at `58bba782da98bcdd72b6e8163ddd0eab9023789d`. If the run had already
   written some files into `tests/canonical/longitudinal_sdr/` before the restart, restore them
   with `git checkout -- tests/canonical/longitudinal_sdr/` and remove new untracked files there
   (`git clean -n` first, then `git clean -f tests/canonical/longitudinal_sdr/`) so the tree is
   clean again.
3. Run the exact same command again with the same `--cache` directory. It prints
   `run scratch: ...` and resumes. If it says another driver holds the lock and no process is
   running, the lock is stale from the restart: report it to the row thread rather than
   deleting the scratch.

If `$HOME` itself was wiped, the checkpoints are gone: rerun the same command from the start.
That is still one declared run; nothing about it changes.

## When it finishes

1. The run must exit 0. A non-zero exit, a traceback or a "refused" line: stop, do not commit,
   and report the last 60 lines of the log to the row thread.
2. Check what changed: `git status --porcelain`. Every changed or new file must be under
   `tests/canonical/longitudinal_sdr/`. Anything elsewhere: stop and report.
3. Check line endings: `git add tests/canonical/longitudinal_sdr/ && git ls-files --eol tests/canonical/longitudinal_sdr/ | grep -v "i/lf\|i/-text"`
   must print nothing for text files (all LF).
4. Commit everything the run wrote in that directory, with a message such as:

   ```
   Regenerate longitudinal-sdr under the X4 re-declaration

   Declared at 58bba782da98bcdd72b6e8163ddd0eab9023789d; run with --skip-reference on <cores> cores, <wall time>.

   Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
   Claude-Session: https://claude.ai/code/session_015s36Cofdm2CMuvpdjPUd58
   ```

5. Push to the same branch: `git push origin claude/project-thread-8qp0iz`. On a network error
   retry after 2, 4, 8 and 16 s. Never force-push, never push to `main`, and do not open a PR.

## What you must not do

- Do not change code, tests, thresholds, margins, seeds, replication counts, laws or
  committed artifacts by hand.
- Do not rerun the study to change a result, and do not run it twice. One run, at `58bba782da98bcdd72b6e8163ddd0eab9023789d`.
- Do not run the test suite to "check" results, and do not edit docs, the red-cell ledger or the
  roadmap. The row thread does all post-run edits.

## Report back to the row thread

Send: the commit SHA you pushed, the wall time and core count, and a summary of verdicts from
`tests/canonical/longitudinal_sdr/properties.csv` and `performance-tests.csv`:

```bash
python - <<'EOF'
import pandas as pd
p = pd.read_csv("tests/canonical/longitudinal_sdr/properties.csv")
v = p[p["role"] != "diagnostic"]
print("cells", len(v), "passed", int(v["property_passed"].astype(bool).sum()))
print(v.loc[~v["property_passed"].astype(bool), ["property", "cell"]].to_string())
new = ["both_correct__n_4800", "P_C__n_4800", "both_correct__n_2000", "P_C__n_2000"]
cols = [c for c in ["property", "cell", "passed", "coverage", "coverage_ci_lower", "se_ratio", "se_ratio_ci_lower", "se_ratio_ci_upper", "bias_equivalent"] if c in p]
print(p.loc[p["cell"].isin(new) | p["property"].eq("weighted_calibration"), cols].to_string())
t = pd.read_csv("tests/canonical/longitudinal_sdr/performance-tests.csv")
s = t[t["implementation"] == "cleverly-sdr"]
print("truth rows", len(s), "passed", int(s["passed"].astype(bool).sum()))
EOF
```

Expected if nothing surprising happens: 61 verdicted cells; `both_correct__n_2000` and
`six_regimens__simultaneous_band` red; the three new gated cells and the weighted controls
green. Report what the files say, whatever it is. Do not interpret or act on a red cell.
