# X315 advisory probe mechanics

Draft for adapter review. No launch on this document alone. A separate brief must
supply the candidate and ancestor SHAs, assignment, one-slot label and preview,
order, checkpoints, sparse additions, setup and measured budget. Follow
[operator](operator.md), [matrix](projections.md) and the
[VM guide](../../guide/study-vm.md). Keep independent of registered output.

## First eight readers

Use registration names as written. Require the committed parquet files on
the VM before any key. Pre-fetch the two Wald property blobs at library
c7f6f61e36b4d2d9c449886d215934e609553409 as well.
The initial checks on CSVs and synthetic records do not verify paired sample
compatibility or the archived-worker import. Require these on the VM.

| Adapter | Registrations | Additional input under each canonical directory |
| --- | --- | --- |
| wald | small_sample_wald, asymmetric_wald | property-replicates.parquet |
| crossfit | tmle3_cvtmle, cvtmle_fold, zepid_cvtmle | property-replicates.parquet |
| ordinary | tmle3, tmle_weighted, tmle_learned_weighted | replicates.parquet |

## Checkout and process isolation

Install the operator checkout on the candidate branch. Use a second detached
lean worktree for its pinned main ancestor. Fetch the ancestor from origin.
Both trees must be clean with the same study and registered code and data,
and the only src diff must be the three X315 production modules.
In particular run before writing any replacement registration on this branch.
The reference worker loads its own library and studies and only the candidate
adapter package. Its first-key check compares the actual ancestor with
guard-disabled on the candidate for every stream. It never suppresses
calibration. For each registration, use a unique private directory outside
both checkouts and a separate process with the operator thread limits.

```bash
source "$HOME/x315.env"
umask 077
export PYTHONHASHSEED=0 CLEVERLY_THREAD_LIMIT=1 PYTHONPATH="$HOME/library/src"
python -m tests.diagnostics.x315_impact.run \
  --adapter "$adapter" --registration "$registration" \
  --archive "$HOME/ancestor" --head-sha "$PIN" --archive-sha "$BASE" \
  --output "$O/$registration" >"$HOME/$registration.log" 2>&1
```

One process per registration, at most eight simultaneously on one VM. Limit
the total per registration to 7,200 CPU seconds including archive calls and
summary. Preserve complete rounds, starting with their first registered keys.
No extension based on a reading. Keep all failed and incomplete pairs. The
coordinator must see anchor, archive, method and time discrepancies. A
complete schedule is not a favorable result. A cap stop is inconclusive
where evidence runs out. A blocked run needs diagnosis before any relaunch.

## Recovery

At each checkpoint take only the published eight-digit JSON files for each
registration. Capture one sorted prefix per registration. Keep the exact
terminal report and any interrupted steps. Preserve the first identity
event. Verify the hash chain, registration, pinned SHAs and previous snapshot
prefixes before committing. Never copy temporary writes or logs. Restore a
verified journal into a fresh private mode 0700 directory only after confirming
the previous process has stopped. Repeat the same command with the same
versions, roots, schedule and inputs. Reuse completed pairs and terminal
readings. An interrupted operation can consume the remaining budget through
the elapsed-time charge. Never drop that charge or reinitialize a journal.

## Options, bands and nested readers

| Adapter | Registrations | Additional inputs |
| --- | --- | --- |
| options | in_sample_design_width, option_outcome_by_arm, option_treatment_adjustment, option_stopping_point, omitted_variable_bound | Registered summaries. No fresh comparator. |
| bands | default_bands, band_t_reference, adaptive_tmle_trial | Both band property-replicates.parquet files and the trial controls table |
| nested | learner_assessment_point, learner_assessment_reassignment | Both property-replicates.parquet files and reassignment run/L1-1000-P-ins.jsonl with manifest and verdicts |

Use the original adaptive trial host including its trial comparator because
the K1 control depends on successful host rows. Allow for these fits in
the CPU projection. Preserve S6 registration 20271308 and its run_sample
stream 20271306. First verify both complete point ladders, with original
failure and success counts. Verify shortcut eligibility again on resume
from the paired checks. Keep actual shortcut mode and all attempted results.

## Remaining readers

Use variable for variable_importance with its five in-sample joint
families, 200 paired keys per stream, full adjustment and all 37 gated
properties. Use sparse for sparse_arm_support with the four registered
streams of 240 pairs and six separate fixed witnesses. Retain the 14
coverage gates, reporting-only ratios and existing X313 ownership. Honor
the registered A3 total of 8,800. Preserve the reviewed historical mismatch
exception, checking the current registration and all thresholds before
launch. No sparse wait or stop grants authority to change X313.

Review pin 33ff757d423 includes the full 20-registration adapter set,
runtime, fixed tests and twelve tier entries. It precedes any response to
implementation review. Test registration check passed. The VM must validate
the actual measured paths. No historical replay or study launch here.
