# X82 follow-up SG declaration: coverage of the part G confidence limits (rev 2)

- Row: X82 part G follow-up SG (`X82-G-plan.md` rev 2, sections 0.1 and 6).
- Depends on: G1 (#392), G3 (#394), G2a (#398, #400), G2b (#404, #408), G2c (#412), all merged.
- Branch: `claude/project-thread-2bgycm` in both repos.
- Rule that this plan serves: a confidence limit that part G added stays descriptive until a
  registered cell measures its coverage. A passing cell adds a `VERDICT_EVIDENCE` row. A red cell
  adds nothing, and the limit stays descriptive.

## Rev 2 changes

The X82 review thread approved rev 1 after three notes (R1 to R3) and answered section 9. Rev 2
applies them.

| note | change |
| --- | --- |
| R1: run a pilot before the brief, and diagnose rows under 0.935 | section 3.1 gives the pilot. The rows under 0.935 at 400 replicates covered 0.938 to 0.954 on 1,600 fresh replicates. The pilot seeds are outside every declared stream, and pilot draws are not evidence |
| R2: the inflated-SE control fails the SE-ratio band above, not `calibration_coverage` | section 5 |
| R3: measure each mutation control before the run | section 5.1. The O1 control detects. The O4 Gram-term control cannot detect, so rev 2 drops it and names the Gateaux unit test as the witness |
| section 9 | Q1 to Q4 yes, Q5 two controls are enough. The 1,600-replicate change is noted in `X82-G-plan.md` section 6 |
| implementation | section 2 now names the laws, regimes and parameters that the study code uses |

## 1. Which limits get a cell

Part G resolves each new confidence limit through `resolve(instrument, rule, fit)`. The rule is
the `+`-joined feature tuple. This table lists every single-feature rule that the code can emit
today, and the SG decision for it. A combined rule (two or more features) stays descriptive in SG.

| instrument | rule | SG decision | reason |
| --- | --- | --- | --- |
| `evalue_limit` | `cde` | **E1: registry pointer** to `cde-tmle`, `rr` rows of both scenarios | the E-value limit is a monotone map of the `rr` limit. `tmle_cde/summary.csv`: coverage 0.943 (z0) and 0.946 (z1), 3,200 replicates, n 2,000 |
| `evalue_limit` | `derived_ctmle` (per-arm `oat`) | **E2: stays descriptive** | the pointer study `ctmle-oat-per-arm` measures `rr` coverage 0.916, 0.900 and 0.918 (`drtmle_oat_per_arm/summary.csv`), and its policy is `reporting`. A new cell would measure the same interval |
| `evalue_limit` | `derived_drtmle` | stays descriptive | the linear remainder note (`_LINEAR_REMAINDER_NOTE`) |
| `evalue_limit` | `stratum` | **E3: new cell** | no registered study reports `rr[V=s]`. `canonical-stratified-tmle` reports `ey[1]`, `ey[0]` and `ate` per stratum only |
| `evalue_limit` | `time_to_event` | **E4: new cell** | the E-value forms the ratio of two reported risks with the delta method on their joint curve. No registered study measures that ratio |
| `evalue_limit` | `response_sd` | stays descriptive | the standardized E-value divides by a sample SD that the interval ignores, and the bias factor is an approximation (VanderWeele and Ding 2017, section 5). A coverage cell would measure the approximation, not the method |
| `ovb_limit` | `response` | **O1: new cell** | plan section 6 |
| `ovb_limit` | `intermediate` | **O2: new cell** | plan section 6 |
| `ovb_limit` | `regime` | **O3: new cell** | plan section 6. Complete data, so the rule is `regime` alone. The unit fixture runs on a missing-outcome law (`response+regime`), which stays descriptive |
| `ovb_limit` | `msm` | **O4: new cell** | plan section 6. Complete data. The cell uses the modified MSM, where the Gram influence term is not zero |
| `ovb_limit` | `shift` | **O5: new cell** | added in G2c (#412). On declared dose atoms only |
| `ovb_limit` | `stratum`, `missing_treatment`, `repeats` | stays descriptive | each needs its own exact law. Follow-up row F (next free id) owns them |
| `ovb_limit` | `consistent_mechanism` | no limit | G2b-2 refuses the limits |

## 2. The cells

Every O cell uses an exact finite-support law that the unit tests already carry. Each law has a
known `psi`, `sigma^2` and `nu^2`, so each bound has a closed-form truth. The fit uses a saturated
GLM for every nuisance: indicators of every `W` level, crossed with `A` (and `Z`) for the outcome.
On a finite-support law that model is correctly specified.

| cell | law | fit | parameters | rows |
| --- | --- | --- | --- | --- |
| O1 | `sensitivity_limit_laws` version `response` (`Y` missing at random given `A, W`) | TMLE, `delta="D"`, in sample | `ate`, `ey1` | 4 (2 parameters x lower, upper) |
| O2 | version `mediated` (`Z` depends on `A` and `W`) | TMLE, `intermediate="Z"`, in sample | `ate` at `Z = 0` and at `Z = 1` | 4 |
| O3 | version `complete`, regimes `always`, `never` and a known-density `coin` (`P(A = 1) = 0.7`) | TMLE, `interventions=` the three regimes | `ey_regime[coin]`, `ate_regime[coin vs always]` | 4 |
| O4 | version `complete` | TMLE, `msm=MSM.linear(modifiers=("W2",))` | `msm[W2]`, `msm[a:W2]` | 4 |
| O5 | `tests.discrete_law_shift` with `dose_atoms=DOSES` | TMLE, policies natural course and `+1`, `density_bins=4` | `ey_policy[+1]`, `ate_policy[+1 vs natural course]` | 4 |
| E3 | `tests.studies.stratified_law` (binary `Y`, three strata) | as `canonical-stratified-tmle`, estimands `rr` | `rr[V=0]`, `rr[V=1]`, `rr[V=2]` | 3 |
| E4 | the `survival` law of `point-treatment-survival` | as `point-treatment-survival-hazard` | `risk_regimen[arm1 @ t=5] / risk_regimen[arm0 @ t=5]` | 1 |

`tests/studies/sensitivity_limit_laws.py` holds the O1 to O4 law: three `W` levels, coded as two
indicators, an `A` by `W` interaction in the outcome, and closed forms of `psi`, `sigma^2` and
`nu^2` for every O parameter. The O cells have 20 rows and the E cells 4, so 24 rows in all.

### 2.1 Strength and truth (O cells)

Each O cell fixes `cf_y = 0.3`, `cf_d = 0.2` and `rho = 1`, so `S = rho * sqrt(cf_y cf_d / (1 - cf_d))`.
The truth of each end is `psi0 -/+ S sqrt(sigma0^2 nu0^2)`. `sigma0^2` and `nu0^2` come from the
law's cell probabilities (`sensitivity_limit_laws`), masked by the observed indicator where the
fit has one. On each weighted exact frame the closed forms equal the package's elements.

As in `omitted-variable-bound-se`, each row reads the bound as an estimate and recovers its
standard error from the reported one-sided limit: `std_error = (lower - ci_lower) / z_0.95`. The
shared schema and verdicts then apply unchanged.

The E cells read the reported `rr` interval (E3) or the delta-method ratio interval that
`evalue()` builds (E4). The E-value limit is a monotone map of that limit, so the coverage of the
interval is the claim.

### 2.2 Design test (one per study, before the run)

| check | how |
| --- | --- |
| the truth is the package's bound on the law | on the exact frame (the frame *is* the law), the saturated fit's bound equals the closed-form truth to 1e-8 for every O row |
| the cell is not degenerate | `S sqrt(sigma0^2 nu0^2) > 0.02` for every O row, and the fit's representer error is nonzero on one sampled draw |
| the rule is the declared one | the bound's `features` equal the cell's rule on one sampled draw |
| the run fits the declared configuration | one sampled draw per cell writes its `fit_configuration` to `cells.csv`, with the saturated GLM fingerprints |
| a smoke | 20 replicates per cell through the shared driver, with finite estimates and positive SEs |

## 3. Sizing

Each row is gated by the shared coverage floor: the 99% exact lower bound must clear 0.90. The
plan's 200 trials cannot pass that gate. At true coverage 0.95, one row passes with probability
0.45 at 200 replicates. Probabilities of passing every one of 28 rows (`scipy.stats`, exact
binomial):

| replicates | true coverage 0.95 | 0.94 | 0.93 |
| --- | --- | --- | --- |
| 800 | 0.94 | 0.16 | 0.00 |
| 1,200 | 1.00 | 0.85 | 0.02 |
| 1,600 | 1.00 | 0.99 | 0.29 |

The table counts 28 rows. Rev 2 has 24, so each probability is slightly higher.

The property families (section 5) read their own draws: **4,000 per cell** at n = 2,000, from a
separate stream. Every row of a cell reads the same fit on each draw. 4,000 draws hold the SE
ratio's interval to about +/- 0.03, inside the 0.93 to 1.07 calibration band.

Declared: **1,600 replicates per cell, n = 2,000**. The study record holds one `n`. 2,000 matches
the E4 law's registered size and keeps every discrete cell well populated.

### 3.1 Pilot (R1)

Seeds outside every declared stream, `n` = 2,000. Pilot draws are not evidence and do not enter
the study.

| cells | replicates | coverage per row | SE ratio | standardized bias |
| --- | --- | --- | --- | --- |
| O1 to O5 | 400 | 0.9275 to 0.965 | 0.94 to 1.07 | under 0.12 |
| O1, O3, O4 rerun | 1,600 fresh | 0.938 to 0.954 | 0.97 to 1.02 | under 0.06 |
| E3 | 400 | 0.935, 0.945, 0.958 | 0.96 to 1.02 | under 0.03 |
| E4 | 100 | 0.960 | 1.08 | 0.07 |

Three rows covered under 0.935 at 400 replicates: O3 `coin_vs_always_lower` (0.930) and O4
`w2_lower` and `w2_upper` (0.9275, 0.930). On 1,600 fresh replicates they covered 0.938, 0.9525
and 0.9475. The 400-replicate Monte Carlo SD is about 0.011, so those rows were noise.

## 4. Study records

Two registered studies, so each one keeps one `n`, one learner family and one docs page:

| study | cells | module |
| --- | --- | --- |
| `ovb-limit-coverage` | O1 to O5 | `tests/studies/ovb_limit_coverage.py` (+ `_properties.py`) |
| `evalue-limit-coverage` | E3, E4 | `tests/studies/evalue_limit_coverage.py` (+ `_properties.py`) |

Each scenario is one cell. Seeds: new, outside every declared stream and outside the pilot
streams (`ovb-limit-coverage` 20262321 and 20262322, `evalue-limit-coverage` 20262311 and
20262312). Policy: `gated`.

Seed note (2026-10-22, after the run). The first `ovb-limit-coverage` run used 20262301 and
20262302. Those were already the seeds of `canonical-composite-drtmle`, so the two studies shared
every resampling stream, and `test_every_named_stream_of_every_study_is_distinct` failed on main
once the registration (#422) merged. The study is rerun once on 20262321 and 20262322 with no other
change. Its results are accepted as drawn: a failing cell withdraws its registry row rather than
prompting another seed. `evalue-limit-coverage` keeps its seeds and its run.

## 5. Witnesses and controls

| claim | witness | control |
| --- | --- | --- |
| the limit covers at the nominal level | the `correctly_specified` property row of each scenario | an `inflated_se_control` row (SE x 1.5) that must fail the `calibration_se_ratio` band above (R2). It over-covers, so it cannot fail `calibration_coverage` |
| O1 needs the response mask | the O1 primary rows | an O1 property row whose `sigma^2` reads all rows, not the observed rows. Its bound must miss its truth by more than 0.25 empirical SD |
| O4 needs its Gram term | the Gateaux unit test of the MSM bound in `tests/unit/` (no study control, section 5.1) | - |

If a control passes (no detection at n = 2,000), the cell's registry row says that the component is
not shown to matter at this size. It does not block the primary verdict.

### 5.1 Detectability (R3)

| control | measured on the pilot | threshold | detects |
| --- | --- | --- | --- |
| inflated SE x 1.5 | SE ratio 1.43 to 1.80 on every row | above 1.07 | yes |
| O1 all-rows `sigma^2` | standardized bias about -1.5 (lower) and +1.6 (upper), coverage 0.61 to 0.66 | 0.25 SD | yes |
| O4 without the Gram influence | SE ratio equal to 3 decimals | outside 0.93 to 1.07 | no |

The O4 control cannot detect. The Gram influence `g` of the MSM bound satisfies
`var(g) = -2 cov(p0, g)`, with `p0` the rest of the curve of `psi * nu^2` (checked to 1e-13 on a
sample). So the term is part of a correct curve, but it does not change `var(psi * nu^2)`.
Removing it moves the limit SE by at most 4%, for every MSM design and strength tried, up to
n = 40,000. Rev 1's exact-frame gaps of up to 40% came from a 12-row weighted frame, not from
the law. Do not add this control back. The Gateaux unit test stays the witness of the term.

## 6. Budget

Measured on one core: O fits 0.03 to 0.1 s, E3 0.05 s, E4 0.3 s. Primary: 7 cells x 1,600
fits, about 0.3 CPU-h. Properties: 7 cells x 4,000 fits, about 0.8 CPU-h. About 1.1 CPU-h in
all. Python only. A Sonnet runner in the cloud runs it.

## 7. Registry (after a pass)

| rule | row |
| --- | --- |
| `evalue_limit/cde` | L2, study `cde-tmle`, its `rr` cells. Scope: TMLE, binary outcome, `cde-tmle` learners, `n >= 2000` |
| each passing new cell | L2, its study and cell. Scope: TMLE, its estimand kind, the saturated-GLM fingerprints, in-sample, `n >= 2000` |

The scope is narrow on purpose. A user fit with another learner prints the descriptive sentence
and the covered configuration. Widening the scope needs a cell with that learner.

## 7.1 Red reading (declared before the run)

A red primary row is a defect suspect until it is diagnosed. A red without a defect leaves the
rule descriptive, and the docs page reports it. No rerun buys a pass.

## 8. Runner

After the declaration PR merges: from a clean tree at main, run each study with the shared
driver (`tests.canonical.regenerate.main`), commit between the two studies, and commit every file
the run writes.

## 9. Review

Rev 1 questions, answered by the X82 review thread: Q1 (1,600 replicates) yes, and note the change
in `X82-G-plan.md`. Q2 (two studies) yes. Q3 (E2 stays descriptive) yes. Q4 (complete-data scope
for O3 and O4) yes. Q5: two controls are enough. Rev 2 was cleared for the declaration PR and the
runner brief.
