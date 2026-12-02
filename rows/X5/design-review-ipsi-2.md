# mediation-incremental (X5 PR 2): pre-run design review, ipsi 2

**Verdict: fix first.** The remediation of ipsi-1 is sound except for one new piece,
`CALIBRATION_ROUTE`.

- **Resolved:** B1, M2, m1 to m5, N2, N3 and N5. M1's diagnosis note is also corrected.
- **The new n = 8000 reading family is sound as a reading.** Its roles, verdict handling,
  prediction source, streams, seeds and cost all check out.
- **`CALIBRATION_ROUTE` is not ready for a run, as written.**
  - It does not game the gate, but it departs from plan 5.1 and 5.6 after the pilot (finding 1).
  - Its two conditions cannot be computed as written, and the coverage condition mostly fails
    on the rows it exists for (finding 2).
  - It publishes a red row in a `gated` record, and it names no mechanism that allows that
    (finding 3).
- **Either decision needs one more text change.**
  - If Eric declines the route, it must be rewritten to the defect-suspect path.
  - If he adopts it, findings 1 to 4 must be fixed first.
- **No fix needs a pilot.** No fix moves a threshold, an R of a gated family, a seed or a stream.

Scope: cleverly-tmle `claude/project-thread-6opwy9` at 9367677b, diff b3f36870..9367677b. The
tree is clean, and the branch is checked out as I found it. I checked it against plan 5.1, 5.4 and
5.6, `mediation_static.py` (routes and readings), `tests/studies/evidence/red_cells.py`,
`declared_run.publish_run`, `registry.py`, `performance.py`, and the committed ipsi-1 pilot CSVs.

Probes (scratch, not committed):

- Targeted tests passed:
  - `pytest tests/unit/test_mediation_incremental_design.py tests/unit/test_study_provenance.py
    -k "incremental or provenance"`: 316 passed. This includes the new B1 test, the m2 pin and the
    `("reading", "S", "truth")` replication at n = 8000.
- Linting:
  - `ruff check` and `ruff format --check` are clean on the four files.
  - mypy reports the same errors in these files at b3f36870 and at 9367677b. They are
    pre-existing, and the diff adds none.
- An end-to-end property smoke on a throwaway record (seed 999001, 3 draws a group, through
  `generate_property_rows` and `summarize_properties`):
  - Every family is summarised, `calibration_reading` included: 11 rows, `diagnostic`, n = 8000,
    `passed` True, and `calibration_reading` NaN.
  - The two `__displacement` rows are written in `g_targeting_necessity_reading`.
- I checked `READING_PREDICTIONS` against `mediation_incremental_pilot_gslow.csv`.
- Monte Carlo of the route's conditions at R = 8,000:
  - Gaussian estimates, 20,000 runs, with the SE set at the row's true SE ratio.
  - Normal approximations at the run's SE-ratio SD.

## Status of the ipsi-1 findings

| ipsi-1 | status | evidence |
| --- | --- | --- |
| B1 | resolved | `PRIMARY_N = N` (`mediation_incremental.py:397`). `test_the_declared_run_reads_every_attribute_it_needs` calls `regenerate._arguments(study, here, None)` on both modules and checks `n` and `replicates`. It passes. |
| M1 | note resolved; route open | The rewritten `_SE_FINITE` is accurate: none refuses, the rows sit below 1 so the conservative reading does not apply, and a row needs about 0.952 to clear. The prediction is recorded only in part (finding 5). The route is new (findings 1 to 4). |
| M2 | resolved | `reported_scenarios=frozenset({LAW})` on the slow-g record. `performance.py:204-232` passes a reported scenario's truth rows by declaration. The docstring says so, and a test pins it. |
| m1 | resolved | The module docstring quotes the reviewer's probe (rejection 0.049 to 0.056, SE ratio 0.95 to 1.01). |
| m2 | resolved | `SLOW_G_CLAIMED = False`, pinned to `classify_committed()["slow_g_claim"]`. `slow_g_sentence` returns `None` unless the sentence is claimed, and its test covers both branches. |
| m3 | resolved | `__displacement` reading: untilted minus tilted `te[0.5]`, scale the tilted SE. The prediction is in the docstring (0.87 and 0.91 of the tilted arm's SD, 2.9 and 2.8 of its own). `g_tilt_role` refuses a displacement on any other effect. See finding 8 for the published columns. |
| m4 | resolved | The docstring now declares the families, the R values, the control predictions, the n5 figures (0.951, 0.916, 0.982), the targeting-necessity minimum (0.33), type-I, power, the primary (0.98) and the red routes. |
| m5 | resolved | The slow-g docstring cites the pilot's truth cell: 0.90 to 0.94 at n = 500, 0.97 to 1.02 at 2000, 0.96 to 1.00 at 8000, all matching the CSV. It names `X5-slow-g` and the `red_cells.CLAIMS` timing. |
| N1 | fixed, with a wrong figure | See finding 6. |
| N2 | fixed | A `STREAMS` comment explains why `x5i-controls` is not used. |
| N3 | fixed | The docstring states that the plug-in borrows the targeted fit's SE. |
| N4 | not addressed | ipsi-1 allowed this to be accepted as is. No action. |
| N5 | fixed | Both figures are recorded. |
| N6 | no change needed | |

## Findings

### 1 (major): `CALIBRATION_ROUTE` changes plan 5.1 and 5.6 after the pilot; it is honest, but it must be declared as an amendment

**What the route does**

- It sends a red S `de` or `ie` row whose SE ratio interval lies below the band, given the two
  conditions, to a finite-sample red.
- That red publishes with the `_SE_FINITE` diagnosis under a new owner row
  (`X5-ipsi-finite-se`).
- Any other red calibration row is a defect suspect, as before.

**What the plan says**

- 5.1: "Every SE-ratio failure below 0.93 and every coverage failure below the floor is therefore
  a defect suspect, and the finite-sample red exists only through over-coverage."
- 5.6 lists the run's readings as calibrated, conservative, "a finite-sample red on the full
  condition of 'Red cells' (5.1), with an owner row", or a defect suspect. The full condition
  needs the SE ratio's 99% interval to contain 1, which 5.1 shows a below-band row cannot meet.
- 5.4 says the IPSI reading rules apply at IPSI's R and that "all of it is fixed now, before any
  IPSI pilot".
- The static study has no such route. A defect suspect "blocks the family's interval for that law
  until diagnosed". Law S's under-coverage is "a documented finite-sample limitation read beside
  the gate, which is unchanged", and the n = 8000 rows are colourless readings
  (`mediation_static.py:119-120, 145-149`).

So the route adds a reading category for below-band rows after the ipsi-1 pilot was read. The
module docstring files it under "Reading, declared before the run (plan 5.6)". That heading reads
as if the plan already allows the route, which it does not.

**Is it gaming?** No, not of the gate.

- The band, the R, the margins, the screen and the cells are unchanged.
- A row the route takes stays red in the committed tables, and the calibrated claim for that row
  is not made.
- It matches the repository's own red-cell table (`docs/development/method-benchmarking.md`, "Red
  cells"): with no defect, the cell is published red with an owner row, and the route is declared
  before the run.
- The pre-run diagnosis exists (`DIAGNOSED`, `_SE_FINITE`), and the route only lets the run confirm
  it. That is more honest than the post hoc relabelling ipsi-1 M1 warned about, because it is
  stated before any run draw.

What it changes is a consequence, not the test: a no-defect red no longer needs a fresh
declaration and a repeat run. That is a scientific choice for Eric, not a gate change. But it
amends the plan, and 5.4 fixed the reading rules before any IPSI pilot.

**Fix**

- If Eric adopts the route:
  - amend plan 5.1 (the IPSI reading paragraph) and 5.6 in the same change, saying it was
    declared after the ipsi-1 pilot, at design review ipsi-1 M1, by his decision;
  - state the owner row's work and acceptance, as 5.6 does for `X5-conservative-se` and
    `X5-slow-g`;
  - reword the docstring heading so the route reads as an amendment, not as plan 5.6.
- If he declines it, replace `CALIBRATION_ROUTE` with the run-as-declared text of ipsi-1 M1 fix
  2: a below-band red is a defect suspect, and by 5.6 a no-defect red needs a fresh declaration.

### 2 (major): the route's two conditions are not computable, and the coverage condition fails on most of the rows it is meant for

**(a) "Coverage within 0.01 of 0.95"**

- The threshold 0.94 sits on the pilot's own readings. On stage 2 (16,000 draws) the four rows
  cover 0.9440, 0.9444, 0.9408 and 0.9401.
- The text does not say whether it means the point coverage or an interval.
- A pure SE shortfall lowers coverage to 2Φ(1.96 r) − 1. That is 0.938 at r = 0.9526 (`ie[2]`) and
  0.940 at 0.9596 (`ie[0.5]`). The pilot matches this: 0.9439 against 0.9440 on `de[0.5]`, and
  0.9411 against 0.9408 on `de[2]`. So the shortfall the route exists to admit breaks the
  condition by construction, on exactly the rows likeliest to go red.
- The chances at R = 8,000, on the stage-2 readings:

| row | P(red) | P(coverage ≥ 0.94) | P(coverage ≥ 0.94, given red), Gaussian |
| --- | --- | --- | --- |
| `ie[2]` (0.9526) | 0.47 | 0.52 (normal), 0.24 (Gaussian) | 0.04 |
| `ie[0.5]` (0.9596) | 0.19 | 0.96 (normal), 0.51 (Gaussian) | 0.05 |
| `de[2]` (0.9637) | 0.08 | 0.62 (normal), 0.67 (Gaussian) | 0.07 |

- The Gaussian model couples the SE ratio and coverage at a correlation of 0.76. The real IC is
  heavy-tailed: a few tail draws move the SD and barely move coverage. The stage-1 readings show
  this, with SE ratios of 0.935 to 0.952 alongside coverages of 0.941 to 0.947. So the true
  conditional chance lies somewhere between about 0.04 and 0.5.
- Either way, a large share of the reds the route is written for fail the condition. They then
  become defect suspects, which is the stuck state of ipsi-1 M1.

**(b) "The n = 8000 reading moving toward 1"**

- The text does not say whether it compares point estimates or intervals, or against which n =
  2000 figure.
- At 1,000 draws the n = 8000 SE ratio's SD is 0.021 to 0.024, and its 99% half-width is 0.055 to
  0.061 (`se_ratio_bootstrap_sd` in the gslow CSV). The movements it has to resolve are 0.01 to
  0.04.
- `de[0.5]`'s own prediction moves away from 1: 0.974 at n = 2000 (stage 2), 0.965 at n = 8000. The
  `te` predictions do too, from 1.004 to 0.963 and 0.965. These are noise at this R.
- The chance that the n = 8000 point estimate lies above the n = 2000 reading:

| row | unconditional | given the n = 2000 row is red |
| --- | --- | --- |
| `de[0.5]` | 0.34 | 0.77 |
| `ie[0.5]` | 0.86 | 0.96 |
| `de[2]` | 0.75 | 0.92 |
| `ie[2]` | 0.96 | 0.98 |

- So the reading cannot "show whether the S shortfall closes with n", as the docstring says. At
  1,000 draws a true ratio of 0.955 at n = 8000 and a true 1.00 give overlapping 99% intervals.

**(c) A reading decides the route.** Plan 5.6 says a reading has no colour. Here the n = 8000
reading decides between an owner row and a defect suspect, so it is a verdict, with no declared
rule and no designed pass.

**Fix** (only if the route is adopted)

- Replace the coverage condition with legs the run already computes. For example: the row's bias
  leg and coverage leg pass (the Clopper-Pearson lower end at or above the floor), and only the
  SE-ratio leg fails.
  - That says "the shortfall is in the SE, not a bias or a coverage failure" without a new
    threshold fitted to the pilot.
  - If a coverage condition is wanted, use one consistent with the diagnosis: the row's coverage
    interval contains 2Φ(1.96 r̂) − 1.
- Make the n = 8000 condition a declared rule computed by code, written as a column of the
  reading row, and pinned by a design test. For example: the n = 8000 SE ratio's 99% interval lies
  wholly above the run's region boundary (0.952).
- Size it before the run:
  - at 1,000 draws its half-width (about 0.06) is too wide for that rule to pass at a true ratio
    of 1;
  - at 4,000 draws the SD is about 0.012, and the extra cost is about 1.1 CPU-h at the pilot's
    1.0 s per n = 8000 fit.
- Record each row's P(the route admits it, given red) and the family's P(no defect suspect after
  the route) in the docstring, computed by the design test.

### 3 (major): the route publishes a red row in a `gated` record and names no mechanism for it

**Evidence**

- The main record is `publication_policy="gated"` (`mediation_incremental.py:627`).
- A red gated property verdict makes the driver raise. `declared_run.publish_run` then copies the
  record and raises again (`declared_run.py:99-130`).
- The ledger refuses a red row in a gated study: `red_cells.findings` says "is red in a study
  registered as 'gated'" (`red_cells.py:1655-1660`). The exceptions are a row in
  `ACCEPTED_BY_EXCEPTION`, an `AcceptedRow` that the project owner grants in writing with the run's
  `replicates_sha256`, and a study registered as `reporting`.
- `CALIBRATION_ROUTE` says only "published red ... under an owner row". It names no exception and
  no re-registration. The static study at least says "published under `reporting`".

**Consequence:** if the route fires, the registering PR has no declared way to land the result,
and the choice of mechanism falls after the run.

**Fix:** name the mechanism in the route now. The cleanest is the ledger's own: "An exception that
also has an owner only lifts the `reporting` requirement" (`red_cells.py:31-35`).

- Admit a route-qualified row by an `ACCEPTED_BY_EXCEPTION` entry with the owner
  `X5-ipsi-finite-se`.
- The grant is Eric's decision on M1, quoted in the route.
- Its `replicates_sha256` is filled in by the registering PR.
- Do not switch the whole record to `reporting` now: that would un-gate every family.

### 4 (minor): the route states no claim for a row it takes

**Evidence:** for a row the route takes, the route does not say what the contract and the evidence
page claim. The static study states law S's limitation in words ("covers about 0.94 at n = 2000,
inside the band and below nominal").

**Fix:** add one sentence. For example: "no calibrated interval is claimed for that row on S at n =
2000; the page states an SE short by about 3 to 5% and coverage about 0.94, with the heavy-tailed
IC as cause".

### 5 (minor): the M1 prediction is recorded only in part

**Evidence:** the docstring and `_SE_FINITE` give P(no S row reads a defect suspect) as "about 0.35
to 0.39". ipsi-1 asked for the whole range:

- 0.35 to 0.71, the upper figure on the 12,000 follow-up draws alone;
- about 1.00 halfway to nominal.

**Fix:** record all three figures. If the route stays, also record the chance after the route
(finding 2).

### 6 (nit): `_Q_REMAINDER` misquotes `q1 te[2]` on the extended pilot

**Evidence**

- The note says "q1+h1 te[2] -0.140 against q1 te[2] -0.139 on the extended pilots".
- `mediation_incremental_pilot_extended.csv` reads `S,q1+h1,te_ipsi[odds x2]` at −0.1403 and
  `S,q1,te_ipsi[odds x2]` at −0.1468.
- The engine pilot's two rows are identical (−0.1245).
- The conclusion, that `q1+h1` moves with `q1`, still holds.

**Fix:** quote −0.147.

### 7 (nit): no test pins `READING_PREDICTIONS` to its source

**Evidence**

- The six effect predictions match the gslow CSV's n = 8000 truth rows exactly: (0.965, 0.932),
  (0.984, 0.946), (0.963, 0.941), (0.981, 0.945), (0.996, 0.943) and (0.965, 0.937).
- But only the key set is tested.
- The five block predictions (1.0, 0.95) are the n = 2000 readings carried to n = 8000, since the
  slow-g pilot fits no block. The comment says so.

**Fix:** add an assertion that reads the CSV, as the static design test does for its predictions'
range.

### 8 (nit): the displacement row publishes meaningless columns

**Evidence**

- The row is written by `control_row` with truth 0 and the tilted SE. So its published `coverage`
  and `se_ratio` compare the tilted fit's SE with the paired difference. In the smoke they read 1.0
  and 2.2 to 5.2.
- `standardized_bias` is the displacement in its own SD, the "2.9 and 2.8" figure.
- The "0.87 and 0.91 of the tilted arm's SD" figure is not a column. It is the row's `bias` over
  the tilted row's own SD.

**Fix:** say both points in the docstring, as N3 did for the plug-in.

## The n = 8000 reading family (question 2): sound as a reading

- **Roles and verdicts.** Each row is `diagnostic`: `role_of`, `_replication` and `_cells_of`
  agree. `calibration_reading_verdicts(families=(CALIBRATION_READING,))` writes the SE-ratio
  interval, and `reported_verdicts` publishes the rows with no colour. The gated column
  `calibration_reading` stays NaN on them. Diagnostic rows get no failure-accounting row
  (`property_failures.py:3102`). The smoke confirms all of this.
- **Efficiency columns.** `ratio_columns` keys the bound by the cell's stem (`S_de_x0.5`) and
  scales it by √n from the row's own `n`, so the n = 8000 rows read against the right bound.
- **Prediction source.** The effect predictions are the slow-g pilot's truth cell at n = 8000
  (1,000 draws). It was fitted by `law.initial`, which takes `bound_at(len(frame))`, the same bound
  the run now uses.
- **The bound change.** `bound_at(2000) == BOUND` exactly (0.014709226893792438). `law.engine(...,
  bound=law.bound_at(n)).fit(static.mediation_data(...))` is what `law.fit` did. So every n = 2000
  fit is unchanged.
- **Streams and seeds.** `x5i-calreading` is a new stream, distinct from `x5i-calibration` and
  every pilot label (`x5i-pilot/ipsi-1`, tag `gslow_n8000`). Fits use `x5i-calreading-fit`.
  `_draw` takes n from the key, so frames are drawn at 8,000.
- **Cost.**
  - The run adds 1,000 fits at n = 8000 to 178,800 at n = 2000.
  - At the pilot's process times (1.0 s at n = 8000 against 0.37 s at n = 2000), that is about
    0.28 CPU-h on about 18.4 CPU-h, or 1.5%.
  - At 4,000 draws (finding 2) it would be about 1.1 CPU-h.
- **Its weakness is only its use.** As a colourless reading at 1,000 draws it is fine. As the
  input to a decision it is underpowered (finding 2b).

## Did anything new break? (question 4)

No regressions found.

- The targeted tests pass, and ruff is clean.
- The property smoke runs through every family.
- Provenance module completeness passes (`_mediation_static_law` was already a listed module).
- The slow-g record's `reported_scenarios` passes registry validation. Its failure bound still
  gates (`reported_bounds_gate` keeps its default), which is right.

## Verdict

**Fix first.** What is left is declaration text plus, if the route is adopted, one computed column
and one test.

- **If Eric declines the route:** replace `CALIBRATION_ROUTE` with the run-as-declared red path
  (finding 1), and fix findings 5 and 6. Then the study can run with no further review; the reading
  family may stay as a colourless reading.
- **If he adopts it:**
  - amend plan 5.1 and 5.6 and the docstring heading (finding 1);
  - make the conditions computable, with legs that do not defeat the diagnosis (finding 2), and
    raise the reading to about 4,000 draws if it carries the n = 8000 condition;
  - name the publication mechanism (finding 3) and the claim (finding 4);
  - record the route's designed chances (finding 5).

  The rewritten route then needs a short re-check before the runner brief.
