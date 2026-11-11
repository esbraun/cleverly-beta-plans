# X4-finite-sample runner brief: regenerate `longitudinal-sdr` once

For a Sonnet run-only thread on a cloud machine with about 4 cores. You run one declared study
regeneration, commit what it writes, push, and report. You change nothing else.

## What you run

The row thread gives you two values before you start. Fill them in everywhere below.

- `RUN_BRANCH`: the branch the run is made from. The run is expected on the combined branch
  `claude/project-thread-obrtl5`, after it merges the X4 branch `claude/project-thread-8qp0iz`
  (it also re-declares the `six_regimens` band cell of the same study).
- `RUN_COMMIT`: the full SHA of `RUN_BRANCH`'s pushed HEAD at the time of the run. The run must
  be made at exactly this commit.
- The X4 part is `claude/project-thread-8qp0iz` at `X4_COMMIT` (below). `RUN_COMMIT` must
  contain it.

```bash
RUN_BRANCH=claude/project-thread-obrtl5   # as the row thread says
RUN_COMMIT=<full sha from the row thread>
X4_COMMIT=ca0d98fd3159349700b892dfc25ce48d5da389d3
```

Plan: `X4-finite-sample-plan.md` rev 2 in the plans repo (read section 6 if you want context;
you need nothing from it to run).

## Setup

```bash
# fresh clone, or an existing clone brought to the branch
git clone https://github.com/esbraun/cleverly-tmle.git && cd cleverly-tmle   # or: cd <clone>
git fetch origin "$RUN_BRANCH"
git checkout "$RUN_BRANCH"
git reset --hard "origin/$RUN_BRANCH"   # only if the local branch has no work of yours
uv sync --frozen --python 3.13 --extra dev
source .venv/bin/activate
python -c "import cleverly, pathlib; print(pathlib.Path(cleverly.__file__).resolve())"  # must be under this clone
```

`uv sync --frozen` installs exactly the versions in `uv.lock`, which is what the committed rows
were made on and what CI uses. Never use `uv pip install`, which ignores the lock. The docs
extra is not needed for the run.

## Stack check (after Setup, and again after any venv rebuild)

The installed stack must equal the one the committed rows record. Otherwise the committed cells
can move for reasons unrelated to the design, and a resumed run would refuse its own scratch.

```bash
python - <<'PY'
import hashlib, json, platform, sys
import joblib, numpy, pandas, scipy, sklearn
recorded = json.load(open("tests/canonical/longitudinal_sdr/manifest.json"))["generated_with"]["subject"]
installed = {
    "numpy": numpy.__version__, "scipy": scipy.__version__, "pandas": pandas.__version__,
    "scikit_learn": sklearn.__version__, "joblib": joblib.__version__,
    "dependency_lock_sha256": hashlib.sha256(open("uv.lock", "rb").read()).hexdigest(),
}
print("python", platform.python_version(), "recorded", recorded["python"])
print("installed", installed)
bad = {k: (v, recorded[k]) for k, v in installed.items() if v != recorded[k]}
sys.exit(f"STACK MISMATCH (installed, recorded): {bad}" if bad else 0)
PY
```

If it prints `STACK MISMATCH`, stop and report the output to the row thread. Do not run, and do
not try to fix it by installing other versions. A different Python patch release (3.13.x) is not
a stop: report it with the results.

## Run guard (check before you start, and again before any resume)

```bash
git fetch origin "$RUN_BRANCH"
test "$(git rev-parse HEAD)" = "$RUN_COMMIT"
test "$(git rev-parse HEAD)" = "$(git rev-parse "origin/$RUN_BRANCH")"
git merge-base --is-ancestor "$X4_COMMIT" HEAD
test -z "$(git status --porcelain --untracked-files=all)"
```

If any check fails, stop and report. Do not run on a dirty tree: the manifest records the git
state, and a dirty run is not a declared run. If the branch head has moved past `RUN_COMMIT`,
stop and ask the row thread which commit to run.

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
Wait with a background command that exits when the process ends, and wait for its completion
notice without ending your turn early:

```bash
# start this with your tool's background option, then wait for its completion notice
until ! kill -0 "$(cat $HOME/x4-run/pid)" 2>/dev/null; do sleep 30; done; echo EXITED
```

While it waits, check progress every 10 to 15 minutes with
`tail -n 5 "$HOME/x4-run/regenerate.log"`. Only if your tool has no background option, poll in
the foreground instead:

```bash
for i in $(seq 1 9); do sleep 60; kill -0 "$(cat $HOME/x4-run/pid)" 2>/dev/null || break; done
tail -n 5 "$HOME/x4-run/regenerate.log"; kill -0 "$(cat $HOME/x4-run/pid)" 2>/dev/null && echo RUNNING || echo EXITED
```

Then read the end of the log for the exit status.

**Stall rule.** If the log has not grown for 30 minutes while the process is still running
(compare `stat -c %Y "$HOME/x4-run/regenerate.log"` with `date +%s`), stop waiting and report the
last 60 lines of the log and the output of `ps -eo pid,etime,pcpu,rss,args | grep -i python` to
the row thread. Do not kill the run unless the row thread says so. Long quiet stretches inside
one phase are normal (see Expected cost), so keep to the 30-minute limit, not a shorter one.

## Expected cost

About 5.9 CPU-h for the X4 part: the committed property fit sets and the band 5.5 (of which
`mtp_up` 3.5 and the overfitting pair 0.6), the three new fit sets 0.17, and the five primary
scenarios 0.21. `interval_calibration/mtp` alone is about 3.5 CPU-h, so a phase that sits on
`mtp` for an hour or more of wall time is expected. On 4 cores with the harness's memory-capped
pools that is about 2 h of wall time; allow 3 h. The combined branch's band re-declaration can
add to this; the row thread gives the total if it differs. Memory stays well inside 16 GB.

## If the machine restarts

The Python phase checkpoints each replicate under `$HOME/x4-run/scratch/checkpoints`, and a
rerun with the same resume key fits only the replicates it had not finished. After a restart:

1. Rebuild the venv if it is gone with `uv sync --frozen --python 3.13 --extra dev` (never
   `uv pip install`), `source .venv/bin/activate`, and rerun the stack check.
2. Rerun the run guard. The tree must still be clean and at `RUN_COMMIT`. If the run had already
   written some files into `tests/canonical/longitudinal_sdr/` before the restart, restore them
   with `git checkout -- tests/canonical/longitudinal_sdr/` and remove new untracked files there
   (`git clean -n` first, then `git clean -f tests/canonical/longitudinal_sdr/`) so the tree is
   clean again.
3. Run the exact same command again with the same `--cache` directory. It prints
   `run scratch: ...` and resumes. After a restart the host name can change, and the driver
   then refuses with `another driver holds .../_lock`. If `pgrep -f regenerate.py` finds no
   process, the lock is stale: remove `$HOME/x4-run/scratch/_lock` and run the same command
   again. That file is the only thing in the scratch you may touch; never delete or edit
   anything else there. If a `regenerate.py` process is running, leave the lock and report to
   the row thread.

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

   Run at <RUN_COMMIT> (X4 part <X4_COMMIT>); run with --skip-reference on <cores> cores, <wall time>.

   Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
   Claude-Session: https://claude.ai/code/session_015s36Cofdm2CMuvpdjPUd58
   ```

5. Push to the same branch: `git push origin "$RUN_BRANCH"`. On a network error
   retry after 2, 4, 8 and 16 s. Never force-push, never push to `main`, and do not open a PR.

## What you must not do

- Do not change code, tests, thresholds, margins, seeds, replication counts, laws or
  committed artifacts by hand.
- Do not rerun the study to change a result, and do not run it twice. One run, at `RUN_COMMIT`.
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

Expected for the X4 part if nothing surprising happens (the band re-declaration of the
combined branch can change the count and the band's reading; the row thread says what to expect
there): 61 verdicted cells; `both_correct__n_2000` and
`six_regimens__simultaneous_band` red; the three new gated cells and the weighted controls
green. Report what the files say, whatever it is. Do not interpret or act on a red cell.
