# X352 refits: runner brief

PRIORITY: fix study. You refit registered cells of three studies and judge them. You need no other page. Use one cloud machine with 4 cores and 16 GB. Expect 7 CPU-hours, so 2 to 3 hours. Never end your turn while the run goes on.

The smaller studies `strata`, `mar` and `tilt` are done by the review.

**Setup.** cleverly-tmle at `eee5c462fd8e3f483ae49eb42d020e615a9fea19` (branch `codex/x352`), a full checkout, clean, installed with `pip install -e '.[dev]'`. cleverly-beta-plans at current main. Do not take main into the library branch. Start every command block with:

~~~sh
cd /home/user/cleverly-tmle && git rev-parse HEAD && export PYTHONPATH=src:. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
export R=/home/user/cleverly-beta-plans/rows/X352/evidence-review/build/registered.py O=/tmp/x352-refits C=/mnt/project-files/X352/refits; mkdir -p $O $C
~~~

**Run.** Forty shards for each study, four at a time. A finished shard is kept, so the same block resumes a stopped run. Copy `$C` back to `$O` first if the machine was replaced.

~~~sh
cat > $O/one.sh <<'S'
s=$1; k=$2; f=$O/$s-$k.parquet
[ -s $f ] || { python $R run $s $k 40 $O/tmp-$s-$k.parquet >> $O/$s-$k.log 2>&1 && mv $O/tmp-$s-$k.parquet $f && cp $f $C/; }
S
(for s in incremental static ext; do for k in $(seq 0 39); do echo $s $k; done; done) > $O/list
nohup xargs -P 4 -L 1 bash $O/one.sh < $O/list > $O/run.log 2>&1 & echo $! > $O/pid
~~~

120 files make a complete run. Watch it with one call of `python /home/user/cleverly-beta-plans/tools/wait_run.py` (options `--pid`, `--progress-cmd "ls /tmp/x352-refits/*-*.parquet | grep -vc tmp"`, `--max-minutes 50`, Bash timeout 3300000; if that is refused, `--max-minutes 9` and 600000).

A shard that fails leaves its error in its log. Run the block once more. If it fails again, stop and report the log. Never leave out a key.

**Judge.** For each study: `python $R score $s $O/out $O/$s-*.parquet | tee $O/out-$s.txt`. It refuses an incomplete run. `ext` takes several minutes and up to 8 GB, so judge one study at a time.

**Deliver.** In cleverly-beta-plans, on your own branch, put `out-$s.txt`, `$s-cells.csv` and `$s-properties.csv` in `rows/X352/evidence-review/refits/`, push, and open a PR. Copy the `-spliced.parquet` files to `$C`. Then write one file in `/mnt/project-files/codex-goal/results/`, named `<date -u +%m%dT%H%MZ>-X352-refits.md`: every line that starts with CHANGED, the missing and extra counts of each study, the PR. Report the lines and interpret nothing.

**Authority.** You change no code, threshold, seed, test or artifact in either repo, and you rerun nothing to change a result. Commit nothing to cleverly-tmle.

**Scratch:** `/tmp/x352-refits`. Delete it when the results are pushed. The review's thread deletes `/mnt/project-files/X352/refits`.
