# X151-F18 step 8: the revision F18 record, registered as a FAIL

**Registered on 2026-12-22 on `claude/x151-f18-pr`, commit `8fe9437c4ec`.** The verdict is FAIL, as
declared. Eric chose "Ship with a stated exception", and [X313](../../../../X313/scope.md) owns the
exception. The diagnosis is `../step7/result.md`.

## What the record holds

`tests/canonical/sparse_arm_support/` in the library:

| file | content |
| --- | --- |
| `registered-summary.json`, `registered-report.txt` | the run's own output, copied byte for byte |
| `summary.json`, `report.txt` | the same readings and verdict, then the `post_hoc` block |
| `provenance.json` | run commit `0d99f070`, the later commit that read the saved units, the units' branches and commits, and one digest per cell |

`test_the_committed_record_fails_only_as_the_stated_exception` pins the failure. It goes red if
anything else fails, if a constant moves off the record's, or if the exception stops being needed.

## To repeat it

From a checkout of the library branch, in the environment of `guide/environment.md`. `P` is this
repository, `M` an empty directory and `R` a directory that holds `../step7/summary.json` and
`../step7/report.txt`.

```bash
for i in 1 2 3 4; do
  git -C P archive origin/claude/x151-f18-step7-out-$i \
    rows/X151/fixes/F18/step7/out/shard-$i/0d99f0708cb2 | tar x --strip-components=7 -C M
done
PYTHONPATH=src:. python P/rows/X151/fixes/F18/step8/register_step7.py check --units M --results R
```

`check` refuses a partial run, another commit, other pins, a replicate count other than 194,000, any
failure but the safety check, and a `summary.json` that `summarize` does not reproduce from the
units to 1e-9. On the machine that registered it, the run commit's module and the present one agree
bit for bit. Another CPU moves 94 readings by at most 2e-14 relative, so `register` copies the
declared part and does not recompute it.

## After a merge of `main`

Repeat the number check against `0d99f070` on the 51 cells. It prints only whether the values are
equal, never a reading.

```bash
PYTHONPATH=src:. python P/rows/X151/fixes/F18/step8/eq.py HEAD.pkl      # in the branch
PYTHONPATH=src:. python P/rows/X151/fixes/F18/step8/eq.py RUN.pkl       # in a tree at 0d99f070
python P/rows/X151/fixes/F18/step8/eq_compare.py RUN.pkl HEAD.pkl
```

If the merge touches `tests/canonical/reruns-pending.md` or `recorded-before.md`, run
`mark_pending.py` and `record_stands.py stands.json` again. Both only add what is missing.

## What does not apply

`sparse-arm-support` is no registered `StudyRecord`. It has no `manifest.json`, grid row or
method-evidence page, so no interval-audit entry, clause binding or support row, and neither ledger
lists it.

## Left for the release

The 0.2.12 release notes do not exist yet. They must say what the first section of `pr-body.md`
says: the FAIL, the missed label share on the ATE and the ATT, and the wide intervals.

## A patch that waits for a decision

`plain-reason.patch` rewords the short reason of the `sparse_arm_plugin` label. The shipped sentence
says that cleverly widens the interval, which is false for the estimates that are only labelled.
Drop the patch if the branch that rewords the support texts lands first. It changes printed notes, so
`schedules-and-intensity` and `msm-projections` must be executed again with it.
