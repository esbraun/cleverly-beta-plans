# X93 plan review 2 (rev 2 of X93-plan.md), 2026-11-08

Reviewer: plan-review subagent (Opus), the same reviewer as X93-plan-review.md. Read: X93-plan.md
rev 2 in full; X93-sources.md in full; and in cleverly-tmle, `src/cleverly/_inference_status.py`
and `inference/cluster.py` (how a data-dependent label is stamped), together with the code read for
review 1. Statements about the papers are checked only against X93-sources.md.

## Verdict: approve with changes

No finding is blocking. Rev 2 resolves review-1 findings 1 to 12. Four new or remaining points
must be fixed in rev 3 before implementation starts (R1 to R4, all major). The rest are minor and
can be folded into rev 3 or the implementation PR.

## Part 1. Review-1 findings: is each one resolved?

| finding | rev 2 resolution | adequate? |
| --- | --- | --- |
| 1 C1 point mass | C1 uses smooth scores in three families, and C1c expects zero | yes. See m4 for the C7 interaction |
| 2 edge refusals | S1 law has support wider than D; docs and refusal text; refusal rates recorded | yes. Option (b) is deferred with a reason (section 9); see m6 |
| 3 DR coverage | gates bias shrinkage at three sizes; coverage is `reporting`; a both-wrong cell is added | yes |
| 4 C3 | untargeted plug-in and curve at fixed nuisances, with the grid break points stated | yes. See m3 (C3 needs smooth nuisances) |
| 5 diagnostic | the selector is dropped, and a comparison figure plus the band replace it | yes |
| 6 pooled fluctuation | one pooled one-dimensional fluctuation per pair | yes. See m1 for the `one_step` wording |
| 7 quadrature, memory | composite rule on a global partition, chunked prediction, and a preflight | yes. Checked: `_grid` builds the edges once from every row before the folds, so $1/\hat g$ is constant on each piece for every row and fold. See m2 |
| 8 range claim | stated for the interior only; boundary sign and variance given | yes |
| 9 data-chosen D | D is a declaration; C8 is the declaration test | yes |
| 10 support | per-pair report, floor, assessment dispatch, and the relative rate | **partly**. The label goes through the wrong mechanism and the floor is not tied to evidence (R2) |
| 11 study controls | band control, tail cell, computed claim-boundary coverage, declared learners, truth error, sizing | **mostly**. One control is not mechanical (m5); compositions are unmeasured (R3) |
| 12a to 12g | all addressed | yes. 12b (strata) creates R3 |

## Part 2. Findings on rev 2

### R1. The Neugebauer and van der Laan p 6 example smooths over V, not over the dose (major: the route rests on a mis-description)

**Evidence.** X93-sources 3 quotes WP 134 p 6: "$E_{F_X}[\sum_{\bar a} m^*(\bar a, V)\lambda(\bar
a, V)]$, where λ can be defined as $\frac1h K(\frac{v - v_0}{h})$". That kernel is in the effect
modifier $v$, centred at $v_0$. The sum runs over a finite regime set $\mathcal A$, and the sources
add: "the WP does not treat a continuous dose explicitly". Rev 2, section 1, says the WP names
"exactly this kind of parameter". It does not. X93 smooths over the treatment $a$, around $a_0$, by
an integral.

What the WP does supply is the projection itself: eq (1), $\beta_{m,\lambda} = \arg\min E\sum_{\bar
a}(Y_{\bar a} - m)^2\lambda$ with a non-negative known $\lambda(\bar a, V)$. Take
$m(a) = \beta_0 + \beta_1(a - a_0)/h$ and $\lambda(a) = K_h(a - a_0)1\{a \in D\}$. Then
$\theta_h(a_0) = \beta_0$, at interior **and** boundary doses. That is the identity section 3.4
already uses, and it is the honest base for the signed boundary weight, which no source writes as
a kernel.

**Fix.** Rewrite the route row:
- Base 1: WP 134 Sec 2.1, eq (1), the weighted projection with a known weight λ. $\theta_h(a_0)$
  is its intercept under the local-linear working model with $\lambda = K_h(\cdot - a_0)1_D$.
- Base 2: 4b Sec 1.3, p 5, the kernel-in-dose parameter $\Psi_{a_0,\delta}$ and its gradient under
  known $g$, which equals $\theta_h$ at interior pairs.
- Cite p 6 only as an example of a known-kernel linear functional, and name its kernel's argument
  correctly.
- Name the step the WP does not take, the finite sum over regimes replaced by a Lebesgue integral
  over doses, as a written step **[derivation]**. The shipped continuous MSM embodies it, and C1
  witnesses it.

Note also that WP 134 is a working paper whose estimators are IPTW and DR estimating equations
(sources table, "TMLE? no"). It supplies the parameter, not the estimator.

### R2. The low-support label uses the wrong mechanism, and the floor of 50 is not justified (major)

**Evidence.**
- `_support_rows` decides labels from the **configuration** (target, estimator, outcome,
  splitting, and so on). A label that depends on the data is an **inference status** in
  `_inference_status.py`. `few_cluster_plugin`, stamped from the cluster count in
  `inference/cluster.py:635`, is the model to follow.
- The plan never says what happens to the band when a pair is labelled. `simultaneous_bands`
  refuses any estimate whose `supplies_inference` is false (`multiplier.py` docstring).
- The floor "Kish size below 50" is a bare number. The S1 tail cell is meant to justify `spanning`'s
  smallest fraction, but no step computes the tail cell's expected Kish size relative to the floor.
  If the cell falls below 50, it measures a labelled pair. If it sits far above, it says nothing
  about pairs near the floor.
- "Failing it moves the default smallest fraction or the support floor, not the gate" is a red-cell
  rule. It is legitimate only as a pre-declared scope change, re-run under a fresh declaration.

**Fix.**
- Add an inference status, such as `low_dose_support_plugin`, with interval `"shown"` and the
  experimental label. Write its `STATUS_RECORDS` entry and stamp it per pair at fit time.
- Say whether a labelled pair joins the band. Recommendation: the band still forms over the
  declared set, carries the label, and the summary names the pairs below the floor. That keeps the
  selection-through-the-band guarantee (review 1, finding 13) intact.
- In the design test, compute the tail cell's expected Kish size, and place the cell just above
  the floor, so the gate validates the floor itself.
- Declare the red-cell response, fraction or floor and re-run, in the declaration commit, as a
  scope change.

### R3. Compositions declared as "yes" have no registered evidence for their intervals (major)

**Evidence.** Eligibility, "its own evidence": "An interval or another repeated-sampling claim
also needs a registered study". Rev 2 ships intervals for several configurations that S1 does not
measure:
- **baseline strata**, now "yes" (12b);
- **in-sample fits** ("both");
- **observation weights and clusters** ("as the continuous MSM supports them");
- an **unbounded outcome** under the linear submodel. S1 uses "binary or bounded Y, so the
  logistic submodel runs".

The support rows track the target, estimator, outcome, weighting and splitting separately
(roadmap, "Classify the analysis and its inference"). Without cells, each of these must read
`experimental`, not `supported`.

**Fix.** Choose per composition:
- (a) add a cell to S1. Cheap candidates: one two-stratum cell, and one unbounded-Y cell at the
  correct-nuisance setting;
- (b) declare the `_support_rows` entries so that only the measured configuration (cross-fitted,
  unweighted, unclustered, bounded Y, no strata) reads `supported`, and every other one reads
  `experimental` with its reason.

State the choice in sections 4 and 7. Strata still deserve C9's exact check either way.

### R4. Some F39 statements outrun the sources (major for the roadmap text; the substance of the boundary stands)

Checked against X93-sources 1.2 to 1.5, 2.4 and 4.

| rev 2 statement | what the sources support | fix |
| --- | --- | --- |
| "With an estimated $g$, no result exists" | none in **4b** or in **Díaz and van der Laan**; Chapter 25, the source most likely to hold one, is unread | "no source read gives one; Chapter 25, unread, may" |
| "rate conditions on a product that nobody has verified" | "none of them is verified **in the paper**" (sources 1.5, [derivation]) | "unverified in 4b" |
| "Corollary 4 verifies A2 to A8 for the dose example, under positivity and a uniform rate for $\hat{\bar Q}$" | Corollary 4 verifies A3, A5, A7 and A8 outright, and A2 and A6 under three conditions: positivity, a uniform rate $O_P(n^{-r_Q})$, and the ratio condition $\lVert(\hat{\bar Q}_n - \bar Q_\infty)^2/\{\bar Q_0(1 - \bar Q_0) + (\bar Q_\infty - \bar Q_0)^2\}\rVert_\infty = o_P(1)$. A4 enters only through the p 24 remark "A3 and A4 are trivially verified", which the sources flag (A4 is not a remainder condition). The corollary's text also says "example 2" and "A = 1", copy slips from Corollary 3 | list the verified set exactly, name the third condition, and note A4's status and the copy slips |
| Theorem 3's inconsistencies stated as fact | the sources mark each as **[derivation]**, this project's reading | keep them, marked as this project's reading |
| known-$g$ simulation coverage "consistent with the conservative interval CI'" | the figures do not say whether CI or CI' was plotted, nor the replication count (sources 1.6) | add "the figures do not say which interval" |
| missing-argument kind: adaptive-optimum inference | right for the adaptive bandwidth. The estimated-$g$ remainder is also an asymptotic gap | "adaptive-optimum inference; asymptotic" |

These are accurate: the conjecture sentence (the only use of "conjecture", p 20); the TMLE-first
reason for excluding the known-$g$ one-step; and the Díaz and van der Laan description (risk only,
no curve interval, the condition (4) quote).

## Part 3. Is the established-method route stated correctly?

Apart from R1, mostly yes:

- **Zheng and van der Laan (2011), Theorems 1 and 2.** These are the generic CV-TMLE theorems for a
  pathwise-differentiable parameter with a finite-dimensional pooled fluctuation. Their inputs are
  the canonical gradient and a second-order remainder. Rev 2 supplies both: section 3.1, with C1c
  as its witness, and section 3.2, with C2 as its witness. The per-pair one-dimensional fluctuation
  pooled over folds matches their form, and matches 4b Section 4 ("one ε pooled over the splits",
  sources 1.4).
- **The canonical gradient under an estimated $g$.** The argument is the standard factorisation
  fact: the parameter does not depend on $g$, so the gradient is unchanged. It is not in the
  Eligibility table's list. It is a standard semiparametric result, carried by a written
  derivation with its own witness. That is acceptable.
- **The DR estimating-function sentence** (WP 134 Sec 3.4.1 for a point treatment) checks out. For
  one time point, the projection terms reduce to $h(A)\{\bar Q(A, W) - m(A)\}/g - \int
  h(\bar Q - m)$, which gives the MSM numerator. Mark it **[derivation]**, as the sources do; the
  WP gives no explicit influence function.
- **The label.** The Eligibility table defines "established method" as "a published method covers
  the target and the proposed estimator". No single source covers a CV-TMLE of this target with an
  estimated $g$. Two honest options: "established method (generic CV-TMLE theorem) with two
  written derivation steps", or "natural extension". Pick one, and write the two steps in the
  contract (minor, m7).

## Part 4. Minor findings

- **m1.** Section 3.3 offers `targeting="one_step"` "as an option", then says "a joint $J \times L$
  fluctuation is not offered". The shipped universal path solves a vector of scores along one path.
  Say that the option runs one universal path **per pair**, or drop it.
- **m2.** The composite rule removes the bin-edge jumps but not the jumps of a tree-based
  $\bar Q$. S1's $\bar Q$ is a booster with the dose as a feature, so its split points fall inside
  pieces, and $q = 4$ converges only at $O(1/q)$ there. Record the doubling diagnostic in every S1
  replication. If it warns often, raise the default $q$ before declaring, not after.
- **m3.** For C3 to hold to quadrature tolerance, use smooth nuisances: an analytic $\bar Q$ and
  the exact $g$. The MSM's trapezoid has no break points at a booster's splits.
- **m4.** In C7, "the plain kernel at a boundary dose" must fail C1 or C2. It cannot, if the
  mutation changes the shared weight function, because both sides of C1 then target the
  plain-kernel estimand consistently. It fails C4 (the moment identity), which already lists it.
  Move it to C4 alone, or have C1's oracle build $w$ independently.
- **m5.** The claim-boundary control "at a bandwidth a user would pick from the comparison
  figure" is not mechanical. Declare it as the member of the declared set closest to the
  exact-law MSE-optimal bandwidth at the curvature dose, computed in the design test.
- **m6.** With option (b) of review-1 finding 2 deferred, a user whose D meets a refusal will
  shrink D after seeing it. Endpoints moved toward min and max are $O_P(1/n)$ and harmless. The
  docs should advise declaring D with a margin inside the expected dose range, so that the first
  fit runs.
- **m7.** Name the route label (Part 3).

## What does not need changing

- The estimand, the boundary facts, the remainder and both rate forms, the one-wrong-nuisance
  statement, and the per-pair targeting.
- The composite-quadrature design, including the exactness claim. $w$ has degree at most 7 for the
  triweight, and $q = 4$ Gauss-Legendre is exact to degree 7.
- The S1 sizes and controls, apart from m5 and R2.
- S2's scope, and the F39 boundary itself.
