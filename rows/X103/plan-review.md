# X103 plan review (rev 1)

Verdict: **amend then implement**

Counts: blocker 3, major 2, minor 9, nit 3.

Reviewed at cleverly-tmle `619ce112` against `rows/X103/plan.md` rev 1 and `rows/X103/sources.md`.
Scratch scripts: `/tmp/claude-0/-home-user/8e5e05ab-f4d3-5689-bf54-3213ed44d78d/scratchpad/review1/sim.py`
and `sim_ps.py` in the same folder. Commands and outputs are quoted in the findings.

The design (three diagnostics, the history strata, the unweighted within-stratum SD, the
`N`-weighted summaries, the discrete censoring-as-exposure contrast, omitting feedback under an
absorbing event) is sound and follows the source. All three blockers sit in the test plan: three
of the mutation controls cannot fail, because the factor they remove has no effect on the
expected contrast. One major finding is a diagnostic that cannot see the error it is named for.

## Verified plan claims

| claim | verdict |
| --- | --- |
| `Mechanism.treatment_observed` is the field at `sequential.py:359`, `censoring_observed` at `:362` | correct |
| `treatment_observed[t]` is an `(n, K)` out-of-fold matrix at the observed history, predicted at every row (rows not at risk read code 0 and are never meant to be read) | correct (`_categorical_node`, `sequential.py:2245-2287`) |
| held / identity nodes store no treatment matrix | correct: `np.zeros((n, 0))`, factor 1 (`sequential.py:1471-1476`). The same holds at continuous nodes (`:1536-1561`) and at collaborative nodes after the first (`collaborative.py:2090-2092`) |
| known (divided) treatment node stores the declared matrix | correct (`sequential.py:1496-1505`) |
| declared-in-sample (tilt) node stores the composed tilted-law factor | correct (`sequential.py:1477-1493`, `:2280-2287`); with observation weights `b` this is the weighted law's mechanism, which is the right one |
| odds-tilt *plan* node: `treatment_observed` is still the fitted model | correct; only `_cumulative_with_unbounded` leaves the tilt factor out of the regimen product (`sequential.py:503-506`) |
| `censoring_observed` is 1-free and empty without censoring nodes | correct: `()` when `data.censoring_names` is empty (`sequential.py:1579-1581`), one entry per node otherwise |
| `censoring_observed` is the censoring retention | **only without eliminated causes**: on `eliminate=` data it is the product with the competing factor (`sequential.py:1655-1660`), see finding 5 |
| cross-fitted SDR/IPSI: `result.mechanism` is out of fold, not per-fold | correct: `result.mechanism` is `repeats[0].mechanism` (`estimator.py:1942-1944`), the out-of-fold fit; per-fold fits are in `fold_mechanisms` (`sdr.py:414-432`) and need not be read |
| collaborative fits store a usable mechanism | correct with a caveat: per-arm selected candidates at the last horizon (`collaborative.py:2028-2098`), see finding 11 |
| hazard engine stores a `fit_mechanism` mechanism | correct (`estimator.py:6264`) |
| at-risk before `A_t` = `uncensored_through(t-1) & event_free_through(t-1)`, the treatment model's fit rows | correct (`data.py:3054`, `:3161`; code at `sequential.py:1466`; the cited `:1346-1358` is the docstring saying so) |
| node order `L_t, A_t, C_t, Y_t` | correct: censoring is fitted on the same rows as treatment (`sequential.py:1466-1469`, `:1599-1609`), so `C_t` follows `A_t` and precedes `Y_t`; `uncensored` is "after time t" (`data.py:406-407`) |
| repeated outcome `Y_s` enters block `s+1` | correct (`data.py:566-568`, `:784`) |
| `Mechanism.cumulative` bounds cumulative prefixes, `sequential.py:443-462` | correct; note `_observed_cumulative` (`estimator.py:3663-3685`) already builds the observed-path prefix the report needs |
| `g_bounds` is a resolved tuple on the config | correct (`estimator.py:1578`; no "auto", `utils/bounds.py:165-185`) |
| `balance.py:335`, `:256`, `:271`, `:444`, `:564-610`, `:571-580` | correct; the continuous refusal is at `:434-440`, not `:436-442` (immaterial) |
| `_weights.py:582` `_balance_object`, `:625` `balance` | correct |
| `engine.py:781-791` computes `retention_at_targets` from `(2, n, M)` `retention_before`; `:904` copies it to the record | correct; the record field is named `retention_before`, `(2, n, K)` at `t_k^-` |
| `S_c(t_k^-)` side of the limit and grid indexing | correct: `searchsorted(grid, horizons, "left") - 1` reads the product strictly before `t_k` (`engine.py:788-790`); reading local `retention_before[a, i, searchsorted(grid, T_i, "left")]` gives `S_c(T_i^-)` |
| stabilization cancels inside a cell [derivation] | correct for all three diagnostics: every numerator is a function of the cell's fixed history and arm, and the censoring numerators are per-node constants |
| status-known identity for the continuous fit [derivation] | correct: `E[I(known)/S_c(min(T~,t)^-) | A, L] = P(T<=t) + P(T>=t) = 1` for continuous `T`, with `T` all-cause and `T~ >= t_k` inclusive; simulated: weighted SMD -0.002 (sim C below). But see finding 4 on what it can detect |
| feedback weight `W_a(t-k) x W_s(t)`, single treatment factor, censoring cumulative, numerators ignore prior exposure | matches sources.md S 3 and S 4 |
| Diagnostics 1 and 3 among the uncensored; censoring as a second exposure "after joint inverse probability weights" | matches sources.md S 4 |
| unweighted within-history pooled SD, optional; "same scale" quote | matches sources.md S 3 (footnote a) |
| `N`, the three summaries, footnotes c and d | match sources.md S 3 |
| "extrapolations that are hard to justify" (regression for continuous exposures) | matches sources.md S 3 |
| "exposure variation given exposure history" | matches sources.md S 7 |
| Diagnostic 3 weights include retention factors `1..t-1` | **not in the source**: sources.md S 4 says D1 and D3 are computed among the uncensored with the treatment weight `W_a(t)`; see finding 7 |
| continuous "censoring" row is "Diagnostic 3 with joint treatment-and-censoring weights (S 4)" | **misattributed**: S 4's "joint inverse probability weights" is for the check of `S(t)` as the exposure, not for an `A` contrast; see finding 4 |
| no assessment-facade row reads `covariate_balance` | correct (grep of `src/cleverly`: only `sensitivity/__init__.py` and `plotting/_weights.py`) |
| no new `KINDS` entry is needed | correct: `test_sweep_coverage.py` counts fit results, methods, engines, targets and support-key values; `BalanceOverTime` is none of them |
| plot matrix families with an `"X103"` cell | correct list: 21 cells, `test_plotting_result_matrix.py:419-696`. `hazard_mtp` is a three-arm categorical policy on a held design (`_capability_sweep_support.py:1457-1464`), so it **draws** |

Simulations cited below (n = 400,000, fixed seed; N-weighted, within-stratum unweighted pooled SD,
as the plan defines):

```text
$ .venv/bin/python -I sim.py
A  D3 at A2, cov L1: unweighted 0.6874
A  D3 at A2, cov L1: true 1/(g1 c1 g2) 0.0039
A  D3 at A2, cov L1: mutation 1/(g1 g2) [drop c1] -0.0038
A  D3 at A2, cov L1: mutation 1/(g1 c1) [drop g2] 0.9043
B  D2a (A1,L2): 1/g1 0.4497   D2a (A1,L3): 1/g1 0.5986
B  D2a (A1,L2): 1/(g1 g2) cumulative 0.4478   D2a (A1,L3): 1/(g1 g2) cumulative 0.5099
B2 D2a (A1,L2) among retained: 1/(g1 c1) 0.4495
B2 D2a (A1,L2) among retained: 1/g1 [drop c1] 0.4863
B2 truth E[L2|do A1=1]-E[L2|do A1=0] / sd: 0.4534
C  plan's status-known A-contrast of W at t=1, true S_c -0.002
C  within-arm known(1/S_c) vs whole arm, std diff, true S_c [-0.0004, 0.0008]
C  plan's status-known A-contrast of W at t=1, S_c ignoring W -0.001
C  within-arm known(1/S_c) vs whole arm, std diff, S_c ignoring W [-0.1672, -0.1789]
C  share known: 0.75

$ .venv/bin/python sim_ps.py      # make_point_survival(n=400_000, seed=3, n_times=4, continuous_event_time=True), true pi and S_c
t=2.0 W1: unweighted 0.3017  1/(pi Sc) -0.0011  mutation 1/pi -0.0030
t=2.0 W2: unweighted 0.3333  1/(pi Sc) -0.0064  mutation 1/pi -0.0085
t=3.0 W1: unweighted 0.3011  1/(pi Sc) -0.0010  mutation 1/pi -0.0041
t=3.0 W2: unweighted 0.3331  1/(pi Sc) -0.0058  mutation 1/pi -0.0090
```

Laws: sim A/B `L1 ~ N(0,1)`, `A1 ~ Bern(expit(0.8 L1))`, retention `c1 = expit(1 - 1.2 L1 + 0.5 A1)`,
`L2 ~ N(0.5 A1 + 0.5 L1, 1)`, `A2 ~ Bern(expit(0.3 A1 + L2 + 0.5 L1))`, `L3 ~ N(0.4 A1 + 0.8 A2 + 0.5 L2, 1)`.
Sim C: `W ~ N(0,1)`, `A ~ Bern(expit(0.5 W))`, event rate `0.5 exp(0.3 A + 0.8 W)`, censoring rate
`0.4 exp(0.8 W)` in both arms, the wrong model a constant rate per arm.

## Findings

### 1. blocker: test 4's retention-factor mutation cannot fail, and the retention factor that matters has no witness

Evidence. For a contrast across `A_t` within `Ā_{t-1}`, any factor that is a function of the
variables before `A_t` (every `g_s` and `c_s` with `s < t`) multiplies both arms' weighted means
alike once `1/g_t` makes `A_t` independent of the past:
`E[f I(A_t=a) C / g_t | h] / E[f I(A_t=a) / g_t | h] = E[f C | h] / E[f | h]` for both `a`. Dropping
`c_1` from the Diagnostic 3 weight at `A_2` therefore leaves the expected difference at zero. Sim A:
true weight 0.0039, mutation without `c_1` -0.0038, mutation without `g_2` 0.9043. Test 4 says
the `c_1` mutation "breaks balance of `L_1`"; it does not. The same argument makes every
pre-exposure factor invisible in the `"censoring"` contrast at `C_t`. The place where retention
does move the expectation is the feedback diagnostic, where `c_s..c_{t-1}` follow `A_s` and select
on it. Sim B2: with `1/(g_1 c_1)` 0.4495 against truth 0.4534, without `c_1` 0.4863. No test pins it.

Remediation. Delete the `c_1` mutation from test 4, keeping its censoring-diagnostic half, and add
a mutation control to it that drops the `C_t` factor. Add the retention witness to test 5: a law
where retention after `A_1` depends on `A_1` and `L_1`, `(A_1, L_2)` among the retained, weight
`1/(g_1 c_1)` near the true effect, and a mutation without `c_1` that moves it. Size the law so the
gap is several standard errors (sim B2's 0.037 gap is too small at n = 20,000; raise the
`A_1` and `L_1` coefficients in the retention model). State in section 2 that pre-exposure factors
set the reference population of Diagnostic 3 and the censoring contrast but not whether their
expectation is zero, so no witness can target them, and that test 1 pins them exactly.

### 2. blocker: test 5's "not cumulative" mutation cannot fail on `(A_1, L_2)`

Evidence. `L_2` precedes `A_2`, so `E[1/g_2(A_2 | H_2) | H_2] = K` (the number of arms). Multiplying by
`1/g_2` rescales numerator and denominator of every cell mean by the same constant. Sim B:
`(A_1, L_2)` 0.4497 with `1/g_1`, 0.4478 with `1/(g_1 g_2)`. The cumulative weight that differs from
the single factor is one over the treatments *between* `A_s` and `L_t`: `(A_1, L_3)` 0.5986 against
0.5099.

Remediation. Pin "not cumulative" on `(A_1, L_3)` with `T = 3`, a law where `A_2` depends on `L_2`
and affects `L_3`, mutation `1/(g_1 g_2)`. Compute the expected gap for the chosen law in the
plan and size `n` so the test passes and the mutation fails with a margin of at least 4 standard
errors.

### 3. blocker: test 10's continuous-time mutation cannot fail on `make_point_survival`

Evidence. Dropout there is `0.03 + 0.02 A + 0.02 W1 + 0.01 W2` per visit
(`datasets/survival_point.py:98-106`). With the true `π` and `S_c` at n = 400,000, dropping `Ŝ_c`
moves the weighted SMD from -0.0011 to -0.0030 for `W1` at `t = 2`, and from -0.0064 to -0.0085 for
`W2` (`sim_ps.py`). The standard error of an SMD at n = 4,000 is about 0.03, so "a mutation that
drops `Ŝ_c` breaks it" passes or fails by chance. "The true model passed as learners where possible"
is not available as worded: the engine takes `censoring_library` hazard learners, and a Cox model
cannot represent dropout at the visits.

Remediation. Build the test on a dedicated law with continuous exponential censoring whose rate
depends strongly on `W` and differently by arm (for example `0.4 exp(0.8 W + 0.8 A W)`), so
dropping `Ŝ_c` changes the expected contrast by several standard errors. Fit with a Cox
`censoring_library` that the law satisfies. State the expected values and the margin in the plan.
The same law serves finding 4's censoring check.

### 4. major: the continuous-time "censoring" diagnostic cannot see a censoring-model error that is the same in both arms

Evidence. The proposed row compares treated with reference among units whose status at `t_k` is
known, weighted by `1/(π Ŝ_c)`. That is an `A` contrast. A wrong `Ŝ_c` shifts both arms' weighted
means, and the contrast moves only by the difference between the two shifts. Sim C: censoring
depends on `W` equally in both arms, and the model ignores `W`. The plan's contrast is -0.001,
the same as under the true model (-0.002), while the risk the fit reports stands on that wrong
censoring weight. A within-arm check that compares the `1/Ŝ_c`-weighted status-known mean with
the whole arm's mean has expectation zero under a correct `Ŝ_c`, by the same identity. It reads
[-0.0004, 0.0008] under the true model and [-0.167, -0.179] under the wrong one. The plan also
attributes its row to S 4 ("joint inverse probability weights"), but sources.md S 4 uses that
phrase for checking `S(t)` as the exposure, which the plan's discrete `"censoring"` row does and
this row does not.

Remediation. Name the plan's row what it is (`"confounding"` at `t_k` with joint weights, or
`"joint"`). Add a `"censoring"` row for continuous-time fits that holds, per arm and target time, the
standardized difference between the `1/Ŝ_c(min(T~, t_k)^- | a, L)`-weighted mean of each baseline
covariate among the status-known units and its mean in the whole arm. That is the
censored-versus-not contrast at the level a continuous-time fit has, and its zero follows from
the identity the plan already derives. Mark it [derivation]. Test it with finding 3's law,
including a mutation that uses a censoring model without `W`. Answer open question 1 this way.

### 5. major: on data that eliminates competing causes the censoring diagnostic's indicator and factor are unspecified

Evidence. With `eliminate=`, `data.uncensored` is the composite "passed the censoring node and had no
eliminated event" and `data.retained` is censoring alone (`data.py:436-446`).
`censoring_observed[t]` is the product of the censoring and competing factors, and the censoring
factor alone is in `censoring_factor_observed` (`sequential.py:1655-1660`, docstring `:1403-1413`).
The plan's `"censoring"` row ("stayed under observation after `t`" against "censored at `t`",
weighted by `c_t` or `1 - c_t`) does not say which indicator it reads. Pairing `censoring_target`
(that is, `retained`) with `censoring_observed` gives wrong weights without any error. Pairing
`uncensored` with `censoring_observed` is coherent but reports an eliminated event as censoring.
No family in the plot matrix eliminates a cause, so nothing would catch it.

Remediation. Specify that the prefix retention factors are the composite `censoring_observed` (the
risk set is the composite). On eliminated data, report censoring as the exposure with `retained` and
`censoring_factor_observed`, and the eliminated cause as its own exposure among the units that
passed the censoring node, with `uncensored` and `competing_observed`. That is S 4's "censoring as
another exposure" applied to each removal mechanism. Alternatively, omit these rows with a stated
reason. Add a test on an `eliminate=` fit that pins the pairing, with a mutation that swaps the
factor.

### 6. minor: the meta tests that cover report classes are not in the plan

Evidence. `tests/unit/test_summary_coverage.py:188-193` fails for a class with `summary`, `to_frame` or
`to_dict` that no fixture builds. `tests/unit/test_summary_contract.py:246` checks every printed
number against the object through a reader (`summary_fixtures/balance.py:read_balance` for the
point report). `tests/unit/test_estimator_contract.py:528` (`BACKEND_ROUTES`) fails for a `to_frame` class
with no declared backend route. `tests/unit/test_documentation_api.py:294` requires
`docs/api/object-index.rst` to list every class on the categorised pages. Section 6's remark about
`OTHER_INPUTS` misreads it: that dict lists public `cleverly.plotting` names, not input types, and
no plotting name is added.

Remediation. Add `summary_fixtures/balance_time.py` (a longitudinal and a continuous-survival
report, with a `read_*` reader), `BACKEND_ROUTES` entries for `BalanceOverTime` (and
`TimeBalanceRow` if it gets `to_frame`), any new note codes fired by a fixture, and
`object-index.rst` entries. Drop the `OTHER_INPUTS` sentence.

### 7. minor: retention factors in the Diagnostic 3 weight are the plan's choice, not Jackson's

Evidence. sources.md S 4: "Diagnostics 1 and 3 are computed among the uncensored... Table 1
conditions on `S̄(t) = 0`", with `W_a(t)` a treatment-only product (S 3). The plan's table cites
"Diagnostic 3" for a weight that also carries `c_1..c_{t-1}`. The choice is defensible: it targets
the population had no one been censored, and by finding 1 it does not change whether the
expectation is zero. But it is unlabelled.

Remediation. Mark it [derivation] in the table and in the technical reference, with the one-line
reason, and say that Jackson's own D3 reweights treatment only.

### 8. minor: the continuous-time row definition leaves three cases open

Evidence. sources.md gives no rule here. The identity in the verified table needs `T` all-cause
(the notebook's continuous fit has two causes, `docs/examples/plots.ipynb` cell 42) and
"followed to `t_k`" read as `T~ >= t_k` inclusive (an administrative censoring at `t_k` is known
event-free). `ContinuousSurvivalResult.data` is `None` on a hand-built result
(`survival/result.py:656-657`), and the report has nothing to read there.

Remediation. State "an event of any cause at `T~ <= t_k`, or `T~ >= t_k`". State that units followed
past `t_k` read `record.retention_before[a, i, k]`, which is already stored, and that only event
units read the new `retention_at_time`. Add a `CapabilityError` with text for `data is None`.

### 9. minor: plot summary view, absolute or signed average

Evidence. Section 3 item 5 draws "the history-averaged absolute SMD". Jackson averages signed `Q`
(Table 2). The absolute value of a signed average hides strata of opposite sign, which is the
failure sources.md S 2 holds against the mean-weight check. The `N`-weighted mean of absolute
values is a different quantity. Section 2 also does not say how a stratum with `nan` SMD (`s_h = 0`
or fewer than two rows) enters the SMD averages.

Remediation. Draw `|Q̄_{τ,k}|` of the signed average as the marker, and name in the notes how many
strata have the opposite sign, or draw the strata range as a whisker. State that `nan` strata
leave both the numerator and `Σ N` of the SMD average, and count them in `dropped`.

### 10. minor: docs page list is incomplete

Evidence. `docs/api/plotting.md:114-116` states the refusal ("Covariate balance over time is not
drawn for any fit over time"), and `:65` names only `CovariateBalance.plot()`.
`docs/user-guide/results-assessment.md` has no balance-check subsection to put the new text under:
"balance" appears only at `:74` and `:1137`. `docs/technical-reference/continuous-time-survival.md`
exists, so "if such a page exists" is resolved. `docs/api/object-index.rst` needs entries
(finding 6). The roadmap text (`docs/roadmap.md:1942-1948`) says balance is "among the units still
following the regimen", and the plan uses all observed histories, as Jackson does. The delivered
line should state the plan's choice. Grep for X103 in `tests/` and `docs/` finds only the matrix
cells, `balance.py:609`, the roadmap rows, and the X100 delivered line. The two notebook hits are
base64 image data.

Remediation. Rewrite `plotting.md:114-116` and `:65`. Name the actual heading in
`results-assessment.md` where the subsection goes, or create a "Covariate balance" section there.
Add the continuous-time row definitions to `continuous-time-survival.md`. Record the
observed-history choice against the roadmap wording in the delivered line.

### 11. minor: collaborative fits need a reading note

Evidence. `assemble_mechanism` fills each row's treatment and retention from the candidate
selected for the arm it received, at the last horizon (`collaborative.py:2063-2098`). Each arm's
weighted mean is a Hájek mean under that arm's model, so the contrast is computable. But the
collaborative selection leaves out covariates that do not help the outcome, so imbalance on them
is expected by design and is not "the model missed something". The point docstring says the
latter (`balance.py:344-345`).

Remediation. On a collaborative fit, put a note in `summary()` and in `plotting.notes` that the
mechanism is the per-arm selection at horizon `h`, and that covariates the selection left out
are not expected to balance. Pin the note's text in test 12.

### 12. minor: witness sizing and the hand-computed fixture

Evidence. Tests 2, 3 and 5 give thresholds (0.05, 0.2, "near the true effect") without the
law's coefficients or expected values. Test 1 needs an LTMLE fit on ten units with a declared
mechanism, which the support preflight and the outcome fits may refuse. Test 10's "bit-identical
to `main`" cannot be asserted inside a unit test except by pinning literal estimates, which the
floating-versions policy (CLAUDE.md, "Tests and tooling") rules out.

Remediation. Write each law and its population value in the plan (a 400,000-row simulation, as
above, is enough), with `n` chosen for a margin of at least 4 SE on both the pass and the mutation.
Make the cell computation a function of `(LongitudinalData, Mechanism, g_bounds)` so test 1 can
pass a hand-built `Mechanism`. For the engine, assert that the new field equals
`retention_before` read at the unit's grid index, and that it draws nothing from the RNG
(`record.off_grid_share` and the estimates equal those of the same seed). Show the neutrality
against `main` once in the PR description.

### 13. minor: the family list omits shipped fits that the dispatch reaches

Evidence. The dispatch sends every non-g-computation `LongitudinalResult` to the new report. Section 1
lists "LTMLE, SDR, IPSI, collaborative, the hazard engine, working-model fits". Longitudinal IPW
(`estimator.py:9289`), SurvivalDRTMLE (`drift.py:1836`, matrix family `time_to_event_drtmle`) and the
learned-regimen and separable fits also reach it. `plotting.balance` must also accept a
`BalanceOverTime` passed directly: `_balance_object` passes through only `CovariateBalance`
(`_weights.py:585`).

Remediation. List them, and smoke IPW and DRTMLE in test 12. Make `_balance_object` pass both
report types through.

### 14. nit: categorical-level restoration has no input on a longitudinal fit

`LongitudinalData` holds float arrays and has no `encodings` (grep of `longitudinal/data.py`), so
"categorical levels restored by the same rule as `_covariate_columns`, applied per block" does
nothing. Drop the sentence, or name the source of the levels.

### 15. nit: Diagnostic 2b wording

"It estimates the same feedback quantity as 2a" overstates the source: 2b conditions on
propensity-score strata, while 2a reweights within history (sources.md S 2). Say "answers the same
feedback question".

### 16. nit: refusal 1 location

The point refusal is at `balance.py:434-440`.

## Check results without findings

- Check 6 (studies): agreed, none needed. The report is descriptive with no interval, and the
  engine field is result-neutral under `method-benchmarking.md:592-608` (no RNG draw, no estimate
  reads it). Python module hashes are not gated, so no `provenance-revisions.md` entry is needed.
- Check 7 (plots and assessment): the operation table is complete. `KINDS` needs nothing. The matrix
  cells move to `"draws"` for 19 families, and to the continuous-node `DataError` text (a
  `ValueError`, which the matrix accepts, `test_plotting_result_matrix.py:749-754`) for
  `ltmle_mtp_censored` and `sdr_mtp_censored`. `hazard_mtp` draws.
- Refusals 1 to 3 and 5 have code and text. Refusal 4 omits the feedback rows on survival fits, which
  is sound: an absorbing event truncates `L_t` after `A_s`, and S 4's censoring weight does not
  cover truncation. Make `average(diagnostic="feedback")` on such a report raise with the same
  text as the plot.

## Open questions

1. Continuous-time censoring: keep status-known at `t_k` for the joint `A` contrast. Add the
   within-arm censoring contrast of finding 4. The interval form is not needed.
2. Feedback on survival fits: omit, as recommended.
3. Default view: the history-averaged summary, as recommended, with finding 9's signed-average
   rule.
4. Return type: one function returning either class, as recommended. The union annotation is
   acceptable, and the docstring's Returns should name both.
