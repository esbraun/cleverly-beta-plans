# X19 progress (cloud thread 790g2z)

Repo branch: esbraun/cleverly-tmle `claude/project-thread-790g2z`, stacked on X4's SDR commits
(fc5f8780..8b9ba864, not yet on main). Base origin/main 287a1fb5 at start.
Bring main in with a merge commit once X4 and X14 merge. Never rebase.

## Facts and decisions

- A3: the plan is reviewed. PLAN-SCREEN-LINEAR-REMAINDER.md lists X19 as "no exposure". The
  one-step IPSI estimator is linear in the EIF; no targeting step, so no linear-remainder issue.
- Stacked on X4 to reuse `fit_fold_mechanisms` and the training-fold recursion pattern of `sdr.py`.
- Deviation: `IPSI` and `ipsi` are exported from `cleverly.longitudinal` only, not top-level
  `cleverly`, because `LTMLE` and `SDR` are not top-level either.

## Log

- [x] Engine (commit 2eb755b5): regimen.py tilt nodes (`Plan.tilt_deltas`, `with_tilts`,
  `refuse_multi_arm_tilt_node`, `tilt_mix_message`), ipsi.py (weights, recursion, fold jobs,
  `_finish`), estimator.py `IPSI` class + `ipsi()`, LTMLE translation of known tilts (R1 refusal
  otherwise), SDR R2 refusal, methods.py refusal texts R1/R2/R5/R8, msm.py ipsi R7 text.
  Smoke on make_longitudinal n=400 in sample and 3 folds works.

- [x] C/T tests (ff3e8bc1, 7949c777, d25e7022): exact laws T1-T18, construction T7-T9,
  e2e refusals R1-R8, CausalStudy wiring (`IPSIMethod`, `_sequential_methods`), diagnostics,
  capability sweep entry. Described tilt nodes ('o:'), R8 texts point to IPSI.
- [x] Mutations M1-M18 all caught (X19-mutations.md, run on a scratch clone at d25e7022).
  Finding: the plan's M14 lower-bound witness does not bind; M14 is caught by the upper
  bound 1.0 instead. Finding: M3 moves the curve only (saturated learners).
- [x] 2026-10-12: merged origin/main 227cf50b (RM39a2 harness: `study_stage`, failure
  accounting) into the X19 branch.
- [x] Oracle `tests/discrete_law_longitudinal_incremental.py` (laws A, A0, Aw, Ax, C, D, Dc,
  Ck). Truths and EIF SDs match the plan probe. Large-n fits of A, C, D, Dc, Ax agree with
  the truths, and SE x sqrt(n) / EIF SD is within 0.993-1.007.

## Deviations (to state on the PR and the evidence page)

- Cross-fitted continuous-outcome fits need `q_bounds` (shipped scale rule); the studies
  declare `Q_BOUNDS = (-8, 17)` (mu in [1, 8], N(0,1) noise).
- Fallback bound (6.2) computed per cell with a refined read mass (reads at arms with
  q-hat = 0 carry no weight). Cells that fail 0.1 SE at the plan's n get a larger n, per 6.2:
  S1 primary n 2,000 -> 5,000 (K=2 bound 0.053); S1 properties n 4,000-5,000; S2 n 8,000.
  The smallest root_n rung (1,000) is a control, as the shared convention files it.
- K = 1 moves from an unpaired primary scenario to an `interval_calibration` label.
- `known_mechanism` and `no_positivity` are `interval_calibration` labels (shared verdicts).

- 2026-10-13: S1 and S2 declared (fd352f6d, 7f6e3468), design test
  `tests/unit/test_longitudinal_incremental_design.py`. Further deviations:
  - No SE factor between cleverly and npcausal: both report sd(IC)/sqrt(n) (plan 6.8 assumed
    one). The paired rows read the default `Margins()`.
  - Five-fold second-order bias. Probes of 400 draws measured standardized bias 0.48 (A,
    2,000), 0.28 (A, 6,000), 0.44 / 0.22 / 0.05 (C, 2,000 / 8,000 / 32,000) on the contrasts.
    The primary rows gate 0.25, so both primaries run at n = 24,000 (user decision
    2026-10-13, "accept" on the sizing card; commit 63d589d8). S1 root-n ladder 6,000 /
    24,000 / 48,000 (6,000 is the control rung); `single_robustness` pair 6,000 / 24,000.
  - One fold is the reported family `in_sample_fit` (bias about 0.2 SD at 4,000 to 8,000),
    not a primary scenario.
  - The plan's `mechanism_requirement` family is `single_robustness` (the BIAS_GATED name
    conflicted with its two-size absolute-bias rule).
  - `POWER_SCALE` 0.033 (exact power 0.882 at 4,000); law Aw also scales the L-on-A effects.
  - Cluster outcome loading 1.0 (iid SE ratio 0.60, below the 0.80 ceiling).
  - Complete-case witness on `mean_x2` (2.5 SE gap); the contrast's gap was too small.
- 2026-10-14: merged X4 (mn6xf7 a3979015) and main 8e90718c. The RM39a2 stage rule needed the
  npcausal adapter split so `study_stage` holds `do.call(ipsi_copy, arguments)` alone.
  Implementation review running (Opus medium, reviews/x19/). Study queue item 9 HELD until the
  review is remediated. The PR also carries X4 until X4 merges.

## Open follow-ups

- D: S1/S2 study modules, npcausal adapter + runner + gates, design test, queue item.
- F (docs), H (checks, PR). Study registration waits for the artefacts (X14 precedent):
  a registered study without artefacts fails the fast suite (as X4's `longitudinal-sdr` does
  on this branch today).

- 2026-10-15: S1 property artifacts (cleverly-tmle f23fc924) assembled from 525 parts of 40 fits
  by `X19-s1props.py`. Parts 0 to 7,960 (cloud): this repo, commit e88035b5, folder
  `X19-s1parts-cloud/`. Parts 8,000 to 20,960 (local queue, run at dd77aea8): branch
  `queue/x19-s1parts` at b6ce277b, folder `X19-s1parts/` (plans #187, closed unmerged). Keep both.
