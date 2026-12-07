Verdict: merge after fixes

Counts: blocker 0, major 1, minor 2, nit 0

Reviewed: `git diff origin/main...HEAD` on `claude/project-thread-qmmow1` (f6837bab, 50e9b46c), base
4e57880a, against the Disposition of `X155-F1.md` and the draft body `pr-body.md`.

## Verified, no finding

- Plan conformance. Every Disposition item is built: `Tensor.n_terms` is now a product of the
  factor counts, R-D4 is sized in `RieszLTMLE._preflight` over draws x regimens x nodes, and R-D4 is
  sized in the point engine's `_plan_extras`. The witnesses are present. Nothing else changed: only
  `bases.py`, `riesz/engine.py`, `riesz/longitudinal.py`, one doc sentence and two test modules.
- `Tensor.n_terms == len(Tensor.terms)`. `terms` emits exactly one name per (left, right) pair,
  and intercept absorption never drops a pair, so the product is exact. A property check
  (`/tmp/claude-0/x155-review/shapes.py`, `shapes2.py`) covered 1,421 nested, Additive-wrapped and
  truncated tensors over Cosine, BSpline, Indicators (with and without intercept), Linear and
  Constant. All were equal, as were named/resolved tensors (72 = 72, and `evaluate` gives 72
  columns) and Interactions over Additive. With unresolved `Indicators`, both `n_terms` and `terms`
  still raise `DataError`. No other `n_terms` caller changes behaviour: of the hits for `n_terms`
  in src, only `StageDictionary.n_columns` reads a `Tensor`.
- The "last horizon covers every node" claim is true. `_stage_history(data, masks, time, label)`,
  `plan.masks(data)`, `masks.at_risk(time)` and `n_max` do not read the horizon. The horizon enters
  only `StageName` text. The fit loops `plans x horizons` (`longitudinal.py:1079-1080`) on
  `state.prepared` with the same `draws` folds. `attach_policy_numerators` does not change the
  masks.
- Placement. The sizing runs after the shipped preflight and its memory guard, before
  `_fit_preflighted` and every learner. `state.plans is None` occurs only in a preview of a tuned
  cap, and on the study route the Riesz catalog already refuses that (R-G6). A learned regimen is
  R-G7. `RieszLTMLE` is not exported. `planned_fits` (`estimator.py:8108`, `preview=True`), the fit
  (`7313`), nominal/replicate planning and `planned_refits` all go through the same `_preflight`.
  On a replicate or subsample, J(n) and L do not decrease with n, so a fitted result's refits
  cannot newly refuse.
- Cost. On `make_longitudinal`, 2 regimens, 2 folds, 2 nodes, the sizing took 0.12 s in total at
  n = 100,000 and 0.01 s at n = 2,000 (`count.py`). The preflight sizing runs twice per call,
  because `ratio=None` re-enters the overriding `_preflight` through `resolved._preflight`
  (4 calls in a plan, 6 in a fit, against 2 for the fit's own sizing). That is harmless at this
  cost.
- Point `_plan_extras` uses the same `history_columns(data, policy=bool(self.policies))` and
  `plan_dictionaries(...)` as `_nuisances` (`engine.py:306-308`), on the draw's folds. The
  replicate planner (`tmle.py:3197`) passes the first draw's folds, as for the other extras.
- Tests. On a main worktree with the branch tests copied in, 4 fail:
  `test_an_oversized_default_dictionary_is_refused_before_any_learner[6-0]`, `[5-2]` (the plan
  does not refuse), `test_a_wide_default_dictionary_is_sized_without_naming_its_terms` and
  `test_an_oversized_regimen_dictionary_is_refused_before_any_learner`. On the branch,
  `test_bases.py`, `test_riesz_{refusals,support,direct,longitudinal}.py` give 353 passed.
  Ruff check and format pass, and so does mypy on the 3 src files.
- Repro `p01_long_oom.py` on the branch: `planned_fits` and `estimate` both raise R-D4 in 0.0 s at
  0.26 GB maxrss.
- Docs and docstrings. The `riesz-tmle.md` sentence ("fit and `planned_fits` refuse ... at any
  stage or node") is backed by the code and the tests. The `_preflight` and `_plan_extras`
  docstrings are accurate and in numpydoc form. The property docstring needs no sections.
  `docs_impact` gives PASS. The `capabilities.md` waiver is true: its 4,096 sentence still holds.
  The `data-design.md` and `estimands.md` waivers are true.
- Project rules: no compatibility code, no study moved, no new test module (so no tier change),
  nothing specific to Python 3.11 to 3.13.

## Findings

### M1 (major): no witness that a later regimen alone is refused; mutating the preflight to the first regimen passes every test

- Where: `src/cleverly/riesz/longitudinal.py:986` (`for plan in state.plans:`) and
  `tests/unit/test_riesz_longitudinal.py:669-703`.
- Claim: the Disposition says "over every draw, regimen and node (... including on a second
  regimen)". The PR body says "also when only a later regimen is too wide".
- Mutation: replacing line 986 with `for plan in state.plans[:1]:` leaves
  `test_riesz_longitudinal.py` and `test_riesz_direct.py` at 119 passed. In the new test both
  regimens are equally wide, so the first regimen refuses.
- Failing input (reachable; `/tmp/claude-0/x155-review/second.py`): `make_longitudinal(n=600,
  seed=3)`, `CONTRAST`, `baseline=[Z0..Z3 (normal), S]`, `time_varying=[[], ["L2"]]`, where `S`
  takes 2 values on rows with `A1 == 1` and 3 values on rows with `A1 == 0`. At node 2, "always"
  has d_c = 5 and L = 2, which gives 2,049 columns. "never" has d_c = 6, which gives 4,097
  columns. Under the mutation `planned_fits` returns a plan. The fit then fits regimen "always"'s
  learners, including a slow 2,049-column Lasso (still running after 3 min), before it refuses.
  On the branch, plan and fit both refuse R-D4 naming 'never' with 0 learner fits.
- Smallest fix: add this case as a test, with learners that raise and `Tensor.terms` patched or
  left alone. On the branch it runs in under a second. Assert that the plan and the fit refuse with
  the same record, and that the message names `'never'`.

### m1 (minor): the "every node" and "every draw" loops have no witness

- Where: the same loop (`longitudinal.py:984-987`).
- A mutation that sizes only `time == horizon`, or only `state.draws[:1]`, would pass. In the
  existing test, and in M1's case, the widest node is the last one, and `repeats=1`.
- Failing input: a column with 3 values overall but 2 among each regimen's node-2 at-risk rows
  makes node 1 the only oversized node. `repeats=2` covers the draws.
- Smallest fix: extend the M1 test with a node-1-only variant. Alternatively, accept the risk
  and say in the body that node and draw coverage rest on inspection.

### m2 (minor): a false waiver reason in the PR body

- Where: `pr-body.md`, the waiver
  `docs/technical-reference/scope-and-refusals.md: it lists no Riesz refusal`.
- The page has a "Riesz-representer TMLE" section (lines 1082-1099) that lists R-D4: "a default
  direct dictionary above 4,096 columns in one stage (R-D4)", under "refuses before any learner".
  The conclusion (no edit needed) holds, because the text stays true. The stated reason is false.
- Smallest fix: change the reason to "its R-D4 row (refused before any learner) stays true; the
  page says nothing about planned_fits".

## Same defect elsewhere (check 6)

These are instances outside this row's Disposition. None is reachable on the default path.

- `bases.py:1162` (`Additive.n_terms`) and `bases.py:1399` (`Interactions.n_terms`) still return
  `len(self.terms)`. `Additive` names each component's terms, a nested `Tensor` included, and
  `Interactions` enumerates products.
- `StageDictionary.n_columns` is computed for user dictionaries too (`direct.py:240`,
  `longitudinal.py:273` evaluate it before `fitted.default`). So
  `DirectRiesz(dictionary=Additive(<wide Tensor>))` would enumerate names, but it would also
  evaluate an equally wide design in the fit, and R-D4 never guards a user dictionary (a
  pre-existing design choice).
- Other riesz guards absent from `planned_fits`: none found. The R-X6 checks are constructor-time
  (`contracts.py`). `AVERAGE_MAP_REFUSAL` (`nested.py:112`) is on a route that no src module
  imports (test-only). R-X4 and R-L1 are already in `_preflight`.
- A pre-existing nit, not counted: the R-D4 message prints the column count without thousands
  separators ("has 1073741825 columns") while it prints the limit as "4,096".
