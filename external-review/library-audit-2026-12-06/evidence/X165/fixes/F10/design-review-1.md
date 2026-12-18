# X165-F10 study design review (Opus, medium)

2026-12-09. Branch `claude/x165-f10` at b388c5bd, in `/home/user/tmle-f10`. Files reviewed:
`tests/studies/snmm_cell_floor.py` (decl), `tests/studies/snmm_cell_floor_run.py` (driver),
`tests/unit/test_snmm_cell_floor_design.py`. Plan: F10 rev 4, Study section.

**Verdict: not ready to run.** Three blockers. Each one makes the expected outcome
"no candidate passes", or makes the study measure an interval the library does not ship.

Probes (scratch, my own seeds, not declared streams) are in `/tmp/x165-f10-designreview/probe/`
(`spread.py LAW N C ARM DRAWS BAND_LOW`). The full declared tuning stage ran in smoke mode, and its
seeds are the declared ones, so it reproduces the declared tuning:
`/tmp/x165-f10-designreview/tune/tuning.csv`, 4 min on 4 cores.

Checks run: `pytest tests/unit/test_study_seed_roots.py tests/unit/test_snmm_cell_floor_design.py`
gives 40 passed. Roots 2026120901–05 occur nowhere else under `tests/` or `src/`.

## Blockers

**B1. Coverage is read from a Wald interval, not the shipped one.**
- Where: `_read_chunks` (run.py:196-197) sets `covered` from `est ± 1.96·std_err`, and
  `fit_arm` (decl.py:~474-487) keeps only `psi` and `std_err`.
- What the library ships: for a gaussian outcome, the SNMM blip interval is `interval_scale
  = "skew_t"` at `max(Satterthwaite df, 5)` (`inference/influence.py:1446-1497`,
  `inference/sparse.py:41-45`). On one r04 draw (n = 2,000, k_eff 4.0) the half-width was
  2.39 SE, with `effective_df` 6.9.
- Effect, measured:

  | source | cell | Wald coverage | shipped coverage | median df |
  | --- | --- | --- | --- | --- |
  | q01's CSV | counts 6–10 | 0.90 | 0.96 | |
  | probe, r04 GLM 10-fold, n = 500 | [5,10) | 0.89 | 0.93 | 11 |
  | probe, r04 GLM 10-fold, n = 2,000 | [5,10) | 0.88 | 0.94 | 8 |
  | probe, r04, n = 500 | [10,20) | 0.92 | 0.95 | |

  The study as written would fail K = 5 for a reason the shipped interval does not have.
- The `t` reference arm (`k_eff - 1` df, decl.py `t_covered`) is also misframed. The shipped
  interval is already a t with a curve-based df. Plan item 5, "variance unchanged, a t reference
  not adopted", is out of date.
- Fix:
  - Record `ci_lower`, `ci_upper`, `effective_df` and `interval_scale` per rep.
  - Read coverage from the shipped CI, and keep Wald only as a secondary column.
  - Recast the diagnostic arm as shipped against `t(k_eff - 1)` against Wald, or drop it.
  - Plan item 5 returns to review.

**B2. The product and balanced laws are biased whatever the cell size, so every band fails.**
- Probes at thick cells, n = 2,000, 10-fold:

  | law, arm | k_eff median | bias/SD | shipped coverage |
  | --- | --- | --- | --- |
  | product, GLM | 89 | −0.53 | 0.93 |
  | product, spline | 89 | −0.51 | |
  | balanced, GLM | 75 | −0.43 | 0.92 |
  | product, n = 500 [5,10) | | −0.80 | |

- Controls are clean: r04, complement, three_level and additive all have |bias|/SD ≤ 0.08.
- Cause: the A2 propensity has an `A1·V` interaction (product, decl.py `_draw_product`) or an
  `L2·cell` interaction (balanced, `_draw_balanced`). Neither the main-effects GLM nor the
  additive spline basis can represent them, and the outcome nuisance is not correct either, so
  double robustness gives no protection.
- Bias/SD grows like √n. Both records fail at every K, `chosen_floor` returns None, and the
  study spends 40–150 CPU-h to learn this.
- The design test (f) (test:128-138) checks one draw at 5 SE and cannot see this.
- Fix:
  - Make the treatment model correctly specified. Either add `A1V` (and `L2·A1V` for balanced)
    as node-2 time-varying columns, or redraw A2 so that its logit is linear in columns that the
    GLM sees. For balanced, a 50/50 cell with no L2 dependence needs that interaction column.
  - Add a design-test bias gate: for each law and arm, at a thick c, about 200 draws, require
    |bias|/SD < 0.1.

**B3. The SE-ratio half of the rule is likely unsatisfiable near K, and nothing settles this
before about 100 CPU-h are spent.**
- Probe SE/SD values:

  | cell | SE/SD |
  | --- | --- |
  | r04 [5,10), n = 500 | 0.90 |
  | r04 [5,10), n = 2,000 | 0.90 |
  | spline, same cell | 0.91 |
  | r04 [8,16), n = 500 | 0.93 |
  | r04 [10,20), n = 500 | 0.94 |
  | r04 [10,20), n = 2,000 | 0.985 |

- `cell_passes` (decl.py ~660) requires the 99% bootstrap interval of the SE ratio inside
  [0.93, 1.07]. At R ≥ 4,400 a true ratio of 0.94 fails with high probability, so even
  [10,20) at n = 500 fails.
- `std_err` is anti-conservative by design at small df, and the shipped skew-t makes up for it.
  So the rule's SE half rejects every candidate even where the shipped interval covers.
- Fix: before the pilot, decide with the plan owner (Eric) whether K is judged on shipped
  coverage alone, or on an SE reading on the interval's own scale (for example the CI half-width
  over t_df against the SD). Then run a 2,000-draw pre-pilot on r04 [10,20) at n = 500 to confirm
  that K = 10 can pass at all. If it cannot, the candidate set needs to go above 10, and that is a
  plan change.

## Major

**M1. The lower-half share can fail a cell on shape alone.**
- `tune_choice` maximises mass subject to share ≥ 0.55, estimated on the same 200 draws. Many
  tuned shares sit at 0.550–0.56 (tuning.csv), on about 100–150 in-band draws, so the SE is
  about 0.045.
- Probe: r04 n = 500 [5,10) was tuned at 0.568 and realised 0.50 over 494 in-band draws.
- `kept_rows` always admits own upper-half reps (decl.py ~572). At R ≥ 4,400 the realised share
  has SE 0.008, so `lower_share ≥ 0.5` in `cell_passes` fails about half the time on such cells.
- Fix: apply the admission rule to own reps as well (skip an upper-half rep that would take the
  share below 0.5). This selects on k_eff only, so it introduces no error selection. Or tune to
  0.6 on fresh draws.

**M2. Learner failures escape the failure bound.**
- `refusal_kind` maps every other `DataError` (for example GLM separation, "information matrix
  is singular") to `"data_error"`, and `"no_estimate"` is not a crash.
- `failures.json` counts only `status == "crash"` (run.py:300-304).
- The plan exempts only F1's rules and the fold check. Probe at [2.5,5), n = 500: 15/800
  `data_error`. These are dropped from kept fits, and that drop is correlated with the thin cell.
- Fix: count `data_error` and `no_estimate` against `FAILURE_BOUND`, per cell over its own
  in-band draws.

**M3. Fallback sizing reads the maximum spread over 240 noisy cells.**
- `fallback_replicates` (decl.py ~720) takes `ratio_spread.max()`.
- `at_target_replicates(240, ·)`: spread 0.707 → 4,400; 1.0 → 8,400; 1.2 → 12,000; ≥ 1.5 →
  None, and then the primary refuses (run.py:370).
- Probe spreads at small k are 0.70–0.80, but the maximum of 240 400-draw estimates of a
  heavy-tailed quantity can pass 1.2.
- The guide says "size each arm at target". Fix: pool the spread per arm across its cells (or
  take a high quantile of the pooled estimate) and size per arm. Also state that
  `FALLBACK_SD = 0.035` equals the predictive SD of a perfectly calibrated normal cell at 400
  (0.0354). The fallback therefore fires essentially always, and the arm-pooled branch is dead in
  practice.

**M4. The boundary check is weak against chance and against the guide's confirmation rule.**
- `boundary_holds` returns true if any of 60 cells has a 99% upper end below 0.95. At true 0.95
  each cell does so with about 0.005, so with 60 correlated cells the chance can reach about 0.26.
- At 600 kept fits the power is 0.98 at 0.90 but only 0.64 at 0.92 and 0.28 at 0.93.
- The guide (Sizing) says to confirm an under-coverage reading on ≥ 3,000 disjoint draws.
- Fix: require the below-nominal reading to be confirmed on a fresh stream at ≥ 3,000 draws for
  that cell, or Bonferroni-adjust over the 60 cells. Read it on shipped coverage (B1).
- The probe suggests the K = 5 boundary does hold: r04 [2.5,5), n = 500, shipped coverage 0.88.

**M5. A smoke run directory can be resumed by a declared run.**
- `--smoke` is not in the resume key (run.py:122-123, 324-325, 374-375). A smoke run without
  `--kept/--laws/--records` has the declared key, and smoke lifts the dirty-tree refusal.
- So a declared run resumes chunks fitted on dirty code. My own smoke tune directory now has a
  declared-identical key.
- Fix: put `smoke` and `git status --porcelain` output in the key. Also record `cleverly.__file__`
  and `__version__`, so a non-editable install is caught.

## Minor

- **m1. Penalised spline propensity.** `LogisticRegression` uses its default C = 1 (L2), on an
  additive spline basis.
  - The estimand is unchanged: the propensity is a nuisance.
  - The penalty shrinks the weak cell's propensity toward the mean. Probe r04 n = 500 [5,10):
    spline against GLM, shipped coverage 0.935 against 0.93, SE/SD 0.91 against 0.90, so the
    effect is small here.
  - The basis is additive, so the spline arm adds no interaction flexibility over GLM, and it
    shares B2's misspecification.
  - Fix: `penalty=None` (or `LogisticRegressionCV`), `SplineTransformer(extrapolation="linear")`
    for the outcome (the default, constant, flattens L2 tails in test folds), and declare the
    choice.
- **m2. The t reference with `k_eff - 1` df has no derivation.**
  - On [2.5,5) the df is 1.5–4, which gives t quantiles of about 2.8–6+, so it covers trivially.
  - It duplicates the shipped Satterthwaite df (B1).
  - If kept, report it beside shipped coverage and say so.
- **m3. The additive law is not identified through additivity.**
  - V occurs only at A1 = 0, so `psi_V` is the contrast of cell (0,1) against (0,0), read
    directly. It duplicates r04 in another coding.
  - Fix: let the joint cell occur thinly (determined), so that k_eff reads a contrast built from
    several cells. Or reword the plan.
- **m4. The tuning grid uses one sign only.**
  - c ≤ 0 throughout, so the minority level is always treated. q01's evidence used c > 0.
  - On shipped CIs the coverage looked similar in a probe, so add c > 0 to one law, or justify.
- **m5. The false-pass claim is per cell and holds only at 0.92.**
  - 0.0048–0.0049 at R ≥ 1,200 is correct (coverage half only, conservative).
  - At a true coverage of 0.925 it is 0.025 at 1,200, 0.046 at 2,400 and 0.13 at 6,400. State
    this.
- **m6. Untuned bands do not block.** With the declared 200 draws only 2 of 84 units are
  untuned: [3,6) for r04 and three_level at n = 500, which is K = 6's boundary band only. Every
  family band and [2.5,5) is tuned, and the pilot refuses fewer than 240 cells (run.py:334). The
  smoke's "~10/84" came from the 30-draw, step-0.25 smoke.
- **m7. The pilot extension wastes draws.**
  - It draws the cross product of laws × records named for the band (run.py:342), not just the
    named cells.
  - Its 2,000 draws replace the pilot's 400 instead of pooling them.
  - Harmless to the result. Document it.
- **m8. The draw cap uses the tuned mass, which is biased upward because the tuner maximises
  it.** Kept fits per draw also lose about 25% to the fold check at `n_folds = 2` near 3 identifying rows
  (probe: 196/800 fold-check refusals at [2.5,5), 10-fold). A 2× slack probably suffices. Report
  the realised mass per unit.
- **m9. `k_eff` sits strictly below the minority count:**
  `(1/n1 + 1/n0)^-1`, so 5 against 250 reads 4.90. So the [2.5,5) band holds counts 3–5, and
  K = 5 means count ≥ 6. State this when comparing with q01's count table.
- **m10. Things that look right.**
  - Seed streams: each draw is `SeedSequence([root, crc32(label), draw])`, with the fold seed a
    spawned child. Lockstep rounds read kept fits through round j − 1 only, so a resume replays
    the same decisions.
  - Adding a boundary band mid-primary does not change the family cells' kept sets: crediting
    goes to the largest lower edge, which stays ≥ 5 for k_eff ≥ 5.
  - `chosen_floor` correctly requires every larger band to pass. A cell with fewer than 3 kept
    fits counts as failing (`expected`).
  - The crediting rule depends only on `k_eff` and canonical order, so it does not select on
    error. Credited reps do come from a different c, though, so report coverage of own and
    credited reps separately.
  - The floor hook is set in workers and in `fit_arm`, and a floor refusal stops the run.
