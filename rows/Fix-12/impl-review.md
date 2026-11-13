# Fix-12 implementation review

**Verdict: merge after fixes.** Blocker 0, major 0, minor 2, nit 2.

Reviewed: `git diff cad94194...fix12-impl` in `/home/user/fix12` (commits 9b029bc9, 0b30e924)
against plan rev 1.1. Main is still `cad94194` (fetched 2026-11-13).

## Verified, no finding

- **Plan conformance (check 1).** Every item of plan sections 3, 4 and 6 and of the Rev 1.1
  dispositions is built: `window_arm_start` (`data.py:3201-3225`) is the one home of the start;
  `history_design` (`data.py:3486`) and `_outcome_arm_start` (`sequential.py:2770`) read it; the
  docstrings of `with_markov_order`, `history_design`, `_window_outcome_design` and
  `_outcome_arm_start` are updated; the two existing mutation controls are retargeted; the held
  law, the design pins, the 8 witnesses, the non-held equality and the two half controls are in
  place; all four planned doc edits are made. Nothing outside the plan changed. Release notes: no
  open notes file exists, so the plan leaves that line to the release thread.
- **Correctness (check 2).** Traced the held law (censoring at nodes 2 and 3, a rule and a known
  policy of `L1`) through `history_design`, `_window_outcome_design` and `_policy_block`. At node 3
  (k = 0) the mechanism design is `[W, L3, A]` and the outcome design is `[W, L3]` (static),
  `[W, L3, rule arm]` and `[W, L3, A]` (policy). At node 1 the range is empty without
  `include_current`, so the node-1 treatment mechanism is `[W, L1]` as before. `_policy_block` at
  node 1 with `time > 1` is not the current node, so it gives the same block that the full-history
  path gives. A continuous held dose under `Shift(0.5, cap=10)` with censoring
  (scratch `probe_cont.py`) gives windowed arm columns equal to the full-history arm columns at
  nodes 1 to 3, for both the outcome and the mechanism designs. A mixed node 1 takes the same
  `component_design` branch as the full history. Neither builder reads folds, so the cross-fit and
  SDR paths get the same designs on their rows. The `SDR` witnesses pass for all three learner
  pairs.
- **Hazard path on current main (check 2).** No hazard code accepts `markov_order`. `hazard.py`
  never reads it. `refuse_hazard_design` refuses any time-varying covariate
  (`hazard.py:2860-2873`), and `with_markov_order` refuses a held design that has none
  (`data.py:1318-1324`), so a held design with a window cannot reach `fit_hazards`. Pooled censoring
  is unreachable in the same way (`pooled_hazards.py:83-88`). Main has no H32 and no
  `test_the_window_would_pool_the_node_hazards_over_the_arms`, so the reconciliation in plan
  section 7 is not needed.
- **Tests (check 3).** 139 pass in the three markov files. Each half was reverted in the **source**
  of a scratch copy of `src/`, and the held tests were run against that copy:
  - Full revert (`window_arm_start` without `treatment_held`): 10 fail, both design pins and every
    witness that needs an arm.
  - Mechanism half only (`history_design` back on the old formula): the mechanism pin,
    `SequentialIPW`, and `LTMLE`/`SDR` with (cell, wrong) fail. `SequentialIPW` misses by
    1.14e-2 to 1.29e-2, the same numbers that the monkeypatched control asserts.
  - Outcome half only (`_outcome_arm_start` back on the old formula): the outcome pin,
    `SequentialGComputation`, and `LTMLE`/`SDR` with (wrong, cell) fail. Under the rule and the
    policy the misses are -7.16e-3 and -2.09e-2, the static plans stay exact, and the control
    asserts the same pattern.

  So each control mirrors a real source revert, and each half has its own witness. The
  smallest margin in a control is 7.2e-3 against a threshold of 1e-3.
  Logs: `/tmp/claude-0/-home-user/d4df085c-b79d-56b9-9354-9298d9e5c682/scratchpad/impl-review/mut_{A,B,C}.log`.
- **Neighbouring tests.** `test_sequential_design.py`, `test_longitudinal_option_fixtures.py`,
  `test_hazard_pooled.py`, `test_longitudinal_pooled_censoring.py`, and the documentation prose,
  links and examples tests pass (4687). The markov-filtered tests of the support key, fold
  assignments, mixed node, learned regimen, structural nested mean and support rows pass (11).
- **Docstrings and tooling (check 4).** numpydoc validation of `window_arm_start` and
  `with_markov_order` is clean (the `history_design` PR01/RT01 findings were there before this
  change). Ruff check and format pass on every changed file, Markdown included. mypy is clean.
  `python -m tests.prose` exits 0 with no unjudged finding, so `tests/prose-report.md` needs no
  change.
- **Project rules (check 5).** No compatibility code, no study, and no provenance edit. Tolerances
  are 1e-10 against observed errors of 2e-16 or less, and 1e-3 against misses of at least 3.5e-3.
  The tests use nothing that differs between Python 3.11 and 3.13 (`zip(strict=)`, `inspect`,
  `exec`).
- **Pattern (check 6).** Only two places compute an arm range under a window, and both now read
  `window_arm_start`: `history_design` (`data.py:3486-3491`) and `_window_outcome_design`
  (`sequential.py:2751-2753`). Every caller inherits through them: `sequential.py` mechanisms and
  retention, `baselines.py` GLM factors, `frequency.py:388`, `pooled_hazards.py:163`,
  `hazard.py:935` and `structural.py:573`. Three windowed paths refuse the window
  (`structural.py`, `learned.py`, `estimator.py:8724`). The other identity-node skips do not
  build window designs: `data.py:2604`, `sequential.py:1109/1191/1406/1800/1885/1957`,
  `regimen.py:1190`, `gformula.py`, `estimator.py:1423/8730` and `validation/*`. The design in
  `collaborative.py:850` reads baseline columns only. The one formula left in a test,
  `test_longitudinal_markov_order.py:395`, is a non-held pin and still holds.

## Findings

### 1. minor: the evidence row overstates the held witness

`docs/technical-reference/evidence.md:454`. The row says order 0 returns the truth "for every
estimator, plan and correct family". The witness covers four estimators (`LTMLE`, `SDR`,
`SequentialGComputation`, `SequentialIPW`), three kinds of plan, and T = 3 with k = 0. The
first column still says the design checks run at "T = 4 and k ∈ {0, 1, 2}", and the held pins
run at T = 3, k = 0. A reader could take this as a claim about every longitudinal estimator that
accepts a window. Fix: write "for `LTMLE` and `SDR` with either family right,
`SequentialGComputation` and `SequentialIPW`, under a static plan, a rule and a policy", and add
"and the held design at T = 3, k = 0" to the first column.

### 2. minor: the doc does not say which estimator misses under each mutation

`docs/technical-reference/longitudinal-tmle.md:1868`. "A window that drops $A$ after node 2 misses
by more than $10^{-3}$" reads as if every listed estimator and plan misses. The controls show
something narrower. Dropping $A$ from the mechanisms makes `SequentialIPW` miss under every plan.
Dropping it from the outcome regressions makes `SequentialGComputation` miss under the rule and
the policy, while the static plans stay exact. Fix: say exactly that, which also records why a
static plan hides the outcome half.

### 3. nit: no held design pin where k ≥ 1 changes the design

`tests/unit/test_longitudinal_markov_order.py:640-670`. With T = 3, only k = 0 can witness the fix,
because at k = 1 the old start at node 3 is already 1. `window_arm_start` returns 1 on a held
design for every k, so the risk is low. Optional: one `window_arm_start(time) == 1` assertion on a
held T = 4, k = 1 panel.

### 4. nit: test name

`tests/unit/test_longitudinal_markov_order.py:649`. The name
`test_the_outcome_designs_keep_the_held_arm_off_a_static_plan` can be read as "keep the arm off a
static plan". `test_the_outcome_designs_keep_the_held_arm_under_a_rule_or_policy` says what the
test checks.

## Note for the parent

The permission check denied an `rm -rf` of scratch subfolders that did not yet exist. I did not
retry it. The scratch folder
`/tmp/claude-0/-home-user/d4df085c-b79d-56b9-9354-9298d9e5c682/scratchpad/impl-review/` still
holds three source copies (`A`, `B`, `C`) and the logs cited above. Delete it once the review is
filed.
