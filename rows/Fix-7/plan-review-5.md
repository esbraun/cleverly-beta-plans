# Fix-7 plan review 5 (rev 5)

**Verdict: implement.**

Plans commit read: `4094467` (`rows/Fix-7/plan.md` rev 5; diff against rev 4 at `fd848da`). Code:
cleverly-tmle `305c37c`. Scope: the remediation table of plan review 4, and the internal
consistency of the edited Part D SE-ratio table with the section 5 owner-close condition. Nothing
else was re-reviewed.

Counts: **0 blockers, 0 major, 0 minor, 1 nit.**

The I2-F interval was recomputed from `git show 305c37c:tests/canonical/refuter_sampled/trials.csv`
with `PYTHONPATH=. .venv/bin/python`, in a scratch copy that is not part of either repository.

## Previous findings

| # | review-4 finding | rev-5 fix | verdict |
| --- | --- | --- | --- |
| 1 | major: owner-close condition read only "below 1" | section 5 refuter row: closes only if all six pass and no row is a defect suspect under the Part D table, or each suspect's diagnosis finds no defect; every suspect is diagnosed after the run and before the registration PR | fixed. The condition now covers all three suspect outcomes (below 1, disjoint from I2-F, whole interval above 1.07). The 1.07 row itself does not repeat the consequence, but the close condition binds it, which is what the finding needed. See nit 1 for the diagnosis method |
| 2 | minor: sampled-row direction conflict; I2-F seed | evidence row now reads "any interval" and is listed as applying first; every other row is qualified "no independent evidence"; paragraph says "in any direction"; seed `stream_seed(STUDY, "fix7", "i2f-se-ratio")` declared | fixed. The 0.96 to 0.99 example now reads as agreement with I2-F under one row only. The declared seed exists (`tests/studies/evidence/seeds.py:58`; `se_ratio_interval` takes `seed=` at `performance.py:150`) and gives 2803228674 and an interval of 0.95787 to 1.08172 (ratio 1.01517), which matches the plan's "1.0152, about 0.958 to 1.082" |
| 3 | nit: Part E budget 9 to 10 CPU-h | Part E: proxy 2.14 at the A9 sizes, plus about 22% on the calibration scenes and primaries for `R_CAL` = 4,400 (4,400 / 3,600 = 1.22), about 11 CPU-h | fixed. It agrees with the summary table and names what was scaled |
| 4 | nit: confirmed departure left out coverage | Part E: "SE-ratio interval excludes 1 or whose coverage interval excludes 0.95"; none (0 of 31, review 4) | fixed |

## Part D table consistency

Every row with independent evidence (only the sampled `gaussian/ate` row) takes the "any interval"
row. Every other row falls in exactly one of four rows by the interval's position against 1: entirely
below, entirely above, or containing 1 (inside or leaving [0.93, 1.07]). The above-1 row splits on
the lower end at 1.07 ("at or below" against "whole interval above"), with no gap and no overlap.
Because all four other rows are qualified "no independent evidence", "this row comes first" is
redundant but harmless. The sampled row's reading in the paragraph (overlap means the two agree,
disjoint means a defect suspect diagnosed before the owner closes) matches the table row and the
section 5 close condition. No finding.

## New findings

### 1. Nit: the diagnosis method is named only for the below-1 suspect

The below-1 row says "diagnosed with paired fresh-seed arms". The disjoint-from-I2-F row, the
above-1.07 row, and the section 5 close condition say only "diagnosed" or "diagnosis". Write "paired
fresh-seed arms ("Red cells")" once in the close condition, or in each suspect row, so that all
three suspects take the same declared procedure.
