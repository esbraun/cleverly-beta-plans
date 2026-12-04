# mediation-incremental (X5 PR 2): pre-run design re-check, ipsi 3

**Verdict: run.** Every ipsi-2 finding is resolved the way its "if he adopts it" fix asked.
No finding below moves a threshold, an R, a seed, a stream or a verdict. Findings A to C are
text-level and can be fixed in the runner brief's commit or in the registering PR. None needs a
pilot or another review.

Scope: cleverly-tmle `claude/project-thread-6opwy9` at b7ca74d8 (diff 9367677b..b7ca74d8), plan
rev 9.0 (5.1, 5.4 and 5.6). I checked it against `property_verdicts.py` (`calibration_verdicts`,
`calibration_reading_verdicts`, `finish`), `properties.py` (the summary's coverage interval),
`red_cells.py` (`ACCEPTED_BY_EXCEPTION`, `AcceptedRow`, `OWNERS`, `findings`) and
`tests/canonical/declared_run.publish_run`. Read-only. The targeted tests (`-k "route or
reading_predictions"`) give 4 passed.

## Status of the ipsi-2 findings

| ipsi-2 | status | evidence |
| --- | --- | --- |
| 1 (amendment) | resolved | Plan rev 9.0: the end of 5.1's reading paragraph points to the exception, 5.4 says "fixed now ... except the calibration route of 5.6, amended after the ipsi-1 pilot by Eric's decision", and a new 5.6 bullet states the route with its owner's work and acceptance. The docstring heading now reads "plan 5.6, with the calibration route amended after the ipsi-1 pilot". `CALIBRATION_ROUTE` opens with the amendment and the decision. Nit: the plan's rev line names only 5.4 and 5.6, but 5.1 changed too. |
| 2 (conditions) | resolved | See below. |
| 3 (mechanism) | resolved | An `ACCEPTED_BY_EXCEPTION` entry plus an owner in `CLAIMS` is exactly the ledger's "exception that also has an owner". `AcceptedRow` holds `reason` and `replicates_sha256`. The owner comes from `OWNERS = owners(CLAIMS)`, which the route also has the registering PR add. `findings` then drops the `reporting` requirement for that key, and `fill` keeps the row in the ledger under its owner. `publish_run` copies the record before re-raising on the red gated verdict, so the result can land. The record stays `gated`. |
| 4 (claim) | resolved | The route and 5.6 say: no calibrated interval for that effect on S at n = 2000, an SE short by about 3 to 5%, coverage about 0.94, the heavy-tailed IC as cause. A row can only be taken when its point reading is below about 0.952, so the figure "3 to 5%" fits. |
| 5 (chances) | resolved, with one caveat (finding B) | The docstring records 0.35 to 0.39, 0.71 and about 1.00. `ROUTE_CHANCES` and `ROUTE_FAMILY` (0.996) are recomputed by a design test. I reproduced each figure. |
| 6 | fixed | `_Q_REMAINDER` now quotes −0.147. |
| 7 | fixed | `test_reading_predictions_are_the_slow_g_pilots_truth_cell_at_n_8000` reads the gslow CSV. It checks the six effect predictions and the five carried block predictions. |
| 8 | fixed | The docstring explains that the displacement row's `coverage` and `se_ratio` mean nothing, and that its `standardized_bias` and `bias` carry the 2.9/2.8 and 0.87/0.91 figures. |

## Finding 2 in detail: the conditions are computable and keep the diagnosis

- **`passed` is set before the route runs.** `summarize_properties` runs `calibration_verdicts` and
  then `calibration_reading_verdicts`, and calls `calibration_route` only after both.
  `calibration_verdicts` writes `passed` on every `interval_calibration` row. With
  `efficiency_band=None`, a positive row's verdict is just its SE-ratio leg and its coverage leg.
- **What the route takes.** It takes a red row when all of these hold:
  - the row is in `ROUTE_LABELS`, which match the declared cells `S_{de,ie}_x{0.5,2}__correctly_specified`;
  - `se_ratio_ci_lower < 0.93` and `se_ratio_ci_upper <= 1.07`;
  - `se_ratio_ci_upper >= ROUTE_BOUNDARY`, so the interval is not wholly below the boundary;
  - the Clopper-Pearson coverage interval is inside (0.92, 0.98) at both splits of the lost draws.
- **Each condition reads a column the run already writes.** None adds a new threshold:
  - `ROUTE_BOUNDARY` is `refusal_bounds(0.572, 8000)[0]` = 0.9518, the plan's own
    defect-suspect boundary;
  - the coverage check uses the same split rule as `least_favourable_reading`.
- **The diagnosis survives.** The old "coverage within 0.01" leg failed by construction. The new
  coverage leg is the band floor, 0.92. At the stage-2 coverages (0.940 to 0.944), a row passes it
  with at least 0.9996, even 0.003 lower. So the leg no longer defeats the shortfall it exists to
  admit.
- **The n = 8000 reading decides nothing.** It is not read by `calibration_route`, and the route,
  5.6 and the docstring all say it "decides nothing". Its rows are `diagnostic`, and they stay out
  of the gated mask.
- **The design test has witnesses.** It checks each of these cases: taken; wholly below 0.952;
  coverage below the band; failing at the upper end; a `te` row; an `S0` row; and green rows
  staying missing.

## Findings

### A (minor): a row the route takes still reads `calibration_reading = defect_suspect`

- **Cause.** The shared `calibration_reading` gives `finite_sample` only when the SE-ratio interval
  contains 1. A row the route takes has its upper end between 0.952 and about 0.98, so its
  `calibration_reading` is `defect_suspect`.
- **Effect.** The committed table will show `defect_suspect` and `finite_sample_shortfall` side by
  side on the same row.
- **Fix.** Add one sentence to `CALIBRATION_ROUTE` and to the `summarize_properties` docstring:
  for a row in `ROUTE_LABELS`, `calibration_route` is the declared reading and overrides the
  shared reading's `defect_suspect`. Add the same sentence to the evidence page text in the
  registering PR.

### B (minor): the designed chances are taken at the point readings, so 0.996 is optimistic

`route_chances` reproduces correctly: P(red) is 0.004, 0.187, 0.079 and 0.474, and P(taken | red)
is 1.000, 0.999, 1.000 and 0.992. Treating the coverage leg as independent does no harm here,
because it passes with about 1. The approximation leaves out three things:

- **The pilot's own error in the true SE ratio** (bootstrap SD about 0.006 at 16,000 draws). If I
  average over it with 40-node Gauss-Hermite:
  - P(red) becomes 0.015, 0.234, 0.122 and 0.478;
  - P(taken | red) becomes 0.999, 0.991, 0.996 and 0.97;
  - the family figure becomes about 0.983, not 0.996.
- **The heavy left tail of the SE-ratio estimate.** ipsi-2 noted that a few tail draws move the
  SD. That fattens the "wholly below 0.952" tail beyond what the normal model gives.
- **Scope.** The run reads its SE-ratio interval by bootstrap, not as `Z99*sqrt(max(c, 0.572)/R)`.
  That makes little difference here, because the four rows have c of 0.55 to 0.59. Also,
  "no S row reads a defect suspect" covers only the four de/ie rows. The S blocks and `te` rows
  (SE ratio about 1.00) are left out, and so was the 0.35 to 0.39 figure.

**Fix.** Text only:

- record "about 0.98 to 0.996 (point readings, and averaged over the pilot's SE-ratio error)";
- write "no S de or ie row" in the docstring and in 5.6.

### C (minor): the reading's cost is not in the plan's budget paragraph

- **What the reading costs.** At 4,000 draws the reading adds 4,000 fits at n = 8000.
  - Measured: about 1.1 CPU-h, at the pilot's 1.0 s a fit (about 6% of the measured 18.4 CPU-h).
  - In 5.4's accounting, which counts an n = 8000 fit as four n = 2000 fits: 16,000 equivalents,
    about 11 CPU-h on the plan's scale.
- **What the budget paragraph says.** It leaves out the reading, even at its old 1,000 draws.
  With the reading, the worst case at the coverage cap would be 410,900 equivalents (about
  286 CPU-h), just over the stated 280.
- **Why it is only minor.** The budget is restated with the cloud rate at declaration, and the
  measured cost is small.
- **Fix.** Add the reading's fits to the 5.4 cost paragraph.

### D (nit): "red only through the SE-ratio lower end" is enforced on a near-equivalent coverage interval

- **The difference.** The verdict's coverage leg reads the summary's survivors-only interval
  (`coverage_ci_*`). The route recomputes the coverage interval over survivors plus lost draws at
  both splits.
- **Where they agree.** With no lost draws they are identical.
- **Where they could disagree.** With lost draws, a row on the very edge could fail the
  survivors-only leg yet pass both split checks.
- **What else is not covered.**
  - A row turned red only by the property failure accounting stays `passed` in the summary, so it
    gets no route value. The route text still calls it a defect suspect.
  - The route test has no lost-draw case.
- **Fix (optional).** Also require `summary_interval(summary, index, "coverage").within(floor,
  ceiling)`, and add one row with lost draws to the route test.

### E (note, no action): what the route cannot tell apart

The route takes any red row whose SE-ratio point estimate is above about 0.93, the plan's
defect-suspect boundary. So a true defect that put the ratio at 0.93 to 0.95 would also be
taken. That is inherent to a 0.93 band edge, and the route is honest about it:

- the row stays red;
- no calibrated interval is claimed;
- the n = 8000 reading and S0 are published beside it.

## Did anything new break?

No.

- **The new column.** `calibration_route` is an object column, NaN except on red gated rows, the
  same pattern as `calibration_reading`.
  - `finish` touches only `passed` and `property_passed`.
  - `reported_verdicts` runs after the route and does not reach gated rows.
  - No shared reader keys on summary columns by name. `DIAGNOSTIC_PROPERTIES` in
    `test_method_evidence.py` lists families, not columns.
  - No other study calls `calibration_route`.
- **Streams and seeds.** The reading goes from 1,000 to 4,000 replicates on its own stream
  (`x5i-calreading`). Nothing has been run on that stream yet, so no seed or stream changes.
