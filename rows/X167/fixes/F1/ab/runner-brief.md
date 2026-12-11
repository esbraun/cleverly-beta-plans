# X167-F1 runner brief: same-machine A/B of the joint fit (plan change 8 (b), amendment A2)

Run-only thread, Sonnet 5.5 medium. Report to the X167 implementation thread
"Implement X167 Deep LTMLE memory fix" (cmsg_01SGEzGjUnRawkmyRzYxJfL942XV9u2gAWaYe866EoizkY),
once, at finish or failure. Do not change code, seeds, scripts, thresholds or tests, and do not
rerun to change a result.

## What it proves

That the X167-F1 branch fits the Deep LTMLE joint network bit for bit like the pinned code on the
G63 (`deep_ltmle_crossfit`) and S-d (`deep_ltmle_stack`) laws: estimates, variances, every fold
network's `n_epochs`, `best_epoch`, both loss tuples and `state_dict` bytes. The pin runs twice
(pin-against-pin control: shows the run is deterministic, so a mismatch is not noise). The branch
runs twice at the default chunk budget (branch determinism), once with only the build chunk
forced (23 rows), and once with both forced (build chunk 23 rows, forward chunk 64 rows).

## Commits

- pin: cleverly-tmle `4b50873d`
- branch: cleverly-tmle `claude/x167-f1` at the commit named in the coordinator's start message
  (record `git rev-parse HEAD`)
- scripts: cleverly-beta-plans at the commit named in the start message (branch
  `claude/project-thread-02mm12` until plans PR #1554 merges), `rows/X167/fixes/F1/ab/ab.py` and `compare.py`

## Setup (one venv for both trees: "same venv" is part of the proof)

```bash
nproc --all                      # record it
mkdir -p /tmp/x167-ab && cd /tmp/x167-ab
git clone https://github.com/esbraun/cleverly-tmle.git branch && cd branch
git fetch origin claude/x167-f1 && git checkout <branch commit>
git worktree add ../pin 4b50873d
cd /tmp/x167-ab
uv venv venv --python 3.13
uv pip install --python venv/bin/python -e "branch[dev,study]"
uv pip install --python venv/bin/python torch --index-url https://download.pytorch.org/whl/cpu
venv/bin/python -c "import torch; print(torch.__version__)"   # must end in +cpu, else stop and report
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
PLANS=<path to a cleverly-beta-plans checkout at that commit>
```

Each run puts its tree first on the path, and runs from inside that tree. Check it once per tree:

```bash
(cd /tmp/x167-ab/pin && PYTHONPATH=$PWD/src ../venv/bin/python -c "import cleverly; print(cleverly.__file__)")
(cd /tmp/x167-ab/branch && PYTHONPATH=$PWD/src ../venv/bin/python -c "import cleverly; print(cleverly.__file__)")
```

Each must print a path inside its own tree. If not, stop and report.

## Cells (12 runs, each the first 4 primary draws)

| label | tree | budget | study |
| --- | --- | --- | --- |
| pin1 | pin | default | g63, sd |
| pin2 | pin | default | g63, sd |
| def | branch | default | g63, sd |
| def2 | branch | default | g63, sd |
| build | branch | build | g63, sd |
| forced | branch | forced | g63, sd |

Command pattern (one process each; run at most `nproc` at once; each process is
single-threaded). Run them in this order of pairs so that compared runs see the same load:
(pin2, def) together, then (pin1, def2), then (build, forced), each pair's g63 and sd runs
together on 4 cores. Wall times here are not timing evidence (the 10k pair is).

```bash
cd /tmp/x167-ab/<tree> && PYTHONPATH=$PWD/src ../venv/bin/python \
  $PLANS/rows/X167/fixes/F1/ab/ab.py --study <g63|sd> --draws 4 --budget <default|build|forced> \
  --label <label> --out /tmp/x167-ab/out > /tmp/x167-ab/out/<label>-<study>.log 2>&1
```

Expected time: about 2.5 min per G63 draw on one core (measured); an S-d draw fits a five-member
network ensemble with a GLM stack, about 5 times a G63 draw (record it). A run that finishes writes `<label>-<study>.json` and
`-states.npz`; a run without its JSON did not finish.

## Polling, restart and checkpoints

Keep the session active for the whole run: start the processes with `nohup ... &`, then poll in
the FOREGROUND (`sleep 300; ls /tmp/x167-ab/out; tail -n 2 /tmp/x167-ab/out/*.log`) until all twelve
JSONs exist. Never end the turn mid-run. The checkpoint is the finished JSON: after a restart,
rerun only the cells whose JSON is missing (same command; a cell restarts from its first draw).
After each finished label pair, push its JSONs and logs (not the npz) to plans branch
`claude/x167-ab-results` under `rows/X167/fixes/F1/ab/results/`.

## Comparisons

```bash
cd /tmp/x167-ab/out
for s in g63 sd; do
  ../venv/bin/python $PLANS/rows/X167/fixes/F1/ab/compare.py . pin1 pin2 $s  > cmp-pin1-pin2-$s.json
  ../venv/bin/python $PLANS/rows/X167/fixes/F1/ab/compare.py . pin1 def $s   > cmp-pin1-def-$s.json
  ../venv/bin/python $PLANS/rows/X167/fixes/F1/ab/compare.py . def def2 $s   > cmp-def-def2-$s.json
  ../venv/bin/python $PLANS/rows/X167/fixes/F1/ab/compare.py . pin1 build $s  > cmp-pin1-build-$s.json
  ../venv/bin/python $PLANS/rows/X167/fixes/F1/ab/compare.py . pin1 forced $s > cmp-pin1-forced-$s.json
  ../venv/bin/python $PLANS/rows/X167/fixes/F1/ab/compare.py . build forced $s > cmp-build-forced-$s.json
done
```

## Results

Commit the 12 JSONs, 12 logs, 12 `cmp-*.json` and a short `results/README.md` (machine, `nproc`, CPU
model, torch version, commits, per-run wall time, the `exact` value of each comparison) to plans branch
`claude/x167-ab-results` and open a results PR into main. Do not commit the npz files. Report to
the X167 thread: the PR link and the twelve `exact` values; for any `false`, paste the
`mismatch` and `max_abs` blocks. Do not interpret them.

## Scratch

Scratch: /tmp/x167-ab (thread container only). Delete it at job end, after the results PR is
pushed.
