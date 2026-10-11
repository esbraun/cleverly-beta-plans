# X25 plan review (rev 1 of the plan)

Reviewer: Opus, high effort. Worktree read at `6a55f038` (`cleverly-tmle-beta-x25`), plus the X20,
X18 and X24 worktrees and plans. One new probe, run single-process:
`_x25_review_survival_probe.py`, log `_x25_review_survival_probe.log`.

## Verdict on the central claim

**"It already works with the refusal off" is right.** Each piece checks out in code.

| piece | evidence |
| --- | --- |
| whole-cluster outer folds | `LTMLE._folds` → `random_partition(..., cluster=data.cluster)` (`estimator.py:2588-2593`). `random_partition` permutes the distinct labels, caps the fold count at J (`resolve_n_folds`, `crossfit.py:1128-1138`) and ends with `check_integrity` (`crossfit.py:1303`). One split serves every target (`estimator.py:2157`) |
| grouped inner learners | mechanism: `cross_fit_companion(..., groups=data.cluster)` (`sequential.py:717, 770`). Outer recursion: `_fit_regimen_crossfit` runs `_fit_node_regression` with `folds=Folds.single`, `fit_rows=outer_train` (`sequential.py:1585-1600`). That calls `cross_fit_predictions(groups=data.cluster)` (`:947`), then `fit_on_rows`, which subsets the codes to the training rows and hands them to `fit_learner` (`_nuisance.py:893-921`) |
| pooled targeting | `_pooled_targeting` takes the stitched out-of-fold fits and solves one score over every follower (`sequential.py:1619-1700`). Nothing in it reads folds or clusters |
| cluster-summed curve | `make_estimate(cluster=)`, `estimate_covariance(cluster=)`, `incidence_total` (`:1071`), `_bands(cluster=)` (`:2471`). The probe hand formula matched to 0.0 on every fit |

Survival and competing risks go through the same `fit_regimen` and `_estimates`. Nothing else in
`longitudinal/` draws folds (`_folds` is the only `random_partition` caller). Weights reach the
status function through the positive-mass count.

**X24 `cv_evaluation` analogue: none is needed** (finding 8).

---

## Findings

### 1. CRITICAL: Study B's failure rule cannot run in this harness

**Evidence.**

- `tests/studies/evidence/properties.py:505-510` raises `ValueError` when any replication failed:
  "a study that lost replications cannot be summarised as though it had not". Reporting studies
  get no exception. `method-benchmarking.md:206-208` says the same: reporting "does not permit
  missing replications".
- X20's 1% rule (`X20-plan.md:523`) counts failed bootstrap draws *inside* one study
  replication. It does not count failed study replications.
- X24 meets this by choosing a zero-failure design before its run (`X24-plan.md:437`).

The plan's own probe predicts about 2% failures at J = 10 with `unequal40`
(`_x25_probe3.log`: 588/600). At 4,000 replications that is about 80 failures, so Study B would
abort.

**Why it fails.** The law causes it. With Rademacher latents and δ = 0.95, all training clusters
can share one sign. Then $p+0.95u\min(p,1-p)$ reaches 0.989 for `always` (0.021 for `never`).
About 80 followers then all carry one outcome. That gives the "has the same outcome"
`LongitudinalError`, or a quasibinomial IRLS divergence (`_x25_probe_failures.log`).

The chance is about $K\cdot 2^{-(\text{training clusters})}$:

| J | estimated failure share |
| ---: | --- |
| 10 | about 1-2%, which matches the probe |
| 12 | about 0.3% |
| 20 | about $10^{-4}$, so about a 10% chance that one of 4,000 fails |

So the risk is not confined to J = 10.

**Required plan change.**

- Delete the "1% / conditional on fitted replications" rule from 3.5.
- Declare a zero-failure design before the declaration commit.

**Decision.** For Study B only, change the latent to $u = s\,v$, with $s$ Rademacher and
$v \sim \mathrm{Uniform}[0.5, 1]$, independent per cluster and per $A_1$ arm. Keep δ = 0.95.

- $E[u] = 0$, so truth exactness is unchanged (3.3 argument).
- A degenerate training fold now needs every training cluster near $v = 1$, about $0.1^{8}$ at
  J = 10.
- $E[u^2] = 0.583$. On a rough design-effect estimate, the iid control moves from 0.55 to about
  0.65 at `equal(40)`. That is still below the 0.80 ceiling.

Before the declaration commit, run a failure-only probe at δ = 0.95 with this latent. Use 2,000
draws per Study B cell. The probe counts exceptions and records no estimates. Also record the
control's design power, as RM36's rule does.

- A cell with any failure in that probe is dropped. Its gap becomes an F28 limit. Decide that now
  and allow no other remedy.
- Study A keeps the Rademacher law at J = 100. Every probe there had zero failures (1,000+ fits
  across three laws). Its controls also need the larger $E[u^2]$ (finding 3).
- State in the law module that the two studies use two declared latents, and why.

### 2. MAJOR: Study A's positive arms are underpowered at R = 2,400

`_clustered_positive_rule` (`property_verdicts.py:1229-1240`) requires the exact 99% coverage
interval to lie inside (0.92, 0.98). It also requires the SE-ratio interval to lie inside
(0.93, 1.07) (`registry.py:57-61`).

The probes give cluster coverage of 0.935 (contrast, `equal(40)`), 0.943, 0.945 and 0.943
(survival, review probe). The table gives the Clopper-Pearson probability that the coverage gate
passes (computed for this review):

| R | true 0.930 | true 0.935 | true 0.940 | true 0.945 |
| ---: | ---: | ---: | ---: | ---: |
| 2,400 | 0.23 | 0.59 | 0.89 | 0.99 |
| 4,000 | 0.42 | 0.86 | 0.99 | 1.00 |
| 6,000 | 0.63 | 0.97 | 1.00 | 1.00 |

There are four positive arms, so at R = 2,400 a gated red is likely even with no defect. The
unequal-size SE ratio of 1.027 also sits near the edge of the R = 2,400 bootstrap band. The
half-width there is about 0.037, so the band needs a point inside (0.967, 1.033).

**Required plan change.** Add a positive-arm design-power rule beside RM36's control rule. Fix R
in the declaration commit.

**Decision.** R = 6,000 for each `clustered_inference` pair. Python fits cost about 0.115 s at
n = 4,000 (review probe, one thread). The extra cost is under 1 CPU-hour. This is sizing before
the run, as X20 did (`2b6a7578`). It does not buy a pass after a result.

### 3. MAJOR: the survival law is gated but was never probed

The plan's 3.3 table has no survival row, but `cluster_robust_survival` / `iid_control_survival`
is a gated pair. The latent sits on $Y_2$ only, among the units at risk. That dilutes the
clustering, so the 0.80 control ceiling was not assured.

Review probe (`_x25_review_survival_probe.log`): J = 100, m = 40, δ = 0.95, 600 draws, five folds,
`ate_regimen[always vs never @ t=2]`.

| statistic | value |
| --- | --- |
| failures | 0 |
| bias / SD | +0.028 |
| cluster SE / SD | 0.990 |
| iid SE / SD | 0.658 |
| coverage, cluster SE | 0.943 |
| coverage, iid SE | 0.813 |

The pair is feasible with the Rademacher latent. A 0.583 $E[u^2]$ latent would push the iid ratio
to about 0.75, too close to 0.80. This is why finding 1 keeps Rademacher for Study A.

**Required plan change.**

- Add this row to the 3.3 table.
- State the redraw rule exactly. Redraw $Y_2$ only where $Y_1 = 0$ and $C_2 = 1$. Keep the
  carried-forward 1 for $Y_1 = 1$ and keep NaN elsewhere.
- State the exactness argument. $F(2) = E[h_1 + (1-h_1)h_2]$ is linear in $h_2$. $L_2$ does not
  read $Y_1$ (`survival_truth` docstring). So $E_u$ returns `survival_truth` exactly.
- Add the law test: survival truths equal `make_longitudinal_survival`'s by identity.

### 4. MAJOR: put the whole-cluster post-condition at the call site, and fix one message

`tests/studies/ltmle_crossfit_properties.py:268-289` already overrides `LTMLE._folds` (a
stratified `make_folds` subclass). A check placed inside `_folds` does not cover an override.

**Required plan change.** Call `check_integrity(folds, cluster=prepared.cluster)` in `fit`,
immediately after `folds = self._folds(prepared)` (`estimator.py:2157`). Leave `_folds` as is. The
D2 and leakage mutations still work: patch `random_partition`, or patch `_folds`.

**Message fix (2.5).** The plan says one cluster gives "fewer than two folds are possible". The
real path first warns "reducing n_folds from 5 to 1: only 1 clusters". It then raises
`ValueError("cluster-respecting cross-fitting needs at least 2 clusters")`
(`crossfit.py:1129-1138`). Pin that text, and expect the warning.

### 5. MAJOR: the remaining refusals are general, but one has no owner

| refusal | cluster-specific? | owner |
| --- | --- | --- |
| `shifts=`, continuous dose | no. Refused for every `LTMLE` (`estimator.py:203-210`) | X12 |
| `incremental=` | no (`:211-215`) | X19 |
| stochastic categorical node | no. The API cannot express it | F1 (X18 c) |
| `q_bounds=None` continuous cross-fit | no | shipped rule |
| `CTMLE` with `id=` | yes | F22 |
| **`msm=` with `n_folds > 1`** | **no** (`estimator.py:2008-2014`, raised at construction for every fit) | **none.** `scope-and-refusals.md:58` has no roadmap link, and the X18 verdict table has no row for it |

X25 is right to keep `msm=` out of scope: it is not a cluster refusal, and no pinned comparator
cross-fits a longitudinal MSM. But under the generous rule it looks like a natural extension.

- A fixed-dimension stack over regimen × horizon cells, with Theorem 3, carries the in-sample
  pooled projection.
- The point-treatment fold MSM already ships (`msm-projections.md:142`).
- The refusal text names an evidence gap, not a theory gap.

**Decision for the orchestrator.** Open a roadmap row for cross-fitted longitudinal MSM
coefficient inference (X25 does not touch it). Or record why it stays refused in the X18 verdict
page. Either way the refusal needs an owner link.

**Required plan change.**

- Add one sentence to 2.7. The cluster handling (split, inner groups, curve, status) is
  target-agnostic, so X12, X19 and F1 inherit it when they ship.
- Make `TestEveryTargetKind` iterate over every estimate name that the result reports, not a
  fixed list. A future target then gets checked by the clustered identity automatically.

### 6. ANSWER: the default behaviour change is acceptable and moves no shipped number

**Proof by construction.** Every `LTMLE` fit with `id=` and `n_folds > 1` raised at
`estimator.py:2553`, before any learner. So no committed artifact, notebook output or doc number
can come from such a fit. Grep of `tests/studies/`:

- no longitudinal subject passes `id=`;
- the only `cluster=` reference is the stratified `_folds` subclass in
  `ltmle_crossfit_properties.py`, which has no cluster.

The notebooks fit in sample explicitly. The X24 and X20 clustered `LTMLE` cells fit in sample.
The new call-site `check_integrity` (finding 4) is a no-op without clusters, so it is
result-neutral for every registered study.

**Required plan change.** Replace 3.7 item 3's "grep, regenerate if found" with this proof. Keep
the grep as a confirmation after the merges.

The PR body and the "Clusters" section state two side effects:

- a plain `fit(id=)` with fewer than 10 clusters now emits `resolve_n_folds`'s `UserWarning`;
- at few clusters, the after-draw support refusals are likelier than in sample (probe: half of
  the fits at J = 4).

The remedy text already names the in-sample fit.

### 7. MINOR: test the inner grouping at the learner boundary

`TestTheInnerFoldsAreGrouped` spies on `cross_fit_companion` / `cross_fit_predictions`. That
proves the argument is passed. It does not prove that a learner receives codes aligned to its
rows. `fit_on_rows` subsets the codes, and `fit_learner` routes them only to a learner whose `fit`
names `groups` (`_fitting.py:122-171`).

**Required plan change.** Use a `SuperLearner` (or a stub whose `fit` takes `groups`). Assert at
its `fit` that `groups` equals `data.cluster[rows]` for the rows it received, at every mechanism
and node fit. Add a mutation in which `fit_on_rows` drops `groups`. The QuasiBinomialGLM subject
never exercises this path.

### 8. ANSWER: X24's cluster-centring fix has no longitudinal analogue here

- `LTMLE` has no fold-evaluated report. `methods.py:503-506` refuses `fold_evaluation`, `repeats`,
  `targeting_scheme` and `split_plan` for a longitudinal design.
- The cross-fitted fit reports one pooled estimate. `_pooled_targeting` solves
  $\sum_i w_i h_t(Z_t-\bar Q^*_t)=0$ over all followers, so the curve is centred at the pooled
  $\hat\psi$.
- `influence_variance` takes `ddof=1` over all J cluster sums.
- Fold-level offsets that remain in $S_c$ are real between-fold variance. No centring removes
  them, and nothing is lost.

The X24 defect needs a per-fold plug-in centred inside a few-cluster fold. That does not exist on
this path. The plan's 2.4 row is right.

**Required plan change.** Add this two-sentence reason to the docs. Add one note: a future
fold-targeted or fold-evaluated `LTMLE` (F21 or X22) must apply X24's centred rule.

### 9. MINOR: the lmtp + ife pairing is feasible at equal sizes, with two checks

The adapter takes `id` and refuses a split cluster (`lmtp_crossfit_adapter.R:121-140`).
`smoke_clustered.R` exercises this only for point treatment. `ife` 0.2.3 uses the variance of
cluster means (`references.md:1376-1381`). At equal m this equals $J\,\mathrm{var}(S_c)/n^2$.
Censoring keeps the row count (NaN cells), so the sizes stay equal.

**Required plan change.** The smoke run must do two things:

1. On one replicate, assert that `ife`'s SE equals the hand cluster-sum formula applied to
   `lmtp`'s own row EIF, to 1e-10. This is an exact identity witness.
2. Run the longitudinal path with `id`, censoring, exact ratios and the realized grouped fold
   column through the adapter. Time the R fits to replace the 2-4 s guess.

### 10. MINOR: the J = 4 drop is accepted, but the reason must change

Accepted. The stated reason ("the cell would measure the failure filter") is true but incomplete.
The binding reason is finding 1: the harness forbids failed replications, and at J = 4 the
failures are structural. Survivors over-cover (t: 0.989), so the shipped $t_2$ interval is not
anti-conservative where it was observed. The page states the unmeasured cross-fitted J = 4-9
range as an F28 limit. It names the in-sample fit, which X24 Study B measures at J = 4, as the
measured path.

### 11. MINOR: gated Study A next to a reporting sibling

`canonical-ltmle-crossfit` publishes `reporting` only because of RM18's declaration
(`canonical_ltmle_crossfit.py:136-142`). The registry default is `gated`. Gating Study A is
consistent with that default. The red-cell policy (stop, look for a defect, otherwise re-declare
`reporting` under F28 before any re-run) matches the project rule.

**Decision.** Keep. Finding 2 removes most of the power risk.

### 12. MINOR: doc and roadmap edits the checklist misses

- `docs/technical-reference/scope-and-refusals.md:69`: the row "`LTMLE` with `id=` above one
  fold". Delete it.
- `longitudinal-tmle.md`:
  - add the two study rows to the evidence table near line 380;
  - change "the ten registered longitudinal TMLE rows" to the new count;
  - lines 127-128 and 284 are already listed.
- X20's licensing-scope sentence (X20 worktree `longitudinal-tmle.md:264`, "fitted in sample,
  cross-fitted or clustered"): name the new `cluster_cross_fit` kind. Also X20's contract row
  "A clustered cross-fitted fit stays refused at fit time" (`X20-plan.md:371`). Wherever it
  landed, rewrite it.
- `_inference_status.py:208`: the "cross-fitted clustered fit reports no confidence interval"
  text. X24 owns it. Confirm that it is gone after the merge.
- `docs/roadmap.md:1345` (F22 table row naming `LTMLE._refuse_cross_fitted_design`). X18 rewrites
  it, and step 13 must catch the result.

### 13. MINOR: seeds, budget, and test details

- **Seeds.** Draw sizes, latent and outcome uniforms from separate child streams of the
  replication seed: `[seed, 7, 0]`, `[seed, 7, 1]` and `[seed, 7, 2]`. Today the probe pulls all
  three from one `default_rng([seed, 7])`, so an `equal` and an `unequal40` cell at one seed get
  unrelated latents by stream position. Use `stream_seed` labels per cell as planned.
- **Budget.** The plan counts 4 × 2,400 for the pairs, but the primary and dynamic pairs share
  fits, so there are three fit sets. After finding 2: about 1,600 + 3 × 6,000 + the band cell
  (2,400 to 9,600). At 0.115-0.19 s per fit that is about 1-1.5 CPU-hours of Python. Study B is
  unchanged at about 0.7 CPU-hours.
- **Leakage witness.** `SiteMean` must implement `predict_proba` for the binary final node and
  `predict` for pseudo-outcome nodes. `site` must be passed in `baseline=`. Name both in the
  test spec.
- **Weighted case.** Confirm that `LongitudinalData` accepts a zero-weight cluster under
  cross-fitting before you pin "39 positive-mass, df 37".
- **J = 3 case.** At J = 3 with `n_folds=3` the training folds hold 2 clusters each. Choose a
  seed that fits, and note it in the test.

### 14. OPTIONAL (not required): a registered fold-unit control

The plan is right that parametric learners cannot see row-level folds (m = 25: 0.843 against
0.842). The roadmap acceptance asks for a mutation control. The fast-tier leakage witness meets
that.

A registered pair would be stronger, with a cluster-memorizing tree plus a cluster-level
covariate, grouped against row folds. It is not required.

**Decision.** Not in this PR.

---

## Section 5 decisions

| item | decision |
| --- | --- |
| R1 | agree. Step 2 re-greps |
| R2 | agree. Study-side law. The 3.3 and finding 1 latents are declared now |
| R3 | agree, with the finding 9 identity witness |
| R4 | replaced by finding 1. Zero-failure design. Failure-only probe before declaration. Any failing cell is dropped to F28 |
| R5 | accept (finding 6). PR body and docs state the warning and the few-cluster failure modes |
| R6 | leave, with no pre-draw per-level cluster count. The after-draw refusal names the remedy, and the longitudinal path has no pre-draw count with or without clusters |
| R7 | out of scope. Pre-existing for the in-sample clustered fit |
| R8 | agree |
| Q1 | two studies |
| Q2 | no bootstrap licence. The kind stays a labelled diagnostic |
| Q3 | not measured. Page limit |
| Q4 | no competing-risk study. The fast-tier identity covers it. Page limit |
| Q5 | add the X20 doc lines of finding 12. Raise the unowned cross-fitted `msm=` refusal to the orchestrator (finding 5) |

## Required plan changes (checklist)

1. 3.5: delete the 1% rule. Add the Study B latent $u=s\,v$ and the pre-declaration failure-only
   probe (2,000 draws per cell). A failing cell is dropped to F28 (finding 1).
2. 3.4: R = 6,000 per `clustered_inference` pair, with a positive-arm design-power table in the
   design test (finding 2).
3. 3.3: add the survival probe row, the exact $Y_2$ redraw rule, and its exactness and law test
   (finding 3).
4. 2.1 and 3.1: put `check_integrity` at the `fit` call site. Correct the one-cluster message and
   warning (finding 4).
5. 2.7 and 3.1: add the target-agnostic sentence. Make `TestEveryTargetKind` iterate every
   reported estimate (finding 5). Escalate the `msm=` owner gap.
6. 3.7: replace the grep with the construction proof (finding 6).
7. 3.1: assert the inner grouping at the learner `fit` boundary, with a mutation (finding 7).
8. 2.4 and docs: the no-analogue reason and the future-fold-targeting note (finding 8).
9. 3.4: the smoke identity witness and R timing (finding 9).
10. 3.5: the J = 4 reason, and the J = 4-9 limit text (finding 10).
11. Step 12: the doc additions of finding 12.
12. 3.3 and 3.1: child seed streams, budget recount, and test details (finding 13).
