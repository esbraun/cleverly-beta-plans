# Fix-12 plan: a Markov window keeps the held treatment

Rev 1, 2026-11-13. Base: cleverly-tmle main `d25c4631`. Evidence of the defect:
[progress.md](progress.md) and `probe_held_window.py` in this folder.

## 0. Sources read

No paper. The defect and the remedy follow from the restriction the library states
(`markov_restriction`, `src/cleverly/longitudinal/data.py:244-265`): "at every node the outcome
regression and the treatment and censoring mechanisms depend on the history only through W and
the last k + 1 nodes". On a held design the treatment of every node is the node-1 decision
(`is_held_node`, `data.py:2104-2117`; `encode_assignment` copies it to every identity node,
`data.py:3500-3505`). So "the last k + 1 nodes" always contain the held treatment. Source of the
finding: X70 (b1) implementation review, finding 1 note (plans branch `claude/project-thread-tkiwcw`,
8b61775, `rows/X70/impl-review-b1.md`).

## 1. Scope

Ships: on a held design (`treatment_held`), every windowed nuisance design keeps the node-1
treatment block (observed arm, rule arm or policy block, by the same rules as today) at every
node whose arm range is not empty. Nothing else changes: non-held designs, the full-history
path and the node-1 designs are bit-for-bit unchanged.

Not refused: the composition is well-posed and becomes correct, so a refusal would be the weaker
remedy (it would remove a working option from long held follow-ups with time-varying
covariates, the setting a window is for).

Out of scope:
- The window still drops the node-1 *covariate* block `L1` at nodes past `k + 1`, on held and
  non-held designs alike. That is what the declared restriction says, and it is the same on
  non-held designs. A user who wants a pre-treatment covariate kept declares it in `baseline=`.
  The user-guide paragraph says so (section 6).
- The hazard path (`survival_model="hazard"`): unreachable with `markov_order` on main (the review
  records that H2 and H1 refuse every such design, and the data layer refuses a held design with
  no block). `fit_hazards` builds its designs with `history_design`, so it inherits the fix. X70
  (b1) adds H32, which refuses `markov_order` on the hazard path; whether X70 then lifts H32 is
  X70's call (section 7).
- No support row for held designs under a window. They stay without a row (experimental).

## 2. Theory

Estimand unchanged, `E[Y^d]`. Identification unchanged. The restriction (order `k`) says each
nuisance at node `t` is a function of `W`, `L_{t-k..t}` and the arms of nodes `t-k-1..t-1` (plus
`A_t` for censoring and the policy block at a policy node). On a held design those arms are all
`A_1`. Under the restriction, the windowed fit with `A_1` is the true nuisance; without it, the
fit converges to the projection that averages over the arms, which is not the nuisance whenever
the outcome, the covariate process or censoring depends on the treatment. So today:

- the censoring mechanism is wrong for every regimen whenever censoring depends on the treatment
  (`SequentialIPW` inconsistent with correct learners; `LTMLE`/`SDR` lose mechanism-side double
  robustness);
- the outcome regression at a static plan is right (the arm is one constant among followers,
  `sequential.py:2737-2742`), but at a rule or policy node 1 the followers hold both arms, so the
  outcome regression is wrong (`SequentialGComputation` inconsistent; `LTMLE` loses outcome-side
  double robustness).

After the fix, each nuisance fitted on the window is consistent under the restriction, and the
existing double-robustness and interval statements of `longitudinal-tmle.md` "Markov order"
apply unchanged. The influence curve and the targeting step are untouched: the fix changes only
which columns the nuisance learners see. No linear-remainder question arises (no new estimator).

## 3. Code

One home for the arm range, used by both builders:

- New `LongitudinalData.window_arm_start(time) -> int` next to `window_start`
  (`data.py:3183`): `1` without an order **or on a held design**, else
  `max(1, window_start(time) - 1)`. Docstring: on a held design every window node's arm is the
  node-1 decision, so the range starts at node 1 and the identity nodes still add nothing.
- `history_design` (`data.py:3456`): `first = self.window_arm_start(time)`. The identity-node skip
  (`data.py:3458-3461`) stays; it is now always preceded by node 1 on a held design. At `t = 1`
  without `include_current` the range is empty as today, so the node-1 treatment mechanism is
  unchanged.
- `_outcome_arm_start` (`sequential.py:2761-2768`): return `data.window_arm_start(time)`.
  `_window_outcome_design` (`sequential.py:2729-2758`) then adds the node-1 block by its existing
  branches (policy block, rule block, nothing for a static arm).
- Docstrings: `with_markov_order` (`data.py:1286-1296`), `history_design` (`data.py:3448-3449`),
  `_window_outcome_design`, `markov_restriction` unchanged (its text is pinned and still exact).

Every caller inherits the change: the retention factors (`sequential.py:1631-1646`), the
treatment mechanism (`sequential.py:2048-2055`, `2157`, `2339`, `2411`), the pooled censoring
designs (`pooled_hazards.py:163`), the GLM factors of `SequentialIPW`'s variance
(`baselines.py:453-476`) and `fit_hazards` (`hazard.py:907-909`). Refusals unchanged:
`ParametricGFormula` (`estimator.py:8685`), `StructuralNestedMean` (`structural.py:1640`) and the
learned regimen (`learned.py:528`) still refuse a window.

## 4. Tests

In `tests/unit/test_longitudinal_markov_order.py` (shared-test edits are pre-approved by Eric,
2026-11-13, subject to the implementation review), with a held exact law beside the existing
ones in `tests/unit/_markov_law_support.py` (or a sibling module if that file's docstring table
would be overloaded):

Held law (the probe's): `W, L1, A, L2, C2, L3, C3, Y`, binary; `L_t | W, L_{t-1}, A`;
`C_t | W, L_t, A`; `Y | W, L3, A`; probabilities that make every component's dependence on `A`
nonzero. Realised exactly by probability weights (one row per support point, NaN after
censoring). Regimens: never, always, rule `A = 1 - L1`, known policy `P(A=1) = 0.7 - 0.4 L1`.

1. Design columns, held design, `T = 3`, `k = 0`: at node 3 the censoring design is
   `[W, L3, A]`, the outcome design under a policy is `[W, L3, policy block of A]`, under the
   rule `[W, L3, rule-arm block]`, under a static plan `[W, L3]`. At node 1 the treatment
   mechanism design is `[W, L1]` (empty arm range).
2. Exact witnesses at `1e-10`, order 0, for every regimen: `LTMLE` and `SDR` with (saturated,
   saturated), (wrong mechanism, saturated outcome), (saturated mechanism, wrong outcome);
   `SequentialGComputation` saturated; `SequentialIPW` saturated. These are nonzero witnesses:
   on main they miss by 3.5e-3 to 3.2e-2 (progress.md). The censoring rows of the law make the
   censoring arm block first-order, and the rule and policy make the outcome arm block
   first-order, so each half of the fix has its own witness.
3. Mutation control: monkeypatch `LongitudinalData.window_arm_start` back to the non-held
   formula and assert the `SequentialIPW` and the rule/policy `SequentialGComputation` misses
   exceed `1e-3`.
4. Non-held unchanged: the existing design pins (`test_the_mechanism_reads_w_the_window_and_the_arms_before_it`,
   `test_a_policy_node_keeps_its_block_only_inside_the_arm_window`, the lmtp history fixture,
   `test_option_markov_order_design.py`) must pass untouched; add one assertion that
   `window_arm_start` equals `max(1, window_start - 1)` on the non-held panel for every node and
   `k`.

Targeted runs: the markov-order unit files, `test_option_markov_order_*`,
`test_longitudinal_option_fixtures.py`, `test_sequential_design.py`, the hazard refusal and
pooled-hazard tests, and the documentation tests for the pages edited.

## 5. Studies

None. The claim is exactness on an exact law under the declared restriction, which the unit
witnesses establish to `1e-10` for every estimator and both double-robustness directions. The
fix changes no estimator, influence curve or interval formula. The one registered study of the
option (`option-markov-order`, G57) uses the four-node non-held law, whose designs are
bit-for-bit unchanged (test 4), so it does not move and needs no rerun. Held designs under a
window keep no support row, so no interval claim is made that a study would have to back.

## 6. Docs

- `docs/technical-reference/longitudinal-tmle.md` "Markov order": one row or sentence: on a held
  design the node-1 treatment is the arm of every window node and stays in every window design;
  cite the new witnesses.
- `docs/architecture-invariants.md` (Markov order paragraph, line 705): the arm range rule on a
  held design and its one home, `window_arm_start`.
- `docs/technical-reference/evidence.md` `markov_order=` row: add the held witness and the
  mutation control.
- `docs/user-guide/longitudinal.md:918`: fix "the last `k` nodes" to `k + 1`, and add that a
  treatment given once and held stays in every model; a pre-treatment covariate to keep goes in
  `baseline=`.
- Release notes: the next release's notes get a "Fixed" line if the release process keeps one
  open (`docs/development/releases.md`); otherwise the release thread picks it up from the PR.
- Prose ledger: `python -m tests.prose`, judge, `--update`, `tests/prose-report.md`.
- No roadmap item to remove (Fix rows have none).

## 7. Order and dependencies

One cleverly-tmle PR, then `close-row Fix-12`. Overlap with X70 (via the coordinator): X70 (b1)'s
witness `test_the_window_would_pool_the_node_hazards_over_the_arms` patches H32 off and expects
a 4.6e-3 miss; after this fix the hazard designs keep the held arm, so with H32 patched off that
miss may vanish and the witness would fail. Whichever PR merges second reconciles: if Fix-12
lands first, X70 either lifts H32 (remedy (a) of its review, then the witness becomes an exact
witness) or rewrites the witness's mutation to patch `window_arm_start`. The `L1`-only point of
that review (the window drops `L1`) is unchanged by this fix and stays with X70's docs.

## 8. Open questions

1. Study or not? Recommend none (section 5).
2. Should the window also keep `L1` on a held design, since it precedes the only decision?
   Recommend no: the restriction is node-indexed and identical on non-held designs; changing it
   for held designs only would make one declaration mean two things. The doc tells users to put
   such covariates in `baseline=`.

## Rev 1.1 (2026-11-13): plan review dispositions

Review: [plan-review.md](plan-review.md), verdict "amend then implement" (0 blocker, 1 major,
2 minor, 2 nit). All adopted:

- Major (existing mutation controls search `history_design` for the moved formula): both now
  mutate `first = self.window_arm_start(time)` to `first = self.window_start(time)`, a
  mechanism-only mutation as before (`test_option_markov_order_witness.py`,
  `test_option_markov_order_design.py`). `mutant_bias_over_sd(EY_NEVER)` is `-0.7304720947352517`
  on main and on the branch.
- Minor (one mutation reverts both halves): split into two controls. The mechanism half
  (mutated `history_design`) is witnessed by `SequentialIPW` missing every regimen; the outcome
  half (patched `_outcome_arm_start`) by `SequentialGComputation` missing the rule and the
  policy while the static plans stay exact.
- Minor (run list): `nox -s docs` equivalent (`sphinx-build -W`) runs before the PR; the fast
  suite runs in CI (project rule: no full suite in the cloud).
- Nits: the `_outcome_arm_start` docstring and the `history_design` comment are updated;
  `study.py:1191` ("the last k + 1 nodes only") stays true. The study page's limitations are
  left as they are: held designs carry no support row, so the study makes no claim about them.

## Implementation review dispositions (2026-11-13)

Review: [impl-review.md](impl-review.md), verdict "merge after fixes" (0 blocker, 0 major,
2 minor, 2 nit). All adopted in cleverly-tmle 5a0fa780: the evidence row and the technical
reference name the four estimators, the three-node design and the two controls; the held
mechanism pin runs at orders 0 and 1; the outcome-design test is renamed. PR: cleverly-tmle #642.
