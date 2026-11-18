# X106 part K2 design review

Stage: **plan review** (procedure "Review the plan before implementation"). Reviewed:
`rows/X106/K2/comparison-plan.md` rev 1. Binding context: `rows/X106/plan.md` rev 3 sections 2
and 3.11 (not reopened here), `external-review/scaling-assessment-2026-11-14/review-procedure.md`,
part K8's harness (`rows/X106/K8/evidence/2026-11-18/`), and the stage-0 profiles in
`rows/X106/K2/evidence/2026-11-18/stage0/`. Code: cleverly-tmle origin/main `70ccd44` (baseline)
and the working tree on `claude/project-thread-dowgzn` (K2a prototype: `_nuisance.py`
`Propensity.columns_for`, three call sites in `ctmle.py`, untracked
`tests/unit/test_ctmle_search_speed.py`). Reviewer: Opus design review, 2026-11-18.

A plan-review READY permits implementing the reviewed proposal. It accepts no optimization claim.

## Verdicts

| component | verdict | gating findings |
| --- | --- | --- |
| K2a observed-arm columns | REVISE (measurement plan only; the code change itself checks out as bitwise) | 1, 2 |
| K2b search counts | REVISE | 9 |
| Penalized-path brief to the coordinator (not a component) | correct before it goes to Eric | 11 |

Counts: **blocker 0, major 4, minor 7, nit 2.**

## How the checks were made

Small checks only, on this container (1 vCPU visible, Xeon 2.1 GHz, 15 GiB, the five thread
variables at 1), Python 3.13, the project venv. The baseline was `git archive origin/main src`
extracted into the session scratchpad. Each arm was imported through `sys.path` with
`cleverly.__file__` asserted under that arm's `src`. No number here counts toward a pilot, and no
repository file was changed.

- **Bitwise spot checks, baseline against prototype.** A SHA-256 over psi, SE, variance and
  influence curve of every estimate, and a second one over every field of `CTMLESelection`
  (arrays by bytes, the rest by `repr`). At n = 2,000 (data seed 431): greedy two-arm, greedy
  three-arm (multinomial law), lasso `(0.1, 0.01)`, learners (one entry). At the probe fixture
  (seed 20261114): greedy at 10k and 100k. Every pair of digests matched.
- **Unprofiled public timing, greedy, `CTMLE.fit`, 100k, one fresh process per run, ABAB.**
  Probe fixture (seed 20261114): baseline 11.70 and 11.54 s, prototype 9.53 and 9.51 s (ratios
  1.228, 1.213). Same law, data seed 431: 11.05 and 11.12 s against 9.00 and 8.79 s (1.228,
  1.265). At 10k: 1.38 s against 1.23 s.
- **Kernel cost.** On 100k float64 two-arm levels, the old comprehension takes 24.7 ms
  (0.247 µs per row) and `columns_for` 1.1 ms, median of 5 after a warm-up.
- **Work-guard count.** With `Propensity.column_for` wrapped and its caller recorded, a probe
  greedy fit at n = 1,000 on the prototype calls it 196 times, every one from
  `Propensity.truncate`.
- **Profile callers.** I read `/tmp/claude-0/k2/greedy-100000.pstats`, the prototype's 10.20 s
  profile and the source of `prof100k-cand.txt`, with `pstats.print_callers`.

## Findings

### 1. Major (K2a). The expected ratio is a profiler artifact, and A1's threshold is above the real ratio

The plan derives "17.7 s to about 10.2 s (1.73x)" and the 38% share from cProfile. cProfile
charges a fixed overhead to each of the 9.14 million `column_for` calls. Unprofiled, the
comprehension costs 0.247 µs per row, which comes to 9.14 m × 0.247 µs ≈ 2.26 s. That matches the
measured saving of 2.0 to 2.3 s on a baseline fit of 11.1 to 11.7 s. The unprofiled share is
therefore about 20%, not 38%, and the paired ratio is about 1.22 to 1.27 (four pairs above).
A1 requires a lower 95% bound of at least 1.30, with 1.6 to 1.7 expected. Under plan 2.2, a pilot
ratio at or below the threshold gives no n and the claim is REVISE. The same correction applies to
D3. 108.7 m rows × 0.247 µs ≈ 27 s saved on an unprofiled baseline of roughly 150 s, a ratio near
1.3, not "210 s to about 130 s".

Required change, before the pilot:
- Restate the stage-0 table's share column and the "Expected" bullet with unprofiled public-call
  times beside the profiled ones. Put the spot timings and the per-row kernel cost in the
  evidence directory. The procedure separates profiled timings from the latency comparison.
- Set A1's threshold from the practical value and record why. The saving is about 2.2 s per fit at
  100k, it is linear in n times candidates, and greedy candidates grow as p²/2. I recommend 1.10.
  With the four pairs above, the paired log-ratio SD is about 0.018 (`s_80` ≈ 0.031 at k = 4).
  The 2.2 rule then gives n = 7 at 1.10 and also at 1.15. At 1.20 it needs about 15 pairs, and it
  fails if the pilot ratio comes in at 1.20. Choosing the threshold now, before any pilot, is
  allowed. Choosing it after the pilot is not.
- Correct D3's and D2's expectations to match.

### 2. Major (K2a). The deterministic work guard as written cannot pass, and the prototype's version is fragile

The plan says a greedy fit "calls `Propensity.column_for` zero times from the search (counted
with a wrapper)". A plain wrapper also counts the scalar calls in `Propensity.truncate`
(`_nuisance.py`, two-arm simplex branch: `self.column_for(1.0), self.column_for(0.0)`). That branch
runs for every candidate's submodel. The probe greedy fit at n = 1,000 makes 196 such calls on the
prototype. The prototype test (`test_the_search_no_longer_looks_up_columns_row_by_row`) asserts
`calls < 200` instead. That bound sits just above the `truncate` count of a modest fixture and
moves with the candidate count, fold counts and p. It is not tied to n, which is the point of the
guard.

Required change: make the guard independent of n and of the `truncate` calls. Either count only
calls whose caller frame is `_Selector._fluctuate`, `_derivative_nuisances` or
`_outcome_adaptive_nuisances`, and require zero. Or run the same fit at n = 1,000 and n = 2,000 and
require equal counts. The baseline count roughly doubles between those sizes, so a reintroduced
per-row loop fails by a factor of about 1,000. Correct the plan's "about 10^5" to the count the
baseline actually makes on the chosen fixture.

### 3. Minor (K2a). The last-match mutation control cannot fail on distinct arms

The plan says the last-match loop "differ[s] from the reference on the non-sorted arms fixture".
It does not. With distinct arms, each level matches at most one arm, so first match and last match
agree. The prototype test admits this and asserts `last_match == reference`, which tests nothing
about `columns_for`. First-match order is observable only with duplicate arm values. `Propensity`
does not refuse duplicates for more than two arms, so `(1.0, 0.0, 1.0)` or `(0.0, -0.0, 1.0)` is
constructible. The searchsorted control is fine.

Required change: add a duplicate-arm fixture, for example arms `(1.0, 0.0, 1.0)` and levels
`[1.0, 0.0]`. On it the comprehension gives `[0, 1]` and a last-match loop gives `[2, 1]`. Run both
`columns_for` and the mutated loop against the verbatim comprehension, so that the control fails on
the mutation. Or, if the plan prefers, drop the first-match claim. In that case state that the arms
are distinct by construction (`CausalData.arm_codes` is `(0.0, …, K-1.0)`), which makes the order
unobservable.

### 4. Minor (K2a). State the exactness argument at its true scope

I checked the bitwise claim and it holds for every input that reaches the three sites. The plan
should say why:
- `data.treatment` is float64 by construction. `encode_treatment` returns
  `np.asarray(..., dtype=float)` or a `searchsorted(...).astype(float)`, and `subset` and
  `with_treatment` keep float. So the `float(arm)` in the comprehension and the
  `np.asarray(levels, dtype=float)` in `columns_for` read the same doubles. Integer, bool and
  float32 inputs would also convert identically: exact widening, and round-to-nearest above 2^53
  in both.
- The arms are `CausalData.arm_codes`, which are Python floats. The one theoretical divergence is
  a NumPy float32 arm scalar. Under NEP 50 the scalar comparison `np.float32 == float` runs in
  float32, while the array path widens to float64. No caller passes one. State "arms are Python
  floats or float64" as a precondition in the docstring.
- NaN matches nothing in either path. `-0.0` matches `0.0` in both, and the binary pass-through
  can carry a `-0.0` treatment. The `KeyError` text is identical, including `nan`, and names the
  first unmatched level in input order.
- The plan says "Both produce `int64` (`dtype=int`)". The derivative site (`ctmle.py:3551` on the
  prototype) had no `dtype=int` on the baseline. That gives int64 for any non-empty treatment. An
  empty one would be float64 and raise `IndexError`, which no fit reaches because n ≥ 1. Say so.
- Memory: 0 and 1 are cached small ints, so the old list cost 8 bytes per slot, not 28 + 8.
  "Peak goes down" overstates it. "No larger" is accurate.

### 5. Minor (K2a). Make the pair digest generic and include the selected mechanism

The digest lists selected `CTMLESelection` fields by name and omits `covariates`,
`restricted_pool`, `patience`, `strategy`, `preorder` and `target_names`. The procedure also asks
for nuisance predictions.

Required change: digest every dataclass field of `CTMLESelection` (arrays by bytes,
`folds.assignment` by bytes), excluding by name only K2b's new fields. Add the selected
candidate's propensity values and targeting outcome (`nuisance.propensity.values`,
`targeting_outcome.observed` and arms) when the harness can reach them. Under `repeats`, digest
each draw's record.

### 6. Minor (evidence). The stage-0 evidence is incomplete, and one count is wrong

- `evidence/2026-11-18/stage0/prof100k-lassodef-cand.txt` is 0 bytes. The plan's "about 130 s"
  rests on it. The session copy at `/tmp/claude-0/k2/` holds 9,808 bytes and reports 120.7 s.
- No command line or environment record says which script and arguments produced each file.
  `prof.py` is the explicit-pair script, and `prof_dflt.py` is the default-grid one. `prof.py`
  dumps its pstats to `/tmp`.
- "Candidate treatment-mechanism fits 3.35 s (198 sklearn fits)": the profile has 180
  `LogisticRegression.fit` calls, 60 non-intercept covariate sets × 3 fits each. The intercepts are
  computed by hand, and the selection folds use 2 inner folds plus 1 full-training fit. The other
  18 `run_fold` calls are the outcome GLM fits of the analysis base and the five selection bases.

Required change: copy the full file, add the commands and an `environment.json`, and correct the
count.

### 7. Minor (stage 0). The "assessed, below threshold" retargeting is honest in size but incompletely itemized

The magnitude is right. `restrict` runs 245 times (110 from `target`, 135 from `influence`, 110 of
those through `penalty`) for 0.73 s, and the repeated half is about 0.33 s. The plan does not list
the other fold-local invariants that plan 3.11 names ("loss inputs"):
- The observed-arm columns themselves. `columns_for(self.data.treatment[rows])` is identical for
  every candidate on a branch. K2a vectorizes it (0.12 s over 110 calls after K2a) where a
  per-branch cache would remove it, also bitwise.
- `_restrict_fit(initial, rows)` in `target`, repeated for every trial of a step that shares one
  initial fit. The `ctmle.py:5647` lambda takes 0.10 s in all.
- The duplicate `restrict(submodel, rows)` in `target` and `penalty`.

Together these come to about 0.5 s, roughly 5% of the unprofiled 9.5 s candidate fit. Required
change: list them with their numbers, state the practical threshold that was applied, and say why
the per-branch column cache was not taken. Then a later part neither repeats the work nor slips it
in unreviewed.

### 8. Minor (harness). Say what the seeds seed and how pairs are ordered

Plan 2.2 specifies alternating order. K8's `drive.py` draws each pair's order from a seeded
generator (`--seed`). The plan's "seeds 401, 403", "411, 413" and "421 to 425" read as data seeds,
but the fixture seed is fixed at 20261114.

Required change: state that these are arm-order seeds, one per cell (A1 and N1 respectively), with
the data and `random_state` fixed. State the inherited deviation from strict ABAB. The budgets and
the 12 GiB guard are fine.

### 9. Major (K2b). The count definitions are not yet precise or testable across strategies

- **The example contradicts the definition.** "111 solves" does not fit "fluctuation solves on
  the branch (candidates plus the logistic preorder's solves)". Greedy has no preorder, and
  `target` calls `solve_submodel` 110 times. The 111th call is the final TMLE targeting in
  `tmle.py` `_solve_rows`, outside every selector.
- **`patience=` does not limit the work to positions read** for the indexed strategies.
  `_indexed_fluctuator` calls `indexed_propensities` up front, so every lasso penalty and every
  learner is fitted before position 0. Each pass of `_indexed_path_iter` also fluctuates every
  remaining candidate, including positions past `stopped_at`. Only the covariate-set generators
  are lazy, and those up to the current step.
- **The hand count can only check the analysis branch.** `CTMLESelection` records only the
  analysis path, so the selection-fold branches' trials and retries cannot be read off the
  record.
- **Unstated cases.** The intercept candidate is computed by hand (`_intercept_propensity`) but
  passes through the `propensity` cache-miss branch. The example's 66 counts it, while the
  definition says "fitted". Lasso "fits" are points on one warm-started `penalty_path` call per fit
  layer. "Step retry" is not itself a scored candidate; the trials after it are. Strategies
  `derivative` and outcome-adaptive have no `CTMLESelection`. Under `repeats`, there is one record
  per draw.

Required change: define each count as an event at one code site, and state the rest explicitly.
1. `candidates` is the number of `_Selector._fluctuate` calls on the branch: trials, re-scored
   trials after a retry, indexed passes, and the lasso final step on the analysis sample.
2. `target_solves` is the number of `_Selector.target` calls: candidates plus logistic-preorder
   solves. The final TMLE solve is excluded, and the summary example is corrected to 110.
3. `mechanism_fits` is cache-miss calls to `_fit_propensity_with` (intercept included, said so)
   plus `len(lambdas)` on a branch's first `_lasso_propensities` miss. `PropensityArrays` and cache
   hits are excluded.
4. Under `patience=`, the counts are the work done, which can exceed the positions read.
5. Derivative and outcome-adaptive fits carry no counts.

For the witnesses:
- Hand-count the analysis branch only. Check every branch against wrappers that patch the names
  `ctmle.py` holds: `cleverly.estimators.ctmle.solve_submodel`, `_Selector._fit_propensity_with`
  and `ctmle.penalty_path`. That excludes the final TMLE solve.
- Use a fixture with at least one step retry on each branch, so that cache hits occur. In the
  stage-0 profile 110 candidates map to 66 mechanisms.
- Add a mutation control that also counts at a cache hit and must fail.
- Add a lasso fixture under `patience=1` that pins counts above the read positions.

### 10. Minor (K2b). The mode is mislabelled

Plan 2.1 defines mode I as "a new read-only API that reports planned work and fits nothing… nominal
upper bounds before fitting". K2b reports realized counts on the fitted record, as J1's
`target_solves` does. Required change: declare K2b as an additive record field that leaves every
existing output bitwise, which is what the witnesses already test. Or keep "I" and note the
deviation from 2.1's definition.

### 11. Major (penalized-path brief). The section misstates the trade-off it asks Eric to decide

- "K2a removes the larger cost on the same path" holds only in profiled time. Unprofiled, K2a
  removes about 27 s from the default-grid lasso fit (108.7 m rows × 0.247 µs). `penalty_path`
  takes 42 to 46 s, and it is NumPy-bound, so its profiled and unprofiled times are close. After
  K2a it is the largest single cost of that fit, about 35 to 40% of roughly 115 to 120 s.
- "It would change the greedy path's inputs" contradicts the sentence before it ("the default
  greedy strategy never calls it"). A tolerance-converged adapter changes the lasso candidate
  mechanisms, through them the indexed path and `final`, and the derivative strategy's
  `cv_penalty` choice. It also changes `L1Logistic(0.0)`, which
  `sensitivity/omitted_variable.py:1151` refits for lasso fits. The scope sentence omits that last
  reader.
- The procedure says to compare maintained library alternatives first. scikit-learn's L1 logistic
  (`liblinear` or `saga`, compiled, with `warm_start`) is already installed. It also converges to
  a tolerance and does not offer the weighted symmetric-multinomial KKT-at-1e-10 contract, so it
  raises the same M1 (b) or mode A question as glmnet. The brief should say so, along with the
  options that need no dependency but change the analysis (a shorter default grid, path
  screening; both mode A).

Required change: rewrite the section with unprofiled numbers, the corrected scope and the
alternatives. Keep the recommendation if it still follows; "no new compiled dependency now" can
still be right on maintenance grounds. Send the corrected brief to the coordinator.

### 12. Nit. The plan calls the test file new; it exists untracked in the prototype

Say "extend the prototype's `tests/unit/test_ctmle_search_speed.py`". Its module docstring and the
`columns_for` docstring both say the comprehension "took about 40% of a greedy C-TMLE fit".
Unprofiled it is about 20% (finding 1). Correct both.

### 13. Nit. Source locator

The baseline comprehension is `ctmle.py:4865-4867` on `70ccd44`, not 4865-4868.

## Checks with no finding

- K2a's arithmetic is unchanged. The gather `g[np.arange(m), columns]` and the reduction read
  identical int64 indices and identical doubles, so M1 route (a) applies. `treatment_risk` is
  recorded, and `_warn_on_unordered_candidates` reads only bitwise values.
- The callers of the new helper are exactly the three sites. Scalar `column_for` callers elsewhere
  are untouched.
- The untimed bitwise cell list covers every selector strategy, both preorders, patience,
  weights with missing outcomes, `penalty=False`, three arms, derivative and outcome-adaptive.
  The stress dimensions are adequate for a per-candidate, per-row saving: covariates (D4, p = 10),
  arms (D5), and candidate paths (D3 at scale, the others bitwise at 2k). Folds, selection folds
  and repeats scale every branch alike and need no cell.
- The budgets fit: about 12 s at 100k, and about 115 s at 1m against 900 s. D3's baseline is
  about 150 to 210 s against 600 s, and D4 is well under 300 s. The N1 limits, floors and sizing
  rule copy plan 2.2.
- Study impact is none (bitwise; plan 2.4, first bullet). Python module hashes need nothing.
  Rollback is one helper and three call sites.
- The NumPy-only library decision is right for K2a and K2b.

## Design review 2

Stage: **plan review**, second round. Reviewed: `rows/X106/K2/comparison-plan.md` rev 2 against
the 13 findings above, plus a search for new problems. Same binding context (plan rev 3 sections 2
and 3.11, the review procedure). Code: the working tree on `claude/project-thread-dowgzn` (K2a
prototype, `git diff origin/main`: `Propensity.columns_for` and three call sites) and its
`tests/unit/test_ctmle_search_speed.py`; baseline worktree `/tmp/claude-0/wtk2/base`
(origin/main `70ccd44`). Evidence: `evidence/2026-11-18/` (`child.py`, `stats.py`, `stage0/`
with `COMMANDS.md`). Reviewer: Opus design review, 2026-11-18. No repository file was changed.

### Checks made

- Ran the prototype's work-guard helper (`_scoring_lookups`) against both arms through
  `sys.path`, `cleverly.__file__` asserted per arm. Baseline: 19,000 scoring-site calls at
  n = 1,000 and 45,000 at n = 2,000. Prototype: 0 and 0. The plan's "19,000 (checked)" is right.
- `pytest tests/unit/test_ctmle_search_speed.py` on the prototype: 10 passed in 0.7 s.
- Read the K2b count sites in `ctmle.py`: `_Selector.target` is called only from `_fluctuate`
  (4859) and the logistic preorder (4910); `solve_submodel` only from `target` (4427);
  `_fit_propensity_with` handles the intercept itself (4319) and cross-fits internally, one call
  per mechanism; `penalty_path` is called once per fit layer inside `_lasso_propensities`
  (4696, looping over `_fit_rows`) and once per layer in the derivative strategy (3496).
- Confirmed that `child.py`'s digest reaches `TMLEResult.nuisance` (the attribute exists on each
  single result) and that `stats.py` is byte-identical to K8's.
- `L1Logistic` and `penalty_path` live in the private module `learners/_l1_logistic.py`. Outside it,
  the only readers are `estimators/ctmle.py` and `sensitivity/omitted_variable.py:1144-1151`. It is
  not exported from `cleverly.learners`, so a user cannot pass it as a nuisance learner.

### Review-1 findings

| # | severity | status | note |
| --- | --- | --- | --- |
| 1 | major | resolved | Unprofiled columns added, A1 at 1.10 fixed before the pilot with its reason, D2 and D3 expectations corrected. The spot pairs and kernel cost are cited from review 1; the pilot evidence must repeat the kernel measurement, as the plan says. |
| 2 | major | resolved | Caller-frame guard, zero at 1,000 and 2,000, baseline count verified (19,000 / 45,000). See finding 14 for a missing positive control. |
| 3 | minor | resolved | Duplicate-arm fixture `(1.0, 0.0, 1.0)` in plan and test; the last-match loop fails against the verbatim comprehension. |
| 4 | minor | resolved | Scope stated in the plan; the `columns_for` docstring carries the "Python floats or float64" precondition. |
| 5 | minor | resolved | `child.py` digests every `CTMLESelection` field except K2b's three, `folds.assignment`, the selected propensity and the targeting outcome. |
| 6 | minor | partly resolved, not gating | Full lassodef-cand profile copied, `COMMANDS.md` added, count corrected to 180. No stage-0 `environment.json` yet (package versions appear only in the jsonl identity line). Add it with the pilot. |
| 7 | minor | resolved | Invariants itemized with costs, threshold named, column cache declined with its reason. |
| 8 | minor | resolved | Seeds stated as arm-order seeds; the inherited deviation from strict ABAB is declared. |
| 9 | major | resolved, with one wrapper error | Each count is one event at one site; patience, derivative, outcome-adaptive and repeats are stated; summary example corrected to 110. The `penalty_path` wrapper as specified does not match the counter (finding 15). |
| 10 | minor | resolved | Declared as additive record fields, not mode I. |
| 11 | major | resolved | Unprofiled numbers, the full reader list including the sensitivity refit, and the scikit-learn and no-dependency alternatives. Superseded in part by K2c (finding 16). |
| 12 | nit | resolved | Plan says "extend"; both docstrings say "about a fifth". |
| 13 | nit | resolved | `4865-4867`. |

### New findings

#### 14. Minor (K2a). The work guard has no positive control in the suite

The guard asserts zero calls from frames named `_fluctuate`, `_derivative_nuisances` and
`_outcome_adaptive_nuisances`. If a scoring function is renamed, or the frame walk stops matching,
the count is zero on any code and the test passes vacuously. That is the "guard that can hide a
term" CLAUDE.md asks to control. The baseline teeth exist (19,000 calls), but no test shows them.
The fixture is also a greedy fit only, so the derivative and outcome-adaptive sites, which the plan
says are counted, are never exercised.

Required change (implementation, checked at implementation review): in the same test, monkeypatch
`Propensity.columns_for` with the verbatim comprehension and assert the counted calls are at least
n on that run. Also run one small `strategy="derivative"` fit and one `strategy="oat"` fit through
the counter, each asserting zero (and at least n under the mutation).

#### 15. Minor (K2b). The lasso witness counts `penalty_path` per fit layer, the counter per branch

`_lasso_propensities` calls `penalty_path` once for each `(fit rows, predicted rows, layer)` of
`_fit_rows`: the outer folds on the analysis branch (3 at the stage-0 fixture) and the nested
folds plus the full-training fit on a selection-fold branch (2 + 1). The plan's counter adds
`len(lambdas)` once per branch's first miss, which matches the covariate-set convention (one
mechanism per cross-fitted set, as one `_fit_propensity_with` call). The plan's witness, "wrapper
on `ctmle.penalty_path` (times `len(lambdas)`)", gives layers × `len(lambdas)` and disagrees with
the correct counter by a factor of 3.

Required change (implementation): keep the counter. Make the witness count cache-miss calls of
`_Selector._lasso_propensities` times `len(lambdas)`, or count distinct `(selector, call)` groups
of `penalty_path` calls. Alternatively record per-layer path fits as a separate quantity, but do
not mix the two units in `mechanism_fits`.

#### 16. Minor (plan text). K2c changes plan 3.11's scope, and two passages are now stale

Plan 3.11 K2 says to keep the Python sweeps when the glmnet adapter is not approved. K2c changes
those sweeps, if only bitwise. That is a reasonable reading of "keep", but it is new scope and
should be recorded as an amendment to 3.11, as K1 did ("*Amended by the K1 comparison plan*").
The comparison plan's opening ("is not part of this plan. The Python sweeps stay until then") and
the end of "Penalized path" (the brief is still framed "for Eric's decision", recommending only "no
new compiled dependency now") predate K2c and contradict it. Required change: amend 3.11 and update
those two passages in rev 3. Not gating for K2a or K2b, which do not touch the L1 module.

#### 17. Nit (harness). Silent fallbacks in the digest

`child.py` uses `getattr(single, "nuisance", None)`, `getattr(nuisance, "targeting_outcome", None)`
and `(single.extra or {}).get("ctmle")`, and skips the component when one is missing. All three are
present today. For the selector strategies, assert their presence, so that a renamed attribute
fails the run instead of dropping that component from both digests.

### K2c stub

- **Scope statement: correct.** The L1 path is not a user-supplied nuisance. Under
  `strategy="lasso"` the candidate mechanisms come from `penalty_path`, not from
  `treatment_learner`. `L1Logistic` is private and not exported. Its readers are the lasso
  strategy, the derivative strategy's `cv_penalty`, and the sensitivity refit
  `L1Logistic(0.0)` for lasso fits. So scaling it is the library's job, which matches Eric's
  distinction between the algorithm and the user's estimators.
- **The function list is incomplete.** It names `penalty_path`, `_solve`, `_descend`,
  `objective`, `_cd_class`, `_hessian_parts` and `kkt`. Add `_polish`, `_mle` (the unpenalized
  path that `L1Logistic(0.0)` reaches), `cv_penalty` and `L1Logistic.fit`. K2c's bitwise witness
  must also cover all three readers, not only the default-grid lasso fit. This is for rev 3, not
  now.
- **Deferral: acceptable.** K2c touches only `learners/_l1_logistic.py`, which K2a and K2b leave
  alone. Its exactness question is harder: the coordinate-descent stopping rule and KKT at `1e-10`
  are M1 comparisons, so any reordered reduction moves them, and route (b) with the lasso and
  derivative replays is likely for some changes. That deserves its own profile and design review.
  It does not block K2a or K2b.

### Verdicts (review 2)

| component | verdict | conditions |
| --- | --- | --- |
| K2a observed-arm columns | **READY** | finding 14 in the implementation; environment record with the pilot (finding 6 residual) |
| K2b search counts | **READY** | finding 15 in the implementation's witness |
| K2c L1 sweeps | stub only, not reviewed for implementation | finding 16 and the function list above go into rev 3 before its own design review |

Counts (review 2): **blocker 0, major 0, minor 3, nit 1.** A plan-review READY permits
implementing. It accepts no optimization claim.
