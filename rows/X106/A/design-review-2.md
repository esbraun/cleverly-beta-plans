# X106 part A design review 2

Stage: **plan review** (procedure "Review the plan before implementation"), second round.
Reviewed: `rows/X106/A/comparison-plan.md` rev 2 against [design review 1](design-review.md)
(21 findings). Binding context: `rows/X106/plan.md` rev 3 sections 2 and 3.1,
`external-review/scaling-assessment-2026-11-14/review-procedure.md`, the assessment fixtures in
`estimators/probe.py`. Code: cleverly-tmle `ace81996`, read with `git show`; the main checkout's
uncommitted edits on `claude/x106-part-a` were not read. Reviewer: Opus design review,
2026-11-14.

A plan-review READY permits implementing the reviewed proposal. It accepts no optimization claim.

## Verdicts

| component | verdict | open findings (none gating implementation) |
| --- | --- | --- |
| A1 projection constant-cell early exit | READY | 24 before the semantic witness is written; 26, 29 before any run |
| A2 Cox Breslow event counts (no speed claim) | READY | 25, 27 |
| A3a weighted AUC | READY | 22, 23 before any run |
| A3b top-weight shares | withdrawn (not reviewed further; recorded "assessed, below practical threshold") | none |
| A4 duplicate-covariate digests | READY | 28 before any run |

Harness findings 26, 27 and 29 apply to every component's runs. Like review 1's finding 1 they do
not block writing code, but no pilot or acceptance run starts until the plan text is fixed.

Counts, new findings: **blocker 0, major 0, minor 7, nit 1.** Review 1: 15 resolved, 6 partly
resolved, 0 not resolved (the six remainders are carried as new findings 22-28).

## How the checks were made

Small checks only, on this container, thread variables at 1, with `ace81996`'s `src/` extracted by
`git archive` into a scratch directory imported through `PYTHONPATH` (`cleverly.__file__`
confirmed inside it). The scratch directory was deleted afterwards. No number here counts toward a
pilot.

- **A1 saturated control.** On the probe law with `W1` replaced by a three-level integer column
  (n = 3,000, seed 721), `Modifiers(['W1'], levels={'W1': (0, 1, 2)})` with
  `Indicators('W1', levels=(0, 1, 2))` runs through `.estimate(..., cross_fit=False,
  simultaneous=False)`. Wrapping `_coefficients_on_constant_cells` showed the contrast design
  `[1, W1==1, W1==2]`, so `P = 3` and `terms = 3`. The proposed exit (`P > terms`) does not fire
  and the cell loop runs. The same holds with levels on the schema only and a bare
  `Indicators('W1')`. As review 1 found, `Linear(['W1'])` on the same column gives `P = 3`,
  `terms = 2`.
- **A2 NaN rule.** The plan's candidate, `np.unique(time[events], return_counts=True)` with counts
  cast to float and set to 0 where `times` is NaN, was compared with the baseline `_risk_sets` on
  2,003 arrays (the review 1 case `[1, nan, nan, 2, -0.0, 0.0]`, all-NaN, and 2,000 random draws
  over `{0.0, -0.0, 0.5, 1, 2, nan, inf, -inf}` with random event masks). `times.tobytes()` and
  `deaths.tobytes()` matched on every array, NumPy 2.5.4. The baseline's `times` comes from the
  same `np.unique` call, which collapses NaNs to one trailing NaN (`equal_nan=True`), and its
  `time == nan` count is 0. Zeroing that count therefore reproduces it exactly. The signed-zero
  representative also matches, because `return_counts` alone takes the same sort path as the
  baseline call (no argsort). Without the float cast the counts are `int64`. The fitted
  arithmetic would still be bitwise, since every count is exact in float64, but the `deaths`
  witness would differ in dtype (finding 25).
- **A3a path.** `TMLE(outcome_learner=GLM(family='binomial'),
  treatment_learner=LogisticRegression(max_iter=1000), n_folds=3, random_state=20261114)` on the
  assessment point law returns a `TMLEResultSet`, and `result_set[None]` is the `TMLEResult`.
  `TMLEResult` has no `nuisance_models` attribute. The call is
  `result.diagnostics.nuisance_models()` (`DiagnosticsFacade`, `assessment.py:3022, 3277`). On the
  first call it made two `_weighted_auc` calls, propensity and outcome, each on all n rows. A second
  call made none, because the facade stores the answer in `result.assessment_cache` through
  `_cached` (`_assessment_cache.py:119`).
- **A4.** At the baseline the constant pass (`np.ptp`) runs before the digest pass and the dedup
  dict keys are whole-column bytes (`validate.py:621-640`), as the plan states.
- **Harness.** `psutil` 7.2.2 is in the venv. The assessment's own point TMLE at 1m completed in
  9.7 s process wall at 741 MiB polled peak, so A3a's 1m public run fits easily in 600 s and 12 GiB.
  A1's 300k baseline extrapolates to roughly 30 s in the constant-cell check (n x P growth from
  3.18 s at 100k), inside 300 s.

## Resolution of review 1

| # | sev | subject | status | where in rev 2 |
| --- | --- | --- | --- | --- |
| 1 | major | budgets, guards, stage RSS, `tracemalloc` separation | resolved (remainders 27, 29) | Harness |
| 2 | major | saturated control exercises the loop | resolved, checked: `P = q = 3` | A1 "Saturated control" |
| 3 | major | Fix-3 consumers and A1 public witness | partly: PR 2 is stated in the baseline and the consumers are named, but no public fixture sets the status (24) | Baseline; A1 and A3a "Semantics" |
| 4 | major | A2 primary benefit unreachable | resolved: no speed claim, one descriptive 300k pair | A2 heading and second bullet |
| 5 | major | A2 NaN event times not bitwise | partly: the zeroing rule is bitwise (checked), but the float cast is not stated (25) | A2 "Change" |
| 6 | major | A3a entry point | partly: `nuisance_diagnostics` is right, but the route is misnamed and the model count is missing (22) | A3a "Entry points" |
| 7 | major | A3b boundary and gain | resolved: withdrawn and recorded | Preamble |
| 8 | minor | A1 expected-ratio sentence | resolved | A1 "Bottleneck" |
| 9 | minor | A1 1m count and censoring | resolved: 3 descriptive pairs, censored baseline reports capacity (about 25 min total, so no runner thread) | A1 "1m" |
| 10 | minor | change and what remains, per component | resolved | each component's "Plan row" |
| 11 | minor | nonregression sizing and stages | partly: formula and stages given, 10k fixtures named, A4's 100k wall default still missing (28) | Counts and rules; each component |
| 12 | minor | A2 fixture and ladder | resolved | A2 "Fixture" and "Semantics" |
| 13 | minor | A3a NaN block rule | resolved: adjacent `!=`, no `np.unique` | A3a "Change" and "Stress" |
| 14 | minor | A4 collision witnesses and drop order | resolved | A4 "Semantics" |
| 15 | minor | A4 memory reporting | resolved: MiB, absolute label, RSS beside | A4 acceptance |
| 16 | minor | sentinel per component | partly: one per component with `co_consts`, but the serialization is not deterministic as written and no "must differ" rule (26) | Harness "Isolation" |
| 17 | minor | A3b call pairs | moot: A3b withdrawn | Preamble |
| 18 | nit | A1 entry point as in the probe | resolved | A1 "Entry point" |
| 19 | nit | in-pair order | resolved: per-pair seeded order (the procedure allows randomized order; plan 2.2's ABAB is tightened, not loosened) | Harness "Order" |
| 20 | nit | cold and warm | partly: "no cache" is wrong for A3a's public path (23) | Preamble |
| 21 | nit | review owner | resolved | Owner line |

## New findings

### 22. Minor (A3a). The public route is misnamed, and the model count is missing

`result.nuisance_models()` does not exist: `TMLEResult` has no such attribute, checked. The
public route is `result.diagnostics.nuisance_models()`, where `result` is
`TMLE(...).fit(...)[None]` (or the `CausalStudy` estimate). On the assessment point fixture it
makes two `_weighted_auc` calls, propensity and outcome, each over all n rows. Review 1 asked for
that count so the public-call effect can be read against the kernel effect. The plan says
"logistic nuisances" without pinning the learners.

Remediation: name the call as above. State that the stage contains two AUC calls of n rows.
Pin the fixture to the probe's `cheap` settings: `GLM(family='binomial')` outcome,
`LogisticRegression(max_iter=1000)` treatment, `n_folds=3`, `random_state=20261114`.

### 23. Minor (A3a). "None of these paths has a cache" is wrong for the public route

`DiagnosticsFacade.nuisance_models` goes through `_cached`, which files the packed answer in
`result.assessment_cache`. A second call in the same process runs no AUC, checked. Each subprocess
makes one call, so the measured stage is cold in both arms and the comparison is still valid. The
cold-and-warm item of the procedure needs the right answer, though, and the stage includes
`_pack_cached`.

Remediation: replace the sentence with: A1, A2 and A4 have no cache; A3a's public route has a
per-result in-memory cache, the `nuisance_models` stage times the first call only, and a cache hit
(no AUC work) is out of scope. Assert in the harness that the result's cache is empty before
the stage.

### 24. Minor (A1). No public fixture sets the status the witness compares

The A1 public witness compares `constant_arm_cell_plugin` on the timing fixtures and the
saturated control. On the continuous timing fixtures `P > q`, so the baseline never sets the
status. On the saturated control at 100k with a binary outcome, no cell of about 17k rows is
constant. Every public comparison is therefore between two empty code sets. That is the exact-law
blindness that CLAUDE.md's nonzero-witness rule addresses. The function-level mutation control of
plan 3.1 (an exit at `P >= q` must fail) covers the function, but plan 3.1 (M8) asks for the
public-level witness. The control's law is also only described as "the same law with `W1`
replaced". Review 1 asked for the level probabilities to be fixed.

Remediation: add a small public fixture (for example 2,000 rows) on the saturated control with
one constant-outcome cell, such as `Y = 1` for every treated row at level 2. Assert that the
baseline sets `constant_arm_cell_plugin` on the coefficients that read that cell, then compare
bitwise across arms. Fix the control's level probabilities (for example uniform) and its outcome
law (the probe's law with `0.05 * W1` read on the level codes, or another stated form).

### 25. Minor (A2). State the float cast and byte-level comparison

The plan's change line omits review 1's "cast the counts to float". With it, the candidate matched
the baseline bitwise on 2,003 arrays, including NaN, plus and minus infinity, and signed zeros.
Without it, `_RiskSets.deaths` becomes `int64`. The fit stays bitwise, but the "bitwise `deaths`"
witness fails on dtype, and the dataclass annotation (`FloatArray`) is wrong. The NaN-time variant
also needs a comparison that treats NaN as equal. `==` on `times` would report a NaN mismatch on
identical arrays.

Remediation: write the change as `times, counts = np.unique(...)`, then
`deaths = counts.astype(float)`, then `deaths[np.isnan(times)] = 0.0`. Specify that every A2
witness compares `tobytes()` and dtype, or uses `np.array_equal(..., equal_nan=True)` plus a sign
check on zeros.

### 26. Minor (harness). The sentinel hash must be deterministic and must differ

"SHA-256 of the changed function's `co_code` plus `co_consts`" is not deterministic if it is done
naively. A1's `_coefficients_on_constant_cells` holds the nested `constant` code object in
`co_consts`, and its `repr` carries a memory address. `marshal.dumps` of the code object includes
`co_filename`, the worktree path, and line numbers that shift with unrelated edits in `tmle.py`.
The plan also compares each run with "the value expected for that arm" but no longer says where
that value comes from. If the harness takes it from the arm itself, the check is circular.
Review 1's rule was that the sentinel of the component under test must differ between arms.

Remediation: hash `co_code` and recursively `co_consts`, replacing each nested code object by
its own hash, with no filename or line numbers. Record both arms' expected values in the evidence
directory before the pilot. Refuse a run of component X unless the baseline and candidate values
for X differ and the run's value equals its arm's recorded value.

### 27. Minor (harness, A2). Two budgets for 300k

The harness declares 300 s per subprocess at 300k. A2's descriptive 300k pair says 600 s per arm.
The Cox fit at 300k probably needs more than 100 s (10.1 s at 30k, roughly linear in n per Newton
step, plus the quadratic scan), so the 600 s figure is the sensible one.

Remediation: state in the harness that A2's 300k cell overrides the default with 600 s, so the
budget is declared once and before runs.

### 28. Minor (A4). The 100k wall bound of plan 2.2 is not carried

Plan 2.2 bounds a memory-focused component's added wall time at 1.15 at 100k by default. A4 moves
that bound to 1m without saying why. Review 1's finding 11 asked for one or the other. A move to
1m is defensible: the stage there is about 10 times longer, so noise is smaller relative to it.
Plan 2.2, however, lets a part loosen a default only with a reason given before runs.

Remediation: either add the 100k cell (upper 95% bound at most 1.15, sized by the 2.2 formula), or
state that 1m replaces it because the stage is longer and the memory effect is largest there.

### 29. Nit (harness). Say who reads the RSS at a stage start

Incremental stage RSS is "polled peak during the stage minus RSS at the stage start marker". The
parent sees the marker only when it reads the child's pipe, which can be up to one poll interval
late. At 10k, stages last about 0.1 s, so a 20 ms poll gives about five samples.

Remediation: have the child write its own RSS (`psutil.Process().memory_info().rss`) into each
start and end marker. Record the number of parent samples per stage. Report a stage with fewer
than 3 samples as "under-sampled" rather than as a ratio.

## Checks with no finding

- The A1 exit stays bitwise as rev 2 words it: it reuses the existing `np.unique(..., axis=0)`
  and compares `first.size` with `terms` in the contrast branch only (`tmle.py:7114-7140`).
- The status name `constant_arm_cell_plugin` exists (`_inference_status.py:887`), and its feed
  from `_modifier_cells` is at `tmle.py:6446-6454, 6527`, as cited.
- The A3a adjacent-`!=` boundaries reproduce the baseline blocks. Equality is transitive away from
  NaN, so comparing with the block start (baseline) and with the previous element (candidate) gives
  the same blocks. Each NaN is its own block in both, and `-0.0 == 0.0` in both.
- The A4 digest design (a list of kept indices per digest, byte comparison) is equivalent to the
  baseline's bytes-keyed dict, with the constant pass first.
- The harness guards are named separately (a polled 12 GiB process-tree RSS guard under the
  16 GiB cgroup, no address-space limit), with termination reasons and censoring as the procedure
  requires. `tracemalloc` runs are separate from timed runs.
- Study impact, library decision and rollback remain complete for bitwise E components.
