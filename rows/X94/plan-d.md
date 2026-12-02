# X94 part D plan: a canonical joint fit and an opt-in improved joint fit

Rev 2, 2026-12-02: adopts plan review 1 (`plan-d-review.md`: 2 blockers, 13 majors, 11 minors;
verdict amend then implement). Each finding's resolution is tagged in the text and listed in
section 10. Rev 1 was the first draft.

Thread "Fix joint learner interval width". Builds on cleverly-tmle main after PR C (thread "Ship
PyTorch learners PR C (X94)") merges; code references are to `claude/project-thread-3i7y6h`
(b6809b28b) and move with it.

Evidence: `rows/X94/joint-interval-diagnosis.md`, `rows/X94/sources-dltmle.md` (plans #1228), the
screens in section 6. Decisions (Eric, 2026-12-02): default towards the canonical dltmle
implementation unless findings say otherwise (01:53Z); "stay canonical, improve the network"
(02:19Z); ship both, so a user keeps the canonical fit and can opt into an improved one with a
better interval (02:22Z); the improved fit's Super Learner takes the user's own learners (02:26Z).

## 0. The problem

S-c's joint fit J has a bias of 0.29 to 0.50 SD at n = 2,000 (1,600 draws; bias SE 0.025 SD), and
its plug-in SE is 8 to 16% above the SD. Arm K (the same fold networks, true mechanism declared) is
unbiased and calibrated. **Both of J's departures are symptoms of the network's Q error** (M1):

- the bias is the second-order remainder, `Σ_t E[(dg_{1:t}/dπ̂_{1:t}) (∫V_{t+1}(η̂) dη_{t+1} −
  Q̂_t) d(π_{1:t} − π̂_{1:t})]` (plan 2.2, Shirakawa et al. Thm C.1; m2): per node, the error of
  `Q̂_t` as a regression of the *estimated* next node, times the cumulative mechanism error. It is
  first order at n = 2,000 because the network's Q heads have per-node RMSE 0.08 to 0.17 against
  0.05 to 0.07 for a near-correct sequential regression (diagnosis section 2);
- the SE excess is the projection term: with Q inconsistent or slow and g estimated, the plug-in
  influence-curve variance overstates the estimator's variance by the variance of the projection
  onto the mechanism's scores (`docs/technical-reference/dr-tmle/theorem.md`, rows 535 to 537 and
  "A parametric mechanism makes the interval conservative"; `sc-diagnosis.md`, confirming run).
  K has no estimated mechanism, so it shows neither symptom.

A variance-only correction (the projection, a cap) would remove the second symptom and keep the
first: with SE = SD and a 0.4 to 0.5 SD bias the coverage is about 0.93. It is refused. The fix is a
better initial Q, which shrinks both: the remainder through its Q factor, and the SE excess as the
projection term vanishes when Q is consistent. S-d's gates carry that prediction (section 5).

Alternatives the diagnosis did not close (m1), none of which changes the remedy, because each is
reduced by a better Q: JG's bias (−0.25 to +0.33 SD, flipping sign) rests on 120 draws (bias SE
≈ 0.09 SD); the network fits Q and g on one trunk, the regime `theorem.md` row 538 calls not
established, where the product's two factors can line up; truncation at `g_bounds` is unlikely on
this law (cumulative follower probability ≈ 0.3 at T = 5; no bound warning fired in any S-c arm).
The implementation reports JG's g_error from the confirm parts when it registers anything that
cites JG.

## 1. Scope

1. **Canonical joint fit (default, unchanged).** `LTMLE(joint_learner=TDTransformer())` keeps
   network-only Q with one-step TD targets, as the source and dltmle do. Part D changes no default
   number. Where our defaults differ from dltmle (`sources-dltmle.md` rows 3 to 5), each difference
   stays only with a measured reason (section 6.1), stated in the class docstring and in
   `methods-learners.md`: fixed epochs without early stopping overfit (g error 0.072 to 0.182,
   replicate 0); the paper's alpha 0.1 raised the g error (0.072 to 0.113) without lowering the Q
   error. The canonical claim follows S-c's resolution (Eric's card of 12-02, option 1 recorded the
   1,600 draws as a diagnostic and kept joint fits experimental): the docs state J's measured bias
   together with its conservative SE, and `tests/unit/test_x94_sc_reading.py`'s docstring changes to
   the remainder-plus-projection reading of section 0 (m8).
2. **Improved joint fit (opt-in), three switches:**
   - (D1) `TDTransformer(td_lambda=...)`, full-path targets. Default `0.0` (canonical).
   - (D2) `TDTransformer(n_networks=...)`, an average of `m` seeded networks per outer fold.
     Default `1` (canonical).
   - (D3) `LTMLE(joint_learner=..., joint_initial="stack")`: each node's initial sequential mean
     is a cross-validated convex combination of the network's head and the user's
     `outcome_learner` / `pseudo_learner` recursion. Default `"network"` (canonical).
   - A preset, `TDTransformer.full_path_ensemble()` (m9), returns `td_lambda=1.0, n_networks=5`.
     The docs recommend it with `joint_initial="stack"`. Without the stack, the preset is the
     same estimator with another learner, under the canonical key and its claim.
3. **Study S-d** (section 5), declared and design-reviewed before any run.

Out of scope: a variance correction (section 0), stacking the mechanism (a per-node selection loss
of its own, interacting with the projection; a later row may add it), other architectures, HAL, any
change to the targeting step or the influence curve, an inner-split stack for one fold (B2).

## 2. D1: full-path targets

**Definition.** For regimen `r`, horizon `k` and node `t < k`, on the followers through `t`, the
canonical survival target is `Z_t = Y_t + (1 − Y_t) V̂_{t+1}`, with `V̂_{t+1}` the detached
regimen-pass head. The λ-target is

`Z^λ_t = Y_t + (1 − Y_t) B_{t+1}`, `B_{t+1} = F_{t+1} ? (λ Z^λ_{t+1} + (1 − λ) V̂_{t+1}) : V̂_{t+1}`,

with `F_{t+1}` the follower indicator of node `t + 1` (followed `r` at `t + 1`, uncensored there,
event-free before it) and `Z^λ_k = Y_k`. For an end-of-study outcome (m4) there is no `Y_t` term:
`Z^λ_t = B_{t+1}` and `Z^λ_T = Y` on the outcome scale. `λ = 0` is today's target bit for bit.

**Composition (M2).** Every branch is a `torch.where` on `F_{t+1}` and on `Y_t`, never a product
with an indicator: positions masked after an event at `t` or censoring at `t + 1` can hold NaN or
arbitrary values, and `0 · NaN = NaN`. The loss term keeps today's `torch.where` on the followers
of node `t`.

**Why it is unbiased.** It is a conditional-expectation identity given the definition of
`Q_{t+1}`, needing no identification assumption (m4). On a follower through `t` with `Y_t = 0`,
conditioning on `H_{t+1}` (which fixes `F_{t+1}` once `A_{t+1}`, `C_{t+1}` are included),
`E[B_{t+1} ∣ H_{t+1}] = P(F ∣ ·) (λ E[Z^λ_{t+1} ∣ ·, F = 1] + (1 − λ) V) + (1 − P(F ∣ ·)) V`,
which equals `Q_{t+1}` when `V = Q_{t+1}` and the later targets are unbiased; induction from
`Z_k = Y_k`. An event at `t` is handled by the `Y_t` branch; censoring at `t + 1` makes `F_{t+1} = 0`,
so the regimen-pass `V̂_{t+1}` (read with `C_{t+1}` set to 1) is used.

**Tests (m3).** An exact finite-support law with a nonzero treatment effect at `t + 1`, a nonzero
deviation probability and a nonzero censoring probability at `t + 1`, with the law's true Q
plugged in as the head (an oracle `V`): the λ-target's conditional mean equals `Q_t` exactly for
λ ∈ {0, 0.5, 1}. Two mutations must fail it: using `Z^λ_{t+1}` on a deviator, and dropping
`C_{t+1}` from `F` (reading a censored unit's padded `Y_{t+1}`). A NaN-sentinel test fills masked
later positions with NaN and with 1e6 and checks the followers' targets are unchanged, with one unit
with an event at `t` and one censored at `t + 1`.

**What it changes.** Only the Q heads' training target. `initial`, the targeting and
`regression_target` (the one-step `Z_t` on the canonical path) are unchanged. `constant_folds`
keeps its current computation: the horizon node and the survival non-horizon nodes where every
training follower had the event at `t` (`_stitch_cell`; m4 corrects rev 1). Early stopping reads the
same validation loss, now with λ-targets.

## 3. D2: seed ensembles

**Design (m5).** An internal ensemble: one `TDTransformer` per fold, as today, holding a tuple of
`m` trained members. Member seeds come from `np.random.SeedSequence(seed).spawn(m)` with member 0
using `seed` itself, so `n_networks=1` is today's fit bit for bit. All members of a fold share the
fold's one validation split (from the base seed), so their early stopping reads the same rows;
bagged splits are not chosen because they would hold different rows out per member and change what
the fold network's validation means. Note that all folds share one seed today (the template is
cloned with the same `random_state`); part D keeps that.

- Prediction averages the members' head logits (Q, treatment, censoring) and applies the sigmoid;
  `g_bounds` acts on the cumulative product afterwards, as today.
- State: `members_` (tuple of per-member `state_`, `training_record`, `n_epochs_`, `best_epoch_`,
  `optimizer_state_`); the singular attributes read member 0 for `n_networks=1` compatibility of
  shape, and `NetworkDiagnostics` gains a member index. `module=` factories and `train_fn` run once
  per member; the causality probe and row-independence check run on each member.
- `keep_learners` files one object per fold under `"joint"` as today; its members are reachable on
  it.

Validity is unaffected: the average is a fixed function of the fold's training rows, so
cross-fitting holds; a causal member set gives a causal average. Cost is `m` times the network.

## 4. D3: the stacked initial

**Candidates.** For each `(regimen, cause, horizon)` cell, two out-of-fold candidates per node,
cross-fitted on the same outer folds: `N_t`, the network's stitched `initial[t]` (with D1, D2 if
set), and `S_t`, the shipped cross-fitted recursion with the user's `outcome_learner` and
`pseudo_learner` (`_fit_regimen_crossfit`, `sequential.py:5857`), stitched the same way. `None`
learners use the default library, as plain `LTMLE` does.

**The stack, from the horizon backwards.** On node `t`'s at-risk rows,
`Q̃_t = expit(w_t clip(logit N_t) + (1 − w_t) clip(logit S_t))`, with both logits clipped to the
targeting's probability bound `alpha` before combining (B1). `w_t` minimizes, over the grid
`{0, 0.01, …, 1}`, the observation-weighted held-out binary cross-entropy against the common
target `Z̃_t = Y_t + (1 − Y_t) Q̃_{t+1}` (`Y_k` at the horizon; no `Y_t` term for an end-of-study
outcome) over node `t`'s followers, excluding rows in a constant fold (below). Ties take the larger
`w` (the network), so `N = S` gives `w = 1`. Both candidates are out of fold for every row, so the
loss is an honest cross-validated risk, and no network is refit inside an inner split.

The candidates are deliberately **not** refit to the common target (M4): each fold's candidate then
stays a function of that fold's training rows alone, which is what keeps the cross-fitted structure.

**The other fields of the stacked `StitchedInitial` (B1).** The point estimate reads only
`initial[t]` (`pooled_node_inputs`; the pseudo-outcome comes from the targeted carried value), but
`_targeted_step` also stores `regression_target`, `constant_folds` and `diagnostics`, which feed
`constant_nodes` and `boundary_cells` (the inference status and the boundary variance supplement),
`validate()` (`validation/longitudinal.py:1500-1540`) and the truncation replay
(`estimator.py:12723`). So:

| field | stacked value |
| --- | --- |
| `initial[t]` | `Q̃_t` on the at-risk rows; 0.5 elsewhere, as today |
| `regression_target[t]` | `Z̃_t = _pseudo_outcome(data, where(at_risk(t+1), Q̃_{t+1}, filler), t)`, `Y_k` at the horizon, so the readers describe the recursion that produced the offset |
| `constant_folds[t]` | the union of both candidates' constant folds. In such a fold the stacked value is that constant (from the candidate that flagged it; both agree at the horizon, where the target and rows are the same); those rows are left out of the weight's loss |
| `diagnostics` | empty; each candidate's records and held-out risks go to the stack record |

`JointFit.stitched` holds the stacked cells, so a truncation replay re-targets the stacked initial
and fits nothing (the selection loss reads no mechanism, so it does not depend on the truncation).

**Validity (M3, M4).** The targeting is the shipped pooled fluctuation with `Q̃_t` as node `t`'s
offset. The stacked initial differs from a plain cross-fitted initial only through `ŵ = (ŵ_1, …,
ŵ_T)`, `T` scalars per cell chosen on all rows. Conditional on the fold fits, the maps
`w ↦ D*(w)` are Lipschitz in `w` (the logits are clipped and the clever covariates bounded by
`g_bounds`), so the class `{D*(w): w ∈ [0, 1]^T}` has a bracketing integral bounded by that of a
`T`-dimensional parametric class (van der Vaart and Wellner 1996, Thm 2.7.11; van der Vaart 1998,
Example 19.7), and the cross term `(P_n − P)(D*(ŵ) − D*(w*))` is `o_P(n^{-1/2})` when either
(a) `ŵ → w*` in probability with `D*` L2-continuous in `w`, or (b) the class's L2 diameter shrinks,
which holds when both candidates are consistent. The shipped pooled ε is the precedent for a
finite-dimensional parameter fitted on all rows. With that, the cross-fitted argument of Díaz,
Williams, Hoffman and Schenck (2023, Thm 3) applies with `Q̃` in place of `Q̂`, and the interval
needs the remainder of section 0, with `Q̃` as the initial, to be `o_P(n^{-1/2})`.

Selection guarantee: for each node, conditional on `Q̃_{t+1}`, the grid choice is a finite-candidate
selector with a bounded (clipped) loss, so its cross-validated risk against `Z̃_t` is within
`O(log 101 / n)` of the better grid point's (van der Laan, Dudoit and van der Vaart 2006, Thm 1, in
its in-sample-over-out-of-fold form). The end-to-end statement "the stacked fit inherits the faster
candidate's rate" is heuristic when the candidates disagree about the next node, and the docs say
so. As for any initial, the interval rests on the better candidate meeting the rate; a user library
far from correct gets no guarantee from the stack.

**Refusals (B2, m7).**

| case | outcome |
| --- | --- |
| `joint_initial="stack"` with `n_folds=1` | `CapabilityError`: "The stacked initial chooses between candidates on their out-of-fold predictions, and a one-fold fit has none. Use `n_folds >= 2`, or `joint_initial=\"network\"`." |
| `joint_initial="stack"` with `joint_learner=None` | `ValueError`: "`joint_initial` combines the joint learner's sequential means with `outcome_learner`'s; set `joint_learner=`." |
| `joint_initial` on SDR, IPSI or a subclass that refuses `joint_learner` | the existing `joint_learner_refusal` routes, extended to name `joint_initial` |
| `outcome_learner=` or `pseudo_learner=` beside `joint_learner=` under `"network"` | unchanged refusal and text |
| the same under `"stack"` | accepted; they fit `S` |

`_validate_joint_learner` takes `joint_initial` at both call sites (`estimator.py:7210`, `:10559`).
`fit_regimen`'s docstring ("no outcome learner is fitted") changes for the stack. Roles and cost
accounting (`estimator.py:7631-7642`, `:8102-8105`) count the S learners; `keep_learners` files S's
fold learners under their usual roles.

**Support key (M5).** The key gains `("joint_initial", "stack")` only; `td_lambda` and `n_networks`
never reach a key, row field or label (`guide/studies.md`, X129 rule). So S-c's row covers any
network on the canonical path and S-d's row covers the stack with any network. Under the stack,
`_longitudinal_nuisance_learners` and the learners map (`_support.py:1297-1316`, `:2107-2125`)
report the S learners beside the joint learner, so `_adaptive_qualifiers` sees them. Until S-d
registers, the stack reads experimental by the nearest-row reason.

**Diagnostics.** The result's nuisance record gains a stack record per cell: `w_t`, each
candidate's held-out risk against `Z̃_t`, and each candidate's constant folds. `validate()` reports
them; no threshold reads them.

## 5. Study S-d `deep-ltmle-stack` (declared before running; design review first)

**Law and seeds (M11).** S-c's law (`deep_ltmle_crossfit.sample`) and its truths, under S-d's own
named seed stream. λ, m and the S library were chosen on S-c replicates 0 to 3; no S-d draw reuses
them.

**Arms** (same outer folds per draw; arms on one network configuration share its fold networks):

| arm | role | fit |
| --- | --- | --- |
| J | reporting | canonical `TDTransformer()`, network-only Q |
| JI | reporting | `TDTransformer.full_path_ensemble()`, network-only Q (D1 + D2) |
| JS | **gated** | JI with `joint_initial="stack"`, `outcome_learner = pseudo_learner =` the declared S library: quasibinomial GLM on a degree-2 polynomial basis of the node's covariate and the baseline (the harness's choice, not a certified library; the row's `limits` name it as information) |
| JS0 | reporting | JS with `w ≡ 0`: S alone with the network's mechanism (M10) |
| JSm | reporting | JS with a main-terms S library, worse than the network at early always-treat nodes (diagnosis section 2), so selection is witnessed in the other direction (M10) |
| JSn | reporting | JS with S on (W, L_{t-1}, L_t): a library outside the law's own Markov set (design review finding 3) |
| KS | gated | JS with the true mechanism declared: SE calibration of the targeting with a stacked offset under a known mechanism, and the JS − KS remainder reading. With the true g any `Q̃` gives zero remainder, so KS cannot fail on a stacking error (design review finding 6) |
| XS1 | control | JS with node `t + 1`'s stacked initial read as node `t`'s (S-c's X2 mutation after stacking), paired against JS |
| XS2 | control | JS with each node's weight forced to the candidate with the larger held-out risk, paired against JS. No declared direction: the worse candidate differs by node, so the report gives the sign of XS2 − JS against JI − JS and JS0 − JS as readings (design review finding 4) |
| XS3 | control | JS with the weight chosen against the network's one-step target `Z_t` instead of `Z̃_t`, paired against JS (M6); gated only if the pilot shows a detectable shift, otherwise demoted to the unit test of the selection target |

JS0, JSm and JSn cost seconds beyond the shared networks; J trains its own network (one per draw).
Every row records per node: each arm's Q error against `law_q`, a stacked arm's weight and the
held-out risks of the network, the recursion and the stack, and a network arm's cumulative-ĝ error.
With the paired JS − KS remainder reading, a learner miss is told apart from a construction defect
node by node (design review finding 5). **Limit:** the declared S reads the law's Markov set
(W, L_t); JSn reports what a library outside it does, and the row's `limits` say so.

**Screen before declaring (M10, m6).** A few draws of JS, JS0 and JI on a fresh exploration stream
(not S-d's): `Q̃` RMSE by node, the weights, the sign and rough size of JS's bias, and JS's SE
ratio. Logit averaging (D2) was screened on replicate 1 (section 6.3).

**Gates (M12).** After the pilot and before the declaration, the declaration states JS's predicted
SE ratio and bias (section 0 predicts SE ratio above 1 while Q error remains) and chooses, on that
evidence, between the two-sided calibration band and the conservative reading of
`guide/studies.md`, stating the designed chance of each reading at its R and the pilot's
dispersion. It reports the pass probability for the 12 calibration cells (JS and KS × 6 targets)
and the 12 gated bias cells (`Margins.standardized_bias`, at their pilot plug-in) with a
family-wise product of at least 0.95. R is sized on the calibration cells and X controls first,
then may rise for the bias cells to twice that R and no further. If the family still misses 0.95,
the pilot extends to 1,600 draws; at 1,600 a gated bias confirmed beyond 0.21 SD (family-wise
one-sided z over the 12 cells) is diagnosed, and an unconfirmed one is declared at the calibration
R with its designed chance stated. The conservative
reading's trigger is stated before the pilot is read: every JS ratio above 1, some JS two-sided
plug-in below 0.90, no KS ratio confirmed off 1, and no defect found; R may then rise
above 3,600. `js_readings` gives each reading's chance, the gap where neither passes, and how often
R reads a true 1.10 as conservative. Two selection readings: paired `JS / min(JI, JS0)` Q error
non-inferior within 1.10, and `JS − JI` below 0 (design review findings 1 to 3). J, JI, JS0, JSm and
JSn are reported (bias, SE ratio, coverage), with no row; J leaves the primary.

**After the pilot.** The declaration sets `DECLARED_REPLICATES` and the properties phase: JS's
chosen reading, KS's two-sided band, the coverage and bias cells, the X shift gates in the pilot's
sign and the X coverage gates, the reporting arms, the readings above, and a design test that
recomputes the declared pass probabilities (design review finding 9).

**Cost (M13).** Before the pilot brief, one S-d replicate is timed under the runner's thread
settings (`OMP_NUM_THREADS=1`; S-c measured 165 CPU-s per replicate for its arms) and the brief
states per-draw CPU-s, pilot CPU-h at 400 draws and projected primary CPU-h at the at-target R
(S-c's was 3,600). Measured single-thread at n = 2,000: 778 CPU-s per draw (J 141, JI 640, each
stack arm under 1), so about 87 CPU-h for 400 pilot draws, 346 CPU-h at 1,600 (budgeted as likely),
and about 640 CPU-h for a 3,600-draw primary without J. The placement (cloud runners or the local queue) follows
"Where a study runs" in `guide/studies.md`.

**Where it runs.** Run-only runner threads (Sonnet medium), sharded by replicate, checkpoints and
partial results pushed per part, foreground polling. No R comparator exists for Deep LTMLE.

## 6. Screens behind the choices (single draws; not evidence for any row)

### 6.1 Canonical settings (replicate 0)

`joint-interval-diagnosis.md` section 3: fixed 100 epochs without hold-out overfits (q 0.157,
g 0.182); alpha = beta = 0.1 gives q 0.138, g 0.113; patience 300 restores the same best epoch;
capacity, learning rate and weight decay move q by at most 0.008.

### 6.2 Full-path targets (replicates 1 to 3, q_error at ate_t5 / ate_t3)

| draw | canonical | λ = 1 | λ = 0.7 | λ = 1, wd 1e-2 |
| --- | --- | --- | --- | --- |
| 1 | .123 / .092 | .100 / .091 | .108 / .088 | .102 / .098 |
| 2 | .133 / .097 | .121 / .101 | .122 / .096 | .121 / .109 |
| 3 | .119 / .091 | .102 / .085 | .100 / .082 | .105 / .084 |

λ = 1 lowers the horizon-5 error on every draw (mean −14%); horizon 3 is unchanged. λ = 0.7 is
similar; λ = 1 is the unbiased-target extreme with the simplest statement.

### 6.3 Seed ensembles (replicate 1, pooled horizon-5 / horizon-3 Q error)

| members | canonical, probability average | λ = 1, probability average | λ = 1, logit average |
| --- | --- | --- | --- |
| 1 | .131 / .086 | .105 / .088 | .105 / .088 |
| 2 | .119 / .079 | .095 / .075 | .096 / .075 |
| 5 | .114 / .075 | .085 / .071 | .087 / .071 |

Logit averaging (what ships) matches probability averaging to 0.002 (m6). D1 + D2: −34% at horizon 5, −17% at horizon 3, against 0.06 to 0.07 for the near-correct
regression.

## 7. Cost

Single-draw wall times on a 4-core cloud container, n = 2,000, T = 5, two regimens, two horizons:
canonical 5-fold network fit ≈ 130 s (S-c's runner measured 165 CPU-s per replicate for all its
arms under `OMP_NUM_THREADS=1`); main-terms recursion 0.4 s; degree-2 GLM recursion ≈ 1 to 2 s; the
stack is `T` grid evaluations per cell (milliseconds). The default Super Learner library inside S
ran over 10 minutes on one draw under CPU contention; the implementation measures it cleanly and
states it. D2 multiplies the network cost by `m`. The implementation records per-fit cost at
n = 2,000 and n = 8,000 for the docs.

## 8. Code (cleverly-tmle, one PR after PR C merges and S-d passes)

- `learners/torch/transformer.py`: `td_lambda`, `n_networks` (validation `0 ≤ λ ≤ 1`, integer
  `m ≥ 1`), where-composed λ-targets in `joint_loss`, member training, logit averaging, `members_`,
  the preset.
- `longitudinal/joint.py`: the S candidate and the stack (a function beside `_stitch_cell`), the
  stacked `StitchedInitial` fields, the stack record, member index in `NetworkDiagnostics`.
- `longitudinal/estimator.py`: `joint_initial`, the refusals, call sites, roles and cost, the
  replay holding stacked cells.
- `_support.py` / `_support_rows.py`: the `("joint_initial", "stack")` key and the S learners in
  the learners map; experimental until S-d.
- Docs: `methods-learners.md` joint section (the canonical fit with its measured bias and
  conservative SE, the improved fit, when to use it, the cost), docstrings, the method-evidence
  page after S-d; `tests/docs_map.py` for any new module; `python -m tests.docs_impact` before the
  PR.

**Tests (fast suite; `torch` marker where needed).**
- D1: the exact-law identity with an oracle head at λ ∈ {0, 0.5, 1}; the deviator and censoring
  mutations; the NaN-sentinel test; `td_lambda=0` reproduces today's loss bit for bit on a fixed
  batch.
- D2: `n_networks=1` reproduces today's fit bit for bit; `n_networks=2` averages member logits
  exactly; member seeds distinct and reproducible; member records under `keep_learners`.
- D3: `N = S` gives `Q̃ = N` and `w = 1`; on a finite-support law where `S` is exact the weight is 0
  and a `w ↔ 1 − w` mutation fails the test (nonzero witness of which candidate); the grid weight
  minimizes the held-out loss; stacked `regression_target` equals `Z̃`; a fold constant in one
  candidate only; logit clipping at 0/1; the targeting with a stacked initial solves `P_n D* = 0`;
  a truncation replay re-targets the stacked initial and fits nothing.
- Refusals: one fold; no joint learner; SDR, IPSI, subclasses; `outcome_learner` under each mode.
- Support: the key holds `joint_initial` and no learner setting; the S learners reach the
  qualifiers.
- S-d: seed-collision and provenance tests; the design test computing the gated cells' pass
  probability; the module joins a tier list.

## 9. Order

1. This rev 2; remediation is complete when a re-review finds no blocker or major.
2. Implementation on a branch from main after PR C merges; implementation review; remediation.
3. Exploration screen (section 5); S-d declaration and design review; timing; pilot brief; runner;
   pilot read; gate choice; primary.
4. Register S-d, docs impact, open the cleverly-tmle PR once S-d passes (row rule), merge on green.

## 10. Review findings and resolutions

| finding | resolution |
| --- | --- |
| B1 stacked fields | section 4 table; tests in section 8 |
| B2 one fold | refused (section 4) |
| M1 variance reading | section 0 rewritten; gates carry the prediction (section 5) |
| M2 NaN in λ-targets | `torch.where` composition and sentinel test (section 2) |
| M3 empirical process | restated as `o_P(n^{-1/2})` under (a) or (b), Lipschitz bracketing cited, grid (section 4) |
| M4 oracle claim | finite grid, clipped loss, per-node statement, end-to-end heuristic, no-refit reason (section 4) |
| M5 support key | `("joint_initial", "stack")` only; S learners in the learners map (section 4) |
| M6 XS3 blind on KS | hosted on JS; gated only if the pilot shows a shift (section 5) |
| M7 XS2 expectation | on JS, shift toward JI's bias (section 5) |
| M8 KS witness | dropped; KS's role restated (section 5) |
| M9 shared member | claim deleted |
| M10 JS screen, JS0, JSm | added (section 5) |
| M11 seed stream | S-d's own stream (section 5) |
| M12 gate direction | chosen after the pilot with pass probability (section 5) |
| M13 cost basis | timing under runner settings before the brief; projection stated (section 5, 7) |
| m1 to m11 | sections 0, 2, 3, 1, 9 (preset name), 4 (refusals), 8 (tests); m11 needs no change |

## 11. Re-review (rev 2): verdict implement

Opus re-review, 2026-12-02 (`plan-d-review.md`, "Re-review"): every blocker and major resolved, no
new one. Minors, folded in at implementation:

- m-a: state the selection bound as `(1 + 2δ)` times the oracle risk plus `C(δ) log K / n`; note
  that the population log loss is strictly convex in `w` when `N ≠ S` on a set of positive mass,
  so `w*` is unique and condition (a) is the generic case with one consistent candidate.
- m-b: a unit test that the weight minimizes the loss against `Z̃_t`, with a mutation scoring
  against the network's one-step `Z_t` that must change `w` on a law with `N_{t+1} ≠ Q̃_{t+1}`
  (XS3's fallback).
- m-c: the conservative-or-two-sided choice applies to JS only; KS keeps the two-sided band; XS1
  and XS2 are paired-shift gates with sizes declared from the pilot, as in S-c.
- m-d: the no-joint-learner refusal is `MethodConfigurationError` with
  `RefusalReason.INVALID_DECLARATION`, like `_validate_joint_learner`.
- m-e: under `n_networks > 1`, `build_module()` and `__getstate__` cover every member, and a test
  checks that a pickled ensemble round-trips to the same heads.
- m-f: the `N = S` test reads "equal to `N` clipped".
- m-g: one cost basis (CPU-s under `OMP_NUM_THREADS=1`) after the timing step; the docs flag the
  default library's cost inside S.
