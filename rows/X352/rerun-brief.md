# X352 rerun of mediation-incremental: runner brief

PRIORITY: fix study. You run one declared study, `mediation-incremental`, whole. You need no other page. Use one cloud machine with 4 cores and 16 GB. Its last run took 4 h 54 min. Never end your turn while the run goes on.

**Reason.** The interval of the direct and indirect effects changed. Refits project that one power cell fails (`power`, `S_ie_x2__alternative`), so the committed result is false for the new code. The declaration is in the docstring of `tests/studies/mediation_incremental.py`. The study stays `gated`: the run is expected to end with an error that names this cell, after it wrote every file. That is a result, not a crash.

**Setup.** cleverly-tmle at `5047b1ab437f1f8d807d8a6ea7b6e593774d6d12` (branch `claude/project-thread-dkwaqq`), a full checkout, clean, installed with `pip install -e '.[dev]'`. The run needs `HEAD` equal to its upstream: check out a local branch of your own from that commit, push it once under your thread's branch name and set it as the upstream.

~~~sh
cd /home/user/cleverly-tmle && git rev-parse HEAD @{u} && git status -s && export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
mkdir -p /tmp/x352-rerun && nohup python tests/canonical/mediation_incremental/regenerate.py --output /tmp/x352-rerun/main --jobs 4 > /tmp/x352-rerun/run.log 2>&1 & echo $! > /tmp/x352-rerun/pid
~~~

The driver prints where it keeps its checkpoints. Copy them to `/mnt/project-files/X352/rerun/` at least once an hour. A stopped run resumes from them: start it again with a new, empty `--output` and without `--fresh`. Watch it with `python /home/user/cleverly-beta-plans/tools/wait_run.py` (`--pid`, `--max-minutes 50`, Bash timeout 3300000; if that is refused, `--max-minutes 9` and 600000).

**Deliver.** The run copies its files into `tests/canonical/mediation_incremental/`. Commit those files only, on your branch, and push. Open no pull request. Then write one file in `/mnt/project-files/codex-goal/results/`, named `<date -u +%m%dT%H%MZ>-X352-rerun.md`: branch and commit, exit code, the error text, every row of `properties.csv` and `performance-tests.csv` where `passed` is False and the role is no diagnostic, the lost fits, wall time. Report the lines and interpret nothing.

**Authority.** You change no code, threshold, seed, test or other artifact in either repo, and you rerun nothing to change a result.

**Scratch:** `/tmp/x352-rerun`. Keep it and the checkpoints until the review's thread says that the pull request has merged.
