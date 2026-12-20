# A · Targeted narration and return contracts

This is a preflight draft for the lead. Use one fresh expiring GCP worker, eight vCPUs, 32 GiB, one hour including setup. Review costs, fleet and [operator guide](../../../guide/study-vm.md) first. No desktop trial or repeat of completed pages. Library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`, clean pushed plans commit `$REV` including [probe](../probes/A/narration.py). The lead owns dispatch and commits. No new study, accuracy threshold or CI judgment. Only fixed public calls and a read of registered rows.

## Dispatch after review

The lead must add a dedicated `a-narration` path to [short.sh](short.sh) before launch. Include `tests/canonical/tmle3` in the sparse library checkout only for this job. Use the source interpreter with the pages dependencies (`uv venv --python 3.13 env` then `uv pip install -p "$py" -e 'library[dev,docs]' catboost lightgbm pyarrow polars` in the work directory, as in [wave.sh](wave.sh), in place of the locked sync for this job). Provision a separate clean wheel interpreter in the same directory with `uv venv --python 3.13 wheel` and `uv pip install -p "$PWD/wheel/bin/python" 'cleverly[all]==0.2.11'`. Keep both isolated. No torch. Add this job to isolated group cleanup. Preserve one-thread limits, Agg, 3 GiB memory stop, origin checks and private snapshot safeguards. The new case body runs from the audit directory.

```bash
mkdir runs/A-narration
one narration-source runs/A-narration/source 360 -I probes/A/narration.py source "$2" "$root"
test -z "$(git -C "$root" status --porcelain)"
py="$HOME/work/wheel/bin/python"
one narration-wheel runs/A-narration/wheel 360 -I probes/A/narration.py wheel "$2" "$root"
test "$(cat runs/A-narration/source.status)" = 0
test "$(cat runs/A-narration/wheel.status)" = 0
```

Invoke `bash briefs/short.sh a-narration "$REV"` once. Budget under twelve minutes of probe time across both interpreters. Keep the session active with foreground checks every few minutes. Save and check environment, source and wheel packets, compare SHA-256 and contents, and have the coordinator push each completed checkpoint to the audit branch. Retain `runs/wave-a-narration.txt` and `runs/A-narration/{source,wheel}.{jsonl,status,stderr,time}`. No library writes. Preserve partials, refusal text and nonzero exits. Reconcile backups after any interruption before considering unstarted work, never repeat a completed case. Verify worker and disk removal.

## Expected evidence

Expect 16 source and 15 wheel JSON records including identity and end. Reconcile every name, exception, warning and control independently of exit. A clean exit can include the raw Riesz error under investigation. Treat a missing arm, mismatched restored data or failed control as inconclusive. Record dependency differences before attributing any difference to the package.

- Match revision, pin, package source vs site-packages and the three file hashes across environments. Verify identical frame hashes before comparing outputs and require the one-bit response change to alter the hash. Every case starts with a deep copy of the untouched input and must report unchanged. Seed 72113031, 1,040 rows, distinct names and a private deterministic recipe. No prior fixtures, code fences, saved answers or notebook cells enter the fits. The two penalties differ from the guide's pair. Check both returned objects and physical printed rows so reprinting the example cannot pass.
- Each environment reads lines 2, 5 and 9 of its own archived `runs/A/{source,wheel}.jsonl` independently of all fits. Require eight true readings and five false controls including a changed skipped count and an omitted learner row. Compare both archive hashes to the pushed inputs.
- Source only, read the pinned Parquet blob `a7e8f77b46a72292704857a97d87b1f5984c2e6e`. Filter to 1,600 unique cleverly continuous ATE rows, n = 1,000. Recount saved endpoints and symmetric normal endpoints from the stored SE separately. The CSV implies 1,519 saved hits. Quickstart 94.81% requires 1,517 symmetric hits. Changing one membership must be detected exactly once. This tests a printed number using existing draws. No hypothesis test, comparison of estimators, lookup of new laws or re-estimation.
- Check 37 options against settings.md lines 173–264 and constructor overrides 270–273. Require trial five vs ordinary ten folds and disabled IPW vs enabled TMLE. Compare omitted and explicit atmle trial plans including five outer folds and ATMLE searches. Explicit tmle must be refused by name. Planning only. Validate the bound summary signature, silence on assignment and difference between question and availability tables. Invalid argument binding must fail.
- Compare three max_iter=23 Riesz plans. Require native RieszTargeting and flat keyword controls to agree. Check whether generic Targeting raises raw AttributeError naming submodel instead of an actionable refusal. Record actual exact-time result type and compare it against the two estimate annotations. The direct study annotation is the positive control.
- Compare estimated-mechanism adaptive IPTW and greedy C-TMLE with derivative C-TMLE. The first two should withhold std_error, ci and pvalue with typed refusals and export diagnostics. Expect estimated_mechanism_plugin for adaptive. Derivative should expose inference, ordinary frame columns, ten printed and ten stored (.031, .013) pairs. Require printed indices 1–10 in order and no matches after changing the first penalty column. Report execution failures independently.
