# X237 Part B plan review 4

**Verdict: amend then implement.** The rule, `E`, the stated exceptions and the study stand. Two points of section 3 would give wrong labels as written. Both are changes of text, and neither needs a new derivation or pilot.

Read: [plan-b.md](plan-b.md) rev 4 at plans main `02db76d9`; code at cleverly-tmle `40bdbdc3`.
**Counts:** 0 blockers, 2 majors, 7 minors, 1 nit.
Scripts and output: [pilot/longitudinal/review4](pilot/longitudinal/review4), run with `OMP_NUM_THREADS=1 .venv/bin/python <script>`:
`cont.py hazard-time-varying hazard-time-varying-multinode` (`cont.txt`), `iso.py` (`iso.txt`), `n4.py` then `n4b.py` (`n4.txt`), `sizes.py` (`sizes.txt`), `lb.py` (`lb.txt`), and review 3's `who.py 20 isotonic-binding` (`isotonic_binding.txt`).

## Findings of review 3

| finding | resolved? | note |
| --- | --- | --- |
| 1 pairs for a continuation, `G14.competing` | Mostly | The row is right and the conditions can be met. The reader cannot apply them as described (finding 1) |
| 2 key of `NodeWidths` | Mostly | Plan, cause, horizon, visit and role are in the key. The horizons that read a continuation are wrong (2) |
| 3 g-formula models | Mostly | Rule, table of units, `_fit_response`, a test and cell 36 are there. Four sums do not serve a categorical target (3), and cell 36 cannot size a loss (6) |
| 4 "up to one point" | Yes | The three examples match `kish.txt`, `event_units.txt` and `persistent.txt`, under their own names |
| 5 readings of cells 20 and 33 | Partly | Cell 20 has 8 columns, but not at its size (5). The reading of cell 33 adds nothing to its gate (6) |
| 6 node bounds | Yes | One direction of the gap is not stated (7) |
| 7 cell 34 | Yes | |
| 8 path to the label step | Yes | Collector, constructor `:3375` and several pairs per unit are there |
| 9 weighted logistic test | Yes | |
| 10 expected values | Yes | |
| 11 "rows only", "longitudinal only" | Yes | Twins and z follow. Cells 25 to 27 and 33 to 36 are the right list |
| 12 stop rule | Yes | The rule is clear. Its two expected rows are not (4) |

The remediation table is true as a statement of what the text adopts, with the gaps above.

## Findings

### 1. Major. A pair can hide another regression, and can license the wrong interval kind

`NodeWidths.of` returns **one** regression, "the largest excess over its limit" (plan line 226), and a record stores one `width`. Section 4 answers a pair by role, visit, horizon and interval kind. Where the pairs are applied is not said. If they are applied to what `of` returns:

- *Masking.* The largest excess is answered by its pair, and a smaller one past .02 with no pair is never looked at. The estimate reads `supported`. Example: the pair of `G14.competing` answers visit 4 of horizon 4 at .029 per event, while a wide `pseudo_learner` at visit 1 is past at .025 per row.
  Part A avoids this: it drops the answered ratios first and takes the largest that **remains** (`_design_width.py:666` to `:672`). With pairs per visit and role the case is ordinary, because a late estimate reads many regressions. The same holds between the row count and the event count of one regression.
- *Kind.* Section 4 says "for the interval kind that the pair licenses". The code table gives a pair "role, visit and horizon" and no kind (line 231). `STUDIED_DESIGNS` is read by row only (`_design_width.py:665`).
  `G01` licenses Wald and percentile intervals (`_support_rows.py:5546` to `:5549`). Its pair would come from `boot_ey_end_of_study`, a percentile cell at n = 1,000 with 2 columns on 48 rows. Its Wald cell runs at n = 2,000 (`ltmle_properties.py:63`). Without the kind, a Wald interval at .042 column per row would read supported on evidence that no Wald cell gave.
- *Horizon.* `DesignWidth` gains plan, cause, visit and role, but not the estimate's horizon, and `qualify_width(record, width, kind, options)` receives none. So the pair rule cannot be applied there either.

No test in section 5 would fail for the first two.

**Remediation.** Make the reader `of(plans, causes, horizon, kind)`. It collects every ratio (each regression, rows and events) that the estimate reads, drops those that a pair of the row answers for this kind, role, visit and horizon, and returns the largest excess of the rest. Give a pair its interval kind.
A record is replayed or combined under a kind of its own, so say that `NodeWidths` is asked again for each kind, or store the width per kind. Bootstrap, band and replay each need this. Add three tests: two regressions past the limit with a pair for the larger one only; a percentile pair beside a Wald interval; rows answered and events not.

### 2. Major. An estimate at horizon `h` does not read the continuation of node `h`

Section 2 says "an estimate at horizon `h` reads nodes `1..h`" (lines 201 to 202), and a hazard or continuation has no horizon in its key. The continuation of node `k` is fitted on `at_risk(k + 1)` and holds the hazards of the visits after `k` (`hazard_backward.py:778` to `:790`, `:1451`). At horizon `k` the panel of node `k` has the single sub-node `k` (`:727` to `:728`).
So that continuation is read only at horizons **above** `k`. Under the plan's rule the estimate at horizon `k` also takes it.

This happens in registered rows. Over 6 draws of each primary (`cont.txt`):

| continuation | read by | `d/(4E)`, median | share past .02 |
| --- | --- | --- | --- |
| `G63.held.in_sample`, always, node 4 | horizon 5 only | .023 | 1.00 |
| competing panel, always, relapse, node 3 | horizon 4 only | .029 | 1.00 |
| competing panel, never, death, node 3 | horizon 4 only | .029 | 1.00 |
| `G63.multinode.in_sample`, always, node 2 | horizon 3 only | .026 | .83 |

`G63.held.in_sample` measures visits 1 to 5 and `G63.multinode.in_sample` visits 1 to 3 (`_support_rows.py:9025`, `:9114`). So horizon 4 of the first and horizon 2 of the second lose their label for a regression they do not read. No pair can answer, because a pair from horizon 5 answers horizon 5 or later. This breaks "per estimate", scope item 2.

**Remediation.** State it: hazards and iterated-mean nodes at visits `1..h`, continuations of nodes `1..h - 1`. Name what `visit` means for a continuation (the node that fits it). Add to the test "Per estimate" a fit whose only wide regression is the last continuation: the last horizon moves and the one before it does not, and the rule `1..h` for continuations must fail.
`G63.held.competing` also belongs in the table of section 4, by cause.

### 3. Minor. Four sums do not give the smallest class of a categorical target

The collector keeps `Σ wy`, `Σ w²y` and the same for the complement. A categorical covariate, a treatment with three levels and a g-formula hazard with two causes go to `_fit_response` as one `multi` model (`gformula.py:1514` to `:1519`, `:1557` to `:1569`), and "its smallest class" needs the two sums for each class.
A class with no row at a node, such as a cause that has no event at one visit, would give `E` = 0 and an infinite ratio.
**Fix:** two sums per class, and the smallest over the classes **present**, as `FittedModel.present` lists them. Test a three-level covariate and an absent cause.

### 4. Minor. The two rows named under the stop rule are misread

The plan expects `G31.isotonic` and the percentile kind of `G11.nodes4` to lose every label, "because their draws do not hold the floor". The rows' own cells say otherwise:

- **`G31.isotonic`.** "2 on 4" is horizon 2 of `isotonic-binding`, which that study reports and never gates (`isotonic_binding_properties.py:49` to `:50`). Its gated cell `projected_t1` is at horizon 1: .002 per event and .001 per row, past in no draw.
  The other gated cell, `isotonic_t2`, is on another law, in `point-survival-curve`. There plan `always` at visit 2 has 2 columns on about 60 rows (.033, past in **every** draw, so not "inside") and about 24 events (.020, past in half), with no fewer than 20 events in 20 draws. The floor holds, so pairs are possible in both units.
- **`G11.nodes4`, percentile.** Its measured visits are 2 to 4 (`_support_rows.py:9030`), and `boot_risk2_survival` gates visit 2: 2 columns on about 133 rows (.015) and 20 events (.025). Over 500 draws its .5% quantile is 10 events. At visit 4 the median is 9 events and not 6, the .5% quantile is 3, and .2% of draws fall below the floor of 2. So the floor holds at both visits.

The count that comes first would find this, but the text prepares the implementer to accept a loss that is not there. **Fix:** correct both rows, add `boot_risk2_survival`, and delete the sentence that names the expected rows. Count by cell, not by study.

### 5. Minor. Cell 20 cannot have 8 columns with 1,600 clusters

`d` is the most columns for which 99.5% of draws stay inside .02. With 1,600 clusters about 400 follow each plan, and 49% of draws have fewer than 400 on a given plan. The rule gives 7 columns, and 1,900 clusters are needed for 8 (`sizes.txt`).
**Fix:** 1,900 clusters or 7 columns. The reading loses nothing with 7.

### 6. Minor. What cells 33 and 36 can show is less than the text says

- *Reading of cell 33.* At a limit of .96 the reading flags half of the time only at a ratio of .9435, which is an SE/SD of about .936 beside a twin of .992. The family gate already fails there: it passes half of the time at .939. At the claimed size (.964) the probability is 0, and at .95 it is .10. "A silent reading rules out a loss of about 4.5%" is true of the other eight.
  **Fix:** say that for cells 32 and 33 a silent reading rules out about 6.5%, and that for these two the page's evidence is the measured ratio with its interval. The gate and the declaration can stay.
- *Cell 36.* A rare covariate holds little of the curve's variance: 2.5% to 17% of the residual variance for a covariate of risk .05 that moves the outcome by .3 to .8 (`sizes.txt`, equal rows). So a loss of .02 in its model moves the interval by at most .003 or so.
  **Fix:** say, as for cell 34, that it shows safety and not the size of a loss, and choose a strong effect.

### 7. Minor. Reading `E` before the scaling is not safe for a bound with a positive lower end

For a bound that starts at 0 the unscaled `E` is the smaller one, so the choice is conservative. For a bound such as (.3, .9) it is not. With 97% of the targets near .3 and 3% at .9, `E` is 1,291 before the scaling and 151 after it. The rule then allows 80 columns on 4,000 rows, where the scaled count allows 12 (`lb.txt`, a made-up law).
The scaled target is what the logistic regression fits, so its `v` governs. How much is lost depends on how uneven the scaled risk is, which was not measured.
**Fix:** keep the rule and state this beside the quasi-binomial gap that section 2 already names. A bounded fit seldom reaches a supported row, so no cell is needed. The test's three node bounds should all start at 0 or say why not.

### 8. Minor. `NodeWidths` is `None` for a bootstrap replicate, but its records need it

`estimator.py:8190` computes the widths once for the fit, and the collector is `None` when no width is read. The bootstrap records at `longitudinal/estimator.py:10440` then use the widths of the original fit. The plan does not say so.
**Fix:** one sentence, and a test that a percentile record names the events of the original fit.

### 9. Minor. Joint coverage of the draws under several pairs

A pair is "the most columns and the fewest units that 99.5% of the draws hold", for one regression and unit. A late estimate that needs four pairs (rows and events, two visits) can lose its label in up to 2% of the draws of its own cell.
**Fix:** require 99.5% of the draws to be supported with all of the row's pairs together, which is what the evidence test should check.

### 10. Nit. A broken sentence in the code table

Line 228: "the same for the complement. and `_fit_response` of the g-formula (`gformula.py:999`)" belongs in the parenthesis with the other fit functions. Cell 31 stands after cell 36 in the table.

## Checks with no finding

- **Section 2, claim and exceptions.** The claim names the condition (residual variance spread over many rows), gives examples as sizes found and not as a maximum, and does not contradict "for the designs named above".
- **Collector.** The fit functions named are the ones that call the learners, `_fit_response` included, and Part A's columns need no fit.
- **Pair conditions** can be met for the outcome node and the hazard, and for a continuation at the last horizon.
- **Second reading.** z = 3.29, and .76, .96 and .10 at .96, .955 and .97 are right. The error of the ratio is .005.
- **Expected values.** .97 and .956 agree with `review2/inside.txt` and `event_units.txt`, and an SE/SD of .956 passes the gate of .93 to 1.07 at 40,000 replications.
- **Budget.** 20 cells and twins at 40,000, 25 cells at 20,000, cell 35 and its twin at 20,000 and 11 controls at 8,000 make 1,428,000 fits.
- **New numbers of section 0** (ladder, survival at each visit, `gcomp`) match the pilot files.
- **Leftovers.** None beyond finding 10.

## Remediation, rev 5 (2026-12-23)

| finding | verdict | section |
| --- | --- | --- |
| 1 | adopted | Section 3: `of(plans, causes, horizon, kind)` drops answered ratios first, and a pair names its interval kind; three tests in section 5 |
| 2 | adopted | Section 2: continuations of nodes `1..h - 1`; a test and its mutation; `G63.held.competing` in section 4 |
| 3 | adopted | Sections 2, 3, 5: two sums per class, smallest over the classes present |
| 4 | adopted | Section 4: both rows corrected, the sentence deleted |
| 5 | adopted | Section 6: 1,900 clusters |
| 6 | adopted | Section 6: what cells 32, 33 and 36 can show |
| 7 | adopted | Section 2 and the test's three bounds |
| 8 | adopted | Section 3 and the test of kinds |
| 9 | adopted | Section 4 |
| 10 | adopted | Sections 3, 6 |
