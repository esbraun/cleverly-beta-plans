# X131 Part C plan review 3 (plan-C.md rev 3)

**Verdict: amend then implement.**

Read: rev 3, reviews 1 and 2 with their tables, `pilot-c/`, review 2's scripts; code at
`4e179ed7` (`claude/project-thread-a3gr5k`). Most remediations hold. The NaN-padded full-history
per-step regressor is sized and powerful, and M1's global gate is right. Two study cells cannot
show the failure they exist for: M3, and LC as worded.

Counts: blocker 0, major 2, minor 5, nit 8.

## Checks run

Scripts are in `/tmp/claude-0/x131c-review3/`, run from `/home/user/cleverly-tmle` with
`OMP_NUM_THREADS=1 PYTHONPATH=src .venv/bin/python`. They use review 2's LD law and helpers, with
`n = 2000`.

- **R3-1** (`full.py`, 600 draws, `full.out`). 2.3's per-step design (step index, `W`, `A`,
  `L_0..L_5` with not-yet-measured columns NaN), Part B's default HGB, unit sums. Oracle size 0.050
  (survival) and 0.050 (censoring); out-of-fold hazard without `L_k` (LF2-type) 1.000; correct
  out-of-fold fit 0.008 (conservative, as 2.4 says); M1 (survival hazards read at `A = 1` for every
  unit, LD's `−0.5` effect) global 0.995, per-step 0.863; `same_half` on the **correct**
  out-of-fold fit 600 of 600.
- **R3-2** (`cap.py`, registered CT law, 20,000 units). Units and person-time past the cap:
  8.9% and 3.5% at `K* = 3`, 3.4% and 1.0% at `K* = 4`, 1.0% and 0.25% at `K* = 5`. The
  registered study's caps are 3 to 5 (`visit-cap.csv`).

## Findings

### 1. major: M3 runs on fits the honest test already rejects, so it cannot show the mutation

- **Location.** Section 6, row M3.
- **Problem.** M3 applies `same_half` to LF2's fits. LF2 is a power cell: P0 tunes it to reject near
  0.9 on the per-step survival reading, and R3-1's honest full-history test rejects it 600 of 600. A
  rejection in M3 therefore says nothing about the split. The cited evidence ("review 2: 300 of 300")
  comes from oracle arrays (review 2's V1), not from LF2. The cell also covers only the survival
  clock on `longitudinal`. The censoring clock and the CT design have no split control, although
  review 2 asked for both.
- **Fix.** Run M3 on null arrays: LO1's and CO1's true hazards, or LF1's and CF1's correct fits. On
  LF1-type fits R3-1 reads 600 of 600 against an honest 0.008. Cover both clocks on each family, and
  the visit clock on CT. Keep the gate at Wilson lower at least 0.90, and correct the cited evidence.

### 2. major: LC's "true hazards" can make the cell vacuous, and it records no contrast

- **Location.** Section 6, row LC; section 2.6, the clusters row.
- **Problem.** If LC's oracle reads the generating hazard, which is conditional on the frailty
  `z`, then `z` sits in `F_0` and cluster members' contributions are uncorrelated
  (`E[E(c_i−w|z) E(c_j−w|z)] = 0`). Unit and cluster sums are then equally sized, and LC passes
  whether or not the cluster code works. Only the hazard a fit targets, the one given the unit's own
  history (integrated over the frailty posterior), correlates them (`pilot-c/frailty.py` makes the
  same distinction within a unit). LC also records no unclustered statistic as a contrast.
- **Fix.** Define LC's oracle as the posterior-integrated hazard given the unit's own path, using a
  two-point frailty as `frailty.py` does. Name which clocks the frailty enters. Record beside it the
  same statistics with unit, not cluster, sums and splits, and require the unclustered Wald to sit
  above the size gate. If it does not, the cell cannot show the failure, and the frailty is
  strengthened in P0.

### 3. minor: section 3 builds the per-step design from the node designs, which apply `markov_order=`

- **Location.** Section 3 (`_clock_arrays`: "the per-step designs from the node designs"); 2.3;
  section 5, the `markov_order=0` witness.
- **Problem.** `LongitudinalData.with_markov_order` makes "nuisance designs read a window of the last
  nodes" (`longitudinal/data.py:1398-1440`). A per-step design built from those designs drops the
  older history, which is the opposite of 2.3's rule. The `markov_order=0` witness checks the
  design's width, but nothing records the global reading's rejection on review 2's V6 law, which
  review 2 finding 1.3 asked for.
- **Fix.** Build the per-step design from `data.with_markov_order(None)`'s history (or the raw
  columns), not from the fit's node designs. Add the V6-shape witness: `markov_order=0`, with a law
  reading `L_{k−1}`, where both readings reject.

### 4. minor: the CF cells are not exact nulls past the visit cap

- **Location.** Section 6, CF1 to CF5, CO1 and L1; 2.5, "The cap".
- **Problem.** Past `K*` the fit freezes `x_{K*}` while the CT law reads the current `L` and `A`,
  so both readings on segment `K*` test a real misfit: 1 to 3.5% of person-time (R3-2), likely too
  little to move CF1 at `n = 2000`, more at L1's 8000. CO1 cannot see it, so a red CF1 would be
  misread as a fitted-size failure.
- **Fix.** P0 records the past-cap share per draw and the CF1 rejection rate split by
  past-cap units. Alternatively, CF cells use a CT variant whose visit process stops below the
  smallest cap. State which in the declaration.

### 5. minor: P0 tunes law constants that size cells share

- **Location.** Section 6, the P0 paragraph; laws LD and CT.
- **Problem.** LF2/LF3's effect size is LD's `L_k` coefficient, which LF1, LO1, M1 and LC read;
  CF2-CF4's are the *registered* CT law's, which CF1 and CO1 read. Tuning one moves the size cells.
- **Fix.** Name per-cell variants (for example LD-h, LD-c, CT-d, CT-c, CT-v), each with its own
  coefficient that P0 sets. Or state that the shared law's constants stay fixed and the power cells
  are reported at whatever power they reach (R3-1 already reads 1.000 on LF2).

### 6. minor: M4 does not cover CT, and a red M4 is not a code fault

- **Location.** Section 6, row M4 and the red-cell readings.
- **Problem.** Review 2 asked for M4 on CF2 to CF4 as well, but rev 3 runs it on LF2 and LF3 only.
  On CT a Cox model without `L` is also misfit on the coarse filtration (selection makes the
  omitted effect non-proportional), so CF2-CF4's per-step power can be form-borne, which M4
  checks. The red-cell rule makes a red control a blocker, but a red M4 is about attribution, not a
  code fault. M4's replicate count is unstated.
- **Fix.** Add M4 on CF2 to CF4. Make a red M4 narrow the power cell's sentence ("detects a misfit",
  not "detects an omitted history covariate"), not block. Give M4 500 replicates like the
  mutations.

### 7. minor: refusing every regressor that cannot take NaN makes `regressor=` close to unusable

- **Location.** 2.3, Layout; section 3, `step_reading`.
- **Problem.** Every multi-step fit with a time-varying covariate has missing columns, so
  `LinearRegression` and most custom regressors are always refused, a narrowing from Part B. The
  missing pattern is a deterministic function of the step index (node `t`, segment `k`), itself a
  column, so a zero fill loses nothing. How the refusal detects NaN support is unstated. Also
  `LocalCalibration.where` (`diagnostics.py:1056-1072`, `.mean()` per column) gives NaN there.
- **Fix.** Pass NaN to regressors whose `sklearn.utils.get_tags(r).input_tags.allow_nan` is true
  (scikit-learn 1.9.1 here; `pyproject.toml` asks at least 1.8). Fill the others with zero and say
  so in the reading's text. Define `where` and `covariates` for per-step rows (`nanmean`, history
  column names).

## Nits

1. **Section 1, item 4.** `CensoredPIT.curve` and `LocalCalibration.curve` are typed `str`
   (`diagnostics.py:306`, `:945`). The `Literal` is `_pit.Curve` (`_pit.py:73`). `_local_seed`
   keys the curve as index 0 or 1 (`diagnostics.py:1041`), so `"visit"` needs index 2.
2. **2.5.** `jump_bound_share` and `visit_bound_share` are record fields that report shares
   (`survival/longitudinal.py:215-220`), not the bounds. Cite the bounding code (`JUMP_BOUND`).
3. **2.7.** Add the converse review 2 finding 1.1 asked for: the global reading can reject a fit
   correct given its window (`markov_order=`, `x_k`, the frozen window); also in the reading's text.
4. **2.3.** "a rejection there says the window is too short" overclaims on CT. A per-step
   rejection there can also be an omitted covariate or a form error, so name all three.
5. **Section 6, M1.** Fix the effect at LD's `−0.5` (R3-1: global 0.995, per-step 0.863, so
   review 2's "fails for sure" was wrong and rev 3's gate is right).
6. **Section 1, item 3.** Key the survival clock on the record (the fit holds `initial_hazards`),
   not on an estimator list. `msm=`, separable regimens and learned regimens ride on
   `LTMLE(hazard)` (`estimator.py:1705`, `:3429`) and are not named. Give one witness for them.
7. **Section 1, CT `"visit"` key.** Name the withheld case `K* = 0` (no visit modelled before the
   last target time), and say whether a fit with no censoring in the data withholds `"censoring"`.
8. **2.5 and 2.3.** Say which segment owns the jump at a visit time `s_{k+1}`: segment `k` for
   death and visit (pre-visit window), segment `k + 1` for censoring (post-visit window). The
   per-step regressors are read at that segment's start.

## Remediation check (review 2)

| finding | holds? |
| --- | --- |
| 1 major | partly. 2.1 is narrowed, and one full-history rule holds for both families (R3-1: sized 0.050, power 1.000). Section 3 contradicts that rule (finding 3), the V6 witness is missing (finding 3), and 2.7's converse is missing (nit 3) |
| 2 major | partly. M4 holds on LD. M3 sits on the wrong fits (finding 1), and M4 is missing on CT (finding 6). M1's global gate is confirmed (nit 5) |
| 3 minor | yes. 2.4 names the oracle cells binding, the red-cell readings are declared, and CF1 uses `CoxHazard("main")`, which is correct for the CT law (exp-linear in current `A`, `L`, `W`, constant in time). The cap caveat is finding 4 |
| 4 minor | yes, with the usability gap of finding 7 |
| 5 minor | yes. Weighted statistics have mean zero for baseline weights, and the witness is added |
| 6 minor | partly. The repeated-outcome witness and LF4's split tuning are done. LC is underspecified (finding 2) |
| 7 minor | yes |
| nits 1-4 | yes. Nit 1's bound names are cited by their share fields (nit 2 here) |

## Remediation (rev 4, 2026-12-06)

| finding | outcome |
| --- | --- |
| 1 major | adopted: M3 runs on LF1's and CF1's correct fits, every clock incl. the CT visit clock |
| 2 major | adopted: LC's oracle is the hazard given the unit's own history averaged over the frailty; the unclustered statistic is recorded beside it |
| 3 minor | adopted: the per-step design from `data.with_markov_order(None)`; V6 witness |
| 4 minor | adopted: CT's visits stop by design at `V` below every fold's cap (P0 checks) |
| 5 minor | adopted: per-cell law variants; P0 moves only them |
| 6 minor | adopted: M4 covers CF2 to CF4, 500 replicates, red narrows the power claim |
| 7 minor | adopted: unmeasured columns filled with 0 (the step index identifies them); the NaN refusal dropped |
| nits 1-8 | adopted |
