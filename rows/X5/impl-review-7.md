# X5 implementation review 7: the learner policy and the Lemma-1 class (cleverly-tmle 6e4bc7c87)

Scope: `git diff c139caff0~1..6e4bc7c87` on `claude/project-thread-6opwy9`. That is three commits:
c139caff0 (the pilot seed root), 4f325646d (rev 8.5, every cell on correctly specified learners)
and 6e4bc7c87 (rev 8.6, the Lemma-1 arm's own class). I checked them against plan rev 8.7: 3.4 (the
label; the brief's "3.3"), 5.1 to 5.3, A.2 and 8 PR 1 step 5. Before writing I merged `origin/main`,
which brought in rev 8.8 (524cbea2). Rev 8.8 already words the Lemma-1 class per block (a', a*) and
z, so the departure the implementer reported is now in the plan (see "Plan wording" below).

**Verdict: pass, go to the pilot.** I found no blocker and no major. The spline arm is gone from
code, tests and docstrings. Every arm fits `TrueLogit` for h and r and `TruePseudoRegression` for u
and v. The witness arm keeps oracle h and r. The population mode fits the declared class on the
grid. The pinned limits match the plan's values to two decimals, and the design test reproduces
them. The Lemma-1 class is correct per block and z, and it has working controls. I found five
minors and four nits. None of them changes a limit, a verdict or a gate. Fix them in passing,
before or in the declaration commit.

## What I checked

| item | result | evidence |
| --- | --- | --- |
| Spline arm removed | done | `SplineLogistic`, `ArmSplineRegression`, `_spline_features`, `SPLINE_C`, `CORRECT_HR`/`SPLINE_HR`, the `hr=` keyword, the `calibration_spline` and `rate_spline` groups, `EFFICIENCY_READING`, `SPLINE_GROUPS`, `CALIBRATION_SPLINE_REPLICATES` and the 36 spline predictions are all gone. A grep of the X5 study modules, the evidence package, `src/` and `docs/` finds no X5 spline reference. The only spline left in a test is the deliberate mutation in `test_mediation_static_design.py:241`. The payload count is now 4 + 51 + 1 + 3 + 2 + 2 (`:1254`). |
| Correctly specified learners in every arm | done | `learners()` (`_mediation_static_law.py:868-912`): Glm for g, q and b, `TrueLogit(name, ·)` for h and r, and `TruePseudoRegression(name)` for u and v. The witness keeps `Oracle` h and r. A robustness cell swaps only its tagged roles. p1 maps to `Intercept` and p2 to `LinearRegression`, as the 5.3 table says. `test_every_property_group_fits_the_correctly_specified_learners` (`:949`) checks the calibration, rate, type-I and power groups (truth cell, all 4 calibration laws, both null laws, S and S0 power), including the class's `law` argument. The pilot (`fit_cells`, `one_rung`, `one_calibration`) calls `law.engine` with no arm keyword, so it uses the same set. |
| `true_pseudo_features` | correct | u_{a'}(a, W) = E[b(a',1,M,W) − b(a',0,M,W) \| A = a, W] and v_{a'}(a, W) = E[Σ_z q(z \| a', W) b(a', z, M, W) \| A = a, W]. M is integrated over Σ_z q(z \| a, W) p(m \| a, z, W): exact sums over Z and M1, and 20-node Gauss-Hermite over M2 around `m2_mean(a, z, m1, w1)`. These are the targets the engine regresses (`_mediation_nuisance.py:283-286` for u; `_pseudo_outcome` and `_mediation_targeting.py:522-536` for v, predicted at A = a*). On S0 the u column drops and v takes Z = 0. On null-ide the duplicate columns are solved by minimum-norm `lstsq`. Controls: an independent Monte Carlo of the targets agrees within 4.5 SE; the A-in-M2 mutation misses by more than 50 SE (`:1095`); the class reproduces each column to 1e-9, and main-effects least squares and the Sv or null-iie features miss by more than 5e-4 (`:1114`); the cache test passes (`:1139`). |
| Population mode | done | `learners(population=True)` returns `TruePseudoRegression(name)`, weighted by the cell masses. `test_the_population_class_reproduces_the_true_pseudo_regressions_on_the_grid` (`:219`) reproduces every true column to 1e-9 on the grid, has the spline mutation miss by more than 1e-3, and uses a `GroupMean` swap that flips S0 g1+b4 nie (+0.28 declared, −0.57 mutated) as the deliberate-mutation control. This is the control 8 PR 1 step 5 asks for. |
| Lemma-1 class | correct | `lemma1_features` (`:648-702`) is E[b(a', z, M, W) c(z) \| A = a', Z = z, W] at the cell's nuisance limits. Here c(z) = g(a') q_v(z \| a') h(a*) / {g(a*)∨B · r(z \| a', M)∨B · h(a')∨B}, the same truncations that `lemma1_blocks` (`:1065-1077`) applies to the fold views, and q_v is the cell's q version through `Oracle`. M is integrated over p(m \| a', z, W). `Lemma1Regression` caches on (law, a', a*, z, B, q version). `lemma1_q_version` refuses every cell whose wrong versions are not a perturbed q. Controls (`:266`): the declared class gives the pin (−0.02, +0.03, −0.00) and equals `GroupMean` (the exact grid conditional mean) to 1e-6. The pseudo-learner class and the true-q feature both move ide by more than 0.2 and fail the pin. g1+q3, q3+p1 and b1 are refused. |
| Per block, not per (a', z) | the code is right | c(z) depends on a* through h(a*)/g(a*), so one feature per (a', z) cannot be correctly specified for both a' = 1 blocks. I ran one ad hoc population fit of q3 on S. A block-blind class (a* := a') moves θ(1,0) by only 1.2e-5 (6e-4 iie SD), and the effects agree to three decimals, because the q tilt absorbs nearly all of the u error. With a* := 1 − a' the effects read (+0.09, +0.03, +0.15). With z swapped they read (+0.05, −0.01, +0.05). The 1e-6 `GroupMean` equality catches all three mutations; the 0.2 pin control catches none of them. See minor m3. |
| Pinned limits | match | `LIMITS` (`mediation_static.py:262-284`) against plan 5.3. On S: g2+b1 (+0.33, −0.44, +0.08); q1+b1 (−2.17, +0.18, −2.68); g1+q3 (+0.20, −0.09, +0.18); g1+b1 (−0.13, +0.14, −0.06); q3+L1u (−0.02, +0.03, −0.00); and g2+p1, h1+b2, r1+b2, h2+b3 and q3+p1 unchanged. On S0: g2+b4 (−0.05, +1.22, +0.64) and g1+b4 (−0.01, +0.28, +0.15). `PLUG_IN_LIMITS`: S (+2.61, −4.38, −0.11) and S0 (+3.07, −5.79, +0.01). Every value agrees with the plan. The design test recomputes each within 0.006, with every tilt score below 1e-10, every consistent cell within 0.01 and every must-fail cell above `MUST_FAIL_BOUND`. |
| `mediation_support` | done | The docstring (`mediation.py:117-121`) and the `supported` reason (`:160-166`) say the label reads no learner, the default Super Learner included. They say the study validates with correctly specified nuisances, the interval holds under [1] Theorem 3's rate conditions, the user checks those conditions for their own learners, and the library checks neither the pseudo-regressions nor the conditions. That matches 3.4 and 5.3. The function takes no learner argument. `test_a_measured_fit_reads_supported_with_the_claim_conditional_on_its_learners` (`test_mediation_refusals.py:184`) covers experimental before registration, supported with the conditional text after, and experimental when in-sample. |
| `PILOT_SEED_ROOT` | done | `"static-2"` (`mediation_static.py:363`). `rooted()` covers every pilot sample stream, every fit stream and every bootstrap tag (`mediation_static_pilot.py:124-133, 512`). `seeds()` is the only path for pilot draws. `test_no_pilot_draw_reuses_a_static_1_seed` (`:1212`) compares every pilot mode, law and replicate (up to 15,999) and every bootstrap tag against static-1's unrooted labels. Dropping the root fails the test, so the test is its own witness. |
| `READING_PREDICTIONS` | match | The 9 `S_<label>__n_8000` values equal the `param` columns of `review9/paired_read.txt` at n = 8000, 600 draws (for example iie 1.020/0.953, θ(1,0) 1.004/0.935, iie_rr 1.017/0.947). The keys equal `PROPERTY_CELLS["calibration_reading"]` (`:1181`). |

## Findings

### Minor

**m1. The `LIMITS` comment overstates where the projection is the exact conditional mean.**
`tests/studies/mediation_static.py:257-261` says the projection "is the exact conditional mean in
every consistent cell". That holds only where b and q are correct. In the consistent b cells (b1 to
b4, b2+p2, b4+p1) and the q3 cells (q3, q3+h1, q3+r1), the pseudo-outcome's conditional mean leaves
the span. With q3, for example, the v target is v + (q3 − q) u. Those limits are 0 by robustness,
not because the fit is exact. `learners()` (`_mediation_static_law.py:876-880`) and plan 5.3
(:1310) state the condition correctly. Plan A.2 (:2247-2248, rev 8.8) repeats the overstatement.
Fix: say "whenever the cell's b and q are correct" in both places.

**m2. The Lemma-1 class is missing from the study's learner record.** The **Learners** paragraph
(`mediation_static.py:9-17`) and `CONFIGURATION["learners"]` (`:606-611`) describe g, q, b, h, r,
u and v, but not the class the `q3+L1u` arm fits. Fix: add one line to each. For example: "`u`
of `q3+L1u`: per block (a', a*) and z, least squares on 1 and the Lemma-1 target's conditional mean
at the cell's nuisance limits (`Lemma1Regression`)".

**m3. The per-block requirement has no named witness.** The only check that fails a block-blind
or z-swapped class is the 1e-6 `GroupMean` equality (`test_mediation_static_design.py:288`). In my
fit those mutations move the effects by at most 6e-4 SD (a* := a') and 0.07 SD (z swapped), so the
0.2 pin control never sees them. The test passes today and would catch both mutations, but nothing
says so, and loosening the 1e-6 tolerance would silently drop the per-block check. Fix: add the
block-blind class (`Lemma1Regression(name, t, t, z, B, "q3")` for every block) as a named mutation
that must break the `GroupMean` equality. A cheaper alternative is a feature-level control on the
grid: within A = 1, Z = z, `lemma1_features(·, 1, 0, z)` regressed on {1, `lemma1_features(·, 1,
1, z)`} leaves a residual above 0.05 (0.16 and 0.08 in my fit, for z = 0 and z = 1).

**m4. Robustness cells have no learner-set test.** `test_every_property_group_fits_the_correctly_specified_learners`
(`test_mediation_static_design.py:949`) leaves out the robustness and witness groups. Nothing
asserts that a robustness cell's untagged roles stay `TrueLogit` and `TruePseudoRegression`. Today
that follows from the structure of `learners()`, but a future edit to the tag loop would pass
unseen. Fix: for every cell of `study.CELLS`, assert that each role not in `tags(cell)` has the
correctly specified class with `law == name`, and that each tagged role is its declared wrong
version.

**m5. `READING_PREDICTIONS` does not say which pseudo-regressions drew its values.** The comment
(`mediation_static.py:399-402`) calls the values "the correctly specified arm of review 9's paired
draws". Those draws (`review9/paired_fit.py` → `route_fit` → `calib_correct_hr.py`, which calls
`learners(law, "truth")` at 3dbe7311b) fitted u and v with the per-arm spline. Plan 5.1 says so
too: "These readings were drawn with per-arm spline least squares for u and ṽ". The run fits
`TruePseudoRegression` instead. The values are still the declared predictions, but the record
should state their provenance. Fix: add "drawn with correctly specified h and r and the static-1
per-arm spline u and v; the run fits the class of 5.3". The same applies to "SE/eff about 0.97 to
0.99 on review 9's paired draws" at `:145`.

### Nit

**n1. Four new lines run past 100 characters.** They are at `_mediation_static_law.py:709`
(116), `mediation_static.py:145` (162), `mediation_static_pilot.py:28` (122) and
`mediation_static_properties.py:471` (105). Ruff ignores E501 under `tests/**`, so these are
leftovers from rewrapping. Fix: rewrap them.

**n2. The feature cache holds rows that never recur.** `_PSEUDO_CACHE` keeps up to 200,000 rows
per key (`_mediation_static_law.py:569-596`), and each `Lemma1Regression` setting has its own key.
W is continuous, so no row recurs across draws, and the cache helps only within one fit. A pilot
worker can hold about 7 × 200,000 entries before any key clears. That is of the order of a few
hundred MB per process, with no gain. The cache changes no value, so this is not a correctness
issue. Fix: clear the cache at the start of each fit, or cap each key at a few fits' rows (say
20,000).

**n3. Two cross-references point at 3.3 for the label.** The label text lives in plan 3.4 (:718),
but the new test docstring says "Plan X5 3.3" (`test_mediation_refusals.py:187`), and plan 5.3
(:1334) cites "(3.3)". Fix: change both to 3.4.

**n4. Leftover arm wording.** `RUNG_TAG = "truth_correct_n500"` (`mediation_static_pilot.py:93`)
still carries the two-arm name. Renaming it is free under the fresh root, but it is harmless.
`mediation_support`'s docstring (`mediation.py:114-121`) says "no study is registered yet, so
every fit reads experimental" and then "a cross-fitted fit reads supported whatever learners fill
its slots". Fix: change the second sentence to "Once a study is registered, a cross-fitted fit
reads supported whatever learners fill its slots".

## Plan wording the code departs from

- **The Lemma-1 class is per block (a', a*) and z, not per (a', z)** (rev 8.7, 5.3 :1315). The code
  is right: c(z) carries h(a*)/g(a*), so the target, and its correctly specified feature, differ
  between the two a' = 1 blocks. Rev 8.8 (524cbea2, now on main) already words 5.3 (:1319), 8 PR 1
  step 5 (:2027) and A.2 (:2249) per block. Nothing further is owed beyond m3's witness. For the
  record, the block-blind reading moves no pinned limit at two decimals (above).
- **`GroupMean` is kept as a mutation arm only.** 8 PR 1 step 5 keeps it "only where a p1 or p2
  comparison needs it". The code uses it in no cell, only as the deliberate mutation of the two
  population-mode controls. The `GroupMean` docstring says so. This is harmless; the plan could say
  "kept as the population mode's mutation arm".
- **Rev 8.8 adds a `learners` assessment row** (3.5 and 6, conditional on X130 Part A merging
  first). That row is outside this range, and nothing in 6e4bc7c87 is owed for it. Track it at
  merge order.

## Checks run

- `ruff check .` and `ruff format --check .` (pinned 0.16.1 in `.venv`): clean. `mypy` (the
  project configuration): no issues in 289 source files.
- `tests/unit/test_mediation_static_design.py`, `test_mediation_refusals.py`,
  `test_property_failures.py`, `test_mediation_exact.py` and `test_mediation_targeting.py`: 624
  passed, 3 skipped (the pilot-gated skips).
- `tests/unit/test_method_evidence.py -k "TestDeclaredRules or TestPropertyDifferential"`: 10
  passed.
- `tests/canonical/property_differential.py -k mediation_static`: 85 passed.
- Ad hoc (scratch, not committed): one population q3 fit on S with the Lemma-1 arm under the
  declared class and four mutations (block-blind a* := a', a* := 1 − a', bound 0 and z swapped), and
  a feature-level regression of the (1,0) feature on the (1,1) feature on the grid. The figures are
  quoted in m3 and above. I ran no study, pilot or fast suite.
