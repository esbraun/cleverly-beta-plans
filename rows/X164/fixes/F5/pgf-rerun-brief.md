# X164-F5 runner brief: regenerate `parametric-gformula` (the shared-target fit sets)

**Why.** Under `g_bounds="auto"` the `LTMLE` arm of `shared_g1` and `shared_g2` withholds
inference (`truncated_cumulative_plugin`). At `634a64bb` each withheld draw was a recorded
failure (T1 on 18 of 1,192, T2 on 950 of 1,200). Commit `8fd5e82c` accepts the withheld status on
the `LTMLE` arm only, labels each row in a new `inference` column, and keeps NICE and `IPSI`
strict. The committed artifacts still describe the old run, so the study must be regenerated.

**Placement.** Cloud, one runner. The figures assume `nproc --all` = 4 at one thread per process.

| stage | work | core-h | wall on 4 cores |
| --- | --- | --- | --- |
| primary | 5 scenarios, 1,000 replicates each | about 0.5 | about 10 min |
| properties | 27 fit sets, 41,800 keys | about 15 | about 3.7 h |
| total | | about 15.6 (`BUDGET_HOURS` = 3.9 h at 4 workers) | about 3.9 h |

**No targeted rerun exists.** The regeneration driver has no fit-set filter, and none of the
study's helper scripts merges two refitted fit sets into the committed artifacts. The smallest
correct rerun with existing tooling is therefore the whole study. Only `shared_g1` and
`shared_g2` should move. The section B check shows whether anything else moved. A targeted module
would cost about 701 s, but it does not exist yet, and writing one is the row's job, not yours.

**Branch and commit.** Branch `claude/x164-f5-pgf`, commit
`8fd5e82c0769b4bb826246d2b5b454dbf87adf78`. The run's resume key records HEAD and whether the tree
is clean. Run detached at that commit on a clean tree, and write `--output` and `--cache` outside
the tree, so the tree stays clean from launch to finish.

**Checkpoints and results** go to `claude/x164-f5-pgf`. Push them from a second worktree, never
from the running tree. Never push to `claude/x164-f5`, because another runner reads it. Never write
into `/mnt/project-files`.

`Scratch: /root/pgfruns, /root/pgfruns-push`

## 0. Setup (and again after any restart)

```bash
git clone <cleverly-tmle remote> /root/cleverly-tmle   # or reuse the session's clone
cd /root/cleverly-tmle
git fetch origin claude/x164-f5-pgf && git checkout --detach 8fd5e82c0769b4bb826246d2b5b454dbf87adf78
git status --porcelain            # must print nothing
# environment as README.md says (a .venv with the dev extra); then pin scikit-learn to exactly
# 1.9.1, the version the committed manifest records (cleverly-tmle issue #1120 rules out 1.10)
.venv/bin/python -m pip install -q 'scikit-learn==1.9.1' \
  || uv pip install -q --python .venv/bin/python 'scikit-learn==1.9.1'
.venv/bin/python -c 'import sklearn; assert sklearn.__version__ == "1.9.1", sklearn.__version__'
mkdir -p /root/pgfruns
cat > /root/pgfruns/env.sh <<'EOF'
PY=/root/cleverly-tmle/.venv/bin/python
PUSHED_HEAD=8fd5e82c0769b4bb826246d2b5b454dbf87adf78
export PYTHONPATH=src:.
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
J=$(nproc --all)                  # the job count of every command below
BRANCH=claude/x164-f5-pgf
EOF
. /root/pgfruns/env.sh
git fetch -q origin $BRANCH
git worktree add -B pgf-push /root/pgfruns-push origin/$BRANCH
```

Every section below starts with `. /root/pgfruns/env.sh` and `cd /root/cleverly-tmle`.

The committed manifest records python 3.13, numpy 2.5.3, scipy 1.18.1, pandas 3.0.5,
scikit-learn 1.9.1 and joblib 1.6.0. Record the versions you ran in your report:
`$PY -c "import numpy, scipy, sklearn, pandas, joblib; print(numpy.__version__, scipy.__version__, sklearn.__version__, pandas.__version__, joblib.__version__)"`.

**Checkpoint push** (`CKPT`). It tars the scratch into one file on the branch. GNU tar exits 1 when
a file changed while it read it, which is harmless. Any other failure, a failed pull or a failed
push makes the whole command fail:

```bash
CKPT='cd /root/pgfruns-push && mkdir -p runs/parametric-gformula \
  && { tar --warning=no-file-changed -C /root/pgfruns -czf runs/parametric-gformula/scratch.tar.gz scratch; [ $? -le 1 ]; } \
  && git add -f runs && { git diff --cached --quiet || git commit -qm "X164-F5 pgf runs: checkpoint"; } \
  && git pull -q --rebase origin claude/x164-f5-pgf \
  && git push -q origin HEAD:claude/x164-f5-pgf'
```

If `git push` fails server-side ("commit_refs"), push through the REST git data API
(guide/environment.md, "Cloud sessions").

**Waiting.** Launch the run in the background with `nohup`. Then make one check at a time:

```bash
python /home/user/cleverly-beta-plans/tools/wait_run.py --pid $(cat /root/pgfruns/run.pid) \
  --log /root/pgfruns/run.stdout.log --done-file /root/pgfruns/run.done \
  --progress-cmd "find /root/pgfruns/scratch/checkpoints -name '*.pkl.gz' | wc -l" \
  --checkpoint-cmd "$CKPT" --checkpoint-every 8 --max-minutes 9
```

- Run it with the Bash tool's `timeout: 600000`. The environment caps a foreground call at
  600000 ms, so `--max-minutes` cannot be longer. Exit 0 means still running, so call it again at
  once.
- Exit 10 means finished. Exit 11 means stopped, so read the log tail and relaunch (section C).
  Exit 12 means the checkpoint push failed, so run `$CKPT` by hand and fix it.
- **Never end your turn while the run is going.** Cloud runners restart when idle, and a restart
  kills background jobs. After a restart, resume from the checkpoints (section C). Do not start
  over.

## A. The run

```bash
. /root/pgfruns/env.sh && cd /root/cleverly-tmle
git status --porcelain            # empty
nohup sh -c "$PY -m tests.canonical.parametric_gformula_study.regenerate --jobs $J \
  --cache /root/pgfruns/scratch --output /root/pgfruns/out --keep-cache \
  && touch /root/pgfruns/run.done" > /root/pgfruns/run.stdout.log 2>&1 &
echo $! > /root/pgfruns/run.pid
```

- The log prints `run scratch: /root/pgfruns/scratch`, then one progress line per fit set
  (`properties/<fit set>`). The checkpoint count reaches about 47,000 at the end: the primary
  replicates plus the 41,800 property keys.
- `shared_g1` and `shared_g2` must now finish with no `DataError` from the `ltmle` arm except
  the GLM separations, which the design pins at about 0.7% of `shared_g1` draws. A stop that names
  `StatusMismatch` on a NICE fit is a finding. Report it, do not relaunch.
- At the end the run writes `summary.csv`, `properties.csv`, `equivalence.csv`,
  `performance-tests.csv`, `property-failures.csv`, `property-failure-accounting.csv`,
  `property-failure-witnesses.parquet`, `replicates.parquet`, `property-replicates.parquet` (or
  its parts) and `manifest.json` into `/root/pgfruns/out`.
- After it finishes, run `$CKPT` by hand once more.

## B. Check and publish the results

```bash
. /root/pgfruns/env.sh
cd /root/pgfruns-push && git pull -q origin $BRANCH
git status --porcelain            # empty
# a row file may come back whole or in numbered parts, so drop the old ones first
git rm -q --ignore-unmatch 'tests/canonical/parametric_gformula_study/*replicates*.parquet'
cp /root/pgfruns/out/* tests/canonical/parametric_gformula_study/
$PY -m tests.studies.evidence.document --slug parametric-gformula
```

Which cells moved (expect only `shared_target`, and the rows' `n`, `failed_replicates` and the
new `inference` column):

```bash
$PY - <<'EOF'
import pandas as pd, subprocess, io
key = ["property", "cell"]
old = pd.read_csv(io.BytesIO(subprocess.run(["git", "show",
      "HEAD:tests/canonical/parametric_gformula_study/properties.csv"],
      capture_output=True, check=True).stdout)).set_index(key)
new = pd.read_csv("tests/canonical/parametric_gformula_study/properties.csv").set_index(key)
both = old.index.intersection(new.index)
num = old.select_dtypes("number").columns.intersection(new.columns)
moved = ((old.loc[both, num] - new.loc[both, num]).abs() > 1e-9).any(axis=1)
print("cells only old:", list(old.index.difference(new.index)))
print("cells only new:", list(new.index.difference(old.index)))
print("moved:", sorted({p for p, _ in moved[moved].index}), int(moved.sum()), "cells")
print(new.loc[moved[moved].index, ["passed"]].value_counts())
from pathlib import Path
from tests.studies.evidence.manifest import row_parts
rows = pd.concat(pd.read_parquet(part) for part in row_parts(
    Path("tests/canonical/parametric_gformula_study/property-replicates.parquet")))
print(rows.groupby(["property", "inference"]).size())
EOF
$PY -m pytest -q -n auto tests/unit/test_parametric_gformula_design.py
$PY -m pytest -q -n auto tests/unit/test_method_evidence.py -k parametric
```

Commit the results on the push worktree, removing the checkpoint tarball in the same commit.
Use `git add -f` so that no ignore rule can drop a `.gz` or `.parquet` file:

```bash
cd /root/pgfruns-push
git rm -rq --cached runs && rm -rf runs
git add -f tests/canonical/parametric_gformula_study docs/technical-reference/method-evidence/parametric-gformula.md
git status --short                # only the study folder and the evidence page
git commit -qm "parametric-gformula: regenerate at 8fd5e82c (withheld LTMLE baseline accepted)"
git pull -q --rebase origin $BRANCH && git push -q origin HEAD:$BRANCH
```

The prose of the evidence page and the study README quotes the old run: the failure counts
(eight of 1,200 in `shared_g1`) and the witness `shared_target/target_g1_treat_all__nice`
(SE ratio 1.0022, R = 1,192). Do not edit them. Quote the new values in the report, and the row
updates the prose.

## C. Relaunch after a stop or a restart

1. On a new machine, redo section 0 at the same commit with the same versions. Then restore the
   snapshot: `git -C /root/pgfruns-push pull -q origin claude/x164-f5-pgf && tar -C /root/pgfruns -xzf /root/pgfruns-push/runs/parametric-gformula/scratch.tar.gz`.
2. Delete the stale `run.pid`, `run.done` and `run.stdout.log`. Keep `/root/pgfruns/scratch`.
3. Check that `git status --porcelain` is empty in `/root/cleverly-tmle`.
4. Rerun the **same** command of section A. The log must say that it reuses the checkpointed
   replicates ("reusing N checkpointed replicates") or the cached Python phase.
5. A refusal that names "another resume key" means the commit, the tree's state or a library
   version differs from the first launch. Fix the environment to match. Never pass `--fresh`. If
   you cannot match it, stop and report.

## Report (one message to the X164 thread, at finish or at a failure)

- the commit, the head of `claude/x164-f5-pgf` after the results commit, `nproc --all`, the
  library versions;
- wall time and core-h, and the failure count per fit set from `property-failures.csv`;
- the section B output: the cells that moved, with their `passed` values, and the row count per
  `inference` status of `shared_target`;
- the new `target_g1_treat_all__nice` SE ratio and R, and every red cell in `summary.csv` or
  `properties.csv`;
- the two pytest results;
- anything this brief did not foresee, quoted from the log.

## Prohibitions

- No change to code, thresholds, seeds, replicate counts, cells or arms.
- No `--fresh`, `--replicates`, `--reuse-subject`, `--skip-properties` or any other flag beyond
  those shown. No rerun to change a result. A red cell is reported as it is.
- No commit or push to `claude/x164-f5`. Nothing in `/mnt/project-files`. No checkpoint written
  into the running tree.

## D. Last step

After the X164 thread confirms it has the results:

```bash
rm -rf /root/pgfruns
git -C /root/cleverly-tmle worktree remove --force /root/pgfruns-push
```
