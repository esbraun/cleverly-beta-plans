# X164-F5 runner brief: regenerate `parametric-gformula` (the shared-target fit sets)

**Why.** Under `g_bounds="auto"` the `LTMLE` arm of `shared_g1` and `shared_g2` withholds
inference (`truncated_cumulative_plugin`). At `634a64bb` each withheld draw was a recorded failure.
Commit `7223401a` makes three changes, and all three need new artifacts:

- It accepts the withheld status on the `LTMLE` arm only, and labels every row in a new
  `inference` column. NICE and `IPSI` stay strict.
- It gives each `shared_target` `LTMLE` cell a withheld count and a coverage over the shown rows
  alone, in `properties.csv` and on the evidence page.
- It adds `test_the_committed_rows_label_their_inference`. That test skips while the committed
  manifest records the old run (`b778e4dd`). Once the manifest records any other commit, it runs
  by itself and pins the withheld counts.

The committed artifacts still describe the old run, so the study must be regenerated.

**Placement.** Cloud, one runner. The figures assume `nproc --all` = 4 at one thread per process.

| stage | work | core-h | wall on 4 cores |
| --- | --- | --- | --- |
| primary | 5 scenarios, 1,000 replicates each | about 0.5 | about 10 min |
| properties | 27 fit sets, 41,800 keys | about 15 | about 3.7 h |
| total | | about 15.6 (`BUDGET_HOURS` = 3.9 h at 4 workers) | about 3.9 h |

**No targeted rerun exists.** The regeneration driver has no fit-set filter, and no tool merges
two refitted fit sets into the committed artifacts. Also, 449 `src/` commits separate the
committed run (`b778e4dd`) from this commit. So the whole study runs.

**What must come out.** Only these may change, and only in these ways:

- The two `shared_g2` `LTMLE` cells, `target_g2_contrast__ltmle` and
  `target_g2_treat_all__ltmle`, may move in any column of any file. Their bound changed at
  n = 8,000.
- Two kinds of column are new:
  - `inference` in `property-replicates.parquet`;
  - `withheld_replicates`, `shown_replicates`, `shown_coverage`, `shown_coverage_ci_lower` and
    `shown_coverage_ci_upper` in `properties.csv`.
- The manifest records the new commit.

Everything else must be identical, value for value, including the three `shared_g1` `LTMLE`
cells, every NICE row of `shared_g2`, the primary phase and every other fit set. At n = 2,000 the
`shared_g1` bound is the same 0.01 as before, so those numbers must be identical too.

The exact values to expect come from a local refit of both fit sets at this commit.

- Withheld rows per cell:

  | cell | withheld | shown |
  | --- | --- | --- |
  | `target_g1_contrast__ltmle` | 18 | 1,174 |
  | `target_g1_rule__ltmle` | 0 | 1,192 |
  | `target_g1_treat_all__ltmle` | 0 | 1,192 |
  | `target_g2_contrast__ltmle` | 950 | 250 |
  | `target_g2_treat_all__ltmle` | 255 | 945 |

- Failures in `property-failures.csv`:

  | fit set | failures |
  | --- | --- |
  | `shared_g1` | 8 |
  | `paired_g1` | 2 |
  | `shared_g2` | 0 |
  | everything else | 0 |
  | total | 10 |

**Stop rule.** If anything else moves, stop. That includes a value outside the allowed cells, a
dropped or extra column, a changed key set, a different withheld or failure count, an evidence-page
line outside the five `shared_target` `LTMLE` rows, or a change to `red-cells.md`. Do not commit
the results, do not rerun, and do not edit anything. Report the output of section B and leave the
scratch in place.

**Branch and commit.** Branch `claude/x164-f5-pgf`, commit
`7223401ad31aba64ed4065e24f03aa6a59bf58e0`. The run's resume key records HEAD, whether the tree is
clean, and the library versions. Run detached at that commit on a clean tree. Write `--output` and
`--cache` outside the tree, so the tree stays clean from launch to finish.

**Checkpoints and results** go to `claude/x164-f5-pgf`. Push them from a second worktree, never
from the running tree. Never push to `claude/x164-f5`, because another runner reads it. Never write
into `/mnt/project-files`.

`Scratch: /root/pgfruns, /root/pgfruns-push`

## 0. Setup (first launch)

Every block in this brief starts with its own `cd`, so you can run any block alone.

```bash
cd /root
[ -d /root/cleverly-tmle ] || git clone https://github.com/esbraun/cleverly-tmle.git /root/cleverly-tmle
cd /root/cleverly-tmle
git fetch origin claude/x164-f5-pgf
git checkout --detach 7223401ad31aba64ed4065e24f03aa6a59bf58e0
git status --porcelain            # must print nothing
uv venv --python 3.13 .venv
uv pip install -q --python .venv/bin/python -e ".[dev]"
# pin the five libraries the committed manifest records (cleverly-tmle issue #1120 rules out
# scikit-learn 1.10)
uv pip install -q --python .venv/bin/python \
  'numpy==2.5.3' 'scipy==1.18.1' 'pandas==3.0.5' 'scikit-learn==1.9.1' 'joblib==1.6.0'
.venv/bin/python -c 'import numpy, scipy, pandas, sklearn, joblib
got = (numpy.__version__, scipy.__version__, pandas.__version__, sklearn.__version__, joblib.__version__)
assert got == ("2.5.3", "1.18.1", "3.0.5", "1.9.1", "1.6.0"), got
print("versions ok", got)'
git status --porcelain            # still nothing (.venv is ignored)
mkdir -p /root/pgfruns
uv pip freeze --python .venv/bin/python --exclude-editable > /root/pgfruns/freeze.txt
.venv/bin/python -V > /root/pgfruns/python-version.txt
cat > /root/pgfruns/env.sh <<'ENV'
PY=/root/cleverly-tmle/.venv/bin/python
HEAD_SHA=7223401ad31aba64ed4065e24f03aa6a59bf58e0
export PYTHONPATH=src:.
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
J=$(nproc --all)                  # the job count of every command below
BRANCH=claude/x164-f5-pgf
ENV
. /root/pgfruns/env.sh
git fetch -q origin $BRANCH
git worktree add -B pgf-push /root/pgfruns-push origin/$BRANCH
```

If the pin step cannot resolve (an index without one of the versions), stop and report it. Do not
run on other versions.

**Checkpoint push** (`CKPT`). It tars the scratch into one file on the branch, together with the
freeze and the Python version. GNU tar exits 1 when a file changed while it read it, which is
harmless. Any other failure, a failed pull or a failed push makes the whole command fail:

```bash
CKPT='cd /root/pgfruns-push && mkdir -p runs/parametric-gformula \
  && cp /root/pgfruns/freeze.txt /root/pgfruns/python-version.txt runs/parametric-gformula/ \
  && { tar --warning=no-file-changed -C /root/pgfruns -czf runs/parametric-gformula/scratch.tar.gz scratch; [ $? -le 1 ]; } \
  && git add -f runs && { git diff --cached --quiet || git commit -qm "X164-F5 pgf runs: checkpoint"; } \
  && git pull -q --rebase origin claude/x164-f5-pgf \
  && git push -q origin HEAD:claude/x164-f5-pgf'
```

Define `CKPT` in the same shell as the wait call, or paste it into each call. Run it once by hand
right after the launch in section A, so the freeze is on the branch before the first wait.

If `git push` fails server-side ("commit_refs"), push through the REST git data API
(guide/environment.md, "Cloud sessions").

**Waiting.** Launch the run in the background with `nohup`. Then make one check at a time:

```bash
cd /root/cleverly-tmle
python /home/user/cleverly-beta-plans/tools/wait_run.py --pid $(cat /root/pgfruns/run.pid) \
  --log /root/pgfruns/run.stdout.log --done-file /root/pgfruns/run.done \
  --progress-cmd "find /root/pgfruns/scratch/checkpoints -name '*.pkl.gz' | wc -l" \
  --checkpoint-cmd "$CKPT" --checkpoint-every 6 --max-minutes 8
```

- Run it with the Bash tool's `timeout: 600000`. The checkpoint starts at minute 6, which leaves
  2 minutes for the push, and the call returns at minute 8, which leaves 2 minutes under the
  600000 ms cap. Exit 0 means still running, so call it again at once.
- Exit 10 means finished. Exit 11 means stopped, so read the log tail and relaunch (section C).
  Exit 12 means the checkpoint push failed, so run `$CKPT` by hand and fix it.
- Each checkpoint is a tarball of roughly 20 MB. About 40 versions will stay in the branch history
  (several hundred MB) after the results commit deletes the file. That is expected. Do not rewrite
  the history.
- **Never end your turn while the run is going.** Cloud runners restart when idle, and a restart
  kills background jobs. After a restart, resume from the checkpoints (section C). Do not start
  over.

## A. The run

```bash
. /root/pgfruns/env.sh && cd /root/cleverly-tmle
git status --porcelain            # empty
git rev-parse HEAD                # 7223401ad31aba64ed4065e24f03aa6a59bf58e0
nohup sh -c "$PY -m tests.canonical.parametric_gformula_study.regenerate --jobs $J \
  --cache /root/pgfruns/scratch --output /root/pgfruns/out --keep-cache \
  && touch /root/pgfruns/run.done" > /root/pgfruns/run.stdout.log 2>&1 &
echo $! > /root/pgfruns/run.pid
```

- The log prints `run scratch: /root/pgfruns/scratch`, then one progress line per fit set
  (`properties/<fit set>`). At the end the checkpoint count reaches about 47,000: the primary
  replicates plus the 41,800 property keys.
- `shared_g1` and `shared_g2` must finish with no `DataError` from the `ltmle` arm except the GLM
  separations (8 in `shared_g1`, none in `shared_g2`). A stop that names `StatusMismatch` is a
  finding. Report it, and do not relaunch.
- At the end the run writes `summary.csv`, `properties.csv`, `equivalence.csv`,
  `performance-tests.csv`, `property-failures.csv`, `property-failure-accounting.csv`,
  `property-failure-witnesses.parquet`, `replicates.parquet`, `property-replicates.parquet` (or
  its parts) and `manifest.json` into `/root/pgfruns/out`.
- After it finishes, run `$CKPT` by hand once more.

## B. Check, then publish

### B1. Install the new artifacts in the push worktree

```bash
. /root/pgfruns/env.sh && cd /root/pgfruns-push
git pull -q origin $BRANCH
git status --porcelain            # empty
D=tests/canonical/parametric_gformula_study
# a row file may come back whole or in numbered parts, so drop the old ones first
git rm -q --ignore-unmatch "$D/*replicates*.parquet" "$D/property-failure-witnesses*.parquet"
cp /root/pgfruns/out/* $D/
$PY -m tests.studies.evidence.document --slug parametric-gformula
git status --short
```

The status may list only the files in `$D` that the run wrote (the nine artifacts, or their parts,
and `manifest.json`) and `docs/technical-reference/method-evidence/parametric-gformula.md`. It
must not list `red-cells.md` or any other page. Anything else means stop (stop rule).

### B2. The full comparison

Write the comparison script once:

```bash
mkdir -p /root/pgfruns/tools && cat > /root/pgfruns/tools/compare.py <<'PYEOF'
"""X164-F5 pgf: compare a regenerated study folder with the committed one.

Usage: $PY compare.py OLD_DIR NEW_DIR NEW_HEAD [--no-manifest]
Exit 0 only when nothing moved beyond the allowance.
"""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from tests.studies import canonical_parametric_gformula as study
from tests.studies import parametric_gformula_properties as P
from tests.studies.evidence.manifest import read_rows

old_dir, new_dir, head = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
check_manifest = "--no-manifest" not in sys.argv
G2 = {"target_g2_contrast__ltmle", "target_g2_treat_all__ltmle"}
WITHHELD = {
    "target_g1_contrast__ltmle": 18,
    "target_g1_rule__ltmle": 0,
    "target_g1_treat_all__ltmle": 0,
    "target_g2_contrast__ltmle": 950,
    "target_g2_treat_all__ltmle": 255,
}
W = set(P.WITHHELD_COLUMNS)
PINS = {"numpy": "2.5.3", "scipy": "1.18.1", "pandas": "3.0.5",
        "scikit_learn": "1.9.1", "joblib": "1.6.0"}
problems: list[str] = []

# name -> (key, the new columns allowed)
FILES = {
    "summary.csv": (["implementation", "scenario", "estimand"], set()),
    "performance-tests.csv": (["implementation", "scenario", "estimand"], set()),
    "equivalence.csv": (["scenario", "estimand", "subject", "reference"], set()),
    "properties.csv": (["property", "cell"], W),
    "property-failures.csv": (["implementation", "group_id", "attempt"], set()),
    "property-failure-accounting.csv": (["property", "cell"], set()),
    "replicates.parquet": (["implementation", "scenario", "replicate", "estimand"], set()),
    "property-replicates.parquet": (["property", "cell", "replicate"], {"inference"}),
    "property-failure-witnesses.parquet": (["property", "cell", "replicate", "statistic"], set()),
}


def read(folder: Path, name: str) -> pd.DataFrame:
    return pd.read_csv(folder / name) if name.endswith(".csv") else read_rows(folder / name)


def differs(a: pd.Series, b: pd.Series) -> pd.Series:
    """True where two aligned columns differ: exact, NaN equal to NaN, any dtype."""
    a, b = a.astype(object), b.astype(object)
    both_missing = a.isna() & b.isna()
    one_missing = a.isna() ^ b.isna()
    unequal = pd.Series([bool(x != y) for x, y in zip(a.fillna(0), b.fillna(0))], index=a.index)
    return one_missing | (unequal & ~both_missing)


new_frames: dict[str, pd.DataFrame] = {}
for name, (key, allowed) in FILES.items():
    old, new = read(old_dir, name), read(new_dir, name)
    new_frames[name] = new
    added, dropped = set(new.columns) - set(old.columns), set(old.columns) - set(new.columns)
    if dropped or added != allowed:
        problems.append(f"{name}: columns added {sorted(added)} (allowed {sorted(allowed)}), dropped {sorted(dropped)}")
    keyed = set(key) <= set(old.columns) & set(new.columns) and not (
        old.duplicated(key).any() or new.duplicated(key).any())
    if keyed:
        old, new = old.set_index(key).sort_index(), new.set_index(key).sort_index()
        if not old.index.equals(new.index):
            problems.append(f"{name}: keys differ: {len(old.index.difference(new.index))} only old, "
                            f"{len(new.index.difference(old.index))} only new")
            continue
    elif len(old) != len(new):
        problems.append(f"{name}: {len(old)} rows before, {len(new)} after (positional)")
        continue
    else:
        new.index = old.index
    frame = old.reset_index() if keyed else old
    free = ((frame["property"] == "shared_target") & frame["cell"].isin(G2)).to_numpy() \
        if {"property", "cell"} <= set(frame.columns) else np.zeros(len(frame), dtype=bool)
    moved = {}
    for column in old.columns.intersection(new.columns):
        d = differs(old[column], new[column]).to_numpy() & ~free
        if d.any():
            moved[column] = int(d.sum())
    if moved:
        problems.append(f"{name}: moved outside the two G2 LTMLE cells: {moved}")
    print(f"{name}: {len(new)} rows compared, {'keyed by ' + str(key) if keyed else 'positional'}")

rows = new_frames["property-replicates.parquet"]
if "inference" in rows:
    if rows["inference"].isna().any():
        problems.append("rows without an inference status")
    ltmle = (rows["property"] == "shared_target") & rows["cell"].str.endswith("__ltmle")
    if set(rows.loc[~ltmle, "inference"]) != {study.INFERENTIAL}:
        problems.append(f"non-LTMLE statuses: {sorted(set(rows.loc[~ltmle, 'inference']))}")
    counts = rows.loc[ltmle & (rows["inference"] == study.WITHHELD)].groupby("cell").size()
    got = {cell: int(counts.get(cell, 0)) for cell in WITHHELD}
    if got != WITHHELD or set(counts.index) - set(WITHHELD):
        problems.append(f"withheld rows {dict(counts)} != {WITHHELD}")
    print(rows.loc[ltmle].groupby(["cell", "inference"]).size().to_string())

summary = new_frames["properties.csv"].set_index(["property", "cell"])
if W <= set(summary.columns):
    for cell, count in WITHHELD.items():
        row = summary.loc[("shared_target", cell)]
        if row["withheld_replicates"] != count or row["shown_replicates"] != row["replicates"] - count:
            problems.append(f"properties.csv {cell}: withheld {row['withheld_replicates']}, "
                            f"shown {row['shown_replicates']}, replicates {row['replicates']}")
    others = summary.drop(index=[("shared_target", cell) for cell in WITHHELD])
    if others[list(W)].notna().any().any():
        problems.append("properties.csv: withheld columns filled outside the LTMLE cells")
    print(summary.loc["shared_target"].loc[list(WITHHELD), ["replicates", "coverage", *P.WITHHELD_COLUMNS]].to_string())

per_set = new_frames["property-failures.csv"]["group_id"].str.split("/").str[1].value_counts()
print("failures per fit set:", {k: int(v) for k, v in per_set.items()})
if dict(per_set) != {"shared_g1": 8, "paired_g1": 2}:
    problems.append(f"failures per fit set {dict(per_set)} != shared_g1 8, paired_g1 2, shared_g2 0")

if check_manifest:
    subject = json.loads((new_dir / "manifest.json").read_text())["generated_with"]["subject"]
    if subject["cleverly_commit"] != head or subject["cleverly_worktree_clean"] is not True:
        problems.append(f"manifest commit {subject['cleverly_commit']} clean {subject['cleverly_worktree_clean']}, expected {head} clean")
    off = {k: subject.get(k) for k, v in PINS.items() if subject.get(k) != v}
    if off:
        problems.append(f"manifest versions off the pins: {off}")

print()
print("\n".join(f"PROBLEM: {p}" for p in problems) or "OK: only the allowed cells and columns moved")
sys.exit(1 if problems else 0)
PYEOF
```

The script compares every CSV and every parquet file of the study with the committed one. The
committed files come from `HEAD` through `git archive`.

- **Keys.** Rows are keyed by (property, cell, replicate), (property, cell), (implementation,
  scenario, estimand), (implementation, group_id, attempt) or the witness key. A file whose key is
  not unique is compared by position.
- **Exact comparison.** Every value is compared exactly in every column: numbers, `passed` and the
  other booleans, and text. A missing value equals only another missing value, so a change from NaN
  to a number, or back, counts as a move.
- **Columns.** It checks the column sets.
- **Counts.** It checks the withheld counts and the failure counts.
- **Manifest.** It checks the manifest's commit, its clean flag and the five pinned versions.
- **Result.** It prints `OK` and exits 0 only if nothing moved beyond the allowance.

It was tested with deliberate mutations, and it caught each one: a change of 1e-15 in a
`shared_g1` `LTMLE` estimate, a flipped `covered` in a `shared_g2` NICE row, a NaN `slope` that
became a number, and a flipped `passed`. It did not flag the allowed `shared_g2` `LTMLE` move.

Run it:

```bash
. /root/pgfruns/env.sh && cd /root/pgfruns-push
D=tests/canonical/parametric_gformula_study
rm -rf /root/pgfruns/old && mkdir -p /root/pgfruns/old
git archive HEAD $D | tar -x -C /root/pgfruns/old --strip-components=3
$PY /root/pgfruns/tools/compare.py /root/pgfruns/old $D $HEAD_SHA; echo "compare exit $?"
```

Then check the evidence page. Only the five `shared_target` `LTMLE` rows may change:

```bash
cd /root/pgfruns-push
git diff -U0 docs/technical-reference/method-evidence/parametric-gformula.md \
  | grep '^[-+]' | grep -v '^[-+][-+]' \
  | grep -v '^[-+]| `shared_target` | `target_g[12]_[a-z_]*__ltmle` |' ; echo "stray lines above: none if empty"
```

A nonzero `compare exit` or any stray line means stop.

### B3. Tests

```bash
. /root/pgfruns/env.sh && cd /root/pgfruns-push
$PY -m pytest -q -n auto tests/unit -k "parametric-gformula or parametric_gformula" -m "not slow"
$PY -m pytest -q tests/unit/test_parametric_gformula_design.py -k committed_rows -rs
```

- The first command must pass with no failure. It covers the design tests, `test_method_evidence`,
  `test_interval_audit` (the screen row `parametric-gformula,neutral,14,0`),
  `test_study_provenance`, `test_manifest_configuration`, `test_canonical_line_endings` and
  `test_documentation_links`.
- The second command must report `1 passed`, not `skipped`. A skip means the manifest still
  records `b778e4dd`, which means the new artifacts were not installed. A failure means a withheld
  count or a column differs. Either one means stop.

### B4. Commit the results

Run this only if B2 and B3 are clean. It removes the checkpoint tarball in the same commit. Use
`git add -f`, so that no ignore rule can drop a `.gz` or `.parquet` file. Name the files, so that a
`__pycache__` folder is never added:

```bash
. /root/pgfruns/env.sh && cd /root/pgfruns-push
D=tests/canonical/parametric_gformula_study
git rm -rq --cached runs && rm -rf runs
git add -u $D
git add -f $D/manifest.json $D/*.csv $D/*.parquet \
  docs/technical-reference/method-evidence/parametric-gformula.md
git status --short                # only $D artifacts and the evidence page; no __pycache__, no runs/
git commit -qm "parametric-gformula: regenerate at 7223401a (withheld LTMLE baseline accepted and counted)"
git pull -q --rebase origin $BRANCH && git push -q origin HEAD:$BRANCH
git rev-parse HEAD
```

Do not edit any prose. The row updates the prose afterwards (see "After the rerun").

## C. Relaunch after a stop or a restart

1. On a new machine, restore the environment from the freeze, not from the setup commands.
   Install from the freeze, so that the resume key matches the first launch exactly:

   ```bash
   cd /root
   [ -d /root/cleverly-tmle ] || git clone https://github.com/esbraun/cleverly-tmle.git /root/cleverly-tmle
   cd /root/cleverly-tmle
   git fetch origin claude/x164-f5-pgf
   git checkout --detach 7223401ad31aba64ed4065e24f03aa6a59bf58e0
   git status --porcelain                      # empty
   [ -d /root/pgfruns-push ] || git worktree add -B pgf-push /root/pgfruns-push origin/claude/x164-f5-pgf
   git -C /root/pgfruns-push pull -q origin claude/x164-f5-pgf
   R=/root/pgfruns-push/runs/parametric-gformula
   rm -rf .venv && uv venv --python "$(cut -d' ' -f2 $R/python-version.txt)" .venv
   uv pip install -q --python .venv/bin/python -r $R/freeze.txt
   uv pip install -q --python .venv/bin/python --no-deps -e .
   mkdir -p /root/pgfruns
   uv pip freeze --python .venv/bin/python --exclude-editable | diff - $R/freeze.txt && echo "freeze matches"
   .venv/bin/python -V | diff - $R/python-version.txt && echo "python matches"
   tar -C /root/pgfruns -xzf $R/scratch.tar.gz
   cp $R/freeze.txt $R/python-version.txt /root/pgfruns/
   ```

   Both diffs must be empty. If either is not, stop and report. Then recreate `env.sh` from the
   heredoc in section 0. On the same machine, after a stop, skip this step.
2. Delete the stale `run.pid`, `run.done` and `run.stdout.log`. Keep `/root/pgfruns/scratch`.
3. Check that `git status --porcelain` is empty in `/root/cleverly-tmle`.
4. Rerun the **same** command of section A. The log must say that it reuses the checkpointed
   replicates ("reusing N checkpointed replicates") or the cached Python phase.
5. A refusal that names "another resume key" means the commit, the tree's state or a library
   version differs from the first launch. Never pass `--fresh`. Stop and report.

## Report (one message to the X164 thread, at finish or at a stop)

- the commit (`7223401a`), the head of `claude/x164-f5-pgf` after the results commit (or the last
  checkpoint commit on a stop), `nproc --all`, the Python version and the five library versions;
- wall time and core-h;
- the whole output of `compare.py`, including the withheld table, the shown coverages and the
  failures per fit set, and the output of the evidence-page check;
- the new `target_g1_treat_all__nice` SE ratio and R (expected unchanged: 1.0022, R = 1,192), and
  every red cell in `summary.csv` or `properties.csv`;
- the two pytest results, with the second one's `passed` line;
- on a stop: which rule fired, the log tail, and anything this brief did not foresee, quoted from
  the log.

## After the rerun (the row's checklist, not the runner's)

- Write the withheld counts (18 of 1,192 for `target_g1_contrast__ltmle`, 950 and 255 of 1,200 for
  the two `shared_g2` cells) and the shown coverages into the study README and the evidence prose.
  The table carries them already; the prose does not.
- Confirm that the prose's figures still hold: 10 failures in all, 8 of them in `shared_g1`, and
  the witness `shared_target/target_g1_treat_all__nice` at SE ratio 1.0022, R = 1,192. They must
  come back unchanged. If one moved, the stop rule should already have fired.
- Do not merge `claude/x164-f5-pgf` without the results commit. Until it lands, the descriptions
  and the evidence page describe columns that the committed artifacts do not carry.

## Prohibitions

- No change to code, thresholds, seeds, replicate counts, cells or arms.
- No `--fresh`, `--replicates`, `--reuse-subject`, `--skip-properties` or any other flag beyond
  those shown. No rerun to change a result. A red cell is reported as it is.
- No library version other than the pins, and no `pip install` after the freeze is taken.
- No commit or push to `claude/x164-f5`. Nothing in `/mnt/project-files`. No checkpoint written
  into the running tree.

## D. Last step

After the X164 thread confirms it has the results:

```bash
cd /root
rm -rf /root/pgfruns
git -C /root/cleverly-tmle worktree remove --force /root/pgfruns-push
```
