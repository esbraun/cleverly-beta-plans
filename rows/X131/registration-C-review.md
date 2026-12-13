# Review of X131 Part C registration design (Opus, medium effort, 2026-12-07)

Read: `registration-C.md`, plan-C sections 2, 2.6, 2.7 and 6, the study driver (wt `b9f8991f`), `gates.csv`, `property-replicates.parquet`,
`_interpretation.py` (Part A/B rows, `_longitudinal_configuration`, `censored_pit_configuration`,
`CalibrationScope.mismatches`, `resolve`, `check_scope_containment`), `diagnostics.py`, `_path_calibration.py`.
I recomputed the ranges and refit one draw of LF1, LF5, LF6 and LF7 (n = 600) through `_longitudinal_configuration`.
Every rate the design quotes matches `gates.csv`. Every gate passed. No row rests on a failing cell.

## Findings

**M1 (major): the survival and censoring rows exclude LF5, so the registry's containment check fails.**
`_longitudinal_configuration` returns `outcome_family = result.config.outcome_kind` (`_interpretation.py:513`).
For a two-cause `from_time_to_event` panel that value is `"competing"`, not `"competing_risks"` (`longitudinal/estimator.py:1108-1125`).
The refit confirms it: LF5 gives `competing`, LF1 and LF6 give `survival`, and LF7 gives `binomial`.
With `{"survival", "competing_risks"}` (design l.58-61), every LF5 fit is descriptive.
Fix: use `"competing"` in the longitudinal rows, or map it in `path_calibration_configuration` and say which you chose.
Add `"competing"` to `_PLAIN_FAMILIES` (`_interpretation.py:2740`). LF7's `"binomial"` is correct.

**M2 (major): the clustered survival licence fails `check_scope_containment` unless LC is cited.**
The cluster check reads the clusters of the passing cells and flags any `clusters_min` that no cited cell reached
(`_interpretation.py:3063-3065`). LF1, LF5 and LF6 are unclustered, so `clusters_min = 200` (l.68) is flagged.
LC is the only evidence for that axis. Fix:
- cite `LC/path_pit` and `LC/path_step` in the two survival rows' study tuples, and build them as size `CalibrationCell`s;
- drop the l.53-54 rule that oracle cells are never cited per row, at least for LC.

**M3 (major): weighted fits would be licensed although no cell was weighted.**
`_longitudinal_configuration` never sets `weighted`, so it stays `False` (`_interpretation.py:485-531`; only the point path sets it, `:397`).
The scope's `weighted {False}` (l.62) therefore constrains nothing. No study cell used weights.
Plan 2.3's argument (mean zero for weights fixed at baseline) is theory without a measurement.
Fix: set `weighted` in `path_calibration_configuration` from `data.weights` (longitudinal) and `data._weight` (CT).
A weighted fit is then descriptive. Add a test that a weighted LTMLE fit prints no verdict.

**M4 (major): a treatment at several nodes is covered but never measured.**
Every LD and LT cell decides `A` at node 1 and holds it afterwards (checked: `is_held_node` is True for nodes 2 to 6).
So the survival clock always took the `.hazards[..., A_1, :]` branch of `_observed_hazards` (`_path_calibration.py:217-227`).
A fit that decides treatment at each node reads `InitialHazards.observed` instead, and its per-step design carries `A_t` at every step.
`test_path_calibration.py:608` is a witness of the code path, not a size measurement.
`nodes {6}` counts `n_times` (`_interpretation.py:530`), not decided treatment nodes, so it does not exclude these fits.
Fix: add an axis for the number of decided (non-held) treatment nodes, scoped to `{1}`, or a check before `resolve` that makes these fits descriptive.
Then state "treatment decided at baseline" in the sentences.

**M5 (major): the answers to Q4 and Q5 contradict each other (CT global censoring).**
Q4 keeps the visit global reading descriptive because "a verdict of passes would imply a power that no cell shows".
Q5 licenses the CT global censoring reading at n = 2,000. At that n, P0 measured a power of 0.05 to 0.21 against the declared drift.
That is evidence of almost no power, which is worse than no evidence.
On statistical merits the censoring-global row should start at `n_min = 8000`:
- CF5c passed there;
- size at 8,000 is shown by L1CT (`censoring_global` 0/500, Wilson upper 0.0076) and by CF5c's other clocks.

CT global survival at `n_min = 2000` is defensible (P0 read up to 0.77 at 2,000, and CF5d passed at 4,000), if the sentence says so.
Alternatively keep n >= 2,000 for both and license the visit global reading by the same argument. Pick one rule.
Also, the P0 rates quoted in the sentences (l.78-80) are not in a committed artifact, so "the registry test recomputes the quoted rates" (l.133) cannot cover them.
Commit the P0 curve or quote only declared-run numbers.

**M6 (major, mainly the sentences): every power cell ran on LD (LTMLE, one cause, a covariate measured after baseline).**
The rows extend power to competing risks (LT), to `SurvivalCTMLE`, and to the end-of-study `LTMLE` censoring clock (LF7). None of these has a power cell.
The declared red-cell reading ties power to "law families".
LF5's global survival size is 1/3000 (0.0003, against 0.018 on LF1), so the statistic behaves very differently on the LT grid. Power does not obviously carry over.
Minimum fix: the per-row sentences say that power was measured only on law LD with LTMLE.
Stronger fix, which I prefer for the global readings: give `SurvivalCTMLE` its own survival row on LF6's axes only:
- outcome `{"survival"}`;
- `covariates_per_row_max 0.001`;
- shares 0.3105 to 0.3940.

It was measured only with baseline covariates and one cause, and the product scope gives it widths and shares no cell ran.

**m1 (minor): the visit-step range is rounded inward.**
The minimum over CF1 is 0.5027518 (1827/3634). Rounded outward that gives 0.5027, not 0.5028 (l.91). As written, CF1's own minimum key falls outside the row.
All other ranges recompute exactly:
- survival 0.3105 to 0.5600;
- censoring 0.2085 to 0.4510;
- CF1 survival 0.3095 to 0.3810;
- CF1 censoring 0.0950 to 0.1535.

**m2 (minor): the CT row's scope is incomplete.**
Lines 72-80 omit `outcome_families`, `estimand_kinds`, `inference`, `treatment_kinds`, `arms`, `known_mechanism`, `coarsened`, `in_sample_adaptive` and `weighted`.
They give the width only as "CT's width".
- Specify `causes {2}` and `outcome_families {"competing_risks"}`, with the configuration setting `causes`. Otherwise `None not in {2}` and every CT fit is descriptive.
- Fix the width rule. Baseline plus time-varying (W1, W2, L) gives 3/2000 = 0.0015, consistent with the longitudinal rows. Baseline only, as in Part A, gives 0.001.
- Fix `coarsened` to the value the configuration writes. `_censored_family` (`:2743`) treats only `ContinuousSurvivalTMLE` as always censored, so `plain_scope` would otherwise print "no missing or censored data".

**m3 (minor): the share-axis lint does not cover the new rows.**
`_share_axis_problems` forces a restricted `observed_share_range` only for `_SHARE_METHODS` and `_CENSORED_PIT_KINDS` (`:2960`, `:3077-3097`).
Add the two path kinds, so that a path row without a share range fails the lint.
`plain_mismatches` says "observed events or censorings" (`:2913`); the visit clock needs its own wording ("visits per gap").

**m4 (minor): declared or empty censoring nodes are unmeasured.**
These are the `known_censoring_nodes` and `no_censoring_nodes` branches (`_path_calibration.py:262-270`). LO1 and all fits ran with every node modelled.
`known_mechanism` reads only the treatment (`:519-523`).
Fix: make the configuration set `known_mechanism=True` (or a new axis) when any censoring node is declared, so such fits are descriptive.
`repeats > 1` (`:252`) is acceptable on theory, because `repeats[0]` is itself an out-of-fold fit. Say so on the page.

**m5 (minor): the clock notes break `reason`'s contract.**
The notes go into `reason` (`diagnostics.py:1416`, `:1517`), but `reason` documents "why the test is withheld or prints no verdict" (`:301-302`).
Every CT reading carries `WINDOW_TEXT` (`_path_calibration.py:464`), so every licensed CT verdict would also have a non-empty `reason`.
Fix: when the reading is licensed, append the notes to `scope_sentence`, or move them into a `notes` field.

**m6 (minor): wiring traps.**
- `_longitudinal_configuration(result, estimand)` needs an estimand and reads `result[estimand].inference` (`:498`, `:518`). A reading has no estimand.
  Factor the shared axes into a helper that takes no estimand, as `censored_pit_configuration` does (`:654`).
- The claim that the configuration "raises on a result-shaped stand-in" (l.104) does not hold for the CT stand-in.
  `_standin` (driver `_standin`, about l.627) carries a real estimator, real data and `record.cross_fitted`, so a CT configuration read off them would succeed and license.
  That is harmless for the p-values, but the design should either accept it or check `isinstance(result, ContinuousLongitudinalResult)` explicitly.
  The oracle stand-in (`_oracle_result`, about l.680) does fail, with an `AttributeError`.
- Do not copy Part A's `except (AttributeError, KeyError, TypeError, ValueError)` (`diagnostics.py:712`) unguarded. It would silently make a real `SurvivalCTMLE` or `LT` fit descriptive on a bug.
  The registry test should refit one key of LF1, LF5, LF6 and LF7, plus CF1, and assert each is licensed. The design refits only LF1 and CF1, and an LF5 refit would have caught M1.
- After wiring, rerun a study smoke. `read_clocks` (driver about l.829) and M1 to M3 call `_path_pit` and `_path_local` on stand-ins, and any exception the reading does not catch would now crash an oracle cell.

**m7 (minor): the shares of the power cells lie outside their own rows.**
- LF4h survival: 0.596 to 0.666;
- LF4c censoring: 0.44 to 0.51;
- CF5c censoring: 0.202 to 0.231.

On a real fit, that power would print as descriptive. The precedent (`_share_axis_problems` docstring) allows this, but the page must state it as a limitation.

**m8 (minor): LC's per-step unit-sum contrast is 0.068 (Wilson upper 0.0748, at or below 0.075).**
Under the declared reading, clustering is therefore not shown to matter for the per-step test on LC. Only the global test shows it (0.172).
The per-step survival sentence must say so. The licence itself stands, because the cluster-sum size of 0.0535 passes.

**n1 (nit):** these wiring items in section 4 are already committed at `b9f8991f`; mark them done and verify rather than re-adding them:
- `registry.py`;
- `asymmetric_audit.py`;
- `interval_audit.py`;
- `descriptions.py`;
- `_support_rows`;
- `test_method_evidence.py:1393`.

**n2 (nit):** `_PATH_METHODS` includes `riesz_tmle` (`diagnostics.py:1328`). Name it with SDR, IPSI and `SurvivalDRTMLE` in the descriptive list.

## Section 5 questions

1. **SDR, IPSI and `SurvivalDRTMLE`: no**, for now. Statistically, a bit-identity witness would carry the evidence over exactly:
   the reading is a deterministic function of the clock arrays, and learners are not a scope axis.
   But no such witness exists. `test_path_calibration.py` has no SDR, IPSI or `SurvivalDRTMLE` test, so "witness-tested" (l.47) is unsupported.
   The plan's section 6 sentence assumed the witness. If an exact-equality witness at matched learners, folds and seed is added, license the censoring clock for SDR and IPSI, and cite the witness in the row's theory.
2. **`nodes {6}`: yes.** Longer paths change the per-step pooled design and the global test's interval spread. Also see M4: the axis that matters as much is the count of decided treatment nodes.
3. **Clustered survival from LC: yes, with conditions.** By plan 2.4 the oracle is the binding size check, because fitted cells are structurally conservative. LC (200 clusters of 10, frailty ±1) passes at 0.0525 and 0.0535. Conditions:
   - cite LC per row (M2);
   - add a fitted clustered `LTMLE` witness asserting that `clock.group` is the clusters and that the reading is licensed;
   - the sentence says it was measured on true hazards and with 200 clusters of 10. Cluster size is not an axis, and the asymptotics rest on the cluster count.

   The clustered censoring clock stays descriptive. LC censoring read 0.051, but it was declared a reading, so no upgrade after the fact.
4. **The visit global reading stays descriptive: yes**, consistent with Part A's rule that a licensed row needs a passing power cell. M2 is a code mutation, not a misfit, so it does not count as power. Keep that rule consistent with Q5 (M5).
5. **The CT global rows: survival at n >= 2,000, yes, with the sentence; censoring, no**, use `n_min = 8000` (M5).
   "Power does not bear on a false alarm" is true, but the licence's "passes" verdict claims detection as well. That is the design's own argument in Q4.

## What is left descriptive that the evidence licenses

Nothing that was declared as gated. Every candidate was either declared descriptive before the run or lacks a witness:
- LF6 censoring (global 0.012);
- LC censoring;
- the CT visit global reading;
- SDR and IPSI.

Keeping them descriptive is correct.
