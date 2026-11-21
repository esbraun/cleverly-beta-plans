# X106 part K2d design review 3 (confirmation)

Stage: **plan review, confirmation pass**. Reviewed: `rows/X106/K2/K2d-plan.md` rev 3
(2026-11-20). Scope:
- whether rev 3 closes findings 1, 2 and 3 of [design review 2](K2d-design-review-2.md), without
  opening a new major gap in "Mode and replay rule";
- a quick check of the minor and nit fixes in rev 3's "Design review 2: findings and fixes" table;
- the stage-1 amendment in "The change", "Acceptance and refusal" (K2d-plan.md:283-292), checked
  against the uncommitted solver in `cleverly-tmle/src/cleverly/learners/_l1_logistic.py`.

Checked against the K2c harness (`evidence/k2c-replay/replay.py`, `judge.py`), the study modules
under `cleverly-tmle/tests/studies/`, `tests/studies/evidence/{properties,schema}.py`, and X106
`plan.md` 2.4 (plan.md:176-203). No code was run. Reviewer: Opus design review, 2026-11-20.

## Verdict

**READY**, with the minor fixes below folded into rev 3.1. They can also go into the harness and
stage-1 work, since none changes the mode, the rule or a threshold. Counts: **major 0, minor 4,
nit 3.**

- **Finding 1 is closed** (K2d-plan.md:41-48, 86-91, 109-111, 125-129). Both arms run fresh on
  every pilot and replay key, in one runner and environment, with every row column and full
  records. Each environment record holds the CPU model and the thread pools. Margins come from the
  baseline arm's own run. K2c's margin file only chooses near-tie keys.
- **Finding 2 is closed** (K2d-plan.md:136-146, 171-172). Every row column is compared: integers
  and strings exactly, floats each within their own declared tolerance. The plan has three
  indicator classes, and they match the rows: `covered` and `rejected` at `properties.py:530-531`;
  `stopped`, `excludes` and `paired` at `option_patience_properties.py:245-260`. Indicator columns
  are in the regeneration trigger, and selftest (c) plants one flip of each kind. The rejection
  margin fits the rows: `rejected` reads the two-sided Wald p-value at the scale's default null
  (`schema.py:79-98`, `influence.py:1855-1857`), and every in-scope row is an ATE on the identity
  scale.
- **Finding 3 is closed in substance** (K2d-plan.md:56-71, 155-159). Rev 3 states all four
  requirements: registration with the blob sentinel and the three imported modules' blobs, the
  exception rule, measurement errors recorded, and the reference's warnings silenced. Selftest (e)
  and (f) are added. Findings 1 to 3 below are details of the wrapper that the K2c harness used to
  get from its `in_ctmle` gate, which rev 3 rightly drops. Each could let a call go unmeasured or be
  measured twice. Each is minor because the fresh baseline arm still catches any row, record or
  refusal difference on the key.
- **The `_kkt` amendment does not weaken the acceptance contract** (finding 4). The test is the
  same formula at the same point, evaluated in different floating arithmetic. What it loses is
  independence from the solver's own gradient code. The fixture witnesses cover that, but one
  agreement assertion should be added. The Gates section still asks for the recomputation, and has
  to be updated.

## Findings

### 1. Minor. A candidate exception leaves the reference unrun, so a candidate-only refusal is never recorded per call

K2d-plan.md:64-66 says the candidate runs first and "its result or exception goes to the study
unchanged", and that the reference runs inside `try`. If the wrapper re-raises the candidate's
exception as soon as it happens, the reference never runs. The per-call rule "exactly one solver
raises" then cannot see a candidate-only refusal. The key's `error` still differs from the
baseline arm, so the refusal comparison still catches it, but selftest (e) asks for the per-call
classification (:155-156).

Fix: state the order. Capture the candidate's result or exception, run the reference in its own
`try`, record the path entry, and only then return the result or re-raise the candidate's
exception.

### 2. Minor. Without the gate the wrapper has no re-entrancy guard, and the reference call's arguments are unstated

K2c relied on `in_ctmle` for two things: to stop recursion when a glmstar fallback re-enters
`penalty_path` by its module name (`replay.py:162-164`, `_l1_logistic.py:995`), and to pass the
study's own arguments. In the all-callers wrapper:

- With `l1_solver="glmstar"`, a fallback calls the wrapped `l1.penalty_path` again. That call would
  be measured a second time, and a second reference solve would run inside the first. The in-scope
  studies use the default solver, so this concerns the item 7 rerun and any cell that sets
  `l1_solver`.
- C-TMLE passes `solver=self.l1_solver, work=set_work` (`ctmle.py:3625-3632`, `:4853-4860`). The
  plan does not say what the reference receives. If it got the study's `work`, the glmstar counters
  would be counted twice. If it got `solver="glmstar"`, the reference would no longer be "main's
  built-in solver".

Fix: add a depth counter so that only the outermost call is measured and nested calls pass
straight through. Call the reference with `solver="builtin"`, `work=None` and the study's `layer`.
Say so in item 1.

### 3. Minor. Control (f) does not reach C-TMLE's own calls through its imported name

`ctmle.py:371-378` imports `penalty_path` by name, so the lasso path (`:4853`) and the derivative
pair solve (`:3625`) call `ctmle.penalty_path`, not `l1.penalty_path`. K2c patched both names
(`replay.py:192-193`). A K2d harness that patches only the module attribute would still reach
`L1Logistic.fit` (`_l1_logistic.py:1140`) and the `cv_penalty` fold paths (`:1060`). Those are
exactly the two calls control (f) asserts (K2d-plan.md:156-159), so (f) would pass while every
C-TMLE lasso path and pair solve went unmeasured.

Fix: in (f), also assert `flips > 0` on a C-TMLE lasso path call and on a derivative pair solve.
Better still, give each key a count check: the number of path entries must equal the number of
`penalty_path` invocations, counted by a thin counter installed on every binding, and a mismatch
is REVISE.

### 4. Minor. The `_kkt` amendment: same contract, but the Gates section and one witness need updating

**What the code does.** The warm path stores `point.residual(penalty)` (`_l1_logistic.py:950-953`,
`:969`) and tests it against `KKT_TOLERANCE` (`:952`). `_Point.residual` (`:484-495`) is `_kkt`'s
formula (`:285-303`): the largest absolute intercept gradient, then `|g + λ sign(b)|` on nonzero
coefficients, then `max(0, |g| − λ)` on zero ones. The `max(0, …)` is applied once over all three
terms, which gives the same value. It is evaluated at exactly the stored coefficients:
`_line_search` builds every trial `_Point` from the new `intercept` and `coef` arrays, not from an
incremental linear predictor (`:644-646`). The binary case keeps class 0's intercept and
coefficients at zero, so `margin = z @ coef[:, 1] + intercept[1]` equals `_smooth_gradient`'s
`eta[:, 1] − eta[:, 0]` (`:220-233`).

The remaining differences are rounding. `_Point.finish` computes `p1` through `np.where` on
`exp(−|margin|)` where `_kkt` uses `expit`, and `residual @ z` where `_kkt` uses `z.T @ weighted`.
The null shortcut, penalty 0, the glmstar polish (`_solve`, `:728`) and the public `kkt_residual`
still use `_kkt`. Against a `1e-10` threshold, with solutions near `1e-14`, a rounding difference
cannot change acceptance except at a knife edge that the old recomputation had as well. **The
amendment does not weaken the contract.**

**What is lost.** The acceptance test now shares its gradient code with the Newton direction. A
defect in `_Point.finish` (a dropped weight, a wrong sign) would move the solver and its own
acceptance test together, and production would no longer catch it. The contract witness catches
it on fixtures, because `kkt_residual ≤ 1e-12` on every penalty restates the objective
independently (K2d-plan.md:388-394). Today one fast test compares the stored value with the
restated one, on one design, at `atol=1e-13`
(`tests/unit/test_ctmle_candidate_sequences.py:258-270`).

**The plan is now inconsistent.** Gates, "Projection" (K2d-plan.md:350-353), still requires r
"**including** the production `_kkt` recomputation". That was review 1's finding 8 fix, and the
amendment removes the recomputation from production. The choice affects the gate. With K2c's
`s = 0.358`, r = 2.98 (with the recomputation) projects P1 at 1.31, below the 1.32 margin, and
r = 3.89 (without) projects 1.36. At p = 20, 3.39 and 3.73 project 1.59 and 1.63, which both clear
1.54. Measuring the code as it will ship is right, but the plan has to say that this is the rule.

Fix:
- Reword Projection to use r of the port as it will ship (warm residual from the solver, `_kkt`
  only where the code still calls it). Record both ratios in `k2d-stage1/RESULTS.md` and note that
  the amendment decides P1's gate.
- In the contract witness, assert `|fit.kkt − kkt_residual(...)| ≤ 1e-13` on every penalty of every
  fixture (three-class, four-class, weighted, quasi-separated and rare arm included).
- Add one mutation control: drop the weight factor in `_Point.finish`'s binary residual. The
  `kkt_residual` assertion must fail.
- Implementation nit: `_newton`'s docstring (`:667`) still says "the caller checks the result with
  `_kkt`", which is no longer true for `penalty_path`.

### 5. Nit. Interval-indicator margins should use the interval's own tolerance

The interval class compares the margin with `tolerance_estimate + z_crit · tolerance_std_error`
(K2d-plan.md:139-143). That is right only when the bounds are `estimate ± z·SE` on the row's own
estimate. `tmle_covered` reads the TMLE interval (`canonical_ctmle_derivative.py:414`,
`ctmle_derivative_properties.py:412`). Its margin should use the `tmle_*` tolerances. Where the row
records `ci_lower` and `ci_upper` (`canonical_ctmle_sequences.py:1009-1012`), the declared
tolerances of those two columns, which item 4 already requires, are the exact bound. State
`z_crit = Φ⁻¹(1 − α/2)` at the row's own `alpha`.

### 6. Nit. NaN in float columns

Item 5 compares float columns within tolerance (K2d-plan.md:136-137). Some property rows have a
missing or NaN SE, which review 2 finding 4 noted. State that NaN in both arms matches and NaN in
one arm is a mismatch, so that the judge does not read `nan != nan` as a change.

### 7. Nit. Flag tier two to the lead together with the fold-flip reading

Tier two (`1e-6` SE, K2d-plan.md:182-193) is declared before the run, so it meets plan 2.4's
"declared float tolerance" (plan.md:197-198). It is also the replay's real estimate tolerance: the
`1.12e-9` cap does not bind in practice. The packet should list it next to the fold-flip
interpretation (:174-178) for the lead to accept. The reason given holds for the in-scope studies:
`tests/canonical/ctmle_sequences/manifest.json:44` records 800 replicates, so the Monte Carlo error
is above `1e-2` SE.

## Quick check of the review-2 minor and nit fixes

| review 2 | rev 3 | status |
| --- | --- | --- |
| 4 exceedance | `delta_probability` declared and capped at `6.6e-9` (:97, :114); tier two with its reason (:182-193); no indicator flip; rows without SE | Closed (nit 7) |
| 5 pilot draw | ordered strata without replacement, smaller penalty defined, polished defined, both arms in the pilot (:100-111) | Closed |
| 6 code identity | three blobs in `tolerances.json` and the replay; judge refuses a mismatch; PR head must match; rerun rule (:119-124) | Closed |
| 7 glmstar arm | in-call glmstar mode rerun on the K2d head on polished and fallback keys plus 50; reference figures restated (:194-202) | Closed (re-entrancy: finding 2) |
| 8 interpretation | stated for the lead (:174-178); fold active set is "match or reported near tie" (:134-135) | Closed |
| 9, 10, 11 | patience gap dropped (:90-91); reference `_normalized` (:63); `git show` sentinel (:59-61) | Closed |

## Model level

Opus medium is enough. No further design review is needed. The implementation review should check
findings 1 to 4 in the harness and in the witnesses.
