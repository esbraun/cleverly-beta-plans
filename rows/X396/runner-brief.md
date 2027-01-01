# Runner brief: the screen of X396 and X384

**Cleared to run.** One cloud runner, four cores. About 1.7 CPU-hours for the first stage (25 to 30 minutes on four cores) and at most 5 more for the confirmation (about 1.5 hours), from [measured rates](evidence/build/tmle-smoke.txt). Peak memory 260 MB a process. This is a screen: it registers nothing and changes no file of cleverly-tmle.

- Code: cleverly-tmle branch `claude/project-thread-iozf8w` at `a78ef735`. Check that `git rev-parse HEAD` gives it and that `git status -s` is empty. No study data is needed, so a lean checkout is enough.
- Driver: [evidence/screen/run.py](evidence/screen/run.py) in this repo. It calls the declared module and only adds files and a resume.
- Authority: push the files named below to a plans branch of your own and open a pull request. Never change code, a seed, a threshold or a result, and never run a set twice for a new answer.
- Scratch: `/tmp/x396`. Delete it once the pull request is merged.

## 1. Set up

```bash
mkdir -p /tmp/x396/out /tmp/x396/log
python3.13 -m venv /tmp/x396/venv && /tmp/x396/venv/bin/pip install -q -e "/home/user/cleverly-tmle[all]"
cat > /tmp/x396/env <<'X'
export PYTHONPATH=/home/user/cleverly-tmle PYTHONDONTWRITEBYTECODE=1 PYTHONWARNINGS=ignore
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
RUN="/tmp/x396/venv/bin/python /home/user/cleverly-beta-plans/rows/X396/evidence/screen/run.py /tmp/x396/out"
X
. /tmp/x396/env && /tmp/x396/venv/bin/python -c "import cleverly; print(cleverly.__file__)"
```

The last line must print a path in `/home/user/cleverly-tmle/src`. Save `pip freeze` without the editable line, for the report.

## 2. First stage

Twelve sets: j is 0 to 3, law is 0 (ordinary), 1 (thin), 2 (fault). Four at once.

```bash
. /tmp/x396/env; cd /tmp/x396
for j in 0 1 2 3; do for law in 0 1 2; do echo $j $law first; done; done > sets
nohup sh -c "xargs -P 4 -L 1 $RUN < sets; touch /tmp/x396/done" > log/first.txt 2>&1 &
```

Keep the session active until `/tmp/x396/done` exists. After a stop, run the same lines again: finished draws are kept. Then

```bash
. /tmp/x396/env; $RUN read | tee /tmp/x396/log/read-first.txt
```

## 3. Confirmation, once

Look only at laws 0 and 2, and there only at the entries `coverage`, `ratio` and `main`. Run `$RUN J LAW confirm` once for each set with an `inconclusive` among them, up to four at once. Then run `$RUN read` again, into `read-confirm.txt`.

- A comparison that was not inconclusive in the first stage keeps its first reading. Do not use its second one.
- Do not pool the stages. Do not confirm law 1: its `silent` entry waits for the caution readings of X413 and reads `inconclusive` by design.
- A `stop`, a `diagnose`, a failure or a withheld fit is a result. Report it and run nothing more for that set.
- `all_shown` and `skew_hits` are numbers without a limit, so the word `clear` beside `all_shown` means nothing.

## 4. Deliver

1. Put `read-first.txt`, `read-confirm.txt`, the package versions, the CPU time and the commit in `rows/X396/evidence/screen/`, and the sets in `draws.tar.gz` there (`git add -f`; expected under 10 MB). Run `python tools/plans_check.py`, open the pull request and merge it on green checks.
2. Write the result as one file for the reviewer: the output of both readings in full, failures, withheld fits and the commit. No judgment.
