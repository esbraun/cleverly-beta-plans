# Runner brief: equivalence check for the walk's held-pair retry fix

Run-only. Do not change code, thresholds, seeds, tests or artifacts, and do not rerun to change a
result. Report back to the X139 thread (cmsg_01SGEzGjUnRawkmyRzYxJfL9FnsDQdXCWiidXRzGU7PBYv)
when done or blocked.

## Why

The continuous-time survival walk retried a trial with its low pairs held, and a held pair at the
floor could read an ulp below it on every retry, stalling the walk at the initial fit. The fix
(cleverly-tmle `d5329fd7`, branch `claude/x139-held-retry`) keeps a held pair at its accepted fit.
It acts only when some unit's initial survival at the last target time is below 1e-8, which is
rare in a study fit and more common in bootstrap refits. This run finds which studies it moves.

## Commits

- base: cleverly-tmle `1840bb8f` (main)
- candidate: cleverly-tmle `d5329fd7`
- script: cleverly-beta-plans `rows/X139/evidence/equivalence.py` on branch
  `claude/project-thread-fq426a` (this branch; the X139 row close removes it from plans main)

## Setup (cloud runner, 4 vCPU)

If `~/cleverly-tmle/.venv` does not exist, create it first: `cd ~/cleverly-tmle && uv sync --extra dev --extra study`.

```bash
cd ~/cleverly-tmle
git fetch origin main claude/x139-held-retry
git worktree add --detach /tmp/held/base 1840bb8f
git worktree add --detach /tmp/held/cand d5329fd7
for arm in base cand; do cp src/cleverly/_version.py /tmp/held/$arm/src/cleverly/; done
PLANS=~/cleverly-beta-plans
git -C $PLANS fetch origin claude/project-thread-fq426a
git -C $PLANS checkout -B claude/project-thread-fq426a origin/claude/project-thread-fq426a
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=~/cleverly-tmle/.venv/bin/python
mkdir -p /tmp/held/out
```

Check each arm imports its own tree: `cd /tmp/held/cand && PYTHONPATH=/tmp/held/cand/src $PY -c "import cleverly; print(cleverly.__file__)"`
prints `/tmp/held/cand/src/cleverly/__init__.py` (likewise `base`).

## Commands

Every continuous-survival study in `SLICES` except `continuous_time_longitudinal` (its engine
does not use this walk). Run both arms at once, `--jobs 2` each:

```bash
MODS="continuous_survival continuous_survival_causes continuous_survival_variance continuous_survival_functionals continuous_survival_bootstrap continuous_survival_bootstrap_cross_fitted refuter_calibration_continuous_survival continuous_survival_properties continuous_survival_causes_properties continuous_survival_functionals_properties continuous_survival_concrete continuous_survival_bootstrap_screen"
for arm in base cand; do
  (cd /tmp/held/$arm && PYTHONPATH=/tmp/held/$arm/src nohup $PY $PLANS/rows/X139/evidence/equivalence.py \
    run --out /tmp/held/out/$arm --jobs 2 --only $MODS > /tmp/held/$arm.log 2>&1 &)
done
```

When both logs show every module `done` or `FAILED`:

```bash
$PY $PLANS/rows/X139/evidence/equivalence.py compare /tmp/held/out/base /tmp/held/out/cand > /tmp/held/out/compare.json
```

Expected time: 1 to 3 hours per arm.

## Keepalive, checkpoints, relaunch

- Keep the session active for the whole run with foreground polling every few minutes (tail
  both logs, list the outputs); never end the turn mid-run. A bare foreground `sleep` may be
  blocked: wait with the Monitor tool and an until-loop. Cloud machines restart idle sessions and
  kill background jobs.
- After each finished module in either arm, copy its `<module>.csv.gz` (and any `.failed.txt`)
  to `$PLANS/rows/X139/evidence/held/<arm>/`, `git add -f` (plans ignores `*.gz`), commit and push
  to the plans branch `claude/x139-held-run` (create it from `origin/claude/project-thread-fq426a`).
  Push at least every 30 minutes.
- After a restart: recreate the worktrees if missing, restore finished outputs from that branch
  into `/tmp/held/out/<arm>/`, and relaunch the same command; `equivalence.py run` skips written
  modules.
- A module that fails is recorded in its `.failed.txt`; report it, do not fix it.

## Where results go

Commit the outputs, `compare.json` and both logs under `rows/X139/evidence/held/` on
`claude/x139-held-run`. Do not open a PR. Report to the X139 thread: the branch head, and from
`compare.json` per study: regenerate true/false, the flips, and the worst scaled difference.
