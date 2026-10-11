# X23 progress log

Worktree `C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x23`, branch `agent/beta-x23`,
built on `agent/beta-f4` at `fe8fd1b1` (F4 + main with RM36). X18 and X20 not merged yet.

## Setup (2026-10-02)

- Branch at fe8fd1b1; venv `.venv` imports the worktree's `src/cleverly`.
- Deviation from the plan's setup: the plan said to start after F4 merges to main; the
  orchestrator branched X23 on `agent/beta-f4` instead. Roadmap edits deferred until X18/F4 merge.
- Baseline pins on the unmodified tree (`_x23_baseline_pins.py`, log `_x23_baseline_pins.log`):
  make_missing_outcome(n=400, seed=4), LinearRegression / LogisticRegression(max_iter=1000),
  cross_fit=False, random_state=0, estimands ey0, ey1, ate.
tmle ate 0x1.1c1481f05746cp+0 0x1.b500ad823e9e2p-4
tmle ey1 0x1.24249d3373fccp+1 0x1.7ad47c4091282p-4
tmle ey0 0x1.2c34b87690b2cp+0 0x1.81e703744dd2dp-4
drtmle_empty ate 0x1.1c1481f05746cp+0 0x1.b500ad823e9e2p-4
drtmle_empty ey1 0x1.24249d3373fccp+1 0x1.7ad47c4091282p-4
drtmle_empty ey0 0x1.2c34b87690b2cp+0 0x1.81e703744dd2dp-4
drtmle_randomized ate 0x1.1b733f0769a50p+0 0x1.b45a0a99daa01p-4
drtmle_randomized ey1 0x1.241ea3fe56ab4p+1 0x1.79a67cc02f91cp-4
drtmle_randomized ey0 0x1.2cca08f543b18p+0 0x1.82d00b80554e7p-4

## Code and tests (2026-10-02)

- 3641da08 Add composite-indicator DR-TMLE for missing data (code + exact law + E1-E21).
- e68a464a merged agent/beta-f4 (68739d13, F4 declaration completion).
- 57c0d36a tests: route pins, refusal rows, data layer, study route, sweep kinds.
- Baseline pins unchanged after the code (re-ran _x23_baseline_pins.py: IDENTICAL).
- Decisions and deviations recorded:
  - Plan 2.5 writes `D_dr = D* - [D_Q if "Q"] - [D_g if "g"]`; the code (and drtmle) pair
    `D*_g` (the Q_r term) with guard "Q" and `D*_Q` with guard "g". Tests follow the code.
  - `with_treatment` now accepts NaN on unrecorded rows and refuses NaN on a recorded one
    (plan said "unchanged"; a full-length replacement must carry the unrecorded rows).
  - `TMLE` with default or "all" estimands drops att/atc/ey_obs/par/paf on a missing
    treatment (as delta= drops par/paf for "all"); an explicit request is refused by name.
    DRTMLE keeps its own estimand rule (default includes att and is refused, as today).
  - Single `missingness_learner` serves both P(Delta_A=1|W) (design W) and pi_Y ([A, W]).
  - variable_importance takes no treatment_delta, so a missing candidate is a DataError at
    the container; no separate VI refusal added.
  - E18 per-arm reference: under the outcome drift eq (10) has a near-zero covariate and
    its fixed point is not numerically identified (both package and reference cap out
    2e-3 apart), so E18 runs guard ("Q",) under the outcome drift and ("g",) under the
    mechanism drift. Measured gaps: psi 8.8e-7, curve 3.3e-4; tolerances 1e-5 and 3e-3.
    Sign-mutation control added.
  - E7 identity witness needs guard ("g",) + bivariate (both-guard fits read the stored
    tilted mechanism, so the identity holds by construction there).
  - Sweep membership (E17): the five new kinds fail under none of M0-M10.
- Subset run (20 related test files, -n 2): 3743 passed, 5 failed -> all 5 fixed (tampering
  field, rule-order pins, the removed observational refusal row).

## Study harness and smoke (2026-10-02)

- Record `tests/studies/canonical_composite_drtmle.py`, properties
  `tests/studies/composite_drtmle_properties.py`, runner `tests/canonical/drtmle_composite/run_study.R`,
  `regenerate.py`, README; registered in `registry.py`; descriptions; band design rows in
  `tests/unit/test_simultaneous_cell_design.py` (p0 0.8832 / 0.8835 / 0.8220; crit 2.326 / 2.324 / 2.508;
  control power 1.0 at 2,400).
- Seeds 20262301 / 20262302 (git grep: unused).
- Primary smoke (`--replicates 8 --n 2000 --skip-properties --allow-failures --jobs 1`, scratch
  `_x23_smoke_out`): R `drtmle` accepts an NA treatment with the default DeltaA; the 3.3 fallback is
  NOT needed. First run failed only on study_collect's key (three scenarios share replicate
  indices) -> runner passes key = c("scenario", "replicate"). TMLE pairing (out$tmle vs composite
  TMLE): mean paired difference 3.6e-9 (binary) and 3.3e-11 (three-arm). DR-TMLE pairs: paired diffs
  <= 6e-4, margin use <= 0.19; 8-replicate "underpowered" verdicts are expected at that size.
- Power at the plan's n = 500 is 0.738 (EIF SD 1.808, ate 0.21) < 0.95 -> declared POWER_N = 1,000
  (planned power 0.957).
- Drifts: plan's Q -> 1-Q left three-arm both-wrong limits tiny. Searched (n=40k, one frame) outcome
  drifts {1-Q, 0.5, arm roll} x treatment drifts {WRONG_G, uniform, arm roll} x recording {wrong, true}
  (`_x23_limits3.log`); no pair moves both three-arm contrasts by 0.02. Declared outcome drift Q = 0.5
  (F4's coarsened drift), mechanism drift WRONG_G_* + WRONG_RECORDED [0.70, 0.95, 0.60].
  n=100k, seeds 7 and 8 (`_x23_limits4.log`), both-wrong minus both-correct on the same frame:
  observational ate -0.069/-0.082, binary ate -0.051/-0.052, three mid -0.093/-0.079, three low
  +0.002/+0.010; one-wrong cells |move| <= 0.002. Floors 0.035 / 0.025 / 0.040; the three-arm low
  both-wrong control is dropped (cannot discriminate), its positive cells kept.

## Replay (3.2) and cost

- Local replay, 2 replicates per scenario, vs committed replicates (round_trip): tmle-mar 0,
  mar-drtmle 0, multi-arm-drtmle 0, drtmle (canonical) 9.7e-17 — identical 9.7e-17 on the
  unmodified tree (68739d13), so pre-existing and not from X23. multi-arm-mar-drtmle has no
  artifacts yet (F4 study not run).
- Cost: R drtmle 23 s/fit (6 fits 139 s, loaded machine) -> ~15.5 CPU-h for 2,400; Python
  primaries ~1 CPU-h; properties ~8.1 CPU-h (`_x23_prop_cost.json`). Total ~25 CPU-h.
- Property smoke (2 reps/cell, `_x23_prop_smoke.log`): every cell fits; summarize refuses partial
  budgets by design.

## Commits (branch agent/beta-x23, not pushed)

3641da08 code+exact law+E1-E21 | e68a464a merge agent/beta-f4 | 57c0d36a route/refusal/data/sweep tests |
dba18c09 positivity composite covariate fix | 09bccf11 study declaration | 801bdb85 docs.
Checks at 801bdb85: ruff format/check clean, mypy clean, sphinx-build -W succeeded, prose 0 undecided,
X23 modules 450 passed (-n 2). Doc/evidence/provenance subset: only expected-red failures (F4's
multi-arm-mar-drtmle and this study's missing artifacts, grid rows, artifact links).

## STATUS: ready for merge/study. Remaining steps

1. After X18 and F4 merge to main: `git fetch && git merge origin/main`; resolve overlaps
   (X18 rewrites the observational refusal text and adds X23 rows; take nothing that re-adds the
   refusal). Remove X18's `_x18_dependent_apply.py` string "written yet; docs/roadmap.md X23 tracks
   this work." with its refusal/test if it landed. Re-run the I4 grep
   (`grep -rn "data\.treatment\b\|data\.observed\b" src/cleverly`).
2. X18 verdict page `natural-extension-verdicts.md`: set parts (a) and (b) owning row to shipped.
3. Roadmap (on the merged file): delete X23 grid row and `### X23`; F5 drop the X23 pointer (keep
   missing treatment for C-TMLE; DR-TMLE composite refusals shrink to evaluation=/nested, strata
   stays X8); F21 add: cross-fitted fit with a missing treatment or a cross-fitted composite fit
   stays refused at every target; fix every `#x23-` link (incl. F4's "X23's dependency").
   Then grep `X23\|#x23-` across docs src tests README.
4. Declared full run (clean pushed tree, nothing else running, thread vars = 1):
   `python -m tests.canonical.drtmle_composite.regenerate --output <scratch outside repo> --jobs 16`
   (~25 CPU-h, ~1.6-2 h wall). Copy artifacts in as LF. Then `python -m tests.studies.evidence.document
   --slug composite-missing-drtmle` to fill the page's generated blocks and measured table.
5. Add the `validation-grid.md` row for the study (from the artifacts), prose --update, sphinx -W.
6. Red cells: apply the declared reporting policy (diagnose positives as defects first; owner rows).
7. Final full fast suite `pytest -q -n auto --dist loadgroup`; open PR per pull-requests.md
   (body: the Q1 deviation — treatment_delta= declaration instead of "a missing treatment coded as
   a missing value"; the drift/floor/power declarations above).

## Review remediation (X23-impl-review.md, 13 findings) — commits f5188df5, 3a1de9b9

- F2: regimes (static, known W rules) and arm MSMs lifted on composite TMLE (DRTMLE refuses them as
  on complete data). Exact-law tests + omit-factor control. Study: ordinary_targeting cells
  binary_regime (truth 0.67) and binary_msm (truth = ate). learned_rule stays refused ("no composite
  derivation ... cross-fitted (roadmap F27)"); intermediate wording names the missing derivation.
- F3: exit_reason/rounds on every property row and package primary row; fit-exits.csv extra
  artifact; method page states a capped fit counts as is. max_outer unchanged (100).
- F6: drift docstring corrected (40k search facts). Dedicated low both-wrong control: mu arm-roll,
  uniform g, WRONG_RECORDED; same-frame diffs at 100k: +0.0264 (s7), +0.0260 (s8); floor 0.013.
  One-wrong halves moved <= 0.0017. Pre-verdict 40-rep smoke at n=2000: mean bias +0.010
  (MC SE 0.008), so the cell may stay red; floor not lowered (recorded in the docstring).
  Logs: _x23_limits5.log, _x23_low_smoke.log.
- F1 E18 docstring; F4 floor wording (g_bounds=(0.01,0.99), nb=0.01; auto formula stated);
  F5 DRTMLE defaults drop unidentified targets; F7 strata/screen/tmle(DeltaA=) tests; F8 warning;
  F9 power 0.957 and complete-case bias -0.0432 pinned; F10 null-label names treatment_delta=,
  variable_importance refuses a missing candidate in its own words; F11 OVB mechanism text +
  owner X9, simulated-confounding stop owner F12; F12 theorem/method-page wording, E5-E7 margin.
- Checks: ruff, mypy clean; sphinx -W ok; prose ledger refreshed (0 new findings); X23 modules
  pass at -n 2; doc/evidence subset only expected-red (missing artifacts/grid row for this study
  and F4's multi-arm-mar-drtmle).
- Remaining steps unchanged (above); roadmap step 3 should also note F12/X9 now own the
  missing-treatment sensitivity stops.

## Completion (branch pushed: origin/agent/beta-x23, no PR)

- Merged origin/main f16e5b7d (F4, X18, X20) as ff71075e: X18's X23 refusal and pointers dropped;
  roadmap X23 row and section deleted; F5/F21 updated; verdict parts (a)+(b) shipped.
- First declared run failed at the fit-exits hook (rows projected before extra_artifacts); fixed in
  the seam commit with a fast test; second declared run (800 x n=2000, 16 jobs) succeeded.
- Verdicts: truth 40/42 (ey[high] three-arm red in BOTH package 0.9225 and R 0.9237 coverage,
  lower ends 0.8949/0.8963 < 0.90; owner composite-high-arm in roadmap red-cell owners);
  paired 21/21; properties 39/39 (incl. low both-wrong control, bias 0.0166-0.0255 >= 0.013).
  Primary exits: 48/2400 cap, 9 stall.
- Fast suite -n auto: 14605 passed, 201 skipped. prose clean. nox -s docs ok.
- Remaining: open the PR when the coordinator says so (body: treatment_delta= declaration instead
  of a missing value; drift/floor/power declarations; the composite-high-arm red pair).
