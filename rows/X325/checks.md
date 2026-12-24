# X325 targeted verification

This is a code and documentation check, with no study, simulations, evidence
generation, study decisions or thresholds. Use one available GCP slot through
the launcher only. The row requires GCP for expensive checks. Allow up to one
hour including setup (USD 0.13 reservation). Use the exact integrated branch
and head in progress.md. Check ownership and open work in both repos again.
Preview the wave, check VM availability and respect the shared cap. Use the
operator guide and a fresh label starting x325 for any interrupted attempt.

On the VM take a clean LF checkout of the public library at the pinned head.
Check HEAD and git status before starting. Use these commands from its root
with the five thread limits at 1. Include every new unit file in the diff.

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
uv sync --locked --python 3.13 --extra dev --extra docs
. .venv/bin/activate
ruff check .
ruff format --check .
mypy
python -m pytest -q -n 4 --dist loadgroup \
  tests/unit/test_{fold_evaluated_cluster_refusal,fold_evaluated_cluster_variance,fold_evaluated_ratio_bias}.py \
  tests/unit/test_{cluster_centring,cluster_ratio_variance,known_score_att,learned_rule_bound_limits}.py \
  tests/unit/test_{omitted_variable_repeats,omitted_variable_standard_error,omitted_variable_plugin_limits}.py \
  tests/unit/test_{few_cluster_reference,sweep_coverage,plotting_result_matrix}.py tests/unit/test_omitted_variable_fold_limits.py tests/unit/test_omitted_variable_part_g.py
python -m tests.prose
nox -s docs
```

Record commands, exit codes, totals, failures and any undecided prose findings.
Keep the runner session active by foreground polling at most every three minutes
until terminal. Save each finished check and partial results at checkpoints
to the current X325 verification log in plans through the operator, never raw logs or identifiers.
Resume only unfinished checks from verified checkpoints after a restart.
No code changes, threshold edits or reruns to change outcomes. The operator
deletes only this run's VM once outputs are safe and verifies disk removal.

## Results at aa493a50c859 against b10cc1be853

- Verified the exact clean LF checkout on x325-checks-a. Locked Python 3.13 dev and docs setup passed. The only new unit file against X321 main is test_omitted_variable_fold_limits.py.

- ruff check . and ruff format --check . both passed. All 3,771 files were formatted.

- mypy passed for all 374 source files.

- Targeted pytest including part G, sweep and plot coverage passed all 2,501 cases in 115.51 seconds with 462 warnings.

- python -m tests.prose passed with 25 adjudicated findings and no undecided items. The two entries on edited pages fall outside edited hunks.

- First nox -s docs failed on two links to a fourth-level heading (MyST indexes through level three). Library 7a1953686b86 points both to the indexed parent section. Rechecking prose and strict docs only.

- At 7a1953686b86 the new independent review confirmed exactly two link fragments changed and both target the section containing the stated rules. The prose rerun found 25 judged and zero unjudged findings.

- At 7a1953686b86 nox -s docs passed with zero Sphinx warnings under -W --keep-going. Clean checkout. All gate results preserved.

VM inserted at 04:24:06 Pacific, deleted by 04:42:11. Verified zero matching instances or disks. Launcher estimate 0.30 VM-hours at USD 0.13 per hour, about USD 0.04. The one-hour reservation was USD 0.13. No study was required.
