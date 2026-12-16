# X142 part 3 plan: the point memory budget for continuous treatments

Rev 1, 2026-12-16. Owner: X142. Source: X136's handover (`audit-evidence-X136.md`): B3
(cleverly-tmle #1172) refuses `max_memory_bytes` on a point fit of a continuous treatment, and
the default memory check skips that fit. The reason given was that "its density table and
density-ratio stacks are not modelled". Part 2 (#1187) and 9y (#1189) changed how the fill and
the stacks are built, but not the arrays' sizes, so the gap is still open. This is a guard
change: no estimate moves.

## 1. The gap and the pilot

`TMLE._point_memory_scope` (`tmle.py` near 5416) returns a refusal subject for every point fit
whose treatment is continuous, unless it is a continuous-dose MSM alone. For such fits:

- `max_memory_bytes=` is refused;
- the default check (which compares the prediction with the available memory) does not run;
- only the binned density's own check, `_refuse_unaffordable`, runs. It counts the hazard
  table alone against the available memory and ignores `max_memory_bytes`.

Pilot (`part3-pilot/`, main 49e97c4d, X136 B4's cell: continuous `A`, two `Shift` policies,
3 folds, `LogisticRegression(max_iter=200)`, `n_jobs=1`, traced peak in designs of `8 n p` bytes):

| route | n x p | peak | largest live array |
| --- | --- | --- | --- |
| binned density, `density_bins=10` | 20k x 100 | 15.48 | each fold's hazard table, 11.25 designs (13.3k rows, 25 hazards, 180k x 125) |
| binned density, `density_bins=10` | 50k x 100 | 14.05 | the table, 10.96 designs (24 hazards, 442k x 124) |
| classifier ratio (the default) | 20k x 100 | 4.28 (3.57 on the 9y branch) | the stacked design |
| classifier ratio | 20k x 20 | 6.72 | the stacked design (relative to a narrow design) |

The table is about 0.73 of the peak, and the density already knows its exact size before the
first learner. `_density_checks` computes the grid (core count refined to the hazards, here 10
to 24 or 25) and `_table_size` computes the records and columns, from which the refusal reads
`records x columns x 8`. The classifier's stack is `B r (t + p) 8` bytes, where `B` is the number of
stacked blocks `_stacked_design` takes (the observed treatment and each policy branch, as
`plan_classifier_ratio` counts them). The size is known once the folds are drawn. So nothing new has to be estimated. The guard only has to read these numbers
and calibrate its margin on them.

## 2. The change

1. **Counts.** `PointCounts` gains `mechanism: int`, the bytes the treatment mechanism's
   largest single fold fit holds beside the data:
   - on the density route, the largest fold's hazard table, from the `_density_checks` grid and
     `_table_size` on that fold's training rows (exact, not the `n (K + 1) / 2` approximation of
     `hazard_design_bytes`);
   - on the classifier route, the largest fold's stacked design, `B r (t + p) 8`, with `B`
     taken from the plan's block count.

   A new `_memory.mechanism_bytes(...)` helper computes both. It is called from
   `TMLE._point_memory_prediction` with the drawn folds, so the guard and the fit read the
   same grid. The helper draws no random numbers and fits no learner (the density's bin edges
   come from the observed doses only).
2. **Prediction.** `predict` gains a mechanism phase,
   `mechanism = held + k mechanism_bytes + shared + workers + vec + msm`, with `k` the fold fits
   running at once (as the nuisance phase counts them). The peak becomes
   `max(nuisance, mechanism, band, bootstrap, jackknife)`. A bootstrap replicate refits the
   density too, so the bootstrap phase adds `running * k * mechanism_bytes`. The jackknife and
   replicate phases add `running * mechanism_bytes`. For a binary or discrete treatment,
   `mechanism = 0`, so every existing prediction is unchanged (pinned by the golden values).
3. **Scope.** `_point_memory_scope` stops refusing a continuous treatment, with two exceptions
   that keep the refusal:
   - **tuned-cap policies**, whose tuner fits run in the preflight before the check;
   - **vector treatments**, which keep their own refusal because their per-component joint
     densities and `PredictionMemory` designs are a different model. Section 4 says why they
     stay out.

   The refusal sentence names what remains refused.
4. **The density's own check stays.** It covers every nested density fit, refits included, and
   reads the available memory. The docstring of `_refuse_unaffordable` and the
   `max_memory_bytes` docs state how the two checks divide the work.
5. **Docs.** The "Memory" section of `point-treatment-tmle.md`:
   - adds a row for the mechanism phase and its evidence;
   - states that continuous treatments are checked, apart from tuned caps and vectors;
   - updates `max_memory_bytes` in the `TMLE` docstring, the scope docstring and the
     `_memory` module docstring.

## 3. Calibration and measurements

The margin is recalibrated rather than assumed. New calibration cells are run through X136 A4's
harness (`external-review/.../evidence/X136/A4-calibration/`), with a `point_mtp_route.py`
beside its `point_route.py`. Each cell uses `p = 100`, L0 learners, two `Shift` policies, a
continuous dose, and records its resident (`n_jobs = 1`) or proportional (`n_jobs > 1`) set
peak above the prepared data:

| cell | route | n | folds | jobs |
| --- | --- | --- | --- | --- |
| C-d30, C-d100, C-d300 | density, `density_bins=10` | 30k, 100k, 300k | 3 | 1 |
| C-d100-j3 | density, `density_bins=10` | 100k | 3 | 3 (processes) |
| C-d100-dflt | density, default bins | 100k | 10 | 1 |
| C-c30, C-c100, C-c300 | classifier (default) | 30k, 100k, 300k | 10 | 1 |
| C-c100-j4 | classifier | 100k | 10 | 4 (processes) |
| C-dboot | density, `n_bootstrap=2` | 30k | 3 | 2 |

The records join `records.json`. Two new small cells, a density one and a classifier one at 20k x 100, join `CELLS`, the
traced cells of the bound test. `generate.py` regenerates `MARGIN` and `FACTOR`.

Acceptance:

- every checked record lies at or under its margined prediction;
- `FACTOR` is at most 2.5 (it is 2.0 now). If the continuous cells need more, the plan comes back
  for review rather than accepting a looser guard;
- the existing records' ratios move only by any change to `MARGIN`;
- the golden predictions of the binary cells are unchanged where `MARGIN` is unchanged.

These cells run on the cloud machine, which has 15 GB and 4 cores. The 300k density cell is
about 11 x 240 MB = 2.6 GB of table. The run is about 40 minutes, in one foreground run of this
thread. That is short enough that no runner brief is needed.

## 4. Alternatives considered

- **Model the table as `hazard_design_bytes(n, K, p)`.** This is wrong when the grid refines,
  because 10 core bins become 24 or 25 hazards. The exact grid is already computed, so it is
  read instead.
- **Fold vector treatments in.** A vector node fits one density per component, holds the earlier
  components' evaluated densities (`retained`), and holds `PredictionMemory` designs (9ab built
  the outcome designs by rows, not these). Modelling them is a separate count with its own
  calibration cells, and X143-C12d now reads 2.2 designs at 100k under the 8 GB line. Vectors
  stay refused, and the refusal says so. The plan review may decide otherwise.
- **Drop the density's own check in favour of the guard.** It would leave nested and refit fits
  unchecked, so both checks stay.

## 5. Tests

- `tests/unit/test_point_memory_guard.py`:
  - **Predictions.** Golden predictions cover a density cell and a classifier cell.
  - **Refusals.** A continuous fit with `max_memory_bytes` below its prediction refuses before
    any learner (spy on `fit_learner`), and one above it runs.
  - **Scope.** A tuned-cap policy and a vector still refuse the budget. Rewrite
    `test_a_continuous_treatment_refuses_the_budget_and_skips_the_check` to say what is still
    refused.
  - **Grid and stack bytes.** The mechanism bytes equal the bytes of the table the density
    actually builds (wrap `_long_expansion`, as the pilot does) for the largest fold, on a grid
    that refines. They also equal the stacked design `_stacked_design` builds.
- **Mutations** (each must break a golden value or a bound):
  - the table counted on all `n` rows rather than the largest training fold;
  - `k` dropped from the mechanism phase;
  - `hazard_design_bytes` used in place of the exact grid;
  - the classifier's block count `B` off by one.
- `test_the_traced_peak_lies_in_the_bound` gains the two continuous traced cells.

## 6. Studies and docs

**Studies.** No study moves: the guard changes no estimate and draws no random number.
`docs_impact` runs before the PR.

**Docs.** Section 2 item 5 lists the pages and docstrings to update.

## 7. Order

Part 3 waits for #1189 (9y): the classifier stack's size and the calibration cells must be
read on code with one stacked copy. Then come implementation, the calibration run, the
regenerated constants, implementation review, and the PR. 9z follows, and depends on X95.
