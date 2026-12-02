# X94 part D plan: a canonical joint fit and an opt-in improved joint fit

Rev 1, 2026-12-02. Thread "Fix joint learner interval width". Builds on cleverly-tmle main after
PR C (thread "Ship PyTorch learners PR C (X94)") merges; code references below are to
`claude/project-thread-3i7y6h` (PR C's branch) and move with it.

Evidence: `rows/X94/joint-interval-diagnosis.md` (diagnosis), `rows/X94/sources-dltmle.md`
(paper and code read first-hand, plans #1228), the screens in section 6. Decisions (Eric,
2026-12-02): default towards the canonical dltmle implementation unless findings say otherwise
(01:53Z); "stay canonical, improve the network" (02:19Z); ship both, so a user keeps the canonical
fit and can opt into an improved one with a better interval (02:22Z); the improved fit's Super
Learner takes the user's own learners (02:26Z).

## 0. The problem, in one paragraph

S-c's joint fit J has a remainder bias of 0.29 to 0.50 SD at n = 2,000 (1,600 draws), and its
plug-in SE runs 8 to 16% above the SD, which is what holds its coverage at 0.954 to 0.964. Arm K
(same fold networks, true mechanism declared, zero remainder) is unbiased and calibrated, so the
influence curve and its variance are right and no variance correction is warranted: with SE = SD
the coverage would be about 0.93. The remainder is `Σ_t E[(Q̂_t − Q_t)(π − π̂)_{1:t} / π̂_{1:t}]`
(plan 2.2), and its large factor is the network's Q: per-node RMSE 0.08 to 0.17 against 0.05 to
0.07 for a near-correct sequential regression on the same draw. The canonical dltmle code, run on
the same draw, is no better (0.15 to 0.22). So the fix is a better initial Q, and the target of
every change below is the Q error, read through the remainder.

## 1. Scope

1. **Canonical joint fit (default, unchanged estimator).** `LTMLE(joint_learner=TDTransformer())`
   keeps network-only Q with one-step TD targets, as the source and dltmle do. Part D changes no
   default number. Where our defaults differ from dltmle (`sources-dltmle.md` rows 3 to 5), the
   difference stays only where a measured screen supports it (section 6.1): fixed epochs without
   early stopping overfit (g error 0.07 to 0.18 on replicate 0), and the paper's alpha 0.1 raised
   the g error (0.072 to 0.113) without lowering the Q error. Each kept difference is stated with
   its screen in the class docstring and in `methods-learners.md`.
2. **Improved joint fit (opt-in), three parts, each its own switch:**
   - (D1) `TDTransformer(td_lambda=...)`: full-path (TD(λ)) targets. Default `0.0` (canonical).
   - (D2) `TDTransformer(n_networks=...)`: an average of `m` independently seeded networks per
     outer fold. Default `1` (canonical).
   - (D3) `LTMLE(joint_learner=..., joint_initial="stack")`: each node's initial sequential mean
     is a cross-validated convex combination of the network's head and the user's
     `outcome_learner` / `pseudo_learner` recursion. Default `"network"` (canonical).
   - A convenience preset, `TDTransformer.improved()` (name settled at implementation), returns
     `td_lambda=1.0, n_networks=5`; the docs recommend it with `joint_initial="stack"`.
3. **Study S-d** (section 5), declared and design-reviewed before any run, with the canonical arm
   J kept as a reporting arm.

Out of scope: a variance correction (section 0 says why), any other network architecture, HAL, a
change to the targeting step or the influence curve.

## 2. D1: full-path targets

**Definition.** For regimen `r`, horizon `k` and node `t < k`, on the followers through `t`
(the units node `t`'s loss reads), the canonical target is
`Z_t = Y_t + (1 − Y_t) V̂_{t+1}` (survival; `V̂_{t+1}` for an end-of-study outcome), with `V̂_{t+1}`
the detached regimen-pass head. The λ-target is

`Z^λ_t = Y_t + (1 − Y_t) [ F_{t+1} (λ Z^λ_{t+1} + (1 − λ) V̂_{t+1}) + (1 − F_{t+1}) V̂_{t+1} ]`,

with `F_{t+1}` the follower indicator of node `t + 1` (followed `r` at `t + 1`, uncensored there,
event-free before it) and `Z^λ_k = Y_k`. `λ = 0` is the canonical target bit for bit. `λ = 1`
uses the unit's observed outcomes until it leaves the regimen or is censored, and the network's
own value from that node on.

**Why it is unbiased for Q_t.** On a follower through `t`, `F_{t+1}` is a function of
`(H_{t+1}, A_{t+1}, C_{t+1})`. Under sequential randomization and coarsening at random,
`E[Z^λ_{t+1} ∣ H_{t+1}, A_{t+1} = d_{t+1}, C_{t+1} = 1] = Q_{t+1}` whenever the later targets are
unbiased (induction from `Z_k = Y_k`), and `V̂_{t+1}` estimates the same `Q_{t+1}` evaluated at
the regimen's arm. So `E[Z^λ_t ∣ H_t, A_t = d_t, C_t = 1] = Q_t` at the truth, for every λ, with
no importance weight: the target switches to the model at deviation rather than reweighting. The
plan's test is an exact finite-support law (unit, section 4) on which the λ-target's conditional
mean equals `Q_t` exactly for λ ∈ {0, 0.5, 1}, plus a mutation that drops the `F` switch (uses
`Z^λ_{t+1}` on a deviator) and must fail that identity.

**What it changes in the estimator.** Only the training target of the Q heads. The stitched
`initial` and the targeting are as today. `regression_target` stays the one-step `Z_t` from the
regimen pass (it feeds `constant_nodes`, `boundary_cells` and the nuisance-loss diagnostic, plan
2.2), and `constant_folds` is still computed on the horizon node only.

**Variance.** Full-path targets have more variance per row than one-step targets; the gain is
less bias from bootstrapping on the network's own early-stopped heads. The screen says the net
effect on Q error is −14% at horizon 5 on three draws (section 6.2). Early stopping keeps reading
the same validation loss (now with λ-targets).

## 3. D2: seed ensembles

`n_networks = m` trains `m` copies of the fold's network, each with its own seed drawn from the
fold's seed stream (`_joint_seed` with an index), on the same training rows and the same
validation split, and averages their head outputs on the logit scale before the sigmoid (for Q,
treatment and censoring heads alike). Averaging on the logit scale keeps every prediction a
probability and is the same rule for all heads. The causality probe and the row-independence
check run on each member. `keep_learners` files each member under its fold with a member index.
The cost is `m` times the network's training (section 7).

Why it helps: the screen's Q error falls from 0.131 to 0.114 with five default members and from
0.105 to 0.085 with five λ = 1 members (replicate 1, section 6.3). Early-stopped networks differ a
lot by seed, and averaging removes part of that variance. It does not change what each member
estimates, so the remainder argument is unchanged.

## 4. D3: the stacked initial

**Construction.** With `joint_initial="stack"`, the fit builds, for each `(regimen, cause,
horizon)` cell, two out-of-fold candidates per node, both cross-fitted on the same outer folds:

- `N_t`: the network's stitched `initial[t]` (as today, with D1 and D2 if set);
- `S_t`: the shipped cross-fitted recursion with the user's `outcome_learner` and
  `pseudo_learner` (`_fit_regimen_crossfit`'s fold recursions, `sequential.py:5857`), stitched the
  same way. `None` uses the default library, as plain `LTMLE` does.

From the horizon backwards, node `t`'s stacked initial is
`Q̃_t = expit(w_t logit N_t + (1 − w_t) logit S_t)` on the at-risk rows, with `w_t ∈ [0, 1]` the
minimizer of the weighted held-out binary cross-entropy against the common target
`Z̃_t = Y_t + (1 − Y_t) Q̃_{t+1}` (`Y_k` at the horizon) over node `t`'s followers, weighted by the
observation weights. Both candidates are out of fold for every row, so the loss is an honest
cross-validated risk; no network is refit inside an inner split. With more than two candidates
(a later extension) `w` lives on the simplex; part D ships two.

**Why the estimator stays a cross-fitted TMLE.** The targeting reads only `initial[t]` as the
offset of node `t`'s fluctuation (`_pooled_targeting`, `sequential.py:5991`; plan 2.2), so a
stacked initial enters exactly where the network's does. The weights are `T` scalars per cell
estimated on all rows. The class `{expit(w logit N + (1 − w) logit S): w ∈ [0, 1]}` with `N`, `S`
fixed by cross-fitting is a one-dimensional parametric family, so the dependence of each row's
initial on its own outcome through `w_t` adds an empirical-process term of order `O_P(n^{-1})`
(van der Vaart and Wellner 1996, Sec 2.6, VC-subgraph of index 2, applied conditionally on the
fold fits), and the cross-fitted remainder argument (Díaz, Williams, Hoffman and Schenck 2023,
Thm 3, the citation the shipped `n_folds > 1` fits carry) holds with `Q̃` in place of `Q̂`. The
interval then needs `‖Q̃_t − Q_t‖ ‖π̂ − π‖ = o_P(n^{-1/2})`. The cross-validated selector's oracle
inequality (van der Laan, Dudoit and van der Vaart 2006, Thm 1; the convex-combination version
the shipped Super Learner cites) makes `Q̃_t`'s risk close to the better candidate's, so the
stacked fit inherits the faster of the two rates. This is the claim the docs make; no theorem
gives a rate for the network itself (plan 2.2 wording stays).

**Mechanism.** Unchanged: the network's heads (averaged under D2), or the user's
`treatment_learner` / `censoring_learner`. Part D does not stack the mechanism. That is a
deliberate scope line: the diagnosis puts the large factor in Q, and stacking the mechanism would
need its own selection loss per node; a row may add it later.

**Lifting today's refusal.** `_validate_joint_learner` (`estimator.py:1435`) refuses
`outcome_learner=` or `pseudo_learner=` beside `joint_learner=`. Under `joint_initial="stack"`
they are accepted and fit the `S` candidate; under `"network"` the refusal and its text stay.
`joint_initial="stack"` with `outcome_learner=None` and `pseudo_learner=None` uses the default
library (no refusal). The refusal table of PR C (plan section 1) gains one row:
`joint_initial="stack"` with a fit the shipped recursion refuses (none known today, since the
joint path's own refusals are a superset) raises the shipped recursion's error.

**Diagnostics.** The result's nuisance record gains `stack_weights[(regimen, cause, horizon)][t]`
and each candidate's held-out risk per node, so a user can see which candidate carried each
node. `validate()` reports them; no threshold reads them.

**Support rows.** `joint_initial="stack"` and `td_lambda`, `n_networks` enter the joint fit's
support key, so S-d's rows (section 5) cover the improved configuration and S-c's evidence stays
on the canonical one. Until S-d registers, every new configuration reads experimental by the
nearest-row reason. The learner inside `S` is not certified (X129 owner rule, Eric 2026-11-30):
S-d validates the construction (selection, targeting, interval), not a library.

## 5. Study S-d `deep-ltmle-improved` (declared before running; design review first)

**Law.** S-c's law unchanged (`deep_ltmle_crossfit.sample`), so S-c's committed draws give the
canonical comparison and the pilot inherits S-c's truths.

**Arms on each draw** (same outer folds; arms reading the network share fold networks within a
configuration, as `shared_networks` does today):

| arm | role | fit |
| --- | --- | --- |
| J | reporting | canonical `TDTransformer()`; S-c's J (identical numbers on S-c's seeds) |
| JI | reporting | `TDTransformer(td_lambda=1.0, n_networks=5)`, network-only Q (D1 + D2) |
| JS | **gated** | JI with `joint_initial="stack"` and `outcome_learner = pseudo_learner =` a declared library: quasibinomial GLM on main terms and on a degree-2 polynomial basis of the node's covariates and baseline (the harness's choice, not a certified library) |
| KS | gated | JS with the true mechanism declared: zero remainder, witnesses the stacking and stitching whatever the weights |
| XS1 | control | JS with node `t + 1`'s stacked initial read as node `t`'s (S-c's X2 mutation, applied after stacking): must shift and lose coverage |
| XS2 | control | JS with the weight forced to the worse candidate per node (argmax of held-out risk): must not shift the point estimate's bias materially on K-type arms but must raise the Q error, witnessing that the weights are read |
| XS3 | control | KS with the stacked initial computed against the *one-step network* target `Z_t` instead of the common target `Z̃_t`: a wrong-selection-loss control whose shift the pilot measures |

XS2 and XS3 are proposed for the design review to keep or replace; the review checks that each
can show its target failure (the stacking can vanish at the truth when one candidate is exact,
so the witness is the nonzero-weight requirement on KS: some node's `w_t` must lie strictly
inside (0, 1) on a declared share of draws).

**Gates (JS and KS).** S-c's calibration band and its conservative reading do not apply: JS and
KS are gated on the full band, two-sided, at the declared R (SE ratio, coverage, and bias within
the band's bias margin), because the claim is "calibrated". J and JI are reported with bias, SE
ratio and coverage, and no row; J's existing S-c record carries the canonical claim.

**Sizing.** Pilot 400 draws, then the at-target rule of `guide/studies.md`. Cost per draw
(section 7): J ≈ 130 s, JI ≈ 5 × 130 s plus the stack (≈ 2 s), on 4 cores, so ≈ 0.25 CPU-h per
draw and ≈ 100 CPU-h for the pilot; the primary is sized from the pilot's dispersion. The design
review decides whether JI can share J's first member (it can: member 1's seed equals J's) to save
one network.

**Where it runs.** Cloud runner threads (Sonnet medium), sharded by replicate, with checkpoints
pushed per part, per `guide/studies.md`. No R comparator (none exists for Deep LTMLE).

## 6. Screens behind the choices (single draws; not evidence for any row)

### 6.1 Canonical settings (replicate 0)

`joint-interval-diagnosis.md` section 3: fixed 100 epochs without hold-out overfits (q 0.157,
g 0.182); alpha = beta = 0.1 gives q 0.138, g 0.113; patience 300 restores the same best epoch;
capacity, learning rate and weight decay move q by at most 0.008. So part D keeps the canonical
estimator and its early stopping, and records why each default differs from dltmle.

### 6.2 Full-path targets (replicates 1 to 3, q_error at ate_t5 / ate_t3)

| draw | canonical | λ = 1 | λ = 0.7 | λ = 1, wd 1e-2 |
| --- | --- | --- | --- | --- |
| 1 | .123 / .092 | .100 / .091 | .108 / .088 | .102 / .098 |
| 2 | .133 / .097 | .121 / .101 | .122 / .096 | .121 / .109 |
| 3 | .119 / .091 | .102 / .085 | .100 / .082 | .105 / .084 |

λ = 1 lowers the horizon-5 error on every draw (mean −14%); horizon 3 is unchanged. λ = 0.7 is
similar; λ = 1 is chosen because it is the unbiased-target extreme with the simplest statement.

### 6.3 Seed ensembles (replicate 1, members averaged on the probability scale in the screen)

| members | canonical h5 / h3 | λ = 1 h5 / h3 |
| --- | --- | --- |
| 1 | .131 / .086 | .105 / .088 |
| 2 | .119 / .079 | .095 / .075 |
| 5 | .114 / .075 | .085 / .071 |

D1 + D2 together: −35% at horizon 5, −17% at horizon 3, against 0.06 to 0.07 for the near-correct
regression. The screen averaged probabilities; the implementation averages logits (section 3),
which the pilot measures.

## 7. Cost

Measured on 4 cores, n = 2,000, T = 5, two regimens, two horizons: canonical network fit ≈ 130 s
per draw (5 folds); main-terms recursion 0.4 s; degree-2 GLM recursion ≈ 1 to 2 s; the stack is
`T` one-dimensional minimizations per cell (milliseconds). D2 multiplies the network cost by `m`
(members train in sequence; `n_jobs` can parallelize members across folds). The implementation
records the per-fit cost at n = 2,000 and n = 8,000 for the docs.

## 8. Code (cleverly-tmle, one PR after PR C merges)

- `learners/torch/transformer.py`: `td_lambda`, `n_networks` parameters, validation (`0 ≤ λ ≤ 1`,
  integer `m ≥ 1`), λ-targets in `joint_loss`, member training and logit averaging in
  `fit_panel` / `predict_heads`, the preset.
- `longitudinal/joint.py`: member filing under `keep_learners`; the `S` candidate and the stack
  (a new function beside `_stitch_cell`), the stack weights in `NetworkDiagnostics` or a sibling
  record.
- `longitudinal/estimator.py`: `joint_initial` parameter, the refusal change, the support key.
- `_support.py` / `_support_rows.py`: keys for the new configurations (experimental until S-d).
- Docs: `methods-learners.md` joint section (the canonical fit, its measured remainder bias on
  S-c's law, the improved fit and when to use it, the cost), the estimator docstrings, the
  method-evidence page after S-d. `python -m tests.docs_impact` before the PR.

**Tests (fast suite, `torch` marker where torch is needed).**
- λ-target exact-law identity at λ ∈ {0, 0.5, 1} and its `F`-switch mutation (section 2);
  `td_lambda=0` reproduces today's loss bit for bit on a fixed batch.
- `n_networks=1` reproduces today's fit bit for bit; `n_networks=2` averages member logits
  exactly; member seeds are distinct and reproducible.
- Stack: with `N = S` the stacked initial equals both; with an exact candidate on a finite-support
  law the weight is 0 or 1 to tolerance; the weight minimizes the held-out loss (checked against a
  grid); the targeting with a stacked initial solves `P_n D* = 0` as before.
- Refusals: `outcome_learner` beside `joint_learner` still refused under `"network"`; accepted
  under `"stack"`.
- Seed-collision and provenance tests for S-d's study module; the study joins a tier list.

## 9. Order

1. Opus plan review of this file (medium effort), remediation until no blocker or major.
2. Implementation on a branch from main after PR C merges; implementation review; remediation.
3. S-d declaration and its design review; pilot brief; runner thread; pilot read; primary.
4. Register S-d, run docs impact, open the cleverly-tmle PR once S-d passes (row rule), merge on
   green.
