# X237 Part B plan review 5

**Verdict: amend then implement.** One point of section 3 can give a wrong `supported` label, or a label that no pair can restore. It is a change of text and of one test. The rule, `E`, the limits and the study stand.

Read: [plan-b.md](plan-b.md) rev 5 at plans main `713cacdc`; code at cleverly-tmle `40bdbdc3`.
**Counts:** 0 blockers, 1 major, 2 minors, 2 nits.
Script and output: [pilot/longitudinal/review5](pilot/longitudinal/review5), run with `OMP_NUM_THREADS=1 .venv/bin/python rmst.py` (`rmst.txt`, 90 s).

## Findings of review 4

| finding | resolved? | note |
| --- | --- | --- |
| 1 masking, kind, horizon | Mostly | Masking, horizon and kind are right for a level at the time of the fit. They cannot be applied to a quantity built from the result (finding 1) |
| 2 continuations of nodes `1..h - 1` | Yes | Agrees with `hazard_backward.py:1451` (`at_risk(k + 1)`). `visit` is defined, and the mutation is in the tests |
| 3 classes of a categorical target | Yes | |
| 4 `G31.isotonic`, `G11.nodes4` | Yes | Numbers match `iso.txt` and `n4.txt`. One phrase on the projected level is wrong (finding 2) |
| 5 cell 20 | Yes | 1,900 clusters, 8 columns, about 475 follow |
| 6 cells 32, 33, 36 | Yes | |
| 7 `E` before the scaling | Yes | |
| 8 bootstrap records | Yes | |
| 9 joint coverage of the pairs | Yes | The sentence above the list still reads as one pair at a time (finding 4) |
| 10 broken sentence, cell 31 | Yes | |

The remediation table is true as a statement of what the text adopts. For finding 1 it does not say where the widths are kept.

## Findings

### 1. Major. The width of a restricted mean, a ratio, a contrast or a band is asked for under its own kind, but nothing keeps what is needed to answer

Line 228 says that `of(..., kind)` "is asked again for each kind that a record is combined, replayed or resampled under". Three other sentences prevent it:

- Line 232: `Support.width` holds **one** `DesignWidth`, and "only a width past its limit is stored". A ratio that a pair answered therefore leaves no trace.
- Line 242: `contrast`, `rmst` and a saved result "carry the record". `NodeWidths` is not kept on the result: section 3 names no field for it.
- `smooth_contrast`, `ratio_contrast` and `linear_functional` (`inference/results.py:812`, `:1598`, `:2013`) receive a mapping of estimates, and no result or fit. They run after the fit, also on a loaded one. `combine_support` receives records and a kind.

The kinds do differ. `Kind` (`_support.py:191`) has `derived`, `band`, `restricted_mean` and `restricted_mean_difference` beside `wald`, and `combine_support` checks the row under the kind of the new estimate. So:

- **Wrong `supported`.** A Wald pair answers a level. The level reads supported and stores no width. A band, a ratio or a contrast of it combines supported records, and reads supported on evidence of no band or ratio cell. `G63.held.in_sample` licenses both `wald` and `band`, and its pairs would come from Wald cells.
- **A label that no pair restores.** `rmst('always', 5)` of `G11.nodes4` reads supported today. It combines the four levels' records from before the target check (`results.py:938`). Over 400 draws of its own cells (`rmst.txt`), some regression that it reads is past .02 in this share of the draws:

| cell | n | horizon 1 | 2 | 3 | 4 | any |
| --- | --- | --- | --- | --- | --- | --- |
| `rmst_survival` (Wald), last visit, events | 2,000 | .00 | .00 | .28 | .88 | .91 |
| `boot_rmst_survival` (percentile), last visit, events | 1,000 | .72 | .86 | .99 | 1.00 | 1.00 |

  The members are wide as `wald` or `bootstrap` records, so their sentence is in the record before the sum exists. A pair of kind `restricted_mean` is never consulted.
- **The horizon of such a pair is not defined.** A pair answers "at the cell's horizon or later". The horizon of both cells is 5 (`RMST_HORIZON = grid.K + 1`), and the regressions belong to horizons 1 to 4, so a pair at horizon 5 answers none of them. `of` takes one `horizon`, while a restricted mean, a band and a working-model coefficient read several.
- **The word "kind" is open.** Section 4 says "interval kind", which can be `Kind` or the interval of a target (`wald`, `percentile`). Under the second reading a Wald pair from a restricted mean answers a Wald level. The evidence of an average then licenses its parts.
- **The table and the stop rule miss it.** The table of section 4 lists `rmst_survival` and not `boot_rmst_survival`. The stop rule counts "the row's measured targets", and restricted means are not among them: they are in `RESTRICTED_CALIBRATIONS`. The rule would stay silent while both restricted means of `G11.nodes4` lose their label.

**Remediation.**

1. Let the record hold what a later kind needs. `Support` keeps **every** ratio past its limit that the estimate reads, **before** any pair, with its unit, role, visit, horizon, plan and cause. Ratios inside the limit never matter. It also keeps the record from before the width check, as `row_record` does for the target check.
   Label and sentence are then derived for one kind: drop the ratios that a pair of the row answers for this kind, take the largest excess of the rest. A combination takes the union of its members' ratios, also when the records compare equal, and derives its own label. So no function needs the fit, and save, load and replay work.
   Storing `NodeWidths` on the result is not enough, because the functions above do not receive one.
2. A pair is keyed by `Kind`. A restricted mean is keyed by its own two kinds, and each ratio is matched at the horizon of the **member** that reads it. A pair from a coefficient or a band says that it answers only that kind of quantity.
3. Section 4: add `boot_rmst_survival` and `rmst_contrast_survival`. The stop rule counts measured targets, restricted calibrations and measured bands.
4. Tests, each on a loaded result too: a level answered by a Wald pair, whose band and ratio read experimental; a restricted mean with a pair of its own kind, supported while a member level is experimental; the same pair does not answer a level.

### 2. Minor. The projected level at horizon 1 does read horizon 2

Section 4 says that the 4 events of `isotonic-binding` "are its horizon 2, which no gate reads" (line 283). The gated cell is the **projected** level, and `_project_fits` (`longitudinal/estimator.py:4893`) averages it with horizon 2 whenever the curve decreases. Its companion cell `binding_witness/never_t1` requires that this happens in at least 25% of the draws.
What is true is that the influence curve, and so the standard error, stays that of horizon 1. The plan nowhere says which regressions a projected level reads, so an implementer has to choose.
**Fix:** say that a projected level takes the width of its own horizon, because the projection moves the point and not the curve that the width shrinks. Correct the phrase to "no gated standard error reads". The unprojected levels follow the same rule.

### 3. Minor. The point rows have pairs without a kind

Line 233 adds the interval kind, role, visit and horizon to a pair of `STUDIED_DESIGNS`. That table also holds `T11.in_sample` and `T12` (`_support_rows.py:10138`), and `T12` licenses `wald` and `derived`. The point reader has no kind and stores one width per fit, and line 244 says that `Classification.design_width` does not change.
**Fix:** say that these fields are `None` for a point pair and that `None` answers every kind, so that Part A keeps its labels. Require all of them for a longitudinal pair, and test both.

### 4. Nit. Two rules for the size of a pair

The paragraph "Pairs" takes "the most columns and the fewest units that 99.5% of the draws hold" for each unit, and the fourth condition asks for 99.5% with all pairs together. Pairs built by the first can fail the second.
**Fix:** "that together keep 99.5% of the draws", and say that the first test, "stay inside", is over all ratios of the estimate.

### 5. Nit. "The last two" has lost its reference

In "When a target counts events" (lines 162 to 164), "The last two are sums of a later fit's predictions" now follows the g-formula and the categorical target. It means the continuation and the earlier node's prediction. **Fix:** name them.

## Checks with no finding

- **Collector.** Sums per class with the classes present cover the binary, categorical, constant and absent cases. One pass of the original fit serves the bootstrap records.
- **Reader for a level.** Dropping answered ratios first and then taking the largest is what `_design_width.py:666` to `:672` does. Rows and events are separate ratios. A lower bound meets no pair.
- **Pair rule** for role, visit and horizon: a pair names no plan or cause, which is safe because it compares columns and units of the same role.
- **Scaled count, cells 20, 32, 33 and 36, second reading.** The new text matches `sizes.txt` and `lb.txt`.
- **Form.** Every table has one number of columns throughout, and cells 1 to 36 each appear once and in order. No leftover of rev 4 was found beyond findings 4 and 5.

## Remediation, rev 6 (2026-12-23)

| finding | verdict | section |
| --- | --- | --- |
| 1 | adopted | Section 3: `Support.wide` holds every ratio past its limit before pairs and `Support.before_width` the record before the check, so each kind derives its own label from the record alone; pairs are keyed by `Kind` and interval at the member's horizon. Section 4: the restricted means of `G11.nodes4`, and a stop rule that counts restricted calibrations and bands. Section 5: the tests, on loaded results too |
| 2 | adopted | Sections 2 and 4: a projected level takes the width of its own horizon |
| 3 | adopted | Section 3: a point pair has `None` in the new fields and answers every kind; a test |
| 4 | adopted | Section 4 |
| 5 | adopted | Section 2 |
