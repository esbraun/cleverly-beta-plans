# RM43 verdict review: groups A, B and E

Reviewer: adversarial statistical reviewer (Opus), 2026-10-14. Scope: `A-simulated-confounding.md`
(F8, F9, F10, F11, F12, F13, F15, F23), `B-sensitivity-bounds.md` (F25, F26, F16) and
`E-estimands-compositions.md` (F3, F6, F17, F27). Repo: cleverly-tmle `main` at `bb7a0ce`,
read-only. Rule applied: `docs/roadmap.md` "Eligibility" (three routes, natural-extension
conditions, standard-step table, failing examples, readiness labels) and
`docs/architecture-invariants.md#theory-and-comparators`.

## What I checked first-hand

| item | how | result |
| --- | --- | --- |
| F25 per-arm product bound and its inversion | own derivation, then an independent numerical check (scratchpad `cde_check.py`): 200,000 random finite laws, binary $A$ and $Z$, $U$ with 2 to 4 levels confounding $A$, $Z$ and $Y$ | the product $B_1B_0$ held on every law (max bias/bound 0.99999999). A single bounding factor at the largest of the four parameters failed (max ratio 1.39 in my sampling; B reports 3.05). $\{e^2/(2e-1)\}^2 = RR$ at $e = E(\sqrt{RR})$ confirmed at RR 1.5, 2, 4 |
| Ding and VanderWeele (2016), arXiv:1507.03984 | WebFetch | Proposition A.2 (eAppendix 2.2), Lemma A.2 ("h(x, y) = (xy)/(x+y-1) is increasing in both x and y"), the $RR_{EU}$, $RR_{UD}$, $BF_U$ definitions and "could be applied comparing any two levels of E" all as quoted by B |
| Smith, Mathur and VanderWeele, arXiv:2005.02908v1 (only version) | WebFetch | Result 1: "If $Y_a \perp A \mid C, U_c$ and $Y \perp S \mid A, C, U_s$", $RR^{obs}/RR^{true} \le BF_m \times BF_s \times BF_c$. **$BF_s = g(RR_{U_sY\mid A=1}, RR_{SU_s\mid A=1}) \times g(RR_{U_sY\mid A=0}, RR_{SU_s\mid A=0})$, a per-arm product.** Equal-parameter rule as quoted by B |
| VanderWeele (2010), PMC4231822 | WebFetch | **not verified**: PMC returned a reCAPTCHA page; Europe PMC refused. Step 1 of F25 rests on my own derivation instead (it is an identity, see the F25 row) |
| Young et al. (2020), arXiv:1806.06136v3 | WebFetch | Section 5 "For these estimands, Dk+1 is a censoring event because ..."; Eq. (20) exchangeability for $(C_{k+1}, D_{k+1})$ jointly; Eq. (23); Section 8.1 "follow from previous work by treating competing events like loss to follow-up"; Section 5 order $(C_{k+1}, D_{k+1}, Y_{k+1})$. All as E quotes |
| Stensrud et al., arXiv:2004.14824 | WebFetch, **v2 (5 May 2020) full text** | E read the abstract only. Section 7.2, Eq. (19) identifies separable effects with time-varying $L_k$ split as $(L_{A_Y,k}, L_{A_D,k})$: outcome hazards and $L_{A_Y}$ factors at $a_Y$, competing-event and $L_{A_D}$ factors at $a_D$, $L_{A_Y,j}$ conditioned on $L_{A_D,j}$. Conditions: exchangeability (11), consistency (12), positivity (13)-(14), dismissible components (15)-(18). Estimators: weighted, bootstrap intervals (Section 10); efficient-influence-function estimators named as future work (Section 11). No defect recorded |
| Wang et al., arXiv:2304.04904v1 | WebFetch (abstract page) | exists, only v1; abstract names "competing risks" and survival outcomes |
| Tan, arXiv:2308.15725 | WebFetch (abstract page) | only v1, as B says |
| Hubbard, Kherad-Pajouh and van der Laan (2016), DOI 10.1515/ijb-2015-0013 | WebFetch publisher HTML (OCR-garbled) | Theorem 1: the split-specific influence curve converges to a limit $IC_\upsilon(P_0)$ "that can still be indexed by the split"; $\psi_{n,0}$ averages over the $V$ splits of one partition; **no averaging over repeated random partitions** |
| Fava, arXiv:2610.02944 | WebFetch (abstract page) | exists, v1 only, 2 Oct 2026; abstract matches E's reading (cross-fold correlation term) |
| DoWhy pin `2116d5c`, `add_unobserved_common_cause.py` | WebFetch raw GitHub | content as A states. `_infer_default_kappa_t` fits `LogisticRegression()` (default L2) once and zeros a standardized column without refit. My tool's hand count puts the lines 2 lower than A's (344 vs 346, 368 vs 370); not decisive, recheck with a numbered copy before the page cites lines |
| `treatSens` `R/genU_contY.R` | WebFetch raw GitHub | group collapse (`tapply`, ~38-39), per-group `rnorm` (~68), expansion by group indicator (~79-84), individual-level `rmvnorm` (~66). As A states |
| code facts | `sed`/`grep` on the repo | every refusal text and `file:line` I sampled in A, B and E matches (simulated-confounding constants `:123-160`, rules `:163-231`; `_calibration_refusal :914-944`; `bounds.py:223-227`; `evalue.py:102-107, 361-377`; `omitted_variable.py:176, 227-236, 760-787`; `_nuisance.py:1291-1295`; `tmle.py:974-1017, 2822-2829`; `learned.py:83-95, 405-427, 468-478`; `composite.py:426-430`; `base.py:574-580`; `drtmle.py:741-752`). `_MISSING_TREATMENT_REFUSAL` is pinned by no test (confirmed: absent from `_REFUSAL_WITNESSES`, `test_simulated_confounding.py:2280-2287`). Two characterizations are wrong: E row F27-11b and F27-11c (findings BLOCKER-1, MEDIUM-3) |

## Verdict table

| row | sub-claim | dossier verdict | classification | reason |
| --- | --- | --- | --- | --- |
| F8 | a: pairwise swap $a \leftrightarrow b$ in the latent tail | move: natural extension | AGREE | definitional; symmetric swap is label-invariant by construction; $g'_a = (1-s)g_a + s g_b$ is correct because $U$ is independent of the data; no response indicator or intermediate. The step-table mapping is decorative (LOW-1). The old contract sentence "a pairwise label swap ... would be a new scientific construction" predates the rule and records no objection |
| F8 | b: declared $K \times K$ transition | move: natural extension | AGREE-WITH-CHANGE | well defined, but the row's missing item is "the law **and its interpretation**", and B gives none beyond Hu et al. Remark 2. State the reading (per-pair transition rates in and out of the assessed contrast) or drop F8b from the row; test equivariance, not invariance (LOW-2) |
| F9 | a: cluster-level latent | move: established method | AGREE-WITH-CHANGE | the move holds, but as a **natural extension**, not "established method" or "published support": `treatSens` is code of the simulate-and-adjust family (A's own table says it "cannot be transplanted"), and its paper was not read (MEDIUM-1) |
| F9 | b: row-level latent on a clustered fit | move: natural extension | AGREE | unchanged law; refusal of `"row"` with a cluster-constant treatment is right |
| F9 | c: mixed latent, declared $\rho$ | move: natural extension | AGREE | definition with one declared parameter |
| F10 | a: block flip calibration | move: natural extension | AGREE-WITH-CHANGE | reference-invariance derivation is correct for an unpenalized fit and the L2 caveat is right (the shipped `_binary_calibration` and DoWhy both use default-penalized `LogisticRegression`). Change: the "block exceeds every single column" witness is not a general property of a prediction-change count; keep it only as a constructed-design witness (LOW-3) |
| F10 | b: block $R \cdot \mathrm{sd}$ | move: natural extension | AGREE-WITH-CHANGE | $R^2$ invariance correct. The binary-covariate reduction test equals the shipped value in magnitude only (sign lost); "fixed full-rank projection" is a mislabel (LOW-1, LOW-3) |
| F11 | a: baseline-only weight model, weights held fixed | move: natural extension | AGREE-WITH-CHANGE | correct, but too narrow: holding probability weights fixed is exact whatever the weight model reads (HIGH-2). Readiness is "no new theory" |
| F11 | b: regenerate weights on perturbed data | move: no new theory | DISAGREE | the wrong law. `weights=` are probability weights that "encode a tilt of the population" (`causal_data.py:258-262`); `weights_estimated` "changes no number". Regenerating them at $(A', Y')$ defines a population that the fit never targeted. The `treatSens` analogy is a category error: its `weights` are treatment-model (ATE/ATT) weights, which this package already refits as $g$. Correct verdict: drop F11b; move one sub-claim "hold the supplied weights fixed; each cell targets the fit's weighted population" (HIGH-2) |
| F11 | c: latent inside the selection model | leave the grid | AGREE-WITH-CHANGE | not a sub-claim that the F11 refusal stops; record "not a claim of this row" rather than a fourth verdict kind (LOW-4) |
| F12 | a: outcome-axis-only cells | move (fold into F12b) | AGREE | correct; note the inconsistent handling against F15b (LOW-5) |
| F12 | b: declared $W$-only response mechanism | move: natural extension | AGREE | $\Delta \perp (A, Y) \mid W$ and $U \perp$ everything give $\Delta \perp (A', Y') \mid W$, hence MAR given $(A', W)$. Verified |
| F12 | c, d: response or observation mechanism reads $A$ | keep: identification | AGREE-WITH-CHANGE | the keep stands for a replay of the **stored** estimator: MAR given $(A', W)$ fails. But identification is not impossible: $\Delta \perp Y' \mid (A', A, W)$ holds, so a refit that carries the original $A$ as an auxiliary variable of the response model identifies the perturbed full-data law. Rescope the missing result to "a replay of the stored estimator", and name the auxiliary-variable refit as a candidate (MEDIUM-6) |
| F13 | a: time-fixed latent, uncensored terminal outcome | move: natural extension | AGREE-WITH-CHANGE | inconsistent with F15a. Covariates $L_{t+1}$ generated under the original $A_t$ depend on $U$ given $A'_t$, and the sequential regression conditions on them. That is the same structure A calls an identification break for $Z$ in F15a. Either narrow F13a to panels with no time-varying covariate after the first treatment node, or withdraw the F15a objection (HIGH-1) |
| F13 | b: censoring or survival outcome | keep: identification | AGREE | the F12c argument at each censoring node; additive shift of an absorbing process is not a law on its support |
| F13 | c: time-varying latent with treatment feedback | keep: identification | AGREE | no law whose strengths name the feedback; Tan (2025) gives bounds, not a law |
| F15 | a: treatment axis with an intermediate | keep: identification | AGREE-WITH-CHANGE | keep the treatment axis, but make it consistent with F13a (HIGH-1), and state the kind precisely: the stress mixes an unnamed $Z$-$Y$ path through misclassification of $A$ |
| F15 | b: outcome-axis-only cells | no row | AGREE | no confounding path |
| F15 | c (missing): intermediate-axis law, flip or shift $Z$ and shift $Y$ with $A$ held | not assessed | **should move: natural extension** | the DoWhy law applied at the $Z$ node (the same per-node move as F13a). $U \perp (W, A)$, so the latent confounds $Z'$ and $Y'$ only, with named strengths; known $g_{Z'} = (1-s)g_Z + s(1-g_Z)$. This is the mediator-outcome stress that a CDE sensitivity analysis wants. The kept row's boundary "fits without an intermediate" blocks it (HIGH-3) |
| F23 | a: logit-link (and normal-score) outcome law on `q_bounds` | move: natural extension | AGREE-WITH-CHANGE | the logit law is well defined, stays in $[a, b]$, is the identity at $k_Y = 0$, and breaks no identification. Changes: report the share of rows at a bound (they never move, which attenuates the induced association); option 2 needs a rank-based $\hat F$ that avoids 0 and 1; "the delta method" is a mislabel (LOW-1, LOW-6) |
| F25 | a: CDE risk-ratio E-value, point and limit | move: natural extension | AGREE-WITH-CHANGE | step 1 is an identity I re-derived; steps 2 and 4 verified first-hand (Prop. A.2; Smith et al. Result 1, whose $BF_s$ is exactly a per-arm product); inversion verified; numerical check passed. Changes: define the parameters as $W$-uniform suprema; say that the "$RR_{ZU\mid a}$" cell ratio mixes $U$'s association with $A$ and with $Z$ when $U$ also confounds $A$; cite $BF_s$ as the structural precedent; the VanderWeele (2010) locator is unverified here (MEDIUM-5) |
| F25 | b: approximate OR and Gaussian branches | move: natural extension, label kept | AGREE | each branch is F25a plus the shipped approximation; the `att`/`atc` reference law $P(U \mid A = c, W)$ is correct for a baseline $U$ |
| F26 | a: plug-in limits, arbitrary learner | keep: regularity/asymptotic | AGREE | $E[\hat\alpha^2] - \nu_0^2 = 2E[\alpha_0(\hat\alpha - \alpha_0)] + E[(\hat\alpha - \alpha_0)^2]$ is first order; the one-step correction is the DR estimator (verified algebra); the package's own exact-law witness (21.3, 45.9) and DoubleML's "non-orthogonal" label support the objection |
| F26 | b: declared known mechanism | move into X26 | AGREE | $E_n[\alpha(g_0)^2]$ is a sample mean of a known function; the ATT/ATC share term by the delta method. Low value, correctly flagged |
| F26 | c: orthogonal $\nu^2$ | no action (shipped) | AGREE | `nu2_estimator="doubly_robust"` ships; code facts verified |
| F16 | a: sample estimate of Tan's bounds | keep: asymptotic | AGREE | Tan v1 Section 3.1 "We leave further development of estimation methods with sample data to future work" is a recorded open step; v1 is the only arXiv version |
| F16 | b: interval for that bound | keep: regularity and asymptotic | AGREE | |
| F16 | c: OV bound and E-value on a longitudinal fit | keep: identification | AGREE | the D&V bound needs a point exposure with $U$; a g-formula with treatment-affected $L_t$ is not that. A nested-functional Riesz route (LOW-9) does not supply the per-period latent law |
| F3 | a: risk under eliminated competing events | move: established method | AGREE | Young (2020) Eqs. (20)-(23) and Section 8.1 verified; the package's `C=1` means uncensored, so $1\{C_t = 1, D_t = 0\}$ is the right composite (`test_influence_gateaux_competing.py:510-512` recodes the same way); composite censoring is the table's indicator reduction. Contract must fix the node position of the composite factor (its regression conditions on the history up to $D_t$) |
| F3 | b: separable effects, baseline covariates | move: established method (source audit) | AGREE | Stensrud (2022) identification plus the Wang (2025) EIC and TMLE with $Z_t := D_t$; the three audit checks are the right ones |
| F3 | c: separable effects, time-varying common causes | keep, provisional (pending source read) | DISAGREE | a keep with no objection is wrong under the rule, and "pending source read" is a main-roadmap readiness label. I read arXiv:2004.14824v2: identification is Section 7.2, Eq. (19), with no recorded defect. It maps to Wang (2025) with $Z_t := (L_{A_D,t}, D_t)$ and $L_t \ni (L_{A_Y,t}, Y_t)$, and the within-node order ($L_{A_D}$ before $L_{A_Y}$) matches Wang's $Z_t$ before $L_t$. Correct verdict: **move, readiness "source audit"**, beside F3 (b) (BLOCKER-2) |
| F3 | d: catch-all | remove from the grid | AGREE | no claim to review |
| F6 | a: MNAR tilt on a shift | move: natural extension | AGREE-WITH-CHANGE | the point curve $\psi_\gamma = E[\bar Q_\gamma(d(A, W), W)]$ is right, and $\pi$ at the shifted dose is already predicted (`_nuisance.py` `_mechanism_columns`). But "no new inference claim" is wrong: the interval columns on a new configuration at $\gamma \neq 0$ reuse the MAR standard error, which is not the curve of $\psi_\gamma$. Move the point curve; withhold or plug-in-label the spread columns at $\gamma \neq 0$ (HIGH-4) |
| F6 | a': MNAR tilt on an incremental fit | move: natural extension | AGREE-WITH-CHANGE | point curve correct ($q_\delta$ reads $g$, which the tilt does not move); same interval change as F6 (a) |
| F6 | b: CDE under a tilt | move via the `IPSI` two-node plan | AGREE | verdict (s) ships tilt nodes beside label nodes (`natural-extension-verdicts.md:50`); identification and positivity mapping correct; the `TMLE` clever covariate is right |
| F17 | a, c: two intervention axes | move: natural extension | AGREE | two separately targeted TMLEs on the same rows are each asymptotically linear with their own curves; the stack gives the joint law. The incremental axis must not share $g^*$ with a regime axis, as E says |
| F17 | b: MSM over declared regimes, shifts or tilts | move: natural extension | AGREE-WITH-CHANGE | the "fixed full-rank projection over a finite set of estimates" step covers only a working model without effect modifiers. `MSM(...)` accepts baseline effect modifiers $V$ (`msm-projections.md:18, 31-43`), and then the projection is over $E[Y_d \mid V]$, not over finitely many scalars. Carry it by the shipped MSM score with the arm indicator replaced by $1\{A = d(W)\}$ (indicator reduction) or $q(a \mid W)$ (finite categorical sum), and say so (MEDIUM-2) |
| F17 | b': arm MSM beside another axis | move: natural extension | AGREE | stack |
| F17 | d: learned rule beside another axis | merge into X11 (c) | AGREE | under C3 the CV-TMLE has the fixed limit curve, so the stack applies |
| F27 | 1: interval at an exceptional law | keep: adaptive-optimum inference | AGREE | Theorem 6 and Hubbard Theorem 1 both need a limit; Fava (2026) verified to exist and to be IPW-only per E |
| F27 | 2: `weak_blip` | evidence row | AGREE | the boundary study itself says the law is within C3 (`learned-rule-cvtmle-boundary.md:31, 79`) |
| F27 | 3: `repeats` > 1, mean | move: natural extension | AGREE-WITH-CHANGE | correct under C3 in its fixed-limit form: each split's error is $P_n D^*(d_1) + o_P(n^{-1/2})$, so the mean follows by linearity. It does **not** follow from Hubbard's split-indexed limit, which treats one partition only. The contract must state the common fixed limit (LOW-7) |
| F27 | 4: full-refit bootstrap | keep: asymptotic | AGREE | |
| F27 | 5: continuous treatment | keep: regularity | AGREE | the listed failing example applies to each frozen dose rule |
| F27 | 6: `intermediate=` | move: established (source audit) | AGREE | a constant second-node rule is in vdL&L's rule set; the single clever covariate is right because no covariate lies between $A$ and $Z$ |
| F27 | 7: `weights=` | move: natural extension | AGREE | chain rule with a known weight; the contract must say whether the rule learner uses the weights |
| F27 | 8: `id=` | move: natural extension | AGREE | cluster as the unit with whole-cluster folds; inherits F28 |
| F27 | 9: `strata=` | move after X28 | AGREE | finite partition |
| F27 | 10a: `DRTMLE` | keep (fold-evaluated DR-TMLE) | AGREE-WITH-CHANGE | the only objection is the package's own refusal text (`drtmle.py:741-752`), which is not a source. Group C moves DR-TMLE regimes (its D2) but no row owns `DRTMLE(cv_evaluation=True)`. Name the missing argument and its kind, or re-cite the row that owns DR-TMLE fold evaluation (MEDIUM-4) |
| F27 | 10b: `CTMLE` | re-cite F18/F19 | AGREE | |
| F27 | 11a: OV bound with frozen fold rules | move after X9 | AGREE-WITH-CHANGE | the point bound follows by linearity; its limits need each component ($\sigma^2$, $\nu^2$ of frozen fold rules) asymptotically linear under C3, which the contract must state (MEDIUM-7) |
| F27 | 11b: simulated confounding and `refute`, frozen rules | move: natural extension | AGREE-WITH-CHANGE | definitional move is fine, but the code fact is wrong: the shipped replay re-evaluates declared `Static`/`Rule`/`Stochastic` regimes and checks the stored arrays against them (`_simulated_confounding_fixed.py:197-215`). Fold-indexed learned rules are not such declarations, and the zero-strength witness needs the fold-evaluated CV-TMLE rerun. It is a new replay path (MEDIUM-3) |
| F27 | 11c: E-value after X11 (c) | move after X11 (c) | DISAGREE | relies on a false code fact: no E-value of a regime contrast ships. `evalue.py:403-406` returns `not_applicable` ("an E-value needs an arm contrast, not the {axis} axis"). A learned-rule or regime contrast $E[Y(d)]$ vs $E[Y(a)]$ is not a contrast of two exposure levels, so the D&V bound needs its own mapping (an F25-type specialization). Correct verdict: keep scoped, or open a separate item for regime-contrast E-values (BLOCKER-1) |
| F27 | 11d, 13 | re-cite F21 | AGREE | |

## Findings by severity

### BLOCKER-1. F27 11c moves an E-value that has no bound (E)

E moves the learned-rule E-value "after X11 (c)", because "then the shipped E-value of a contrast
applies". No such E-value ships. `_select_evalue` refuses every non-arm axis:
`evalue.py:403-406`, `AssessmentStatus.NOT_APPLICABLE`, "an E-value needs an arm contrast, not the
{key.axis!r} axis". A regime contrast is not a contrast of two exposure levels:
$E[Y(d)] - E[Y(0)] = E[(Y(1) - Y(0))1\{d(W) = 1\}]$, and the ratio divides that by $E[Y(0)]$. The
Ding and VanderWeele bound needs its own specialization for this target, which is what F25 had to
supply for the CDE. As written, the move would ship a claim without theory.

Fix: verdict "keep" for 11c, scoped to "an E-value for a learned-rule contrast". Note that the
same gap covers every regime contrast. Whether a bounded F25-style specialization exists is a
separate reading. Do not open it under F27.

### BLOCKER-2. F3 (c) is kept without an objection (E)

E keeps F3 (c) "provisional, pending source read", with "no objection recorded". The rule puts the
burden on an objection. "Pending source read" is a main-roadmap readiness label, and the label
list reserves the grid for "waiting on published theory". The source is open: arXiv:2004.14824v2
(5 May 2020) reads in full. Section 7.2, Eq. (19), identifies the separable effects with
time-varying common causes. The factors are: outcome hazards and $L_{A_Y}$ factors at $a_Y$, and
competing-event and $L_{A_D}$ factors at $a_D$. The paper gives weighted estimators with bootstrap
intervals and names efficient-influence-function estimators as future work (Section 11). That is
not a defect.

Wang (2025) carries the estimator under the mapping $Z_t := (L_{A_D,t}, D_t)$,
$L_t \ni (L_{A_Y,t}, Y_t)$. The within-node orders agree: $L_{A_Y,j}$ is conditioned on
$L_{A_D,j}$, as Wang conditions $L_t$ on $Z_t$. Fix: move F3 (c) beside F3 (b), readiness
"source audit". Add one audit check: the user declares the partition of $L_t$, which the dismissible
component conditions (15)-(18) need and the data cannot check. PMC8536652, which E could not read,
is probably the *Lifetime Data Analysis* version of this paper. Confirm before citing it.

### HIGH-1. F13a and F15a contradict each other (A)

F15a keeps the treatment axis on a CDE fit because, after $A' = A \oplus F(U)$, the intermediate $Z$
"depends on $A$, hence on $U$", so the latent confounds $Z$ and $Y$. F13a moves the per-node flip
with the sentence "Later covariates $L_{t+1}$ stay as generated under the original $A_t$; with a
non-differential flip that is the misclassification reading the point surface already uses."
These are the same structure. $L_{t+1}$ is a post-treatment variable that the sequential regression
conditions on, and it depends on $U$ through the misclassified $A_t$, while $Y'$ depends on $U$.
The identical argument also underlies F12c ($\Delta$ depends on $U$ through $A$).

The plan's default (review HIGH-1) treats a perturbation that reaches a conditioned-on variable
through $A$ as an identification break. Apply it consistently. Narrow F13a to panels with no
time-varying covariate node after the first treatment node, and keep the rest with F13c, kind
identification. Alternatively, the project accepts the misclassification reading for all three
rows, and then F15a and F12c move with a contract that names the induced path. Either is defensible.
The current mix is not.

### HIGH-2. F11b regenerates weights under a law with no target population; F11a is too narrow (A)

`weights=` are probability weights: "the weights encode a tilt of the population"
(`causal_data.py:258-262`). `weights_estimated` "Changes no number; it makes the reports state
that the intervals condition on the estimated weights". The package never fits the weights.
Holding them fixed is exact for any weight model. Let $S$ be selection with inclusion probability
$\pi(A, W, Y)$, and let the perturbation act per unit with $U$ independent of $(S, W, A, Y)$. Then
$E[S\,h(W, A', Y')/\pi(A, W, Y)] = E[h(W, A', Y')]$. The same holds for a general tilt $w$:
$E[w\,h(W, A', Y')]$ is the fit's weighted population with the perturbation applied. Regenerating
the weights at $(A', Y')$ instead weights by a function of values that never governed selection.
That defines no population, and the roadmap asks exactly "which population each cell targets".

The `treatSens` `weights` argument computes ATE/ATT weights from each refit's propensity. Those
are treatment-model weights, which this package already refits as $g$. Fix: one sub-claim, "hold
the supplied weights fixed; each cell targets the fit's weighted population", readiness "no new
theory", for every estimated-weight fit. Drop F11b and the `weight_model=` callable. The declared
input list of F11a becomes unnecessary.

### HIGH-3. F15 misses a supportable intermediate-axis law (A)

A keeps F15 with boundary "fits without an intermediate". That blocks a law that needs no new
argument: flip or shift $Z$ in the latent tail and shift $Y$, with $A$ held. Then $U \perp (W, A)$.
The latent confounds $Z'$ and $Y'$ with named strengths. The known intermediate mechanism is
$(1-s)g_Z + s(1 - g_Z)$, by the shipped `flipped_mechanism` identity. This is the DoWhy law at
another node, the move A accepts in F13a. It is also the mediator-outcome stress that
`mediationsens` targets in the simulate-and-adjust family. It is the confounding path that F25's
E-value treats. Add F15c as a move (natural extension, definitional). Evidence: $A$ unchanged on
every row; a mutation that flips $A$ instead fails; the $g_{Z'}$ identity. Scope the F15 keep to
the treatment axis only.

### HIGH-4. F6 (a), (a') extend an interval without theory (E)

E says the tilt on a shift adds "no new inference claim", because "the spread columns keep the
shipped caveat (MAR standard error at fixed $\gamma$)". At $\gamma \neq 0$ the curve of
$\psi_\gamma$ differs from the MAR curve: it carries $\pi$ and the tilt's derivative. A reused MAR
standard error is an uncertainty estimate for a different parameter. The Eligibility rule states
that "A supported point estimate does not make its confidence interval supported" and that "A
configuration that passed does not certify another configuration". The shipped arm-axis caveat is
outside RM43's scope, but RM43 must not extend it to new configurations.

Fix: move the point curve. At $\gamma \neq 0$ on the shift and incremental axes, report the
spread under the existing `plugin_std_err` / `plugin_interval_*` names that `missingness.py`
already uses for fits without an interval. Alternatively, withhold the spread. The move then has
no repeated-sampling claim.

### MEDIUM-1. F9a route and readiness overclaim (A)

"Move: established method" and readiness "published support" for the level rule rest on
`treatSens` code, verified at `R/genU_contY.R` ~37-84. A's own table puts that code in the
simulate-and-adjust family that "cannot be transplanted". The JREE paper and the multilevel paper
were not read. Published support needs a paper that derives the method. Verdict: natural extension
(DoWhy law with a declared level). `treatSens` is a design precedent for the default level, not a
base.

### MEDIUM-2. F17 (b) step does not cover effect modifiers (E)

The standard step "a fixed full-rank projection" projects a fixed finite set of jointly
asymptotically linear estimates. `MSM(...)` accepts baseline effect modifiers
(`msm-projections.md:18`, $\phi(a, V)$ in `:31-43`). With $V$, the working model projects
$E[Y_d \mid V]$, not a finite vector. The extension still holds through the package's own MSM
derivation. The clever covariate $h\phi/g$ becomes $h(d, V)\phi(d, V)1\{A = d(W)\}/g(d(W) \mid W)$
for a deterministic regime (indicator reduction), or $q(a \mid W)$-weighted for a known stochastic
one (finite categorical sum). A tilt adds its mechanism term per declared $\delta$. Record those
steps. Verdicts (l) and (x) are the longitudinal precedents.

### MEDIUM-3. F27 11b misreads the replay code (E)

E says that "the regime replay already supports" frozen rules (`_simulated_confounding_fixed.py:203-206`).
The replay re-evaluates the declared `Static`/`Rule`/`Stochastic` regimes and refuses unless the
stored arrays equal them (`:197-215`). It refits the full-sample regime TMLE. A learned rule's
arrays are fold-indexed and match no declaration, and the estimator is the fold-evaluated CV-TMLE.
The proposed witness ("frozen replay at zero strength reproduces the estimate exactly") holds only
if the replay reruns the fold-evaluated CV-TMLE with the stored fold rules. Keep the move. Name it a
new replay path, and state its reading: the confounding of the value of these fixed rules, not of
the learning procedure.

### MEDIUM-4. F27 10a keeps on a self-citation; ownership gap with group C (E, C)

The only objection for a fold-evaluated `DRTMLE` is `drtmle.py:741-752` ("Neither follows by
looping over the pooled reduction"). The package's own refusal is not a source, and it names no
argument kind. Group C moves DR-TMLE regimes (C's D2, `drtmle.py:752-760`) but no reviewed row
owns `cv_evaluation=True` on `DRTMLE`. Either state why no standard step carries fold evaluation
of the reduced-dimension corrections (kind: asymptotic), or hand it to the row that owns DR-TMLE
compositions (F5), and re-cite as 10b does.

### MEDIUM-5. F25 contract wording and parameter definitions (B)

The math is right. I re-derived it and checked it numerically (see the first table). Four changes
are needed:

- Define each strength as a supremum over $w$ (or state $W$-uniform parameters). Step 3 needs that.
- When $U$ is baseline and also confounds $A$, $\sup_u P(u \mid A = a, Z = z, W)/P(u \mid W)$
  measures $U$'s association with the cell $\{A = a, Z = z\}$. That mixes $U$-$A$ and $U$-$Z$
  association. Do not name it "$RR_{ZU\mid a}$" or call it the "intermediate" strength. Name it the
  cell density ratio against the interventional law.
- Cite Smith, Mathur and VanderWeele (2021), Result 1, $BF_s$, as the structural precedent. It is
  the same per-arm product with conditioning on $S$ in place of $Z = z$. Say that its parameters
  ($RR_{SU\mid A=a}$) are defined differently, so the contract keeps its own definitions.
- The VanderWeele (2010) Theorem 1 locator was not verifiable here. Step 1 is an identity and needs
  no source, so the page can cite the derivation and treat VanderWeele (2010) as context.

### MEDIUM-6. F12c's missing result overstates the gap (A)

$\Delta \perp Y \mid A, W$ and $U \perp$ everything give $\Delta \perp (A', Y') \mid A, W$. MAR
therefore holds given $(A', A, W)$. A refit whose response model reads the original $A$ as an
auxiliary variable identifies the perturbed full-data law through
$E[Y' \mid A', W] = E\{E[Y' \mid \Delta = 1, A', A, W] \mid A', W\}$. The keep is right for a replay
of the stored estimator, which cannot use an auxiliary variable. Rescope the missing result:
"a replay that keeps the stored estimator; an auxiliary-variable refit is a different estimator,
not shipped". Do not write that identification is impossible. The same holds for F12d and for
censoring in F13b.

### MEDIUM-7. F27 11a limits (E)

The point bound for frozen fold rules follows by linearity once X9 gives the regime bound. Its
limits need $\sigma^2$ and $\nu^2(d_{nv})$ asymptotically linear for data-adaptive rules: a
C3-type limit for each component (Hubbard Theorem 1 form). The contract must state that condition,
or ship the point bound only.

### LOW

- LOW-1 (A). For the definitional rows, the dossier maps operations onto estimator standard steps
  that do not describe them: F8a "indicator reduction", F9 "a cluster as the unit", F10b "a fixed
  full-rank projection", F23 "the delta method", F11a "the chain rule". For a definitional law the
  plan needs a documented definition, its reading and a no-break argument. Drop the mislabelled
  step names from the verdict page.
- LOW-2 (A). F8b: a declared transition matrix is label-equivariant, not invariant. Test that
  relabelling the matrix with the codes gives identical cells.
- LOW-3 (A). F10: the "block value exceeds every single-column value" witness is a constructed case,
  not a property. The F10b reduction test matches the shipped value in magnitude only.
- LOW-4 (A, E). "Leave the grid" (F11c) and "remove from the grid" (F3 d) are not RM43 verdicts.
  Record them as "not a claim of this row" so that the verdict table has only the three kinds.
- LOW-5 (A). F12a ("move, fold into F12b") and F15b ("no row") are the same zero-confounding case
  with different outcomes. Use one treatment.
- LOW-6 (A). F23: rows at a bound never move, so report their share. Option 2 needs
  $\hat F = \text{rank}/(n + 1)$ so that $\Phi^{-1}$ stays finite. Give option 2 a lower confidence,
  as A does.
- LOW-7 (E). F27 row 3 holds under vdL&L Theorem 6's common fixed limit. Hubbard Theorem 1 treats
  one partition with split-indexed limits ("Thus, in this case Bn has only V possible values"), and
  it does not carry the mean over repeated partitions. Cite Theorem 6, not Hubbard, for this row.
- LOW-8 (locators). A's DoWhy line numbers read 2 higher than my tool's count. Recheck them with a
  numbered copy. E cites Stensrud et al. (arXiv:2004.14824) as abstract-only, but v2 reads in
  full. B's Tan (arXiv v1) and Smith et al. (v1) are the only versions. No misquote found in the
  quotes I checked (Young 2020, Ding and VanderWeele 2016, Smith et al. 2021, Hubbard 2016).
- LOW-9 (B). F16c: the nested-functional Riesz representers of Chernozhukov, Newey, Singh and
  Syrgkanis (dynamic treatment effects) could carry a sequential omitted-variable bias if a
  per-period latent law existed. That candidate is worth recording in the search log. The keep
  stands, because the per-period latent law is the missing piece.

## Cross-row consistency issues

| issue | rows | resolution |
| --- | --- | --- |
| a post-treatment variable that depends on $U$ through the misclassified treatment | F12c (keep), F13a (move), F15a (keep), F13b (keep) | one rule for all (HIGH-1) |
| zero-treatment-strength outcome-axis cells | F12a (move), F15b (no row) | one treatment (LOW-5) |
| per-node application of the DoWhy law | F13a (move) vs F15 intermediate axis (not assessed) | F15c moves (HIGH-3) |
| interval columns of a sensitivity sweep on a new configuration | F6 (a), (a') vs the Eligibility interval rule | plug-in labelling (HIGH-4) |
| E-value reach | F25 (CDE specialization needed) vs F27 11c (regime contrast assumed shipped) | 11c keeps; a regime-contrast E-value needs its own F25-type mapping (BLOCKER-1) |
| DR-TMLE fold evaluation | F27 10a (keep on a self-citation) vs group C (moves regimes, silent on `cv_evaluation`) | one owner (MEDIUM-4) |
| "pending source read" placement | F3 (c) kept in the grid vs the readiness labels | main roadmap (BLOCKER-2) |
| refusal citations | F6 tilt refusals (`missingness.py:158-189`) cite no F row; F10's categorical refusal cites none; F16's two longitudinal refusals cite none; `_MISSING_TREATMENT_REFUSAL` has no text pin | as the dossiers propose; each change gets a pre-fit text pin |
