# X79 runner brief (run-only thread, Sonnet medium)

Owner thread: "Repeat-stability control rows" (cmsg_01SGEzGjUnRawkmyRzYxJfL9TKjnNPyMAoYCdPQtbbELuV).
Report back there with message_thread when done or blocked. Do not edit code, docs or tests.
Pre-run design review passed (X79-impl-review.md).

## Setup (cloud container, 4 vCPU, 15 GB)

    cd /home/claude/cleverly-tmle   # clone of esbraun/cleverly-tmle
    git fetch origin claude/project-thread-2pccj4
    git checkout claude/project-thread-2pccj4 && git reset --hard origin/claude/project-thread-2pccj4
    git log -1 --format=%H          # must be b545a579... (or a later commit the owner names)
    uv venv --python 3.13 && uv pip install -e ".[dev,docs]"   # if .venv is missing
    export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
    export LOCALAPPDATA=/home/claude/x79-runs PYTHONPATH=/home/claude/cleverly-tmle

The tree must stay clean and HEAD must equal its upstream for every step. Make NO commit
between steps 2 and 6 (the checkpoint scratch is keyed by the commit). Run every long step as a
tracked background Bash task with output redirected to a log under /home/claude/x79-runs/logs
and check its exit code (never pipe into tail/head). Arm a ~35-minute send_later keepalive while
a step runs. Do not write to /mnt/project-files (full).

## Steps

1. Point study (~20 min):
   `.venv/bin/python -m tests.canonical.repeated_crossfit.regenerate --jobs 4 --output /home/claude/x79-runs/point-out`
   The declared run copies artifacts, manifest.json and run.log into tests/canonical/repeated_crossfit/.
2. `.venv/bin/python -m tests.canonical.longitudinal_repeated_crossfit.inherit`
   Record the source sha256 it prints.
3. `.venv/bin/python -m tests.canonical.longitudinal_repeated_crossfit.part --part stability_i --jobs 4`  (~2.5 h)
4. `.venv/bin/python -m tests.canonical.longitudinal_repeated_crossfit.part --part stability_d --jobs 4`  (~6 min)
5. `.venv/bin/python -m tests.canonical.longitudinal_repeated_crossfit.regenerate --jobs 4 --output /home/claude/x79-runs/long-out`  (~45 min; primary phase)
6. `.venv/bin/python -m tests.canonical.longitudinal_repeated_crossfit.inherit --check fb4461a8`
   Must print `matches fb4461a8 outside ('repeat_stability',)`.
7. Point drift check (save output to /home/claude/x79-runs/logs/point-drift.txt):

```python
import pandas as pd, numpy as np, subprocess, io
old = pd.read_csv(io.StringIO(subprocess.check_output(["git","show","fb4461a8:tests/canonical/repeated_crossfit/properties.csv"]).decode()), float_precision="round_trip")
new = pd.read_csv("tests/canonical/repeated_crossfit/properties.csv", float_precision="round_trip")
old["cell"] = old["cell"].replace({"one_repeat_control": "one_repeat"})
old.loc[old["cell"] == "one_repeat", "role"] = "positive"
new = new[new["cell"] != "second_draw_control"]
key = ["property", "cell"]
m = old.merge(new, on=key, suffixes=("_o", "_n"))
assert len(m) == len(old) == len(new), (len(m), len(old), len(new))
worst = 0.0
for c in [c for c in old.columns if c not in key]:
    a, b = m[c + "_o"], m[c + "_n"]
    if c == "property_passed" and False: pass
    if pd.api.types.is_float_dtype(a) and pd.api.types.is_float_dtype(b):
        both = a.notna() & b.notna()
        assert (a.isna() == b.isna()).all(), c
        d = float(np.max(np.abs(a[both] - b[both]))) if both.any() else 0.0
        worst = max(worst, d); print(c, d)
    else:
        same = (a.astype(str) == b.astype(str))
        bad = m.loc[~same, key + [c + "_o", c + "_n"]]
        print(c, "mismatches:", len(bad)); print(bad.to_string()) if len(bad) else None
print("max float difference", worst, "OK" if worst <= 1e-9 else "DEFECT SUSPECT > 1e-9")
```
   Note: `property_passed` of the stability positive rows may legitimately differ only if the new
   control fails; report any mismatch rather than judging it.
8. Check line endings: `git ls-files --eol tests/canonical/repeated_crossfit tests/canonical/longitudinal_repeated_crossfit` (no crlf).
9. Commit the two studies' artifact changes only (tests/canonical/repeated_crossfit/*,
   tests/canonical/longitudinal_repeated_crossfit/*), message "X79: rerun repeat_stability in
   both repeated cross-fitting studies", ending with the two trailer lines the owner uses:
   Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>
   Claude-Session: https://claude.ai/code/session_017GZGiHMeP6WVmb3XzEUFQy
   Then `git push -u origin claude/project-thread-2pccj4`.

## Report to the owner thread

Artifact commit; each step's exit code and wall time; the inherit source sha256; the
`--check` output; the point drift output (max float difference, any discrete mismatch); the
repeat_stability rows of both properties.csv files (cell, role, spread_ratio, ci_lower,
ci_upper, passed, property_passed); scratch and checkpoint paths. On any failure or red
repeat_stability row: stop, do not rerun or edit anything, and report the error text.
