# X176 coverage

Pinned cleverly-tmle main `4e57880a`. Probes in `probes/` (run from the audit folder where they
import `harness`). Verdicts: pass, a finding id, or n/a with the reason. "exact" and
"asymptotic" as in plan section 2; asymptotic checks judge |z| <= 3 Monte Carlo SE.

## C1 Promise inventory

pass: [promises.md](promises.md), every promise with its check. No tutorial is assigned to X176
(roster); the E-value, bounds and tilt cells of other rows' tutorials are theirs.

## C2 Correctness

| item | verdict | evidence |
| --- | --- | --- |
| E-value closed form, inversion below 1, limit nearest the null, 1 when the interval covers the null | pass (exact) | p07: `evalue_from_rr(3.9) = 7.263`, `(1.8) = 3.0`, symmetric under inversion; the published worked example awaits the first-hand read (local research thread, `sources.md`) |
| E-value paths agree: ATE-derived RR equals the RR fit's RR, both exact | pass (exact) | p08: three draws, equal to 6 decimals, both `approximate=False` |
| E-value invariant to arm relabeling | pass | p10: RR 1.3187 and 0.7583 give E 1.96692 and 1.96693 (relabeled fit refits the treatment learner) |
| Marginal bounds, Gaussian law, against the closed-form sharp ATE bound ATE +- k(Gamma) | pass (asymptotic) | p04, 40 draws at n = 4,000, Gamma 1, 1.5, 2, 3: half-widths 0.3217 / 0.5450 / 0.8474 against 0.3220 / 0.5454 / 0.8474; centre offset z = 2.1 equal at every Gamma, i.e. the Gamma = 1 AIPW estimate's own draw error |
| Marginal bounds, binary law, against the population binary closed form | pass (asymptotic) | p08, 200 draws at n = 4,000: |z| <= 0.45 at every end and Gamma |
| Gamma = 1 gives lower = upper = AIPW | pass (exact) | p04, p07, p08 |
| bounds widen monotonically in Gamma | pass | p04, p07, p08 |
| set interval covers the identified set | pass (smoke, no alarm) | p08: 186, 185, 184, 188 of 200 at Gamma 1, 1.5, 2, 3 (0.92 to 0.94; alarm line 0.90). At Gamma 1 the set interval is the AIPW interval, so the shortfall is the point fit's at n = 4,000 with 10 folds, outside SH's scope |
| missingness tilt: gamma = 0 equals the reported estimate | pass (exact) | p05: 200 of 200 at atol 1e-10 |
| missingness tilt on a law that is the documented tilt: tilted ATE at the true gamma | pass (asymptotic) | p05, 200 draws at n = 2,000: bias 0.28 MC SE, coverage 189/200 |
| tilt curves of arm means monotone in gamma | pass | p10 |
| tipping_gamma finds the crossing | F3 on ratios; pass on differences | p11: ATE tips at 0.985 |
| path agreement: repeat bit-identical; `n_jobs=4` equals `n_jobs=1` (continuous bounds) | pass (exact) | p07 |
| nonzero witness of each vanishing term | pass | unit tests: `test_marginal_sensitivity.py` mutation controls (quantile side, 1/e weight, nuisance swap), `test_missingness_tilt_targeted.py` (kappa = 1, no mechanism term), `test_evalue_part_g.py` (no square root) |
| Monte Carlo smoke alarm | none | p05, p08 |

## C3 Input edge cases

| item | verdict | evidence |
| --- | --- | --- |
| grid inputs: numpy scalars, strings, scalar tilt, NaN tilt | F5 | p07, p10 |
| string treatment labels | pass | p07 |
| explicit untiltable estimand beside a tiltable one | F8 | p10 |
| gamma below 1, NaN Gamma, empty grid, bad level, unknown estimand | pass (ValueError naming the argument) | p07 |
| arm_gamma missing an arm | pass (refuses, names the arm) | p07 |
| tilt of 1e6 (saturation) | pass (finite) | p07 |
| search without 0 | pass (ValueError) | p07 |
| frame not mutated | pass | p07 |

## C4 Errors and refusals

| item | verdict | evidence |
| --- | --- | --- |
| each X176 operation on every composition the fuzzer fits (157 fits of the point cases; longitudinal, survival and mediation cases rerun separately) | F6, F7, F9; the rest refuse with a `CapabilityError` and a reason | p09 |
| capability rows agree with the calls | F7 (tipping on 8 compositions) | p09 |
| tilt refusal order (`fit_wide_tilt_refusal`) | pass | p07 (no missing outcome), p09 |

## C5 Support-label honesty

| item | verdict | evidence |
| --- | --- | --- |
| marginal-bound limits licensed only inside study SH | F1 (licensed at every Gamma; measured at 1.5) | p06 |
| SH scope otherwise enforced (10-fold default fit reads descriptive, names `folds=10`) | pass | p06 |
| E-value support: converted paths carry the derived kind; limits of part G configurations resolve through `evalue_limit` | pass (code read, `evalue.py:1095-1100`, `_limit_reading`) | |
| tilt interval readings: binary, two arms, n >= 1000, GLM learners; continuous descriptive | pass | p05 fit inside scope; code read |

## C6 Scale

See [rows/X143/audit-evidence-X176.md](../X143/audit-evidence-X176.md).

| item | verdict |
| --- | --- |
| `marginal_bounds`, continuous outcome | F2 (X143) |
| `marginal_bounds`, binary outcome (0.08 s at 100k) | pass |
| `evalue` (0.06 s at 100k) | pass |
| `missingness` default grid (1.3 s at 100k) | pass |
| `tipping_gamma` | pending harness verdict cells (143 s at 100k against a 10 s fit in p02) |
| peak memory (no analysis above 0.1 GB over the fit, except the LP, 2.1 GB per fit) | pass; LP in F2 |

## C7 API consistency

| item | verdict | evidence |
| --- | --- | --- |
| free function and facade defaults agree | F7 | p09, p10 |
| scalar and sequence grids across siblings | F5 | p07 |
| error types | F9 | p09 |
| no global state changes (NumPy RNG, warning filters) | pass | p07 |
| `_rule_bound.py` (learned-rule bound pieces) | pass: covered by the learned-rule bound unit tests (`test_learned_rule_bound*.py`, `test_optimal_rule_sensitivity.py`) and X175's audit of the bound itself; X176 read the module for state and API only |

## T11

| item | verdict |
| --- | --- |
| published worked example reproduced by hand | E-value: pending `sources.md`; marginal bounds: the closed forms (p04, p08) stand in, as no published numeric example of Tan's bound with this estimator was found in the repository's sources; tilt: p05 builds the law from the SRR definition |
| centre at sensitivity zero | pass (Gamma 1, gamma 0) |
| monotone widening | pass |
| grid against single calls | pass (marginal rows equal single-Gamma calls, p07 `gamma=np.float64(2)` vs grid) |
