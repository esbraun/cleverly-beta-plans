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
| oracle-nuisance exact identity | marginal bounds: pass by substitution: with correctly specified GLMs the population closed forms are matched within MC error (p04, p08); the library's own unit test (`test_marginal_sensitivity.py`) reproduces the LP's sharp bound with oracle nuisances on a finite law to `rtol=1e-12`. Targeted tilt (a fluctuation solved per gamma, `missingness.py:833-857`): delegated to its unit tests, read for this row: `test_missingness_tilt_targeted.py::test_the_score_is_solved` (the tilted score at the solution, per target kind), `::test_every_curve_matches_the_exact_derivative` (the curve against the exact Gateaux derivative) and `::test_each_term_is_live` (mutation controls per term); p05 checks the solved tilt against the law's truth | |
| TMLE against one-step ladder | n/a: X145's ladder compares estimators of the fit's own target; the X176 analyses target other parameters (bound ends, tilted means) for which no one-step comparator ships. The tilt's targeting is checked by its unit tests (score solved, Gateaux derivative) and p05 coverage | |
| invariances: row order, non-default index, float32, column order, boolean treatment, Arrow-backed pandas, polars | pass (exact to 1e-10) | p12 |
| invariance: dotted and spaced names | pass; integer column names fail at the fit (already X147-F5) | p12 |
| symmetry: ATE(a, b) ends against -ATE(b, a), ratio inversion | pass: exact at Gamma 1 (4e-7); off Gamma 1 one end moves by up to 2e-4 because the binary quantile is the indicator 1{mu > 1 - tau}, and the relabeled fit's mu (equal to 1e-7) crosses the threshold on one row (p12 follow-up counts 1 to 2 flipped rows per side). The documented margin condition, not a defect | p12 |
| outcome affine (3Y + 10) | pass (ends scale by 3) | p12; also the reviewer's probe |
| path agreement: `to_frame`, `summary`, `to_dict`, `save`/`load` then the analysis, pickling the bounds, `keep_learners` | pass (exact) | p12 |
| path agreement: `max_memory_bytes` | n/a: a point fit refuses the keyword (`MethodConfigurationError`, it runs no memory guard) | p12 |
| path agreement: study API against the direct class | pass: p10 and p11 use `TMLE(...).fit`, p04 to p08 the study API; both reach the same functions | |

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
| 1% treated, near positivity violation (binary bounds, tilt) | pass (finite, wider) | p12 |
| p > n (150 rows, 203 columns), default LP | pass (completes) | p12 |
| polars and Arrow-backed inputs | pass (equal) | p12 |
| zero and extreme weights | refused at the fit (`DataError`, effective sample size) | p12 |
| one giant cluster and singletons | pass | p12 |
| n below the fold count | refused at the fit (`DataError`) | p12 |
| all-zero binary outcome | fails at the fit with a raw scikit-learn error (X150's and X147's surface, not filed here) | p12 |

## C4 Errors and refusals

| item | verdict | evidence |
| --- | --- | --- |
| each X176 operation on every composition the fuzzer fits (157 fits of the point cases; longitudinal, survival and mediation cases rerun separately) | F6, F7, F9; the rest refuse with a `CapabilityError` and a reason | p09 |
| capability rows agree with the calls | F7 (tipping on 8 compositions) | p09 |
| tilt refusal order (`fit_wide_tilt_refusal`) | pass | p07 (no missing outcome), p09 |
| longitudinal, survival and mediation fits (27 fits) | pass apart from F6 (mediation); no capability mismatch | p09 reruns per case |
| `planned_fits` raises the same refusal | n/a: the X176 operations are post-fit calls with no `planned_fits`/`planned_refits` preview; their refusals are declared before any learner by the capability rows (checked in p09) | |
| warnings counted on default calls | pass: 0 warnings from marginal (continuous), tilt, tipping and E-value default calls on fits inside the registered scopes | p12 |

## C5 Support-label honesty

| item | verdict | evidence |
| --- | --- | --- |
| marginal-bound limits licensed only inside study SH | F1, blocker (licensed at every Gamma; measured at 1.5) | p06 |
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
| `tipping_gamma` | F4 (harness R0: warm median 127.7 s against a 10.2 s fit, threshold 60 s) |
| peak memory (p02: binary analyses at most 0.03 GB over the fit, the continuous bound 0.31 GB at 30k; the LP 2.1 GB per fit; harness R0 peak 1.47 GB, the fit's) | pass; LP in F2 |

## C7 API consistency

| item | verdict | evidence |
| --- | --- | --- |
| free function and facade defaults agree | F7 | p09, p10 |
| scalar and sequence grids across siblings | F5 | p07 |
| error types | F9 | p09 |
| no global state changes (NumPy RNG, warning filters) | pass | p07 |
| `EValue.plot()` returns a figure registered with pyplot (one open figure per call) | reported to X180, which owns `plotting.confounding` and the open-figure rule | p12 |
| error text names the user's arguments | pass (unknown estimand lists the fit's parameters) | p12 |
| `_rule_bound.py` (learned-rule bound pieces) | pass: p13 checks every closed form against an independent computation on random inputs (K = 2, 3, 4): `vertex_moments` against dense simplex sampling (4e-16 relative), `majorant_weights` dominates the supremum (min gap -7e-15, rounding), `_value_maximum` and `_contrast_maximum` on indefinite and zero coefficients (never below the sampled maximum, attained to 4e-15, regimes in the simplex), `uniform_gains` against sampled regimes (none beats lambda*), the moment ratio recomputed at its returned regime (3.7e-10), and an independent Dinkelbach iteration on a fine simplex grid (|relative difference| 2.5e-11 at K = 2, 4.7e-5 at K = 3, the grid's resolution; natural course 3.9e-12). The fold-rule regimes (`combined_rule_regimes`, `split_mean_regimes`) are checked end to end by `test_learned_rule_split_mean.py` and `test_learned_rule_stacked.py`. The public learned-rule omitted-variable bound that reads these pieces is X175's surface |

## T11

| item | verdict |
| --- | --- |
| published worked example reproduced by hand | E-value: pass against the EValue 4.1.4 vignette's reproduction of the 2017 examples (`sources.md`; the article itself was not read): `evalue_from_rr` 3.9 -> 7.263034, 1.8 -> 3.0, 0.80 -> 1.809017, 0.91 -> 1.428571, and the limit rule (nearer limit only, 1 when the interval crosses the null) matches `evalues.RR`. The Gaussian conversion divides by the marginal SD, the authors' conservative reading, which the docs did not say: X176-F11 (minor, docs, #1065); marginal bounds: no published numeric example of the DGK estimator exists in the sources the docs cite (the docs state the paper itself was not read); the population closed forms of Tan's model (p04, p08) are the hand computation, and the unit test matches the authors' replication code; tilt: p05 builds its law from the SRR definition |
| `simulated_confounding`, `benchmark`, positivity, truncation, balance | n/a: owned by X175 and X177 |
| centre at sensitivity zero | pass (Gamma 1, gamma 0) |
| monotone widening | pass |
| grid against single calls | pass (exact): p14, marginal bounds grid (1, 1.5, 2, 3) against each Gamma alone, binary and continuous outcomes, and the tilt grid (-1, 0, 0.5, 1, 1.5) against each gamma alone for `ate` and `rr`: every numeric column equal (difference 0) |
| watch item | at p/n = 0.4 (n = 300, p = 120) the estimated continuous bounds were not nested in Gamma (findings review probe: upper end 0.22, 0.077, 0.099 at Gamma 1, 1.5, 2), within one SE. Estimation noise of the cross-fitted quantile at small n, not a defect of the population bound; no finding |
