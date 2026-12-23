# X237 Part B plan review 2

**Verdict: amend then implement.** The structure is sound. The definition of `E` for weights must change before code, and section 4 needs its missing rows.

Read: [plan-b.md](plan-b.md) rev 2 at plans main `67e4b1a3`; code at cleverly-tmle `40bdbdc3`.
**Counts:** 1 blocker, 6 majors, 7 minors, 0 nits.
Scripts and output: [pilot/longitudinal/review2](pilot/longitudinal/review2). Each runs with `OMP_NUM_THREADS=1 .venv/bin/python <script>`; `inside.py` takes `OUT 3000 in-K2-n2000-b-0.8-sd4`
or `OUT 2000 in-K3`, and `weights.py` takes `OUT 1500`. Library fits, two processes.

## Findings of review 1

| finding | resolved? | note |
| --- | --- | --- |
| 1 limit for hazards and uneven risk | Mostly | The unit is right for unweighted rare risks. Open: weights (finding 1), common uneven risks (2), continuous outcomes (3) |
| 2 cluster gate | Yes | Section 2, tests, cell 31 and a control |
| 3 products across nodes | Yes | The flag and the count of treatment columns are stated. The test reads the rank |
| 4 study can pass while the claim is false | Partly | The second reading has no narrow controls to read against (7) |
| 5 moved rows | **No** | The remediation table says "All 49 studies are scanned". Four of them report "none counted", and at least four rows that move are missing (4) |
| 6 one reason per estimate | Partly | The compared `Support.width` creates a false reason (6) |
| 7 jackknife | Yes | The key holds the option (`_support.py:2413`), so the branch is feasible |
| 8 `history_width` | Yes | |
| 9 replay | Partly | The step can state the sentence twice (8) |
| 10, 11, 12, 13, 16 | Yes | |
| 14 tests | Partly | The logistic test cannot pass as written (10) |
| 15 rare cell of levels | Yes | |

## Findings

### 1. Blocker. The weighted `E` lets through fits that lose far more than the tolerance

Section 2 scales the events as `Σ w y · Σ w / Σ w²`. That gives an upweighted event the full weight of its stratum and divides by the average inflation of the sample.
When high weights and high risk coincide, `E` exceeds the plain count of events.

`weights.py`: two randomized visits, 8,000 rows, a 5% stratum with risk .6 and weight 5, the rest with risk .01 and weight 1, null effect, 1,500 draws (error of a ratio about .018).

| columns | rows (Kish), `d/m` | plain events | plan's `E`, `d/(4E)` | level SE/SD, coverage | contrast SE/SD, coverage |
| --- | --- | --- | --- | --- | --- |
| 1 | 1,320, .0008 | 75 | 167, .0015 | .999, .953 | 1.003, .956 |
| 8 | 1,309, .0061 | 77 | 171, **.0117** | .983, .943 | **.937, .935** |

Both limits pass with room. `weight_loss.py` agrees: the fit absorbs .089 of the residual variance where `d/(4E)` is .012.

*Why.* With weights the share absorbed is about `d Σ w³v² / (Σ wv · Σ w²v)`. With `v ≤ 1/4` it is at most `d Σ w³v / (4 Σ wv · Σ w²v)`.

**Remediation.** Define `E = Σ wy · Σ w²y / Σ w³y`, and the same for the complement; take the smaller. It is the plain count at equal weights, and it carries the bound `d/(4E)` through for any weights
(same `Σ v ≈ E` step). Here it is about 64, so 8 columns read .031 and are flagged. Two sums on the fit record are then not enough: record three for the target and three for its complement.
Add a test where weight and risk go together, a mutation back to the plan's formula, and a study cell (cell 18's weights do not test this unless they follow the risk).

### 2. Major. A common, well-predicted outcome passes both limits and loses more, and no cell runs it

Section 2 dismisses `Σ v < E` because "the residual share of the variance is small, which dilutes the loss". That is an argument for a level. In a contrast the spread of `Q` mostly cancels, so little dilutes it.
`kish.py` gives `(1 - F) d/K` at the edge of the rule for an index of standard deviation 4: .029 with a quarter on the plan and .036 with a sixteenth. At 6 it is .040 and .050.

`inside.py`, index SD 4, about 487 followers, `d/m` .018, `d/(4E)` .011:

| design | 2 columns: level; contrast; its coverage | 9 columns: level; contrast; its coverage |
| --- | --- | --- |
| 2 visits, 2,000 rows, 3,000 draws | 1.000; .994; .947 | .977; **.972**; .941 |
| 3 visits, 4,000 rows, 2,000 draws | 1.013; 1.000; .947 | .975; **.973**; .946 |

The excess over .02 is small, and each ratio alone is within its error of .98. The rule can stand. The sentence cannot, nor can "`1 - d/min(m, 4E)` bounds from below" without a size for the exception.
A strong history of the same binary state gives such an index.

**Remediation.** Drop the dilution claim. State the size of the exception (about .03 to .04 for an index SD of 4) in section 2, the docs and the rows' limits. Add a gated cell with a common outcome, index SD 4, at the rows
limit, beside its narrow control.

### 3. Major. `E` is meaningless for a continuous outcome and moves with the declared bounds

The plan gives `E` to a bounded outcome scaled to [0, 1] and says that an unbounded one "has no `E`". `LTMLE` and `SDR` scale **every** outcome. With no bounds they use the padded sample range (`OutcomeScaler.from_outcome`).
`records.py`: one lognormal outcome, 954 followers, 3 columns, `LinearRegression`, so the fits are equivariant to the scale:

| `q_bounds` | `E` at visit 2 | `d/(4E)` |
| --- | --- | --- |
| none | 110.1 | .007 |
| (0, 1e5) | 18.9 | **.040** |
| (0, 1e6) | 1.9 | **.39** |

The same regression changes label when the user declares wider valid bounds, which is what the package asks users to do. The text would also speak of "events" of a cost. The `SDR` target at visit 1 leaves [0, 1] (-.03 to .54),
where neither `E` nor its complement is defined. A test that "an unbounded outcome has none" contradicts the scaling.

**Remediation.** Count events only where the target is an event: a binary outcome, a hazard, survival, a cause, and a targeted prediction of one of them. A continuous outcome reads rows only, whatever its scaling.
Decide this from the data's family and not from the range of the target. State which `E` an `SDR` node before the last takes: none, or the events of the last node. For a quasi-binomial fit of a skewed scaled outcome, state the gap, and give cell 6 a skewed mean so that
it is measured. Test that the label does not change with `q_bounds`.

### 4. Major. Section 4 omits rows whose gated cells are past the limit in every draw

`cells.py`, 20 draws of each cell at its own `n`:

| row | cell | rows: median ratio, share past .02 | events: the same |
| --- | --- | --- | --- |
| `G28.g.gcomp` | `g_ice`, n = 2,000 | .0285 (5 on 175), 1.00 | .015, 0 |
| `G11.nodes4` | `boot_risk4_survival`, n = 1,000 | .036 as 2 fitted columns on 55 (.090 as the 5 offered), 1.00 | 2 on about 6, .08 |
| `G11.nodes4` | `rmst_survival`, n = 2,000 | 5 offered on 115, .043, 1.00; 2 on 115 is .017 | 2 on about 18, .03 |
| `G01` (percentile kind) | `boot_ey_end_of_study`, n = 1,000 | .042 (2 on 48), 1.00 | .026, 1.00 |
| `G05.in_sample` | `boot_ey_clustered`, n = 1,500 | .026 (2 on 75), 1.00 | .016, .30 |

`widths.md` already shows the first and the third study past the limit in its last column (.0296 and .0338). `G28.g.gcomp` has no larger calibration cell. `G46.sdr.sdr_categorical_k4` names a cell at n = 4,000
(`_support_rows.py:7650`) and is not listed either. The four `G29` rows (`parametric-gformula`) are not read at all. Under the plan's own stop rule each of these sends it back to a revision.

**Remediation.** Add these rows. Run the count over **every** cell that a row names, at that cell's `n`, before the declaration of the rule. Read `parametric-gformula`, the two band studies and `canonical-ltmle-competing` too. Change the
stop rule to one that can be met: a row found by this count joins the table, and only a row that loses its label goes back to a revision. Section 9 puts the list second and section 4 puts it first; make it first.

### 5. Major. The pair rule for events fails open

- **It can license almost anything.** `isotonic_t2` has 4 events in one replicate. If the count is about Poisson with mean 4, 1.8% of draws have none, so "the fewest units that 99.5% of the draws hold" is 0. `_answers` then accepts any fit with 2 columns.
  With event-free nodes left out it is 1 event.
- **It transfers a diluted loss.** The `survival_t5` cell reads five visits, and its first visit (17 events) carries a small share of the variance. A pair taken from it also licenses an estimate **at** visit 1, which that regression alone decides. "A passing cell that reads that
  regression" does not require that the regression matters there.
- 200 draws give the 99.5% point from one order statistic, and the 99.5% test itself turns on one or two draws.

**Remediation.** Take a pair from a cell where the regression governs the estimate, and apply it only to estimates whose horizon is at least that cell's. Put a floor on the units, for example one event per column. Where 99.5% of the draws do not hold that floor,
take no pair: let the label move and list it. Use 2,000 draws; only the masks and targets are needed. Add a test that a pair from horizon 5 does not answer horizon 1.

### 6. Major. A compared `Support.width` turns two estimates of one row into "two support rows"

Section 3 adds `Support.width`, "which the combination compares", and a withheld estimate "keeps `width` with no sentence", so its record stays supported. `_combine` treats supported records of one row as one only when they are equal but for the reason
(`_support.py:438` to `:452`). `records.py`, two supported `G01` records with different widths:

`equal widths: supported | different widths: experimental - This estimate combines estimates of two support rows.`

So a contrast of two withheld levels gets a false reason. The same follows for any supported estimate that records a width inside its limit.
The constructors at `_support.py:417`, `:453`, `:459`, `:5249`, `:5415` and `:5436` also build a `Support` without `width`, so the field is lost at the first contrast, target check or replay.

**Remediation.** Give the field `compare=False, repr=False`, as a carried datum, and let `_combine` choose the largest excess itself. State that only a width past its limit is stored. List the constructors above in the code table, each carrying the governing width.
Test a contrast and a band of withheld levels of one row, and `width` after a target check, a replay, and save and load.

### 7. Major. The second reading has nothing to separate width from size, and little power near the tolerance

- It says that "a narrow control on the same law tells the width from the size of the sample". The cell table holds one narrow control (cell 24, the easiest law). Yet `narrow.txt` shows why one is needed: the confounded three-visit `SDR` reads .973 at **3** columns.
  By the text, such a cell makes the claim "false for that design" although width is not the cause.
- `reading.py`: at 20,000 replications the flag fires with probability .06 at a true .975, .28 at .97, .66 at .965 and .92 at .96. So a silent reading shows a ratio above about .96, not .98. If all 31 cells sit at .98 exactly, one is flagged by chance with probability .14.

**Remediation.** Declare a narrow twin for each law family that the claim names: confounded `LTMLE` and `SDR`, hazard, uneven risk, weights, policies, clusters. Define the reading on the ratio of the two SE/SD values with its own interval, and adjust it for the number of cells. State the ratio it can detect. Add
the twins to the budget (about 8 cells at 20,000).

### 8. Minor. A replay can state the sentence twice

`replay_support` keeps the text of an experimental record, width sentence included, and `qualify_width` would append another in the replay's wording. A replay at the fitted bound must also reproduce the record exactly. **Fix:** say that the step replaces an existing width
sentence, as `replay_support` does for the truncation sentence, and that it is applied to `row_record` too.

### 9. Minor. "It reads no fitted value" is false for `E`

The target of an earlier node or a continuation is a later fit's prediction, as section 3 says itself. The sum of that target is a fitted value. It does not breach the nuisance standard: no learner's class, setting or performance is read. **Fix:** say so in section 2 and in `nuisance-learners.md`.

### 10. Minor. The logistic test cannot pass on its own law

The test wants the ratio to match `d/K`. On the uneven law `logit_exact.txt` gives .959 against .940, and .973 against .966. The other condition, above `1 - d/(4 Σ v)`, is near .85 there, so it is nearly empty.
**Fix:** compare with `Σ v h / Σ v` from the actual leverages, or state a tolerance that the control with constant `v` still fails.

### 11. Minor. `fit_continuation` has no fit record

It returns a bare array (`hazard_backward.py:788`) through a closure. `_NodeRegression` and `InitialHazards` do exist as carriers for the other fits. **Fix:** name where the sums of a continuation and of a pooled hazard are kept until the label step.

### 12. Minor. "Rows only" leaves two controls that cannot carry the condition

The rare-hazard control has `d/m` = .019, inside the limit on rows, so under that answer it cannot meet "every draw must carry the condition". The plan drops cells 25 to 27 only. **Fix:** under "rows only" drop that control, and check the uneven one's `d/m`. Drop the events tests and
the events column of section 4 too.

### 13. Minor. The pilots do not test a low `E` with weights, a scaled outcome or an earlier node

Section 2 defines `E` for all of them, and every cell of the pilot table is an unweighted binary outcome at the last node, or a hazard. **Fix:** say so beside the table, and after findings 1 and 3 pilot the weighted case.

### 14. Minor. Study learners count the columns offered

`MarkovCellMeans` is offered 5 columns at visit 4 and fits 2. Section 4 mixes the two counts ("the columns that `CellMeans` builds" against 5 from the scan). **Fix:** one column in the table for each, and the declaration for every learner in it.

## Checks with no finding

- **The step `v ≤ 1/4`, so `K ≥ 4 Σ v`.** Correct for equal weights. It also holds for any error variance `s²`, because the absorbed share is `d Σ s²v / (Σ v Σ s²) ≤ d/(4 Σ v)`.
- **The sentences below the pilot table** match `events.txt` and `rare.txt`. The new cell `ev-haz-n10000-d9` (`d/(4E)` about .026) reads 1.006 and 1.003, in agreement. `narrow-ltmle-conf-K3-d10` reads .976 and .976 against .995 and 1.001 at 3 columns: within the error of .98.
- **Hazards.** One regression over all plans: a plan with few events has small `v` and so small leverage. No contrary design found.
- **Reading `E` at fit time, masks before.** Feasible, apart from finding 11. Bootstrap replicates do not classify.
- **Jackknife branch, cluster indicators, order before the target check, helper beside `outcome_design`.** Feasible as written. The two callers of the design (`CovariateHistoryRows` and `outcome_design`) have the same columns without a policy.
- **Budget.** `timing.py`: one fit takes .56 s for cell 2, .42 s for cell 4, .06 s for cell 3 and .03 s for cell 24 on the shared machine, which fits about 40 CPU-hours before finding 7's twins.
- **Docs.** The list is complete for the rule. Findings 2, 3 and 9 add sentences.
- **Linear remainder.** Not applicable.

## Remediation, rev 3 (2026-12-23)

| finding | verdict | section and reason |
| --- | --- | --- |
| 1 | adopted, with another formula | Section 2. `E = (Σ wy)² / Σ w²y`, the Kish size of the events. `event_units.py` computes the loss exactly: it is `d / Kish(w v)` within .012 on six laws, so the bound from `v <= 1/4` is four times this Kish size. The third-moment form gives .020 against .019 on this law, and overstates the loss for light weights on high risk (.025 against a loss of .006). `weight_units.py` shows that the row count, Kish of `w`, is right as it is. Test, mutation and cell 33 added |
| 2 | adopted | Section 2, "Where the bound is not one", with sizes; cell 32 and its twin; docs and limits |
| 3 | adopted | Section 2, "When a target counts events"; tests on `q_bounds` and `SDR`; cell 6 |
| 4 | adopted | Section 4: the missing rows, the count over every cell as the first deliverable, and a stop rule that can be met |
| 5 | adopted | Section 4, "Pairs": governing regression, horizon, floor of one event per column, 2,000 draws |
| 6 | adopted | Section 3: `compare=False, repr=False`, and the constructors |
| 7 | adopted | Section 6: nine narrow twins at 40,000 replications, a reading on the ratio, and what it can detect |
| 8 to 14 | adopted | Sections 2, 3, 4, 5, 10 |
