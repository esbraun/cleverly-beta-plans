# X82 follow-up SG declaration: coverage of the part G confidence limits (rev 1)

- Row: X82 part G follow-up SG (`X82-G-plan.md` rev 2, sections 0.1 and 6).
- Depends on: G1 (#392), G3 (#394), G2a (#398, #400), G2b (#404, #408), G2c (#412), all merged.
- Branch: `claude/project-thread-2bgycm` in both repos.
- Rule that this plan serves: a confidence limit that part G added stays descriptive until a
  registered cell measures its coverage. A passing cell adds a `VERDICT_EVIDENCE` row. A red cell
  adds nothing, and the limit stays descriptive.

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
| O1 | `tests.discrete_law_mar` (missing at random, `pi(W, A)`) | TMLE, `delta="Delta"`, in sample | `ate`, `ey1` | 4 (2 parameters x lower, upper) |
| O2 | new `tests.discrete_law_cde` (binary `W`, `A`, `Z`, `Y`; `Z` depends on `A` and `W`) | TMLE, `intermediate="Z"`, in sample | `ate` at `Z = 0` and at `Z = 1` | 4 |
| O3 | `tests.discrete_law` (complete data) with the four regimes of `test_omitted_variable_axes.REGIMES` | TMLE, `interventions=REGIMES` | `ey_regime[coin]`, `ate_regime[coin vs never]` | 4 |
| O4 | `tests.discrete_law` (complete data) | TMLE, `msm=MSM.linear(modifiers=("W",))` | the `A` and `W` coefficients | 4 |
| O5 | `tests.discrete_law_shift` with `dose_atoms=DOSES` | TMLE, `policies=SHIFTS`, `density_bins=4` | `ey_policy[+1]`, `ate_policy[+1 vs natural course]` | 4 |
| E3 | `tests.studies.stratified_law` (binary `Y`, three strata) | TMLE, `strata="V"`, estimands `rr` | `rr[V=0]`, `rr[V=1]`, `rr[V=2]` | 3 |
| E4 | the `canonical-ltmle-survival` law | `TimeToEvent` LTMLE | `risk_regimen[always @ t=2] / risk_regimen[never @ t=2]` | 1 |

### 2.1 Strength and truth (O cells)

Each O cell fixes `cf_y = 0.3`, `cf_d = 0.2` and `rho = 1`, so `S = rho * sqrt(cf_y cf_d / (1 - cf_d))`.
The truth of each end is `psi0 -/+ S sqrt(sigma0^2 nu0^2)`. `sigma0^2` and `nu0^2` come from the
law's cell probabilities, as `tests.discrete_law.residual_variance` and `riesz_second_moment`
compute them, masked by the observed indicator where the fit has one. The O2 to O5 representers
are the ones `test_omitted_variable_axes.py` writes.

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

Declared: **1,600 replicates per cell, n = 2,000**. The study record holds one `n`. 2,000 matches
the E4 law's registered size and keeps every discrete cell well populated.

## 4. Study records

Two registered studies, so each one keeps one `n`, one learner family and one docs page:

| study | cells | module |
| --- | --- | --- |
| `ovb-limit-coverage` | O1 to O5 | `tests/studies/ovb_limit_coverage.py` (+ `_properties.py`) |
| `evalue-limit-coverage` | E3, E4 | `tests/studies/evalue_limit_coverage.py` (+ `_properties.py`) |

Each scenario is one cell. Seeds: new, outside every declared stream. Policy: `validation`.

## 5. Witnesses and controls

| claim | witness | control |
| --- | --- | --- |
| the limit covers at the nominal level | the `correctly_specified` property row of each scenario | an `inflated_se_control` row (SE x 1.5) that must fail `calibration_coverage` |
| O4 needs its Gram term | the O4 primary rows | an O4 property row with `_gram_influence` set to zero, whose SE ratio must leave `calibration_se_ratio` |
| O1 needs the response mask | the O1 primary rows | an O1 property row whose `sigma^2` reads all rows, not the observed rows, whose bound must miss its truth by more than 0.25 empirical SD |

The two mutation controls are declared now, with their direction. If a control passes (no
detection at n = 2,000), the cell's registry row says that the component is not shown to matter at
this size. It does not block the primary verdict.

## 6. Budget

Probe before the brief: 20 draws per cell on one core. Estimate from the unit-test fits: about
0.3 s per O fit and 2 s per E4 fit. O: 5 x 1,600 x 0.3 s = 0.7 CPU-h. E3: 1,600 x 0.3 s = 0.1
CPU-h. E4: 1,600 x 2 s = 0.9 CPU-h. With the property rows, about 3 CPU-h in total. Python only. A
Sonnet runner in the cloud runs it.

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

## 9. Questions for the review

1. Plan section 6 says 200 trials. Section 3 shows that 200 cannot pass the coverage floor. Is
   1,600 replicates at n = 2,000 acceptable?
2. Two studies with one scenario per cell, in place of one study per cell?
3. E2: is "stays descriptive" right, given the pointer study's `rr` coverage of 0.90 to 0.92?
4. O3 and O4 run on complete data, so they license `regime` and `msm` alone. Combined rules
   such as `response+regime` stay descriptive. Is that the right first scope?
5. Are the two mutation controls in section 5 the right ones, or should each O cell have one?
