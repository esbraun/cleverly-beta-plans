# X352 study: runner brief

PRIORITY: fix study. You run the registered study `policy-ratio-interval`: 27 cells, 4,000 keys each, stream 935201. You need no other page. Use one cloud machine with 4 cores and 16 GB. Expect 8 to 10 CPU-hours, so 3 to 4 hours. Never end your turn while the run goes on.

**Setup.** cleverly-tmle at `9b71f4c2e2977375accf521b364e2e604fada687` (branch `claude/project-thread-dkwaqq`), clean, installed with `pip install -e '.[dev]'`. A lean checkout is enough. Start every command block with:

~~~sh
cd /home/user/cleverly-tmle && git rev-parse HEAD && git status -s && export PYTHONPATH=src:. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
export O=/tmp/x352-study C=/mnt/project-files/X352/study; mkdir -p $O/out $C
~~~

**Run.** 108 shards of 1,000 keys, four at a time. A finished shard is kept, so the same block resumes a stopped run. If the machine was replaced, copy the shards from `$C` to `$O/out` first.

~~~sh
cat > $O/one.sh <<'S'
f=$O/out/$1-$2.csv; t=$O/tmp-$1-$2.csv
[ -s $f ] || { rm -f $t; python -m tests.studies.policy_ratio_interval $t --shard $1 $2 $(($2+1000)) >> $O/$1-$2.log 2>&1 && mv $t $f && cp $f $C/; }
S
python -c "from tests.studies.policy_ratio_interval import READS
for c in ['separable_ratio','mediation_plain','mediation_rare','incremental_plain','incremental_rare']+[c for c in READS if c not in ('separable_ratio','mediation_plain','mediation_rare','incremental_plain','incremental_rare')]:
    for a in range(0,4000,1000): print(c,a)" > $O/list; wc -l $O/list
nohup xargs -P 4 -L 1 bash $O/one.sh < $O/list > $O/run.log 2>&1 & echo $! > $O/pid
~~~

Watch it with one call of `python /home/user/cleverly-beta-plans/tools/wait_run.py` (options `--pid`, `--progress-cmd "ls /tmp/x352-study/out | wc -l"`, `--max-minutes 50`, Bash timeout 3300000; if that is refused, `--max-minutes 9` and 600000). A shard that fails leaves its error in its log. Run the block once more. If it fails again, stop and report the log. Never replace a lost fit or a withheld reading, and never leave out a key.

**Judge**, once, with all 108 files: `python -m tests.studies.policy_ratio_interval $O/verdicts.csv --score $O/out/*.csv; echo exit $?`. Exit 1 means that a gate is red.

**Deliver.** In cleverly-beta-plans, on your own branch, put `verdicts.csv` and the shard logs, joined into one `timing.txt`, in `rows/X352/evidence-review/study/`, push, and open a PR. Join the 108 shards into one `rows.csv.gz` and copy it to `$C`. Then write one file in `/mnt/project-files/codex-goal/results/`, named `<date -u +%m%dT%H%MZ>-X352-study.md`: the commit, the exit code, every row of `verdicts.csv` where `passed` is False with its `checks`, the lost count of each cell, each distinct `error`, CPU-hours, the PR. Report the lines and interpret nothing.

**Authority.** You change no code, threshold, seed, test or artifact in either repo, and you rerun nothing to change a result. Commit nothing to cleverly-tmle.

**Scratch:** `/tmp/x352-study`. Delete it when the results are pushed. The review's thread deletes `/mnt/project-files/X352/study`.
