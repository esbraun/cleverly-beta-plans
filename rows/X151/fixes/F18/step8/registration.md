# X151-F18 step 8: registering the revision F18 record

What to do when the registered `sparse-arm-support` run lands. The library side is ready on
`claude/x151-f18-pr`. Every command runs from a clean checkout of that branch, in the environment
of `guide/environment.md`. Do not push to `claude/x151-f5-v0212`: it is the run commit
(`0d99f0708cb29cd344fc5cd0d58c24dec888008a`).

`P` is this plans repository and `M` is an empty directory.

## 1. Fetch the units and the summary

The run writes units to `claude/x151-f18-step7-out-<i>` (i = 1 to 4) and the summary to
`claude/x151-f18-step7-results`. **Read the dates first.** Until the run lands, both hold the smoke
rehearsal of 2026-12-21 20:30Z: units under `smoke-0d99f0708cb2`, and a summary with
`"partial": true`. The script refuses both.

```bash
git -C P fetch origin
for i in 1 2 3 4; do
  git -C P rev-parse origin/claude/x151-f18-step7-out-$i
  git -C P archive origin/claude/x151-f18-step7-out-$i \
    rows/X151/fixes/F18/step7/out/shard-$i/0d99f0708cb2 | tar x --strip-components=7 -C M
done
mkdir -p R && for f in summary.json report.txt; do
  git -C P show origin/claude/x151-f18-step7-results:rows/X151/fixes/F18/step7/$f > R/$f
done
```

`M/0d99f0708cb2/` must hold the 51 cells. If a shard's folder is named otherwise, correct the path;
do not rename a cell.

## 2. Check

```bash
PYTHONPATH=src:. python P/rows/X151/fixes/F18/step8/register_step7.py check --units M --results R
```

It refuses a smoke or partial run, another commit, other pins, a replicate count other than
194,000, a failing gate, and a `summary.json` that `summarize` does not reproduce from the units.

**A failing gate stops here.** Register nothing. The claims listed in section 6 then have to
change, and the row decides what ships.

## 3. Register

```bash
PYTHONPATH=src:. python P/rows/X151/fixes/F18/step8/register_step7.py register --units M --results R \
  --units-branches "claude/x151-f18-step7-out-<i> (i = 1 to 4)" \
  --units-commits SHA1,SHA2,SHA3,SHA4 --summarized-at 0d99f070
ruff format tests/unit/test_sparse_arm_support.py && ruff check tests
```

It changes these files, and commits nothing:

| file | change |
| --- | --- |
| `tests/canonical/sparse_arm_support/summary.json`, `report.txt` | the run's, copied byte for byte |
| `tests/canonical/sparse_arm_support/provenance.json` | run commit, units' branches and commits, one digest per cell, and the digest's exact rule |
| `tests/canonical/sparse_arm_support/registered-summary.json`, `registered-report.txt` | deleted: they are the replaced record's reading before its one amended control |
| `tests/unit/test_sparse_arm_support.py` | the test of that amendment is deleted; the test of the readings the page quotes reads the new record |
| `tests/studies/sparse_arm_support.py` | one docstring sentence: the record ran on these pins |
| `docs/technical-reference/inference.md` | the result paragraph replaces the `X151-F18-STEP7-RESULT` comment |

## 4. By hand

1. `docs/roadmap.md`: replace the `X151-F18-STEP7-RESULT` comment. Say that X151-F18 closes, and
   which of F15, F16 and F17 stay open, from the gates and the ladder in `report.txt`.
2. `docs/roadmap.md`, the Fixes table: close the F18 part of X151, and keep the owner row of the
   pending reruns (fix 6).
3. `docs/user-guide/inference.md`: "is checked in a separate simulation study" may now link the
   record's section.
4. Read the stated limits in `inference.md` ("The study leaves these limits") against `report.txt`.
   They were written from development draws, and each says so.
5. The pull request body: fill the three fields marked `<<...>>`.

## 5. Checks

These must turn green, and only the first is red before the record:

```bash
pytest -q -n auto --dist loadgroup tests/unit/test_sparse_arm_support.py \
  tests/unit/test_documentation_prose.py tests/unit/test_documentation_links.py \
  tests/unit/test_study_provenance.py tests/unit/test_study_seed_roots.py \
  tests/unit/test_docs_map.py tests/unit/test_test_tiers.py \
  tests/unit/test_reruns_pending.py tests/unit/test_recorded_before.py
ruff check . && ruff format --check .
python -m tests.docs_impact --worktree --body-file BODY.md
nox -s docs
```

`test_the_committed_record_passes_every_gate_at_the_library_pins` is the red one. X151-F18 owns it.

If `main` has moved, merge it first and repeat the number check against `0d99f070` on the 51 cells:
the estimates, standard errors and intervals must be exactly equal, or the record does not describe
the code that ships. It prints only whether the values are equal, never a reading.

```bash
PYTHONPATH=src:. python P/rows/X151/fixes/F18/step8/eq.py HEAD.pkl      # in the branch
PYTHONPATH=src:. python P/rows/X151/fixes/F18/step8/eq.py RUN.pkl       # in a tree at 0d99f070
python P/rows/X151/fixes/F18/step8/eq_compare.py RUN.pkl HEAD.pkl
```

After a merge that touches `tests/canonical/reruns-pending.md` or `recorded-before.md`, run
`mark_pending.py` and `record_stands.py stands.json` again from the branch. Both only add what is
missing.

## 6. What does not apply

`sparse-arm-support` is no registered `StudyRecord`: it has no `manifest.json`, no grid row and no
method-evidence section. So it has no interval-audit entry, no asymmetric-audit entry, no
clause-binding row and no support row of its own, and neither ledger lists it. Its first
registration changed only its record folder and its test module.

If the study fails, these claims are wrong and must change: the gates and controls paragraphs of
"Calibrated variance propensity" and "Arm leverage correction" in `inference.md`, the "answers
X151-F18" sentence in `docs/roadmap.md`, and the `SPARSE_ARM_VARIANCE` clause in
`src/cleverly/_reruns_pending.py`.

## 7. A patch that waits for a decision

`plain-reason.patch` rewords the short reason of the `sparse_arm_plugin` label. The shipped sentence
says that cleverly widens the interval, which is false for the estimates that are only labelled. It
changes printed notes, so `schedules-and-intensity` and `msm-projections` must be executed again
with it.
