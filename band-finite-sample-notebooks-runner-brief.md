# Runner brief: re-execute the tutorial notebooks after the band default flip

For a run-only cloud thread. Re-execute eleven tutorial notebooks whose stored output shows the
old default simultaneous band, push the executed notebooks to a results branch, and report to the
band-finite-sample thread. You change no code or prose; you only run the executor.

```bash
git clone https://github.com/esbraun/cleverly-tmle.git && cd cleverly-tmle   # or an existing clone
git fetch origin claude/project-thread-obrtl5
git checkout -B band-wave2/notebooks bb7b6cbc   # the code is fixed at this commit
uv sync --frozen --python 3.13 --extra dev
source .venv/bin/activate
export PYTHONPATH=.
test -z "$(git status --porcelain --untracked-files=all)"
```

For each stem, in order: longitudinal-survival interventions treatment-rules weekly-outcomes
sequential-offers schedules-and-intensity discharge-to-readmission msm-projections
model-based-over-time separable-effects sequential-pricing

```bash
nohup python scripts/execute_notebook.py --timeout 7200 "docs/examples/$STEM.ipynb" > "$HOME/nb-$STEM.log" 2>&1 &
echo $! > "$HOME/nb.pid"
```

Wait without ending your turn (background wait loop, relaunch on the 2-hour background limit;
the executor restarts the notebook from scratch). Check: exit 0 and `git diff --stat` shows only
that notebook. A failure: keep the log, skip to the next stem, report it. After each successful
stem, commit it alone (`git add docs/examples/$STEM.ipynb`, message "Re-execute $STEM after the
band default flip", with your session's trailers) and push `band-wave2/notebooks` (no force;
retry 2, 4, 8, 16 s; on "commit_refs" use the GitHub push_files tool). Never push to
`claude/project-thread-obrtl5` or `main`, open no PR.

Report: the branch and SHA, per stem the exit status and wall time, and any failure with the last
40 lines of its log.
