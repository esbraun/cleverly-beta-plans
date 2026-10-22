# X82 part J plan: the placebo on a dose whose declared support reads the covariates or the history (rev 2)

- Row: X82 part J (TRACKER row 31). Thread "Placebo on history-dependent supports"
  (cmsg_01SGEzGjUnRawkmyRzYxJfL9LtGSRtUs9VrgviXXB1JLaj), started 2026-10-22 22:41Z.
- Ask: Eric, 2026-10-22 22:39Z to 22:40Z ("why are point placebo checks refused?", then "ask the
  appropriate thread to scope it"). The coordinator's note asks for a plan, not code, assigned to
  X82 unless it clearly does not fit.
- Parent plan: `X82-plan.md` rev 5, sections 4.1 (scope axes), 5.1 (placebo), 5.13, 7, 8.
- Code read: cleverly-tmle main ca880889. The refusal is `_refuse_row_varying_support`
  (`src/cleverly/validation/refute.py:1252-1289`), added by #428 and reworded by #432. The point
  draws are `_permuted_treatment` (`:905-922`) and `_drawn_treatment` (`:4420-4444`). The
  longitudinal kernel is `src/cleverly/validation/_markov_placebo.py`. The support is
  `cleverly.interventions.policy.Support` (`policy.py:510-575`); the fits check it with
  `check_observed_support` (`policy.py:2676-2710`) and `check_continuous_policy`
  (`policy.py:2273`).
- Plan check: `reviews/x82/J/j1.py`, output `reviews/x82/J/j1.out`.
- Branch: `claude/project-thread-y7ra5x` (plans only until the code part starts).

## Rev 2: review remediated (2026-10-22)

`X82-J-plan-review.md` (Opus medium): APPROVE WITH CHANGES. Every finding is adopted.

| id | change | section |
| --- | --- | --- |
| B1 | a vector treatment maps its continuous components in column order, each band read on the receiving row's covariates, the donor's categorical components and the placebo doses already mapped; witness with a component-2 band that reads component 1, mutation control maps on the observed component 1 | 3.1, 6 |
| B2 | the point draw is per row (the code never draws per cluster); the cluster intersection rule is longitudinal only, evaluated on the placebo frames `H'_t`; an empty intersection on any draw is refused before any refit, naming the cluster and node | 3.1, 3.2, 3.3, 6 |
| M1 | the false positivity sentence is replaced. The positions kernel draws the donor uniformly among the `k = 5` nearest previous positions, so the placebo transition has a spread and a density ratio can exist; the constant-band kernel is unchanged | 3.2 |
| M2 | the pre-refit check runs the refit's whole preflight on each placebo data set (point `preflight_point_policies`; longitudinal regimen preflight on `H'_t`), plus a deterministic check of every row at the pooled extreme positions | 3.3 |
| M3 | existing point rows cover `{"permute"}`, longitudinal rows `{"markov"}`; `draw` stays descriptive. SP and SL record the draw through a study-level constant, declared result-neutral; no artifact is hand-edited | 5 |
| M4 | the PJ1 design test computes the declared classifier's population fit on the placebo law before the declaration commit; `ratio="density"` stays descriptive | 5 |
| M5 | out-of-band atoms and mixed-finite bands stay refused as gaps, with the true reason: a draw stratified by a function of `W` is exact but is not implemented | 3.1, 10 |
| M6 | the zero-width control now asserts the no-new-atom property | 6 |
| m1 to m8 | placebo-history zero-width, inverted and non-finite bands; donors with no position; held continuous nodes refused with a callable band; a row-equivariance guard on callable bounds; citations; "least dependence" reworded; the SJ pass probability (0.976); LJ1 learners, width term and single-thread timing; witness data that carry their controls; the observed-`A_1` contrast enumerated | 3, 4, 5, 6 |

## 0. Summary

| item | decision |
| --- | --- |
| the placebo draw | permute each dose's **position within its own band**, `u = (A - L(h)) / (U(h) - L(h))`, then map it into the receiving unit's band, `A' = L(h') + u' (U(h') - L(h'))`. `draw` resamples `u` i.i.d.; the longitudinal kernel runs on `u` |
| validity | exact null for every policy contrast, point and longitudinal (section 3). Every placebo dose lies inside its unit's band by construction |
| rejected | the within-band restricted permutation (it leaks the observed dose when bands are narrow, section 2), clipping, a draw from a fitted `g(a | h)`, and keeping the refusal |
| what stays refused | gaps: an atom outside some unit's band, a band finite on a side for some rows only, a held continuous node with a callable band. Exact refusals: a policy that fails the fit's preflight on a placebo draw, an empty cluster band on a placebo history, a callable that is not row-wise. Mixed vector nodes are unchanged |
| verdicts | the reading ships descriptive (L1, exact null), like every MTP placebo today (parent 8.8). One short follow-up study, SJ, with two cells (one point, one longitudinal), turns the verdict on inside its scope |
| owner | X82 part J (code) and SJ (study). Opus medium implements J, because the edge cases are statistical. A Sonnet runner runs SJ. X86 item (i) then adds the placebo to the pricing notebook |
| cost | J: one code PR. SJ: about 3 to 4 CPU-hours (estimate; the declaration smoke measures it) |

## 1. The problem

`refute(..., tests=("placebo", ...))` refuses up front when any declared support bound of the
treatment is a function (`Support(lower, upper)` with a callable bound). Two families reach it:

| family | declaration | example |
| --- | --- | --- |
| point MTP and continuous-dose fits | `treatment_support=Support(0.0, lambda h: 6.0 + 2.0 * h["W2"])` (the band reads the covariates) | the `Support` docstring example |
| longitudinal MTP fits | `continuous_treatment=` with a per-node band that reads the policy frame (`[W, L_1..L_t, A_1..A_{t-1}]`, `longitudinal/data.py:3056`) | the pricing notebook: `[4 + 2 e_t, 8 + 2 e_t]`, `e_t` the month-`t` engagement |

The refusal exists because both draws ignore the receiving unit's covariates. A permuted dose
from a unit with a high band lands on a unit with a low band. The refit then stops on the
declared-support check partway through the replicates (the pre-#428 crash).

j1 measures the share of plainly permuted doses that leave their band on a simple law (`W ~ U(0,1)`,
band `[2W, 2W + h]`, doses in `[0, 2 + h]`): 0.297 at `h = 2`, 0.768 at `h = 0.5` and 0.949 at
`h = 0.1`. So even a wide band loses a large share.

## 2. Options

The placebo null needs one property: the placebo dose of each unit depends on the data only
through that unit's non-treatment variables and through a draw that is independent of every
non-treatment variable (parent 5.1.1 and 5.1.2). It must also keep every dose inside its band, so
that the refit meets the same declaration as the original fit.

| option | construction | exact null | keeps the band | why chosen or rejected |
| --- | --- | --- | --- | --- |
| **A. band rank (chosen)** | permute (or draw, or kernel-draw) the within-band position `u`, then map it into the receiving unit's band | yes: `A'` is a function of the unit's own band and of `u'`, and `u'` is a permutation of the whole column | yes, by construction | reduces to today's draw when the band is constant. Keeps the continuous law (no new atoms). Keeps the rank marginal and, longitudinally, the rank persistence |
| B. restricted permutation | a uniform permutation among the permutations that keep every dose inside its new unit's band | no. A unit with a narrow band can receive only doses of units with nearly the same covariates, often its own. Its own dose carries its outcome information, so the leak is of order `1 / (feasible donors)`, not `1 / n` | yes | j1b, narrow band (`h = 0.1`): 9.3% of units keep their own dose (band rank: 0.2%), and the placebo position correlates 0.177 with the observed one (band rank: 0.001). The placebo slope departs from 0 by 2.5 to 2.8 Monte Carlo SE in j1 and j1b, with a sign that depends on the chain length; the band-rank slope stays within 1.4 SE of 0. Sampling it uniformly also needs a Markov chain whose mixing has no bound here |
| C. clip | permute, then clip each dose to its band | yes (a function of the band and the permuted dose) | yes | it creates point masses at the band edges. A continuous MTP refit then refuses an undeclared atom (`_refuse_undeclared_atoms`), or the density ratio is undefined there |
| D. draw from a fitted `g(a | h)` | draw each dose from the fit's own treatment model | no: the fitted model reads every unit's dose, and a misspecified model leaks the original treatment's link with the covariates | only if `g` is correct; a classifier-ratio fit has no density to draw from |
| E. keep the refusal | - | - | - | the placebo is the cheapest check that finds a leaked treatment column or a misdefined estimand. MTP fits with a band are the fits most likely to carry such a fault, because their policy reads the band |

## 3. Construction and proof

### 3.1 Point treatment

Let `L_i`, `U_i` be the declared bounds of row `i` (`Support.bounds` on the same lazy covariate
frame that `check_observed_support` reads, `policy.py:2993-3000`). On the rows that record a dose:

1. `u_i = (A_i - L_i) / (U_i - L_i)` for each row with `L_i < U_i`. The original fit has already
   checked `L_i <= A_i <= U_i`, so `u_i` lies in `[0, 1]`.
2. `permute`: `u'` is a uniform permutation of the `u` column. `draw`: `u'` is i.i.d. from the
   empirical law of `u`.
3. `A'_i = L_i + u'_i (U_i - L_i)`. A row with `L_i = U_i` takes `A'_i = L_i`, and its own `u` does
   not enter the pool. The other rows keep the existing pool rule (rows with an unrecorded dose
   keep `NaN`).

**Edge cases.**

| case | rule | reason |
| --- | --- | --- |
| every bound is a constant | the existing draw, bit for bit (no transform) | no fit that runs today changes. A witness checks the draws equal main's |
| one side infinite on every row, the other finite and callable | the offset form: `A' = L_i + (A_{pi(i)} - L_{pi(i)})` (or from `U`) | the position is an offset from the finite bound; the same proof applies |
| a row where a bound is infinite and another row where it is finite | refuse, `IMPLEMENTATION_GAP`, roadmap `X82`: "not implemented: a draw stratified by the bound pattern is exact but changes the dose law by row" | a permutation within strata that are functions of `W` keeps the null (the proof needs `u' ⊥ (Delta, Y) | W`, not `u' ⊥ W`), so a valid draw exists; J does not ship it |
| declared atoms | each row carries a type (atom `k`, or continuous) and `u`. The pair is permuted. An atom keeps its value; a continuous position maps into the band | an atom is a point mass of the dose law and must stay one |
| an atom outside some recording row's band | refuse, `IMPLEMENTATION_GAP`, `X82`, naming the atom and the first such row: "not implemented: a draw stratified by which atoms each band holds is exact but changes the atom share by row" | as above: valid, not shipped |
| a vector treatment | the component block (categorical components and positions) permutes jointly, as today. Then the continuous components map **in column order**: component `j`'s band is evaluated on the receiving row's covariates, the donor's categorical components and the placebo doses of components `< j` (the chain-rule frame, `_component_frame`, `policy.py:2561`; `check_component_supports`, `:3453`) | the refit reads that same frame, so each dose lies in the band the refit checks |
| clusters | the point draw is per row, as today (`_permuted_treatment` and `_drawn_treatment` never read `data.cluster`; parent 5.1.1 says otherwise, and the code holds). The cluster rule is longitudinal only (3.2) | - |
| a declared known treatment mechanism | no new case: a known mechanism on a continuous dose is refused at fit time (point: `data/known_mechanism.py:71`; longitudinal: `_markov_placebo.py:376`, `known_node_mechanisms`) | - |
| a callable bound that is not a row-wise function of the frame (for example a closure over the observed dose) | refuse before any refit: evaluate the callable on a row-permuted frame and require the permuted bounds. A function of a whole covariate column (a rank) passes if it is equivariant | the proofs need the band to be a function of the row's frame; a closure over `A` leaks the treatment into the placebo |

**Proof of the exact null (point).** The proof needs `u' ⊥ (Delta, Y) | W`; it does not need `u' ⊥ W`. Pool the placebo data sets over all `n!` permutations
(`permute`) or over the draw law (`draw`). In the pooled law, `(W_i, Delta_i, Y_i)` is paired with
`u'_i`, and `u'_i` has the empirical law of `u` independently of `(W_i, Delta_i, Y_i)`. The dose
`A'_i = L(W_i) + u'_i (U(W_i) - L(W_i))` is a function of `(W_i, u'_i)`. So
`E[Y | A', W] = E[Y | W]` in the pooled law, and the steps of parent 5.1.1 ("Target") apply
unchanged: every identified counterfactual mean of every policy equals `E[E[Y | W]]`, and every
policy contrast is exactly null. With atoms, the type joins `u'` in the same independent pair. ∎

The draw keeps each unit's own dose in the pool with probability `1 / n`, as today's
permutation does. That is the same leak as today's placebo, and the pooled law above already
accounts for it.

### 3.2 Longitudinal treatment

The kernel of parent 5.1.2 runs on positions at each node whose band is callable:

1. At each such node, `u_t = (A_t - L_t(H_t)) / (U_t(H_t) - L_t(H_t))` on the at-risk rows, with
   `H_t` the observed policy frame.
2. Fit the kernel on the position columns instead of the dose columns at those nodes: node 1 draws
   i.i.d. from the at-risk `u_1`; a later node takes the node-`t` position of the donor whose
   node-`(t-1)` position (or code, or constant-band dose) is nearest the drawn one, with the
   existing tie rule.
3. Draw each unit's position trajectory from the kernel, independently of the panel.
4. Map sequentially: at node `t`, build the **placebo** policy frame `H'_t` (the observed `W`,
   `L_1..L_t`, and the placebo `A'_1..A'_{t-1}`), then `A'_t = L_t(H'_t) + u'_t (U_t(H'_t) -
   L_t(H'_t))`. The refit evaluates the band on that same frame, so every placebo dose lies in the
   band the refit checks.
5. Mask by the observed at-risk pattern, as today.

**Details (review B2, M1, m1).**

| case | rule |
| --- | --- |
| the donor draw on positions | the donor is drawn uniformly among the `k = 5` at-risk units whose node-`(t-1)` position (or code, or constant-band dose) is nearest the drawn one, ties broken by the existing rule. It reads no non-treatment variable, so the proof is unchanged. The constant-band kernel keeps today's single nearest donor, bit for bit |
| a donor with no defined position at `t-1` or `t` (zero width, not at risk) | not a donor |
| zero width | decided on `H'_t`: a unit with `L_t(H'_t) = U_t(H'_t)` takes that dose. Positions are drawn for every unit at risk, so a band that is zero-width on one history and not on the other needs no special case |
| an inverted, infinite or `NaN` band on a placebo history the data never recorded | refused in the 3.3 pre-check, naming the node and the first row |
| a cluster-constant dose | the cluster's band at node `t` is `[max L_t(H'_t), min U_t(H'_t)]` over its rows, on the placebo frames. The position is mapped in that band, so the dose stays constant within the cluster. The observed dose lies in the observed intersection, but on a placebo history (a band reading `A_{t-1}`) the intersection can be empty: refused in the 3.3 pre-check, naming the cluster and the node |
| a held continuous node (`longitudinal/data.py:964-966` copies node 1's support to every node) with a callable band | refuse, `IMPLEMENTATION_GAP`, `X82`: the copied dose can leave a later band that reads `L_t` |

**Proof of the exact null (longitudinal).** Write `O⁻` for the non-treatment variables, as in
parent 5.1.2. Given the data, the drawn position trajectory `ū'` is independent of `O⁻`. The
placebo dose `A'_t` is a function of `(h⁻_t, ā'_{t-1}, u'_t)`, so by induction `ā'_t` is a
function of `(h⁻_t, ū'_t)`. Then given `h⁻_t`, `ā'_t` is a function of `ū'_t` only, and `ū'_t` is
independent of `O⁻`. So step 2 of the parent proof holds:
`E[Q_{t+1} | h⁻_t, ā'_t, at risk, uncensored] = E[Q_{t+1} | h⁻_t, at risk, uncensored]` for every
`Q_{t+1}` that is a function of `O⁻`. Steps 1, 3 and 4 are unchanged. Every policy has the value
`E[Q_1(W)]`, and every policy contrast is exactly 0 (1 for ratios). ∎

The parent proof has the placebo dose independent of `O⁻`. Here it depends on `h⁻_t`, which is
allowed because the regressions condition on `h⁻_t`. The proof needs the band to read only the
policy frame, which holds by the frame's definition (`longitudinal/data.py:3056-3075`: it never
holds `A_t`, a censoring indicator, the outcome or a later column).

**Identification on the placebo law (review M1).** The null holds through the treatment-free
sequential regressions: each `Q_t` is free of `a'_t`, so any policy integrates it to `E[Q_1]`.
It does not need a density ratio. Today's single-nearest-donor kernel makes the node-`t` dose
nearly a point mass given the history, so the population ratio of an MTP is undefined there and
the refit's targeting step extrapolates. The constant-dose placebo shipped today has the same
property. J's positions kernel draws among the `k = 5` nearest donors, which gives the transition
a spread. LJ1 measures the size that results. Step 4 makes the band read the placebo history, so a
band that reads `A_{t-1}` stays consistent.

### 3.3 The preflight, before any refit (review M2)

A policy can map every **observed** dose inside the band and still leave the band at another
in-band dose (an uncapped shift on a unit whose observed dose sat low in its band). Placebo doses
also take new values, so a piece boundary that reads the frame, a tie, or (under `draw`) a rare
atom dropped from the sample can fail a check that the original fit passed. J draws all `R`
placebo data sets first and runs the refit's **whole** preflight on each: point
`preflight_point_policies` (`policy.py:2944-3021`: R-a2, the undeclared atom R-b4, R-b2, then
`check_continuous_policy` with partition, monotonicity, collapse, tie and atom-image checks), and
the longitudinal regimen preflight on `H'_t`. The support check is an assertion there: it holds
by construction. A failure on any draw refuses before any refit, with the underlying refusal and
its `RefusalReason`, prefixed "on placebo draw r". The draw outcome depends on the seed, so J also
checks every row at its band's two pooled extreme positions (`min u`, `max u`), which makes the
check deterministic for monotone policies. A stochastic policy with a known density is not
support-checked by `check_continuous_policy` (`policy.py:2346`); its support stays the original
fit's responsibility, as today. The Assumption 1 case (R-a1) reads:

> the policy assigns a dose outside the declared support at a dose inside it, on a placebo draw.
> Assumption 1 of Díaz, Williams, Hoffman and Schenck (2023) asks for a policy that maps the
> whole declared support into it. Cap the policy at the band, for example as the pricing notebook
> does.

This refusal is exact, not a gap: on that draw the target is not identified. The pricing
notebook's policies cap at the band (`price < U / 1.12` before the 12% rise), so they pass.

## 4. Size, power and what a rejection shows

**What changes against today's placebo.** With a constant support, the placebo dose is
independent of the covariates. With a band, it depends on them through the band's location and
width. The band rank keeps the observed position law and, longitudinally, its persistence. It is
not the least dependence possible: when the bands share an interval, a draw on that interval is
independent of `W`, but it discards the rest of each band. The dependence has two consequences:

| consequence | effect | where it is measured |
| --- | --- | --- |
| the treatment model must follow the band on the placebo law | a treatment model that cannot represent `g'(a | h)`, the band's location-scale family of the position law, is misspecified on the placebo law even when it was adequate on the original law | the SJ size cells |
| an outcome model misspecified in the covariates acquires a dose slope on the placebo law, because the dose now correlates with the covariates through the band | the targeting step corrects it only when the treatment model is adequate (double robustness), so a both-wrong fit can reject | the SJ size cells, and j1's band-rank column (OLS with no treatment model, linear band: no slope, as the band is linear in a modeled covariate) |

**Reading.** The placebo report on a banded fit adds one sentence: "The placebo dose keeps each
unit's declared band. It moves each dose's position within its band, so the placebo dose depends
on the covariates through the band. A rejection can also show a treatment model that cannot
follow the band." The rest of parent 5.1.3 (t rule, `R = 20`, degenerate cases) is unchanged.

**Power.** The stale-row mutation of parent 8.2 carries over: a declared share `q` of rows keeps
its own dose. SJ sizes `q` in its design test for a conditional shift of at least 0.850
permutation SD (per-trial power 0.95 at `R = 20`, parent Rev 5), from the declared law, the
efficiency SD and `n` (AGENT-BRIEF "Power-cell sizing").

## 5. Evidence ladder and calibration

**Without SJ.** The banded placebo runs and prints descriptive (L1: the null is exact, the size of
the t rule on this draw is not measured). This matches every MTP placebo today: no SP or SL cell
covers an MTP fit (parent 8.8).

**A new scope axis.** The draw moves size, so `CalibrationScope` gains `placebo_draws`, a
frozenset of `{"permute", "draw", "markov", "band_permute", "band_draw", "band_markov"}`, and
`FitConfiguration` records the draw from the refute call. Existing point rows cover
`{"permute"}` and longitudinal rows `{"markov"}`, because SP and SL ran only those; `draw` stays
descriptive (review M3). The SP and SL studies record their draw through a study-level constant
in each study's module, which the containment test reads; the edit is declared result-neutral in
`tests/canonical/provenance-revisions.md`, and no recorded artifact is edited. The
treatment-kind and estimand-kind axes already keep SP and SL rows off banded MTP fits; the axis
is still needed to separate SJ rows from constant-band MTP fits and from `band_draw`. The
scope-containment test of parent 4.1 item 7 checks the axis, with a mutation control: a copy of
an SP row widened to `band_permute` fails it.

**SJ, one short follow-up study (two cells).** Declared, design-reviewed (Opus medium) and run by
a Sonnet runner, under the parent 7.2 rules.

| cell | fit | law | band | readings | `n` |
| --- | --- | --- | --- | --- | --- |
| PJ1 | point TMLE, MTP shift capped at the band, GLM outcome, classifier ratio with a quadratic logistic treatment model (`ratio="density"` is not covered and stays descriptive) | continuous dose, Gaussian outcome, confounded | `[L(W), U(W)]` with location **and** width reading `W` (so the scale part of the map is exercised) | placebo `t` (size and power) | 2,000 |
| LJ1 | LTMLE, `T = 3`, MTP policies capped at the band; GLM outcome and pseudo-outcome regressions and the quadratic-logistic classifier ratio, named in the declaration with their fingerprints | the pricing law shape: binary end-of-study outcome, the band reading `L_t` and `A_{t-1}` | location `a + b e_t + c A_{t-1}` and width `w_0 + w_1 e_t`, each with a nonzero coefficient (reads the placebo history, section 3.2 step 4) | placebo `t` (size and power) | 2,000 |

Each cell: 200 size trials and 50 power trials, `R = 20` refits per trial (parent 8.2). The
design test checks, before the declaration commit: the bands make the plain permutation leave the
band on a large share of rows (so the cell exercises the new draw), the kernel positions differ
from the dose space (LJ1), and the power cell's computed shift reaches 0.850 permutation SD. It
also computes, on a large Monte Carlo sample of each placebo law, the population fit of the
declared classifier ratio and reports its misspecification before the declaration commit
(review M4); a law on which the declared classifier is badly misspecified is changed before
the commit, not after a red cell. Pass probability: two size readings at true size 0.05 pass
together with probability `0.9879^2 ≈ 0.976`; each power reading passes with probability about
1.000 at per-trial power 0.95. In LJ1's power cell a stale unit keeps its whole observed
trajectory.

**Cost (estimate).** PJ1: about 5,200 fits at about 0.5 s, under 1 CPU-hour. LJ1: about 5,200
three-node refits at 1 to 2 s at `n = 2,000` (the notebook's 30 refits at `n = 10,000` took about 2
minutes, possibly wall time on several threads), about 2 to 3 CPU-hours. The declaration smoke
measures both on one thread before the runner starts.

**Not in SJ.** A constant-band MTP placebo cell. It stays descriptive under parent 8.8, as today.
One cell costs under 1 CPU-hour if Eric asks for it.

## 6. Tests (fast suite)

| check | witness | mutation control |
| --- | --- | --- |
| exact null, point | on an enumerated law (`n = 6`, two covariate values, a band whose location and width read `W`), the pooled placebo law over all permutations has `E[Y | A', W] = E[Y | W]` exactly, and the MTP plug-in contrast with the pooled law's own regression is exactly 0 | the restricted permutation (option B) on the same law gives a computed nonzero contrast; a draw that reads `Y` to pick `u'` gives another |
| exact null, longitudinal | the parent `b1` enumeration, extended: a two-node panel with censoring, a node-2 band reading `L_2` and `A_1`; every regimen's value is equal, contrast exactly 0 | mapping node 2 with the **observed** `A_1` instead of the placebo `A'_1` puts doses outside the refit's band (the support assertion fails), and its enumerated contrast is nonzero, because the observed `A_1` correlates with `Y` |
| doses stay in the band | every placebo dose of every replicate lies in its row's band (point, longitudinal), on a vector whose component-2 band reads component 1 with a nonzero coefficient, and on a longitudinal cluster whose rows have bands with nonzero spread (the dose stays constant within the cluster) | today's history-free donor draw on the same data leaves the band (the #428 reason); mapping component 2 on the observed component 1 fails the refit's component check; a per-row map in a cluster breaks the constancy; an empty cluster band on a placebo history is refused before any refit |
| no change for constant bands | on a constant-support fit, the drawn columns equal main's for the same seed, bit for bit; the test data contain a row where the affine round trip changes a bit | applying the transform on a constant band changes that row's last bit, in the same test |
| atoms | atoms keep their exact values and their pooled share | an atom outside one row's band is refused, naming the atom and the row |
| one-sided and mixed bounds | the offset form keeps every dose above its finite bound; a mixed-finite band is refused | - |
| zero-width rows | the dose equals the bound; the row's position is not in the pool; the zero-width row stays in the exact-null witness law; no row of positive width receives `A' = L` with positive pooled share | putting a zero-width row's position (defined as 0) in the pool gives rows of positive width a pooled share above 0 at `A' = L`, an edge atom, which the preflight's undeclared-atom check refuses |
| preflight up front | an uncapped shift that passes on the observed doses but leaves the band on a draw is refused before any refit (the refit counter stays 0), and the extreme-position check refuses it on every seed; a piece boundary that a placebo dose ties is refused the same way | the capped shift runs |
| row-wise callable guard | an equivariant band (including a rank of a covariate) passes | a closure over the observed dose is refused |
| inverted or non-finite placebo band | refused in the preflight, naming node and row | - |
| reading | a banded fit's placebo prints the band sentence and stays descriptive with the registry empty | the scope-axis mutation of section 5 |
| refusal removed | `_refuse_row_varying_support` is gone; its tests in `test_mtp_declared_support.py` and `test_longitudinal_refutation.py` become run tests | - |

## 7. Docs

- `refute` docstring and the placebo section of the refutation guide: one table row for the banded
  draw, its exact-null condition and the extra reading sentence.
- `docs/roadmap.md` X82 table: add part J and follow-up SJ.
- The pricing notebook (X86 item (i)) says today that `refute` refuses the placebo. After J merges,
  X86 (i) gets a follow-up (call it (i2)): add `placebo` to the Step 11 tests, descriptive until SJ
  lands, and replace the "does not run" table row. Its run time grows by one more test at
  `n_replicates=10` (about 40 s).
- Prose ledger and `nox -s docs` as CLAUDE.md requires.

## 8. Parts, order and cost

| PR | content | after | model | blocks |
| --- | --- | --- | --- | --- |
| J | sections 3, 4 (reading), 5 (axis), 6, 7 | none (Part A, C merged) | Opus medium implements; Opus medium reviews | nothing |
| SJ | declaration, design test, run, registry rows | J merged | Opus medium writes the declaration and design review; a Sonnet runner runs it | nothing |
| X86 (i2) | the pricing notebook adds the placebo | J merged (SJ only changes its rung) | Sonnet medium, Opus medium review | nothing |

J is part of X82, so it blocks the beta with the rest of the row (Eric, 2026-10-21 23:42Z). It
does not hold up any other part.

## 9. Plan check j1

`reviews/x82/J/j1.py`: OLS slope of `Y` on `(1, A', W, W^2)` with a true dose slope of 1 and a
misspecified covariate part, `n = 400`, 100 data sets, 10 placebo draws each. Output in
`reviews/x82/J/j1.out`. This is plan evidence, not registry evidence. The restricted permutation
uses a swap chain started from the observed assignment (10 proposals per unit), which is how a
practical implementation would sample it.

| `h` | band-rank slope (MC SE) | restricted slope (MC SE) | plain permutation out-of-band share |
| --- | --- | --- | --- |
| 2.0 | +0.001 (0.004) | -0.018 (0.004) | 0.297 |
| 0.5 | +0.006 (0.014) | +0.007 (0.018) | 0.768 |
| 0.1 | +0.100 (0.073) | +0.394 (0.159) | 0.949 |

`reviews/x82/J/j1b.py` repeats `h = 0.1` with 200 data sets and a chain five times longer (50
proposals per unit), and measures the mechanism directly (`j1b.out`):

| placebo | slope (MC SE) | share of units that keep their own dose | correlation of placebo and observed position |
| --- | --- | --- | --- |
| band rank | +0.018 (0.057) | 0.002 | +0.001 |
| restricted | -0.169 (0.060) | 0.093 | +0.177 |

The slope of the restricted permutation is noisy and its sign moves with the chain length. The
own-dose share and the position correlation show the leak without that noise. The restricted
draw also departs from 0 at `h = 2` (-0.018, 4.5 SE), where most swaps are feasible; a chain of
10 proposals per unit may not mix there, which is a second defect of option B, not a defect of
the band rank.

## 10. Questions for the review

1. Is the location-scale map the right position variable, or should the position be the empirical
   conditional rank? (Section 2 prefers the declared band because it is known; a conditional rank
   needs a fitted model and loses the exact null.)
2. Is refusing a mixed-finite band and an out-of-band atom right, or does a valid draw exist for
   them? (Review answer, adopted: a stratified draw is valid; J refuses both as gaps.)
3. Does the cluster-intersection rule keep the exact null when the cluster's rows have different
   covariates? (Review answer: yes, it is a function of the cluster's frames; the empty case on a
   placebo history is refused, 3.2.)
4. Is one point and one longitudinal cell enough scope for SJ, given the new axis?
