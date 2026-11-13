# Runner brief: one combined `longitudinal-sdr` regeneration (band-finite-sample + X4-finite-sample)

For a Sonnet run-only thread on a cloud machine with about 4 cores. You run one smoke and one
declared study regeneration, check a replay witness, commit what the run writes, push, and report
to the band-finite-sample thread (cmsg_01SGEzGjUnRawkmyRzYxJfL9U7s9FBHmjdbd7DZtZZUUvu). You change
nothing else. Declarations: `band-finite-sample-declaration.md` (plans branch
`claude/project-thread-obrtl5`) and the X4-finite-sample declaration (plans branch
`claude/project-thread-8qp0iz`). This brief reuses the X4 brief's setup, stack check, keep-alive
and restart rules.

```bash
RUN_BRANCH=claude/project-thread-obrtl5
RUN_COMMIT=baf5a290af99e567bcade0e3dbfa5443954d7af8
X4_COMMIT=ca0d98fd3159349700b892dfc25ce48d5da389d3
BASELINE=3fa0ff10   # the committed artifacts both declarations start from
```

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

If it prints `STACK MISMATCH`, stop and report the output to the band-finite-sample thread. Do not run, and do
not try to fix it by installing other versions. A different Python patch release (3.13.x) is not
a stop: report it with the results.

## Run guard (before the smoke, before the run, and before any resume)

```bash
git fetch origin "$RUN_BRANCH"
test "$(git rev-parse HEAD)" = "$RUN_COMMIT"
test "$(git rev-parse HEAD)" = "$(git rev-parse "origin/$RUN_BRANCH")"
git merge-base --is-ancestor "$X4_COMMIT" HEAD
test -z "$(git status --porcelain --untracked-files=all)"
```

If any check fails, stop and report.

## Smoke: the band cell on its own stream (commit nothing)

Run it in ONE process exactly as below. The smoke stream is set on the module; worker processes
and `regenerate.py` would not see it and would draw the declared stream, which must stay unseen
until the declared run. Write it to `/tmp/band_smoke.py` and run
`OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONPATH=. python /tmp/band_smoke.py`:

```python
import time, warnings
import pandas as pd
from tests.studies import longitudinal_sdr_properties as p
from tests.studies.evidence import property_failures as pf
from tests.studies.evidence.properties import REPLICATE_COLUMNS
from cleverly.exceptions import ParameterSpaceWarning

p.BAND_STREAM = "six_regimens/band-finite-sample-smoke"   # never the declared stream
R = 20
rows, seconds, spaced = [], [], 0
for r in range(R):
    start = time.time()
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        rows += p._band_rows((r, R), p._draw_band((r, R)))
    spaced += sum(issubclass(w.category, ParameterSpaceWarning) for w in caught)
    seconds.append(time.time() - start)
new = pd.DataFrame(rows)[list(REPLICATE_COLUMNS)]
print(sorted(new["cell"].unique()))
assert new["cell"].nunique() == 6 and len(new) == 6 * R
old = pd.read_parquet("tests/canonical/longitudinal_sdr/property-replicates.parquet")
# Stand-ins for the X4 cells the committed rows lack (summary plumbing only; never registered).
stand = []
for pattern in ("both_correct", "P_C"):
    rows_ = old.loc[old["cell"] == f"{pattern}__n_2000"].assign(cell=f"{pattern}__n_4800", n=4800)
    stand.append(rows_)
for role in ("correctly_specified", "noise_control", "shrunken_se_control"):
    rows_ = old.loc[old["cell"] == f"selection_weighted__{role}"]
    stand.append(rows_.assign(cell=f"selection_weighted_n2400__{role}", n=2400))
merged = pd.concat([old.loc[old["property"] != "simultaneous_coverage"], *stand, new],
                   ignore_index=True)
summary = p.summarize_properties(merged)
joint = summary.loc[summary["property"] == "simultaneous_coverage"]
print(joint[["cell", "role", "coverage", "coverage_ci_lower", "coverage_ci_upper",
             "coverage_gain_ci_lower", "passed"]].to_string())
diff = pf.differential(summary, pf.module_context(p.STUDY, merged, summary, {}, p), module=p)
assert diff.empty, diff
refused = int(new.loc[new["cell"].str.endswith("refused_band"), "covered"].sum())
print("refused", refused, "ParameterSpaceWarning", spaced,
      "seconds/replicate mean", round(sum(seconds) / R, 3), "max", round(max(seconds), 3))
```

The X4 cells are not in the committed rows yet, so the smoke copies their `n = 2,000` rows in as
stand-ins only to exercise the summary; nothing from the smoke is registered. On this branch it
takes about 1 to 2 minutes. Paste the output in your report. It must list six cells, and the
asserts must hold. If any assertion
fails, stop and report; do not start the declared run. Then check that the tree is still clean
(`git status --porcelain` prints nothing).

## The command

```bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
JOBS=$(nproc --all)
mkdir -p "$HOME/sdr-run"
nohup python tests/canonical/longitudinal_sdr/regenerate.py \
    --skip-reference --jobs "$JOBS" \
    --cache "$HOME/sdr-run/scratch" --keep-cache \
    > "$HOME/sdr-run/regenerate.log" 2>&1 &
echo $! > "$HOME/sdr-run/pid"
```

- `--skip-reference` reuses the committed `lmtp` rows; no R, no Docker.
- Do not pass `--fresh`, `--replicates`, `--n`, `--skip-properties` or `--primary-only`.
- Library warnings in the log are expected.
- A fit that raises stops the run (for example a band estimand under a constant-node status).
  Paste the traceback and stop; do not rerun or skip.

## Keep the session alive while it runs

Never end your turn while the run is going: the session must stay active until the run exits.
Wait with a background command that exits when the process ends, and wait for its completion
notice without ending your turn early:

```bash
# start this with your tool's background option, then wait for its completion notice
until ! kill -0 "$(cat $HOME/sdr-run/pid)" 2>/dev/null; do sleep 30; done; echo EXITED
```

While it waits, check progress every 10 to 15 minutes with
`tail -n 5 "$HOME/sdr-run/regenerate.log"`. Only if your tool has no background option, poll in
the foreground instead:

```bash
for i in $(seq 1 9); do sleep 60; kill -0 "$(cat $HOME/sdr-run/pid)" 2>/dev/null || break; done
tail -n 5 "$HOME/sdr-run/regenerate.log"; kill -0 "$(cat $HOME/sdr-run/pid)" 2>/dev/null && echo RUNNING || echo EXITED
```

Then read the end of the log for the exit status.

**Stall rule.** If the log has not grown for 30 minutes while the process is still running
(compare `stat -c %Y "$HOME/sdr-run/regenerate.log"` with `date +%s`), stop waiting and report the
last 60 lines of the log and the output of `ps -eo pid,etime,pcpu,rss,args | grep -i python` to
the band-finite-sample thread. Do not kill the run unless the band-finite-sample thread says so. Long quiet stretches inside
one phase are normal (see Expected cost), so keep to the 30-minute limit, not a shorter one.

## Expected cost

About 5.9 CPU-h for the X4 part (of which `interval_calibration/mtp` about 3.5, so an hour or more
on `mtp` is normal) plus about 1.6 to 2.1 CPU-h for the band cell (13,600 fits at about 0.45 s).
On 4 cores, about 2.5 h of wall time; allow 4 h. Memory stays well inside 16 GB.

## If the machine restarts

The Python phase checkpoints each replicate under `$HOME/sdr-run/scratch/checkpoints`, and a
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
   process, the lock is stale: remove `$HOME/sdr-run/scratch/_lock` and run the same command
   again. That file is the only thing in the scratch you may touch; never delete or edit
   anything else there. If a `regenerate.py` process is running, leave the lock and report to
   the band-finite-sample thread.

If `$HOME` itself was wiped, the checkpoints are gone: rerun the same command from the start.
That is still one declared run; nothing about it changes.

## When it finishes

1. The run must exit 0. A non-zero exit, a traceback or a "refused" line: stop, do not commit, and
   report the last 60 lines of the log.
2. `git status --porcelain`: every changed or new file must be under
   `tests/canonical/longitudinal_sdr/`. Anything elsewhere: stop and report.
3. **Replay witness.** Write these two lines to `/tmp/changed.txt` (the baseline cells the band
   re-declaration re-draws; cells new to the study are detected and skipped):

   ```
   simultaneous_coverage/six_regimens__simultaneous_band
   simultaneous_coverage/six_regimens__pointwise_joint_control
   ```

   Save the script below as `/tmp/replay_witness.py` and run
   `PYTHONPATH=. python /tmp/replay_witness.py "$BASELINE" /tmp/changed.txt`. It must exit 0. If
   it exits 1, stop, commit nothing, and report its output.

```python
"""Replay witness of the combined longitudinal-sdr rerun (declaration: 1e-9 absolute).

Usage: PYTHONPATH=. python replay_witness.py <baseline-commit> <changed cells file>

The changed-cells file lists one ``property/cell`` per line: the baseline cells a declaration
re-draws. Cells absent from the baseline are new and are skipped. Every other property row, and
every replicate row, must match the baseline.
"""

import io
import subprocess
import sys

import numpy as np
import pandas as pd

BASE, CHANGED = sys.argv[1], sys.argv[2]
DIRECTORY = "tests/canonical/longitudinal_sdr"
TOLERANCE = 1e-9
changed = {line.strip() for line in open(CHANGED) if line.strip()}


def baseline(name: str) -> pd.DataFrame:
    raw = subprocess.run(
        ["git", "show", f"{BASE}:{DIRECTORY}/{name}"], check=True, capture_output=True
    ).stdout
    return pd.read_parquet(io.BytesIO(raw))


def compare(name: str, keys: list[str], keep=None) -> bool:
    old, new = baseline(name), pd.read_parquet(f"{DIRECTORY}/{name}")
    if keep is not None:
        old, new = old.loc[keep(old)], new.loc[keep(new)]
    old = old.sort_values(keys, ignore_index=True)
    new = new.sort_values(keys, ignore_index=True)
    ok = len(old) == len(new) and old[keys].equals(new[keys])
    worst = 0.0
    for column in old.columns:
        if column in keys:
            continue
        a, b = old[column], new[column]
        if pd.api.types.is_numeric_dtype(a) and pd.api.types.is_numeric_dtype(b):
            both = a.isna() & b.isna()
            difference = (a.astype(float) - b.astype(float)).abs().where(~both, 0.0)
            column_worst = float(np.nanmax(difference.to_numpy())) if len(difference) else 0.0
            if difference.isna().any():
                column_worst = float("inf")
            worst = max(worst, column_worst)
            if column in {"covered", "rejected"} and not (a.fillna(-1) == b.fillna(-1)).all():
                ok = False
        elif not a.astype(str).equals(b.astype(str)):
            ok = False
            print(f"{name}: column {column} differs")
    ok = ok and worst <= TOLERANCE
    print(f"{name}: rows {len(old)} vs {len(new)}, worst numeric difference {worst:.3g}, ok={ok}")
    return ok


_old = baseline("property-replicates.parquet")
present = set(_old["property"].astype(str) + "/" + _old["cell"].astype(str))
_new = pd.read_parquet(f"{DIRECTORY}/property-replicates.parquet")
added = sorted(set(_new["property"].astype(str) + "/" + _new["cell"].astype(str)) - present)
print("new cells, skipped:", added)


def unchanged(frame: pd.DataFrame) -> pd.Series:
    names = frame["property"].astype(str) + "/" + frame["cell"].astype(str)
    return names.isin(present) & ~names.isin(changed)


results = [
    compare("replicates.parquet", ["implementation", "scenario", "replicate", "n", "estimand"]),
    compare("property-replicates.parquet", ["property", "cell", "replicate"], keep=unchanged),
]
sys.exit(0 if all(results) else 1)
```

4. Line endings: `git add tests/canonical/longitudinal_sdr/ && git ls-files --eol tests/canonical/longitudinal_sdr/ | grep -v "i/lf\|i/-text"`
   must print nothing.
5. Commit everything the run wrote in that directory, with a message like:

   ```
   Regenerate longitudinal-sdr under the band-finite-sample and X4 re-declarations

   Run at <RUN_COMMIT> (X4 part <X4_COMMIT>); --skip-reference on <cores> cores, <wall time>.
   ```

   ending with the attribution trailers your session uses.
6. Push: `git push origin "$RUN_BRANCH"`, retrying after 2, 4, 8 and 16 s on a network error. If
   the push fails server-side ("commit_refs"), use the GitHub push_files tool. Never force-push,
   never push to `main`, open no PR.

## What you must not do

- Do not change code, tests, thresholds, margins, seeds, replication counts, laws or
  committed artifacts by hand.
- Do not rerun the study to change a result, and do not run it twice. One run, at `RUN_COMMIT`.
- Do not run the test suite to "check" results, and do not edit docs, the red-cell ledger or the
  roadmap. The band-finite-sample thread does all post-run edits.

## Report back

Send the pushed SHA, wall time and core count, the smoke output, the witness output, and the output
of this (save as `/tmp/report.py`, run with `python /tmp/report.py`):

```python
import pandas as pd
p = pd.read_csv("tests/canonical/longitudinal_sdr/properties.csv")
v = p[p["role"] != "diagnostic"]
print("cells", len(v), "passed", int(v["property_passed"].astype(bool).sum()))
print(v.loc[~v["property_passed"].astype(bool), ["property", "cell"]].to_string())
cols = [c for c in ["property", "cell", "role", "passed", "coverage", "coverage_ci_lower",
                    "coverage_ci_upper", "coverage_gain_ci_lower", "coverage_gain_ci_upper",
                    "se_ratio", "se_ratio_ci_lower", "se_ratio_ci_upper", "bias_equivalent"] if c in p]
new = ["both_correct__n_4800", "P_C__n_4800", "both_correct__n_2000", "P_C__n_2000"]
families = ["weighted_calibration", "simultaneous_coverage"]
print(p.loc[p["cell"].isin(new) | p["property"].isin(families), cols].to_string())
t = pd.read_csv("tests/canonical/longitudinal_sdr/performance-tests.csv")
s = t[t["implementation"] == "cleverly-sdr"]
print("truth rows", len(s), "passed", int(s["passed"].astype(bool).sum()))
```

Report what the files say, whatever it is. Do not interpret or act on a red cell.
