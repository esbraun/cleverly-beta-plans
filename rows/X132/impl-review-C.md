# X132 Part C, families PR: implementation review

**Verdict: merge after fixes** (no blocker; one major for the row, fixed before P0-C runs).

Reviewed: cleverly-tmle `git diff origin/main...HEAD` (7fec4e78..a0c21e02, six commits) against
plan C rev C4 sections 2.1-2.5, 2.7 and 4 items 1-4, 6. Reviewer: Opus, 2026-12-06.

| severity | count |
| --- | --- |
| blocker | 0 |
| major | 1 |
| minor | 5 |
| nit | 1 |

## Verified, no finding

- **Targeted run:** the three new test modules, `test_weight_calibration.py`, `test_sweep_coverage.py`,
  `test_plotting_result_matrix.py`, `test_learner_assessment_families.py`,
  `test_assessment_cache_budget.py`, `test_continuous_survival_memory.py`: 1938 passed (`-n 2`,
  12 min). Sweep coverage and the plot matrix pass with no new exemption.
- **Mutation controls run** (on the files, restored, sha256 verified): (i) event rows back in the
  censoring risk set at their own time (`_last_index` strictly -> through): the streamed-sums test
  and the tie/mean-zero test fail; (ii) the weight `c` dropped from the mediated `h` member: the
  weighted-`h` witness fails. Both controls bite.
- **2.1 mediation:** static members match `_Clever.y` (`_mediation_targeting.py:269-284`): `g` per
  compared arm; `h` at `a' = treated` weighted by unclipped `h(control)/g(control)` on the cross-arm
  block only (the equal-arm blocks' factor is 1; the name list test pins the absence); `r` per arm and
  level weighted by the initial OOF `q`, so `E[q/r | A = a', M, W] = 1`; compatibility on `g(a*)`
  groups with its sandwich chi-square; treatment codes are indices of `treatment_levels`, as
  `MediationTMLE._codes`. Incremental: tilt ratio `g_delta/g` and `g_delta`-weighted `h` per arm,
  read from the initial OOF `g`, note names the shrink bound. R-C3 divisor pin present.
- **2.2 survival:** traced the recorder: `Omega_k = 1/(pi S_c(u_k))` unfloored, increment
  `D Omega_k - Omega_{k-1}` and variance `Omega_{k-1}(Omega_k - Omega_{k-1})` are the martingale
  null form; tie rule (event rows strictly before `T`, censored rows through `C` with label 0)
  matches the engine's shift of events below tied censorings; both passes rebuild the same
  retention (deterministic replay is already enforced). Skip redraw: the global `level` is the
  cumulative `-log(1 - lambda)` with each row's head made relative to `1/pi`, zero-hazard steps can
  never be picked, runs are contiguous because `Omega` is monotone along a row. Probe (n = 400,
  2-fold, 349 tied times, 187 censorings): members tested with redraws; with `PAIR_CAP` patched to
  100 the record keeps no `omega`, sums are identical, the members switch to `endpoint_redraw` and
  print the largest step hazard. `lambda = 1` steps give `p = 0` with the count.
- **2.3 band variance deviation (asked):** the derivation is right. Linearizing SMD minus the
  estimated centre gives per row `K h_A - sum_a m0_a c_a` with `h_a = w_a c_a - g/S_a`; its mean
  given `(L, T)` is 0 and its variance `sum_a pi_a S_a h_a^2 - (sum_a m0_a c_a)^2`; the first term
  reweighted by `K/S_A` is unbiased. Off the floor it reduces exactly to the plan's
  `treatment term + sum K w^2 (1 - S) c^2`. The censoring row's `(K/S - 1) c` with variance
  `(1 - S)c^2/S`, reweighted to `K(1 - S)c^2/S^2`, is also right. The plan's form is the variance
  given the true centre, the shipped one the variance of the statistic actually standardized, so
  the deviation should stand. Shipping a normal band pending P0-C is defensible for the joint rows;
  for the censoring rows see MA1.
- **2.4 CL:** decision steps (`before = 1/prefix`, reached `before/pi`), departures end the path,
  contradictions stop the unit, censoring steps per segment `[entry, stop)` for a visit or death
  and through `stop` with label 0 for censoring; second pass replays the first pass's masks; heads
  make the exact skip ignore decision jumps. Probe on the sweep fixture: per-regime pairs 62,425 and
  39,387, no contradictions, visit and cumulative members built.
- **2.5 ATMLE:** `g` and `1 - g` on every pooled row with the bounds of `probability_bounds`,
  missingness at the row's own `(S, A)` with `(low, 1)`, controls-only omits arm 1 (R-C4), `cv`
  note, division pin of `atmle.py`.
- **2.7:** projection fits run A's point path (old branch removed); EP routes to `nuisance_fit`
  with its `g_bounds`; a curve without its fit gets `API_REDIRECTION`; ranking: R-C1 text and
  `KEEP_FITS_REFUSAL` on `keep_fits=False` (the real result carries `keep_fits`).
- **Check 7, early `return None`** (`_weight_refusals.py:166-169`): no fit of these families can hold
  a sampling or replicate design today. `MediationTMLE.fit` takes `MediationData` and the
  `MediatedTreatment` design refuses weights, cluster, strata and replicates; `TrialWithExternalData`
  refuses `replicates` and has no `phase_two`/`case_control`; the continuous-time estimators take a
  plain frame (`ContinuousSurvivalData`). The skip is not reachable.
- **Shared-test edits:** all three legitimate, not gaming. DR17 subtracts only the record's
  `omega` bytes (bounded by `PAIR_CAP`, pinned by the memory model) and keeps the 2.5x ratio on the
  rest; the family-size change 10 -> 18 follows from the members joining the mediation family; the
  cache budget entry names the new cached key with the same keep rule as the blip key.
- **Check 9, nuisance standard:** no learner added, nothing reads a learner's class or settings in
  the new modules, no study yet; docs not written (known).
- **Check 10:** survival storage is `O(n G)` plus `omega` only at or below the cap; the memory model
  counts the recorder's chunk, its vectors, the steps and `omega` in the initial, walk, final and band
  phases from an exact pre-fit pair count. Above the cap nothing `O(n M)` is kept. CL: see mi1.
- **Project rules:** no migration code apart from mi3; numpydoc present on the new public and private
  functions; no version-dependent syntax; tolerances on enumerated laws are exact-law (`1e-10`,
  `1e-12`), Monte Carlo ones seeded.

## Findings

### MA1 (major): the censoring rows' normal band is known to be miscalibrated on heavy censoring, and the planned P0-C cell would not see it

- **Where:** `src/cleverly/sensitivity/_balance_time_ipcw.py:78` (`_IPCW_FORM = "gated"`, one switch
  for joint and censoring rows), `:218` (censoring variance); plan C 5.2 band row.
- **State that fails:** the 2.3 probe in `progress.md` (heavy censoring law, extreme `1/S`): the
  censoring arm-1 rows have sd of z 1.5-3.6, so their Bonferroni findings fire far above nominal.
  The reweighted variance `sum K (1 - S) c^2 / S^2` is a heavy-tailed `1/S^2` sum, under-estimated on
  most draws when a few known rows have small `S` above the floor (the 5% floored-share rule does not
  bind there). Plan 5.2's band row runs "survival oracle, 2,000, floor near 5%", not the heavy-weight
  law, so the band gate can pass on a law where the defect is absent; and if it fails, the single
  `_IPCW_FORM` switch would also drop the joint rows, which are calibrated.
- **Smallest fix:** (a) add the heavy-censoring law (the one that gave sd 1.5-3.6) to P0-C's band
  row, gated family-wise per row kind; (b) split the switch into `_IPCW_FORM["joint"]` and
  `_IPCW_FORM["censoring"]` so the fallback can empty one kind; (c) optionally a label-light guard
  such as an effective-count rule on `c^2/S^2` shares, if P0-C shows the failure is localized.

### mi1 (minor): the CL memory model counts no stored `omega` when its bound passes the cap, though the regime's real pairs can be under it

- **Where:** `src/cleverly/survival/_step_runs.py:65`, called from `_memory.py:1011` with
  `step_pairs = _segment_cells(...)` (`longitudinal.py:2047`), the cells of every kept segment of
  every unit.
- **State:** a regime's pairs are only its followers' cells (fixture: 62k and 39k against one shared
  bound). When the bound exceeds `PAIR_CAP` and the regime's pairs do not, the recorder stores up to
  80 MB per regime that the model counts as 0, so `max_memory_bytes` can be passed unseen.
- **Fix:** in `step_runs_bytes`, when `pairs` is a bound above the cap, count `PAIR_CAP` (the worst
  case), as `censoring_steps_bytes(pairs=None)` does; the survival model is exact and needs nothing.

### mi2 (minor): the CL endpoint redraw spreads a run's Poisson points over decision jumps, and P0-C's tail gate covers only the survival form

- **Where:** `src/cleverly/validation/_weight_cl.py:313-322`.
- **State:** a (unit, bin) run that crosses a visit (a decision with `pi` near 1, or a non-decision
  visit) has `log(exit/entry) > hazard`; the count is right (`Poisson(hazard)`) but the points are
  placed log-uniformly over the decision gap, where no censoring step exists. Plan 5.2 gates the
  endpoint redraw on the survival heavy-weight law only.
- **Fix:** add a CL cell (cap patched) to P0-C's endpoint row, or store per-run segment heads (already
  kept below the cap) and place points over the censoring spans only.

### mi3 (minor): `censoring_steps` and `step_runs` default to `None`, against plan 1.2 and the compatibility rule

- **Where:** `src/cleverly/survival/engine.py:418`, `src/cleverly/survival/longitudinal.py:269`;
  readers `_weight_survival.py:471-473` (silently drops the cumulative members, changing the family)
  and `_weight_cl.py:371-373` (`zip(..., strict=True)` raises `ValueError` on `()`).
- **State:** every fresh fit sets the field, so the default only serves an old pickle, which CLAUDE.md
  rules out; on such a record the two families behave differently (silent omission vs crash).
- **Fix:** make both fields required (no default) and drop the `is not None` branch and `or ()`.

### mi4 (minor): the band family and the floored-share rule read the labels, against plan 2.3

- **Where:** `src/cleverly/sensitivity/_balance_time_ipcw.py:170-172, 220, 389, 395`.
- **State:** `share` and `expected` are reweighted by `K/S_A`, `se` and `constant` read the known rows,
  so a row's entry into the family depends on the arm and on who was censored; the plan says the
  rule is "decided from the scores and the retention, never the labels". A truly label-free form
  needs `S(tau)` on rows censored before `tau`, so the plan's wording is not attainable as written.
- **Fix:** record it as a declared deviation (progress log and the band docs) and let P0-C's
  family-wise cell measure it; no code change unless P0-C shows a size effect.

### mi5 (minor): the band tests state the `g`-omitted control but do not assert it; plan 4.2's floored-term mutation is absent

- **Where:** `tests/unit/test_balance_over_time_continuous_bands.py:119-124` (docstring: "without `g`
  ... sd of z 1.28"; only the shipped form is asserted).
- **State:** dropping `g` from `h` in `joint_form` would not be caught by an assertion that the
  mutant misses; plan C section 4 requires every mutation control to assert a value that differs from
  the shipped form's.
- **Fix:** in that test compute the variance with `g = 0` (a local copy of the formula) and assert
  its sd of z is above 1.2 on rows 0 and 3.

### n1 (nit): stale docstrings and comments say the continuous-time families are not read

- `src/cleverly/validation/_weight_calibration.py:1692` ("a family not yet read (mediation and the
  continuous-time families)"), `src/cleverly/validation/_learner_assessment.py:974` ("A family fit
  carries no inverse-weight reading"), `_weight_refusals.py` `weight_tools_refusal` Returns (names
  augmented-trial and mediation only) and the module docstring (Part C families still described as
  refused). Update with the docs pass.

## Pattern search (check 6)

- mi1: `censoring_steps_bytes` (survival) takes the exact pre-fit pair count, so only the CL site has
  the bound/actual gap.
- mi3: the two record fields above are the only new defaulted fields in the diff
  (`retention_at_time_other` has none).
- mi2: the survival endpoint redraw uses one contiguous run per (row, bin), so only CL is affected.

## Remediation (2026-12-06, row thread)

| finding | disposition |
| --- | --- |
| MA1 | (b) fixed: `_IPCW_FORM` is per row kind (`joint`, `censoring`), with a band note when a kind is descriptive; test `test_each_row_kind_falls_back_to_its_se_alone`. (a) plan C rev C5 5.2 adds the heavy-censoring band row, gated family-wise per row kind. (c) left to P0-C's reading |
| mi1 | fixed: `step_runs_bytes` counts `min(pairs, PAIR_CAP)` when `pairs` is a bound |
| mi2 | plan C rev C5 5.2 adds a continuous-longitudinal endpoint row (cap patched, tail gate) |
| mi3 | fixed: `censoring_steps` and `step_runs` are required record fields (`_Initial` too); the `is not None` branch and `or ()` are gone |
| mi4 | declared: validation-methods says the joint and censoring rows' eligibility and floored share read the arm and who was censored, and why a label-free rule is not attainable; P0-C's family-wise cells measure it |
| mi5 | fixed: `test_dropping_the_centre_s_reweighted_part_from_the_variance_fails` runs `joint_form` with `g = 0` (shipped sd 0.99, mutant 1.28 at the first horizon) |
| n1 | fixed: `inverse_weight_calibration` Raises, `_learner_assessment` comment, `_weight_refusals` module and function docstrings |

MA1 is major, so a narrow repeat review checks these fixes (guide/process.md, repeating a review).
