# Review of X4-finite-sample-plan.md

Reviewer: Opus (medium), 2026-11-11. Code at cleverly-tmle `3fa0ff10`. Reviewer scripts are in
`/tmp/claude-0/x4review/` (`passprob.py`, `tails.py`, `tails2.py`); the planner's `current.py`,
`verify.py` and pilot CSVs in `/tmp/claude-0/x4probe/` were rerun or recounted. No library code
was changed and nothing was committed.

Verdict: **implement after fixes.** The diagnosis is right and well evidenced, and moving the gated
coverage claim to an in-regime size is the right direction. But the plan applies the X39 rule in a
way that departs from X39 itself (it deletes the below-regime rows instead of keeping them as
reporting rows with an owner), and it applies the rule to one family when the same study has at
least one other gated Wald cell below twice its tail size. Both are fixable without a replan.

## What was checked and holds

- **Diagnosis numbers reproduce.** `current.py` and `verify.py` rerun: kappa 146.36,
  n_kappa 2,326 (arms 1,484 and 5,853); pattern curves 2,326 / 84 / 150 / 1,572 / 730; controls
  190 and 623 with limits 4.535 and 4.578; always-path cell probability 0.00146 (2.93 rows at
  n = 2,000); 528 of 1,000 diagnostic draws degenerate, coverage 0.835 there and 0.979 elsewhere;
  registered SE-quartile coverage 0.824 / 0.856 / 0.976 / 0.988, corr 0.285; at n = 8,000 coverage
  0.950. Pilot CSVs recount to 0.942 (SE ratio 1.005) for `both_correct` at 4,800 and 0.9475
  (0.986) for `P_C` at 4,800, streams 300,000 to 301,999, fitted with `sdr_family_fit`.
- **A finer split of the degenerate draws supports the mechanism.** On the diagnostic rows:
  empty cell (50 draws) coverage 0.860, mean SE 0.053; one row (149) 0.805, SE 0.060; two or more
  rows all Y = 1 (17) 0.647; all Y = 0 (312) 0.856, SE 0.055; mixed (472) 0.979, SE 0.076. The SE
  collapses whenever the cell carries no within-cell variation, and the conditional bias takes the
  sign of the cell's outcomes. The diagnostic's overall bias is -0.0024 +/- 0.0022, so the
  registered cell's bias interval just excluding 0 (lower end 1.1e-5) reads as chance.
- **Pass probabilities reproduce** (`passprob.py`): critical counts 925 / 1,380 / 1,835;
  Jeffreys-averaged pass 0.9953 and 0.9995 at R = 1,500, joint 0.995. R = 1,500 fixed before
  declaration from a probe is not buying a pass: at a true coverage below 0.90 a larger R lowers
  the pass probability. Choosing the *smallest* in-regime n keeps the cell as hard as the rule
  allows, which is the right choice.
- **Seeds.** `_seed` hashes the label through `stream_seed`, so `__n_4800` labels read fresh
  streams; the pilot's raw `sample(n, 300_000 + r)` seeds cannot meet a hashed stream in practice.
- **Comparator untouched.** The family has no R pairing; `--skip-reference` reuses the committed
  `lmtp` rows; `extra_artifacts` is empty for this study, so the flag is not refused; `gates.csv`
  and `timing.csv` are not deleted by the regenerate path (only failure files are). No
  provenance-revisions row is needed.
- **Complete regeneration is the right scope.** `testing-strategy.md` "Targeted reruns" requires
  a fixed design that preserves sample sizes and cells; a new cell at a new size fails that.
- **Routes (a) and (c) are rightly rejected** (see MINOR 3 for one wording fix). A new law that
  cuts the largest weight from 85 to 43 or 14 is "weakening the law" on the brief's never-game
  list. On (c): the TMLE-literature robust variance estimators (for example the substitution or
  targeted variance estimator of Tran et al., "Robust variance estimation and inference for causal
  effect estimation", J. Causal Inference 2023) plug in the fitted conditional variances
  w^2 Q(1-Q), which are zero in a degenerate saturated cell, so they read zero here too. A Jeffreys
  floor on Q in the variance only would help this discrete test learner but has no general form
  for arbitrary learners and no theory in the library; the bootstrap is barred for cross-fitted
  fits (X20). No estimator-side change has a clear benefit here, so not demanding one is correct.
- **The X39 rule does not excuse the other red cell.** The band members' largest n_kappa is 649
  (`ey_regimen[always]`), so the band at n = 2,000 is in regime and stays red under
  `band-finite-sample`. This is evidence the rule is not being used selectively to excuse reds.

## Findings

### BLOCKER 1. The plan deletes the below-regime rows, which is not what X39 does and is on the never-game list

The plan says route (b) is "the project's own rule for the same symptom, applied as written", then
removes `both_correct__n_2000` and `P_C__n_2000` from `FIT_SETS`, `PROPERTY_CELLS` and the summary,
and deletes the `X4-finite-sample` owner. X39 does the opposite with a below-tail-size Wald row:
`tests/long_horizon_design.py:wald_gated` says "Below it the Wald row reports", and the one such
row that fell below the floor (`long-horizon-sdr`, `sdr_categorical_k5_switch/ey_regimen[switch]`,
coverage 0.9133) stays in the published artifacts, in `tests/studies/evidence/red_cells.py` under
owner `X39-below-tail-size`, and on the roadmap's owner table (`docs/roadmap.md` line 555). The
AGENT-BRIEF never-game list names "dropping/relabelling cells" explicitly, and `both_correct__n_2000`
leaving while `both_correct__n_4800` enters is exactly that shape. The plan's own risk 2 sees the
problem but answers it with "the reading stays published through the diagnostic", which is weaker
than the registered artifact. It also retires `P_C__n_2000`, a passing gated cell, which removes
evidence for no gain.

Fix: keep both n = 2,000 fit sets on their committed labels and seeds (they redraw the committed
rows in the complete regeneration at no extra cost). Under the X39 reading, their bias clause and
reported-error screen stay gated, and their coverage becomes a reporting clause because n < 2
n_kappa. Add the two `__n_4800` fit sets as the gated coverage cells. Keep `both_correct__n_2000`
in the red-cell ledger with its coverage published, re-read as "reporting, below the tail size":
either fold it into the `X39-below-tail-size` owner (generalising that owner's text beyond
`long-horizon-sdr`) or keep `X4-finite-sample` with the new reading. `P_C__n_2000` passes the
floor, so it needs no owner, only the reporting label. Rewrite the file list accordingly: no
deletion from `red_cells.py`, `support_dispositions.py` or `_support_rows.py` (re-word instead),
`test_sdr_shortfall_reading.py` keeps its cell tests, the roadmap owner row is re-read rather than
deleted, and the cell count becomes 58 rather than 56. Make the family docstring's rule state the
three-size layout of the exact-ratio patterns (2,000 reported coverage; 4,800 and 8,000 gated).

### MAJOR 1. The rule is applied to one family; at least one other gated Wald cell of the study is below 2 n_kappa

The plan's guard and its statement "moves exactly two cells" cover only
`sequential_double_robustness`. Applying a rule that was written after X4's run, triggered by a
red cell, invites a selective-application objection unless it is applied to every gated Wald cell
of the study. The reviewer computed n_kappa (`C_KAPPA` 0.25, `kappa` and `n_kappa` of
`tests/long_horizon_sampling_sd.py`) for every exact-law gated Wald cell outside the family
(`tails.py`, `tails2.py`):

| cell | n_kappa | n | n / (2 n_kappa) |
| --- | ---: | ---: | ---: |
| `interval_calibration` static | 346 | 2,000 | 2.89 |
| dynamic | 144 | 2,000 | 6.94 |
| survival_h2 | 612 | 2,000 | 1.63 |
| competing_h2 | 600 | 2,000 | 1.67 |
| policy_mix | 213 | 2,000 | 4.69 |
| msm_identity (duration) | 379 | 2,000 | 2.64 |
| msm_logit (duration) | 394 | 2,000 | 2.54 |
| simultaneous band, largest member | 649 | 2,000 | 1.54 |
| root_n_and_efficiency static, smallest size | 346 | 1,000 | 1.45 |
| type_i_error, null law | 385 | 4,000 | 5.19 |
| power, static | 346 | 4,000 | 5.78 |
| **`weighted_calibration` selection_weighted (always vs never)** | **1,159** | **2,000** | **0.86** |

The weighted curve is `law.weighted_eif(..., OBS_WEIGHTS, base=SELECTED_PROBS)` under
`SELECTED_PROBS`; its SD equals the study's `EFFICIENCY_SD["static"]` (3.0457), so it is the curve
the cell's bound uses. That cell is gated on coverage and the SE-ratio band at n = 2,000, below
2 x 1,159 = 2,318. It passed (0.9378, lower bound 0.927), so uniform application turns no row
green, but it shows the rule as written does not stop at two cells. `mtp_up` (quadrature law) and
the two clustered labels (latent cluster law, misspecified GLMs) have no finite exact curve and
were not computed.

Fix: state the rule study-wide in the properties module and make the guard test iterate over
every exact-law Wald-gated cell (not only the SDR patterns), asserting n >= 2 n_kappa for gated
coverage and recording the cells it cannot compute (`mtp_up`, clustered) with the reason. For
`weighted_calibration`, either (i) keep the n = 2,000 cell with coverage reported and add a gated
cell at the smallest in-regime size (2,400 on a 400 step), sized by the calibration R rule of
the brief (the SE-ratio band needs pass probability >= 0.90 under perfect calibration; the current
R = 4,000 suffices) and with a probe on fresh streams, or (ii) give an explicit, theory-based
reason why the X39 rule does not apply to a weighted fit. Option (i) is the better one: it costs
about 4,000 fits and removes the selective-application objection. Recompute the family-wise pass
probability over all new gated cells (target >= 0.95).

### MINOR 1. The 400 step is not justified

X39 rounds on a 4,000 step (`tests/long_horizon_design.py:STEP`), which here would give 8,000 and
collapse the two sizes. The plan's 400 step is outcome-blind but chosen by the planner. Fix: say in
the declaration why 400 (for example: the smallest step that keeps the two gated sizes distinct
and the cell as hard as the rule allows), and pin it with `WALD_GATED_STEP` as planned.

### MINOR 2. `failure_probe` runs every fit set

`failure_probe(draws, start=...)` loops over all of `FIT_SETS`, so "run it on the two new fit
sets" either costs the whole study or needs a filter. Fix: add a `fit_sets` filter argument (or
run it over a filtered list in a script) and record the probe's scope in the design-test
docstring, which currently says the probe covered "every fit set".

### MINOR 3. Two mechanism sentences are not literally right under cross-fitting

"A degenerate cell has fitted value equal to its outcomes" holds for a cell with two or more equal
outcomes, but not for an empty or one-row cell: there the held-out row's training folds lack the
cell and `CellMeans` falls back to the training mean (`tests/discrete_law_longitudinal.py:588`).
The conclusion (no plug-in variance sees the cell's variance) still holds, as the split above
shows. Fix: reword the diagnosis and the "(c) cannot help" paragraph to "the cell carries no
within-cell variation, so no plug-in variance sees it", and add the per-stratum split (empty /
one row / all equal / mixed) to the diagnostic's `reading.csv` as the plan already offers.

### MINOR 4. Prose count sites need more than the number

`validation-grid.md` line 106 also says "the `both_correct` cell at n = 2,000 and the band are red
as finite-sample limits" and "sequential double robustness in four patterns with two controls";
`evidence.md` line 509 names `X4-finite-sample`. Fix: rewrite those sentences to the post-fix
state (under BLOCKER 1, the n = 2,000 cell stays published as a below-tail-size reporting row),
not only the count. `test_longitudinal_sdr_design.py`'s docstring "Every number here was fixed
before any registered run" also needs a dated exception for the re-declaration.

### MINOR 5. The guard's witnesses are adequate but should cover the reporting side

The three witnesses are non-vacuous: the retired size fails, dropping the EIF term gives 3,200
for `P_C`, and the pinned kappa and n_kappa catch a swapped curve or a moved `C_KAPPA`. After
BLOCKER 1 and MAJOR 1, add: (a) a check that every cell below 2 n_kappa has its coverage clause
reported, not gated (the mutation "gate the n = 2,000 coverage again" must fail it), and (b) the
weighted-cell witness (n_kappa 1,159 so 2,000 fails and 2,400 passes).

### MINOR 6. Declared red-cell route for the new cells

The route is sound. Add that a red at 4,800 is not followed by another size move: the rule has
already fixed the size, so a red there goes to an owner under the 2026-10-08 reading rule.

## File list check

Grep for `X4-finite-sample`, `both_correct__n_2000`, `P_C__n_2000`, `x4_both_correct`,
`sdr_shortfall` and `54/56` over `src/`, `tests/` and `docs/` finds no site outside the plan's
section 6, apart from the generated tables in `sequentially-doubly-robust-estimation.md` (covered
by regeneration) and the prose in MINOR 4. Under BLOCKER 1 several rows of section 6 change from
"delete" to "re-word" and `weighted_longitudinal`-side files join if MAJOR 1 option (i) is taken
(`FIT_SETS`, `FIT_SET_SIZES`, `descriptions.py`, the weighted docstring rows).
