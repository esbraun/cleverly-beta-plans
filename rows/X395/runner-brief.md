# X395 study: runner brief

PRIORITY: fix study. You run the declared study `static-arm-rr-interval`: 4 laws, 8,000 fits each, seed root 395701. You need no other page. Use one cloud machine with 4 cores. Expect about 1.4 CPU-hours and 45 minutes. Never end your turn while the run goes on.

**Setup.** cleverly-tmle at `71983abf` (branch `codex/x395`; write the full commit in your report), clean, installed with `pip install -e '.[dev]'`. A lean checkout is enough. Start every command block with:

~~~sh
cd /home/user/cleverly-tmle && git rev-parse HEAD && git status -s && export PYTHONPATH=src:. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
export O=/tmp/x395-study C=/mnt/project-files/X395/study; mkdir -p $O/out $C
~~~

**Run.** One process for each law, three at a time. A finished law is kept, so the same block resumes a stopped run and starts an unfinished law again from its first draw. The draws are fixed by the seed. If the machine was replaced, copy the finished laws from `$C` to `$O/out` first.

~~~sh
cat > $O/one.sh <<'S'
f=$O/out/$1.csv; t=$O/tmp-$1.csv
[ -s $f ] || { rm -f $t; python -m tests.studies.static_arm_rr_interval $t --law $1 > $O/$1.log 2>&1 && mv $t $f && cp $f $C/; }
S
pip freeze --exclude-editable > $O/versions.txt; python -V >> $O/versions.txt
printf 'median\nprimary\nfixed\nordinary\n' > $O/list
nohup xargs -P 3 -L 1 bash $O/one.sh < $O/list > $O/run.log 2>&1 & echo $! > $O/pid
~~~

Watch it with one call of `python /home/user/cleverly-beta-plans/tools/wait_run.py` (options `--pid`, `--progress-cmd "wc -l /tmp/x395-study/tmp-*.csv /tmp/x395-study/out/*.csv"`, `--max-minutes 50`, Bash timeout 3300000; if that is refused, `--max-minutes 9` and 600000). A law that fails leaves its error in its log. Run the block once more. If it fails again, stop and report the log. Never replace a lost fit or a withheld reading, and never leave out a draw.

**Judge**, once, when all four files are there (each has 8,001 lines):

~~~sh
python -m tests.studies.static_arm_rr_interval $O/verdicts.csv --score $O/out/{primary,median,fixed,ordinary}.csv; echo exit $?
~~~

Exit 1 with a written `verdicts.csv` means that a gate is red.

**Deliver.** In cleverly-beta-plans, on your own branch, put `verdicts.csv`, `versions.txt` and the four logs joined into one `timing.txt` in `rows/X395/evidence-review/study/`, push, and open a PR. Join the four laws into one `rows.csv.gz` and copy it to `$C`. Then write one file in `/mnt/project-files/codex-goal/results/`, named `<date -u +%m%dT%H%MZ>-X395-study.md`: the full commit, the exit code, the eight rows of `verdicts.csv` (law, role, shown, hits, above, below, exposure, rescues, reverse, log_factor, failed, passed), each distinct `status` with its count, CPU-hours, the PR. Report the lines and interpret nothing.

**Authority.** You change no code, threshold, seed, test or artifact in either repo, and you rerun nothing to change a result. Commit nothing to cleverly-tmle.

**Scratch:** `/tmp/x395-study`. Delete it when the results are pushed. The review's thread deletes `/mnt/project-files/X395/study`.
