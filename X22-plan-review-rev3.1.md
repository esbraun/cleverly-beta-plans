# X22 plan confirm review, rev 3.1

**Verdict: amend then implement.** One blocker remains in the F4 fix. It is a local amendment to
I-2.1 and I-3.2. Every other finding of `X22-plan-review-rev3.md` is resolved correctly.

| severity | count |
| --- | ---: |
| blocker | 1 |
| major | 0 |
| minor | 2 |
| nit | 0 |

Scope: the sections the rev 3.1 table names (I-1.2, I-1.3, I-2.0, I-2.1, I-2.4, I-2.6.3,
I-2.6.5, I-2.8, I-3.1, I-3.2, I-3.3, I-4, I-5, I-6, II-2.2, II-3.1), against `cleverly-tmle`
`92671c64`. I did not re-review the unchanged sections.

## 1. Resolution of the rev 3 findings

| id | resolved | check |
| --- | --- | --- |
| F1 base side imports the main checkout | yes (minor 2 refines it) | `PYTHONPATH` precedes the editable `.pth`. A dummy `cleverly` under `PYTHONPATH=<dir>/src`, imported from `/tmp`, resolved to `<dir>/src/cleverly/__init__.py`. If a base side runs without `PYTHONPATH`, `meta.json` names the main checkout and its HEAD, so `compare` exits 2. The A/A control and the re-write after each merge are in G1 and G13 |
| F2 the contrast bound | yes (minor 1 refines it) | The one-column claim is right. The contrast is stated as `c·Σ|g_j| se_j / se_contrast` with no a priori value. The counterexample test asserts the ratio exceeds 3. The mutation `√2 c` fails that test |
| F3 the replay list | yes | `replay --all` minus `REPLAY_EXCLUDED`; 69 studies. The budget arithmetic holds: 12 sides × 0.7-0.75 CPU-h ≈ 8.5-9 CPU-h |
| F4 the outer exits | **partly** | Right for point IPSI and for DRTMLE in the default `"drtmle"` order. Wrong for the `"benkeser"` order and for the missing-outcome reduction (finding 1) |
| F5 the witness setup | yes | `q_bounds=(0, 1)`, a raw-scale stub and a cell-mean classifier. On `{W1}` the classifier returns `ḡ` exactly. On `{W1, Z}` it returns `g_0` exactly, so the mutation is detected. `g_bounds=(0.01, 0.99)` does not bind on `[0.25, 0.75]` |
| F6 the (h) text | yes | The consistency sentence now names the fitted mechanism. The X33 (e) counterpart is corrected the same way. It names each family's fitted nuisances on the window and states the product-rate condition for the interval |
| M1-M8, N1, N2 | yes | `_retarget_detailed` is the builder; C-TMLE uses `restrict(rows)`; the vacuous control is replaced; the roadmap range is `:830-852` (`### X21` is at `:853`); the page `point-treatment-survival.md:250` is repointed to X33; R-abc4 names `NO_ALTERNATIVE`; the label test has a control; the X33 collisions are listed; the budget is restated; the nit fixes are applied |

## 2. Findings

### Finding 1. Blocker. The DRTMLE exits read a rule ratio that can be stale

**Evidence.** I-2.1 says the ruled solvers record `Fluctuation.rule_ratio` "at the reported fit".
The DRTMLE exits then test `fluctuation.rule_ratio <= 1`. Two DRTMLE paths judge the outcome
equation at a pair that differs from the one the solver saw:

- `solve_with_reduction`, `targeting.py:1943`. The round restates equation (8)'s score through
  `_restated_outcome_score` at the pair the round exits at. Its docstring (`:2581-2594`) says this
  is a no-op under the `"drtmle"` order. Under `"benkeser"`, steps 4 and 6 move both the
  regression and the mechanism after equation (8) is solved. The helper replaces `score`, not a
  new `rule_ratio`.
- `_solve_missing_outcome_reduction`. In every round the outcome is solved first (`:2200`). Then
  the observation mechanism, the treatment mechanism and the reductions move (`:2215-2249`), and the
  outcome scores are recomputed at the new pair (`:2251` onwards). The `worst` at `:2294` is built
  from those restated scores. The plan instead puts `spec.tol * fluctuation.rule_ratio` there, which
  is the solver's value at the old pair. This happens in every round, not only under one order.

Under a declared rule, both paths can therefore exit at `"tolerance"`, with `failure is None`,
while the outcome equation at the reported pair misses its rule. That is the stale-score hazard the
shipped restatement exists to remove. The new I-3.2 row "(b) alternating exits" asserts
`rule_ratio <= 1` on the same stale field. It can pass for the wrong reason, and none of its
mutation controls drops the restatement.

**Remediation.**

1. `_restated_outcome_score` takes the `StopContext`, and under a declared rule recomputes
   `thresholds` and `rule_ratio` at the restated pair. For `scaled_var`, `sd_j` must come from the
   restated `Q*`.
2. The missing-outcome loop computes the outcome's rule ratio from the restated standard and extra
   scores it already builds. It does not read `outcome_fit.rule_ratio`.
3. In I-3.2, add a witness: on the test law under `order="benkeser"` and on the missing-outcome
   fit, the solver's ratio and the restated ratio differ by more than a named floor.
4. Add a mutation control: read the solver's `rule_ratio` at the exit, and the test must fail.
5. Point IPSI needs no change. Its outcome solve is the last step of each round (`:858`), so its
   recorded ratio is current at `:877`.

### Minor 1. `rule_bound_se`: state when "never above" holds, and define `se_j`

`residual_se <= rule_bound_se` follows from the rule only when the rule was met at the reported
iterate. It also needs `se_j` defined as the threshold's own `sd_j/sqrt(n_u)`. That definition
matches the package variance: `influence_variance`, `inference/cluster.py:152` and `:158`, gives
`n_c·var(sums, ddof=1)/n²`, which equals `sd_j²/n_u` for `IC_uj = (n_u/n)·Σ c_ij`. An unconverged
fit can exceed the bound. Write "for a fit that met the rule", and have the test assert the
inequality only there.

For a score-column contribution (D4), "at most `c`" for a single arm mean holds only up to the
in-sample covariance between the score part and `Q*_a(W)`. Write "about `c`", or have the test
compute the value instead of asserting `<= c`.

### Minor 2. `meta.json` should record the diff, not only a dirty flag

`compare` exits 2 on the same tree and commit. Suppose A is written from the main checkout before
any edit and B after uncommitted edits. Both have the same tree and HEAD, so `compare` refuses a
valid comparison. The likely response is `--same-source`, which disables the guard. Record the
sha256 of `git diff HEAD`, plus the untracked files under `src/`. Refuse only when the tree, HEAD
and diff hash are all equal.

## 3. New sections with no finding

| section | result |
| --- | --- |
| I-2.0 default-path exception for the outer exits | sound. The `if spec.stopping == "relative":` branch keeps the shipped expression verbatim. Pins and replay cover it |
| I-2.1 point IPSI exit `max(spec.tol·rule_ratio, settled) <= spec.tol` | equivalent to `rule_ratio <= 1` and `settled <= tol`. The stall rule reads the mechanism score only |
| I-2.6.3 restriction and DRTMLE texts | correct as pinned |
| II-2.2 Markov text | correct. LTMLE robustness is per family over all nodes, which is what the text states |
| I-3.3 label test and control | sound |
| I-4, I-5 | consistent with the fixes; G3b carries the F4 tests (amend per finding 1) |

---

## Rev 3.2 check

**Verdict: implement.** The rev 3.1 blocker and both minors are resolved. One new minor remains.
It is cheap and does not block the start of implementation.

| item | resolved | check against `targeting.py` at `92671c64` |
| --- | --- | --- |
| F1 stale DRTMLE ratio | yes | `_restated_outcome_score` (`:2564`, called at `:1943`) gains `stop=` and refreshes `thresholds` and `rule_ratio` at the restated pair. Under `"drtmle"` it remains a no-op (`:2581-2594`), so the default path is unchanged. The missing-outcome loop now computes the ratio from the restated `standard_score` and `extra_score` (`:2251` onwards). It no longer reads `outcome_fit.rule_ratio` from `:2200`. Point IPSI's solve at `:858` is the last step of each round, so its ratio is current at `:877`. The closing judgements (`:2092`, `:2123`) read `fluctuation` from the closing pass. "The ratio of the record they judge, at that record's pair" is the correct rule there, and G3b records which record each site reads |
| `rule_ratio_at` | yes | It is a pure function of the scores, the contributions, the `StopContext` and the rule. It is the one place that computes thresholds, so the solvers and the restatements cannot drift apart |
| M1 | yes | `se_j = sd_j/sqrt(n_u)` matches `cluster.py:152` and `:158`. The inequality is now claimed only for fits that met the rule. A D4 row reads "about `c`" and is computed by hand |
| M2 | yes | `meta.json` stores the hash of `git diff HEAD` and of untracked files under `src/`. `compare` refuses only when tree, HEAD and diff hash are all equal. G1 tests the case of one tree and HEAD with different hashes |

### Minor 3. The stale-ratio mutation control is only conditionally detected

The mutation "the exits read the solver's `rule_ratio`" fails the record-equality assertion only
if the solver's ratio and the restated ratio differ **at the reported pair**. Witness (2) requires
a difference above 1e-2 "at some round". The last round of a converging alternation moves `Q*`
and `g` least. So the stale ratio and the fresh ratio can agree there, and they can also fall on
the same side of 1.

**Remediation.** Make the test assert, for **every** round in the trace, that the ratio the exit
used equals the hand ratio at that round's pair (1e-12). Witness (2), a difference at some round,
then guarantees that the mutation fails.
