# Statistical-claims review of X60 to X67 (commit 87e0700)

Scope: `docs/roadmap.md` lines 250-257 (grid rows) and 1500-1636 (sections), checked against
every `roadmap="X6n"` site in `src/cleverly`, the Eligibility rules (roadmap.md 346-457), "Reading a
gap correctly" (2287), `docs/architecture-invariants.md#theory-and-comparators`, `docs/references.md`,
and the technical-reference pages. No file was edited. pytest was not run.

Request-to-site match: every one of the 94 sites maps to a part whose request text covers it,
with the exceptions in M7 (X61(c) omits `msm`), m1 (X62(f) is unreachable) and M10 (X62(e) and the
variant chooser). The STE scan found no sentence over 25 words and no em dash.

## Blockers

### B1. Research parts sit in main-roadmap items, under labels the Eligibility rules do not define

Lines 250-256 (grid), 1512, 1528-1530, 1542-1543, 1545, 1546, 1548, 1549, 1558, 1562-1563,
1573, 1575-1576, 1579, 1615.

Wrong: Eligibility (roadmap.md, "An extension that fails one condition is new theory. It stays in
the future investigations grid") and the readiness list ("waiting on published theory ... belongs
only in the future investigations grid") put every claim that needs new theory in an F row. X60 to
X67 hold about 20 such parts. They use two labels that the readiness list does not define: "needs a
source" and "research under Eligibility". X62's first sentence (line 1536) also contradicts its own
table: "F5 keeps the compositions that need a new regularity or asymptotic argument". Parts (a),
(b), (d nested), (e), (g) and (h) of X62 are exactly those compositions.

Fix: move each kept claim to an F row with its kind. Leave a one-line pointer in the X item. The
code can name F items, as `roadmap="F21"` does in `drtmle.py:1242`.

| part | destination | kind |
| --- | --- | --- |
| X62(a), (e) for C-TMLE, (g), (h) | F5, new rows | regularity (C-TMLE); asymptotic (DR-TMLE) |
| X62(d), `reduced_crossfit="nested"` | F21, beside "nested on the composite" | asymptotic |
| X62(b), X61(e) | new F row "Other DR-TMLE settings", or F21 | asymptotic |
| X61(d) | F18 (selector paths) and F19 (`oat`), see M8 | adaptive-optimum inference; asymptotic |
| X61(f) | new F row "Fold policies that read A or Y" | asymptotic |
| X63(e), X64(d) | new F rows | identification; regularity |
| X64(g) | new F row, or a sentence in F18's style | adaptive-optimum inference |

In the grid, use only the defined labels: "published support", "natural extension", "no new
theory", "source audit", "pending source read". Parts X60(d), X61(a), X64(a), X64(c) and X66(d) need
no move, because the repo already holds their base. M1, M3, M5, M6 and M12 give the corrected
steps.

## Major

### M1. X60(d), line 1512: the identification already follows from the CDE conditions

Wrong: the part says that $E[Y(A, z)]$ (set $Z = z$, leave $A$ natural) needs a source for its
identification. Under the conditions that the shipped controlled direct effect already uses,
$Y(a, z) \perp Z \mid A, W$ and $P(Z = z \mid A, W) > 0$, the parameter is
$E[\bar Q(A, z, W)]$. Its curve is
$1\{Z=z\}/P(Z=z \mid A,W)\,(Y - \bar Q(A,z,W)) + \bar Q(A,z,W) - \psi$. That is an indicator
reduction with $1\{Z = z\}$ as the treatment and $(A, W)$ as the covariates. X50(c) uses the same
reduction with $\Delta$. PAR then follows by linearity, and PAF by the delta method.

Fix text: "| (d) | `intermediate=` beside a natural-course target | $E[\bar Q(A, z, W)]$, an
indicator reduction to $1\{Z = z\}$ with $(A, W)$ as the covariates, as X50 part (c) uses for
$\Delta$. It holds under the controlled-direct-effect conditions $Y(a, z) \perp Z \mid A, W$ and
$P(Z = z \mid A, W) > 0$, and the contract states both. With missing outcomes the indicator is
$\Delta \cdot 1\{Z = z\}$. PAR follows by linearity and PAF by the delta method |". Grid: "natural
extension for parts (b) to (d)". If the owner reads the natural course with an intermediate as the
observed $E[Y]$, then no intervention exists and the request is `different_estimand`, not a gap.

### M2. X60(b), line 1510: ATT and ATC are not an indicator reduction

Wrong: "with the composite indicator $\Delta \cdot 1\{A = a\}$ ... The steps are an indicator
reduction and a fixed-dimension stack." The ATT conditions on $A = 1$, not on
$\Delta \cdot 1\{A = 1\} = 1$. The respondents form a different population. Its control-arm term
$E[\bar Q(0, W) \mid A = 1]$ has the clever covariate
$g(1 \mid W)/\{p\, g(0 \mid W)\, \pi(0, W)\}$, which no arm-indicator substitution produces. Also,
"stacked in each validation fold" reverses the construction: the contract stacks the validation
rows of all folds.

Fix text: "the shipped in-sample missing-outcome ATT and ATC curves, cross-fitted under Zheng and
van der Laan (2011), WP 273, Theorem 2. That theorem covers a $d$-variate parameter, and its
untargeted empirical component is the treated share and the covariate law of the treated. The
ATT coordinates join the joint fluctuation over the stacked validation rows." Keep "natural
extension", and record WP 273 Theorem 2 as the base locator.

### M3. X61 intro, line 1519: the cited base contradicts the repo's own first-hand read

Wrong: "Zheng and van der Laan (2010), WP 273, Theorem 1, gives that update". The first-hand read
in `docs/references.md` (lines 157-180, "Zheng & van der Laan (2011)") says that WP 273 chooses
one fluctuation by pooled validation loss. It also says the result "does not validate ... a
separate fluctuation in each fold". The refusal that part (b) covers, `tmle.py:1495`, says "no
published result covers a fold-local update". Part (b) is a "natural extension" whose base is
that update, so a base locator the repo can stand on must be named. The year also differs:
references.md and X28 use 2011.

Fix text: "The fold-specific update fits the fluctuation on the validation rows. Hubbard et al.
(2016), DOI 10.1515/ijb-2015-0013, Theorem 1, and Montoya et al. (2023), Section 3.2, Step 2(c),
publish that update, as the hard-stop review (part (a) of F21) and X11 part (h) record." Report the
`tmle.py:1495` message and the WP 273 sentence in `cv-tmle.md:178` to the owner. Both contradict
references.md.

### M4. X61(a), line 1525: Kennedy (2019) is already read, and it gives the fold-mean form

Wrong: "pending a source read of Kennedy (2019)". `docs/references.md` ("Incremental
interventions") records a first-hand read of arXiv v3. In that read, Section 4.2, Algorithm 1, fits
every nuisance on the training rows and averages the fold means. Section 4.3, Theorem 3, gives its
asymptotics. Section 3.3, Theorem 2 and Corollary 2, give the mechanism term. X53(d) is pending for
a different reason: Díaz et al. Theorem 2 assumes that the regime does not depend on $P$, under
missing outcomes. That reason does not apply here.

Fix text: "| (a) | ... | each fold's update solves the efficient influence function equation of
Kennedy (2019), arXiv v3, Theorem 2, on its validation rows. The fold average is the estimator of
Section 4.2, Algorithm 1, and Section 4.3, Theorem 3, gives its limit |". Grid: "natural extension
for parts (a) to (c)".

### M5. X64(a), line 1573: "Kennedy (2019) gives that term for the odds tilt only" is not what the repo read

Wrong: references.md records Kennedy (2019), Appendix 8.2, Lemma 3, as "the added term when the
intervention reads $P$". It records Kim, Kennedy and Naimi (2021), Appendix F, Lemmas F.2 to F.5, as
proofs "for a general intervention distribution". The gap is that a user-written estimated density
supplies no derivative of $g^*$ with respect to $P$. references.md line 769 says this already.

Fix text: "the regime curve plus the term of Kennedy (2019), Appendix 8.2, Lemma 3, which Kim,
Kennedy and Naimi (2021), Appendix F, prove for a general intervention distribution. That term
needs the derivative of $g^*$ with respect to $P$. A user-written density supplies none, so the
part needs a declared family with its derivative. For a declared family it is a natural extension.
For an arbitrary user density it stays refused".

### M6. X64(c), line 1575: a known stochastic density already has a read base

Wrong: "A source read is needed before the contract". references.md records Kennedy (2019),
Appendix 8.2, Lemma 2 ("the curve of a known stochastic intervention"), with Kim et al. (2021),
Lemma F.2, as its proof. The step also omits the support condition.

Fix text: "the curve of Kennedy (2019), Appendix 8.2, Lemma 2:
$g^*(A \mid W)/g(A \mid W)\,(Y - \bar Q(A, W)) + \int \bar Q(a, W) g^*(a \mid W)\,da - \psi$. The
contract requires $g^*(\cdot \mid W)$ to be absolutely continuous with respect to $g(\cdot \mid W)$,
with a bounded ratio, and it states the error of the integral over $a$". Grid: natural extension.

### M7. X61(c), line 1527: the request omits `msm`, and "target" is the wrong word

Wrong: `tmle.py:1550-1566` refuses `rr`, `or` and `msm` under `cv_evaluation=True`, and it names
X61. The part lists only `rr` and `or`. Also, "The target is the ratio of fold averages" mislabels
an estimator choice. Both forms estimate the same population ratio.

Fix text: "| (c) | `cv_evaluation=True` with `rr`, `or` or `msm=` | the delta method on the
fold-evaluated arm means for a ratio, and a fixed full-rank projection of those means for an MSM.
The estimator is the ratio of the fold averages, not the fold average of the fold ratios |".

### M8. X61(d), line 1528: a read source outlines the `oat` fold average, and F18 and F19 hold it

Wrong: "No read source derives it". F19 records Benkeser, Cai and van der Laan (2020),
arXiv:1901.05056v1, Appendix D. Appendix D outlines the $(1/V)\sum_v$ fold average for the
cross-fitted outcome-adaptive C-TMLE and states no theorem. Selector-path inference is F18.

Fix text: "| (d) | ... | for `strategy="oat"`, the fold average that Appendix D of
arXiv:1901.05056v1 outlines without a theorem ([F19](#f19-...)). For the selector paths, see
[F18](#f18-...) |". Move the part as B1 says.

### M9. X62(c), line 1544: the weight transport needs the declared mechanism to be the tilted one

Wrong: "The chain rule with a known weight carries the step". `dr-tmle/supported-estimands.md`
("Why `weights=` transports") needs the mechanism that the reductions condition on to be the $P_w$
mechanism. Weighted loss gives that only for a fitted mechanism. The randomized route reads a
declared $g_0$. `point-treatment-tmle.md` ("Weights", line 674) says that the declaration equals the
tilted-law mechanism only when the weights depend on $W$ alone. The part also names no base
locator.

Fix text: "known weights in each targeting equation, with the reduced regressions and $\pi$ fitted
under weighted loss, as the transport argument of the DR-TMLE supported-estimands page states. The
declared mechanism is the tilted-law mechanism only when the weights depend on $W$ alone. The
contract requires that condition. Base: Díaz and van der Laan (2017), Section 2.1 and Equation
(1)."

### M10. X62(e), (h), (i), lines 1546, 1549, 1550: duplicates of F5, X50(c) and X51(a)

- (e): continuous-dose `DRTMLE` and `CTMLE` fits are modified treatment policies. F5 keeps "C-TMLE
  incremental and modified treatment policies" and "DR-TMLE ... modified treatment policies".
  `validation-methods.md` also cites F5 for continuous-treatment C-TMLE and DR-TMLE.
  `study.py:_variant_roadmap` returns X62 for a continuous design before its `axis == "policy"`
  check, so the code routes F5's claim to X62. Fix: cite F5 in (e), and tell the owner that
  `_variant_roadmap` should test the `policy` and `ipsi` axes before the continuous check.
- (h): the step "the tilt reads $g$, as the incremental target of F5 does" misreads the shipped
  target. `point-treatment-tmle.md` (policy table) and references.md (`lmtp` audit) define
  `RiskRatioTilt` as the `lmtp` `ipsi` rule. That rule is a modified policy on the natural value,
  with a known two-point randomizer, and it "is not the odds tilt of Kennedy (2019)". Its F5
  analogue is the modified-treatment-policy row. Fix: put it in F5 as "risk-ratio tilt, with the
  modified-treatment-policy rows".
- (i): with complete outcomes, the natural-course TMLE returns the sample mean and the curve
  $Y - E[Y]$ exactly (`evidence.md`, `ey_obs` row). This part is the $\Delta \equiv 1$ case of
  X50(c) and X51(a). For `CTMLE` the arm mean has no interval (F18, F19), so the stack gives points
  only. Fix: "the $\Delta \equiv 1$ case of X50 part (c) and X51 part (a). C-TMLE gives points
  only, as X51 states" or fold it into those parts.

### M11. X63(a) and X63(f), lines 1558 and 1563: by their own step text these are not gaps

Wrong: each step says that the law of $A$ given $W$ "is not identified when the recording reads
$A$". `scope-and-refusals.md` classifies the same reason as `invalid_declaration` for `policies=`
and `incremental=` with a missing treatment. The shared preflight raises it that way
(`composite.py:580-586`). "Reading a gap correctly" keeps only `implementation_gap` and
`inference_gap` on the roadmap. `policy.py:2010` and `causal_data.py:1460` code the same condition
as `implementation_gap`, which is inconsistent with that preflight.

Fix: remove (a) and (f), and tell the owner to recode the two sites to `invalid_declaration` with
the preflight's sentence. If the owner wants a route, write it as a new declaration: "under the
declared condition that the recording does not read $A$ given $W$, the recorded rows identify the
law of $A$ given $W$." Then the open step is the observed-data curve under that coarsening. Mark
it pending source read.

### M12. X66(d), line 1615: a reading for a policy that reads $g$ already ships

Wrong: "A source is needed for that reading". X66 parts are declarations, not estimator claims. X47
accepted declarations on that basis. The shipped incremental replay already declares a reading for
a policy that reads $g$ ("mechanism rebuilding", `test_simulated_confounding_incremental.py`,
`validation-methods.md` line 1221). The shipped continuous policy replay applies a known rule to the
perturbed treatment. `RiskRatioTilt` is such a known rule (see M10).

Fix text: "the contract declares one of the two shipped readings: rebuild the mechanism on each
perturbed draw, as the incremental replay does, or apply the known rule to the perturbed
treatment, as the policy replay does." Grid: "natural extension".

### M13. X64(d), line 1576: "the mechanism term of the tilt node" names the wrong node

Wrong: a `RiskRatioTilt` node is a known-randomizer policy on the natural value (M10), with no
mechanism derivative. The mechanism term belongs to the plan's odds-tilt (`Incremental`) nodes.

Fix text: "a density ratio at each modified-policy or risk-ratio-tilt node inside the cross-fitted
`IPSI` estimator, beside the mechanism term of each odds-tilt node."

### M14. X65(a), line 1591: $E[Y^2]$ is not shipped, and the delta method changes the shipped convention

Wrong: "from the shipped missing-outcome estimates of $E[Y]$ and $E[Y^2]$". No $E[Y^2]$ estimate
ships. A continuous `ey_obs` ships in sample only inside PAR with a fixed `q_bounds`
(`point-treatment-tmle.md`, admitted-fits table). The shipped standardized conversion divides by a
plug-in SD and propagates no SD uncertainty (`evalue.py:_standardising_sd`).

Fix text: "a plug-in population SD $\{\hat E[Y^2] - \hat E[Y]^2\}^{1/2}$, from two natural-course
means under missing at random, of $Y$ and of $Y^2$, each with a fixed `q_bounds`. The plug-in is
used as the shipped conversion uses its SD. The part depends on a continuous natural-course mean."

### M15. X65(c), line 1593: no base locator for an E-value among the treated

Wrong: "The E-value conversion then applies" says that the bounding factor covers a risk ratio in
the treated or the control population. Among the treated only the control-arm counterfactual is
confounded, so the strengths have a different reading. The repo cites Ding and VanderWeele (2016)
only for the total-population factor and the per-arm split of X49. I cannot confirm the
treated-population claim from the repo's sources.

Fix text: "... and the delta method. The E-value conversion needs a cited bound for the causal risk
ratio among the treated, with its reading of the strengths. Until that locator is read, the part
is pending source read." Grid: move (c) to "pending source read".

### M16. X65(d), line 1594: the off-axis ratio duplicates F27's E-value row

Wrong: a derived ratio off the arm axis exists only to feed `evalue`. `evalue.py:467` refuses a
non-arm axis as `invalid_declaration`. F27 records "an E-value for a learned-rule contrast" as
regularity: "A regime contrast is not a contrast of two exposure levels, so the bound needs its own
mapping." The part says "No new theory is needed" for the whole cell.

Fix: split the cell. Keep the method, fold-evaluation and controlled-direct-effect cases as "no
new theory". For the off-axis case, write "the E-value of a regime or policy contrast needs its own
mapping, as F27 records. The derived ratio has no consumer until that mapping exists."

### M17. X67(a) and X67(c), lines 1629 and 1631: some generated effects are not exactly computable

Wrong: the intro says that each process "has a known effect on its generated law". (a) With a
longitudinal outcome process that reads observed time-varying covariates $L_t$, the regime effect
needs the counterfactual law of $L_t$. That law is an unknown part of the observed law, so the
sequential g-formula is not exact. (c) An incremental target needs the true propensity, which is
also unknown.

Fix text (a): "a sequential outcome process that reads the baseline covariates and the treatments
only, or that also generates each time-varying covariate. Then the sequential g-formula on the
generated law gives the effect exactly." Fix text (c): add "An intervention that reads the
propensity, such as an odds tilt, needs a process that also generates the treatment."

### M18. Acceptance lines: no exact-law reductions, and some miss required evidence

Lines 1514, 1532, 1552, 1566, 1581, 1601.

Wrong: X57 sets the pattern "each composition reduces exactly to each standalone fit". The new
lines omit exact reductions where they exist. X63 and X64 make interval claims (X63(b) and (c); X64(b),
(c) and (e)) but require no registered study. Eligibility condition "its own evidence" requires one.
X65(a), (c) and (e) report confidence-limit E-values or bounds, and X65 also requires no study. X61 and
X62 require no pre-fit refusal test, although several of their parts stay refused.

Fix text (add to each):

- X60: "each setting equals the logistic iterative stacked fit to solver tolerance at a finite law".
- X61: "a pre-fit refusal test for each request that stays refused".
- X62: "part (i) equals X50 part (c) and X51 part (a) at $\Delta \equiv 1$; a pre-fit refusal test
  for each request that stays refused".
- X63: "a two-level intermediate equals the shipped binary controlled direct effect; a fit with no
  covariates equals the unadjusted arm means exactly; a registered study for each interval claim".
- X64: "a two-point continuous randomizer equals the shipped finite randomizer; a known density
  equal to a shift's density reproduces the shift fit; a registered study for each interval claim".
- X65: "a registered study for each part that reports a confidence limit".

## Minor

- m1, line 1547, X62(f): `composite.py:696-703` is reached only by an estimator that is not `TMLE`,
  `DRTMLE` or `CTMLE`. The package has no fourth `TMLE` subclass. `_assessment_method` is set only
  in `tmle.py`, `drtmle.py` and `ctmle.py`. Fix: "a future method other than `TMLE`, `DRTMLE` and
  `CTMLE`. No shipped method reaches this refusal."
- m2, lines 1502 and 1509, X60: "settings that the ordinary in-sample `TMLE` accepts" and "The
  in-sample `TMLE` ships each setting" are false for the natural course. `tmle.py:2357-2378`
  refuses the three settings in sample too. "The contract states that the submodel solves the same
  stacked score" is not in the stacked contract. The Variations table (`point-treatment-tmle.md`
  line 580) states it for in-sample options. Fix: "The in-sample `TMLE` ships each setting for arm
  targets. `point-treatment-tmle.md` (Estimator options) states that each one solves the same
  score."
- m3, line 1511 and grid line 250, X60(c): "no new theory" means "adds no statistical claim". Weights
  and clusters add an interval claim. Relabel it "natural extension". Name the grouped-fold
  conditions that it inherits (`cv-tmle.md#grouped-folds`: independent clusters, equal sizes, no
  interference, remainder rates; F22).
- m4, line 1559, X63(b): "A known nuisance removes its term" is imprecise. The $(g - g_0)$
  remainder term vanishes. The curve stays valid but is not efficient in the known-$g$ model, as
  `point-treatment-tmle.md` says for the ATT. The part adds an interval, so relabel it "natural
  extension". Restrict it to policies whose definition does not read $g$.
- m5, line 1574, X64(b): name the base. Use Díaz, Williams, Hoffman and Schenck (2023), Section 2,
  journal page 849, and Theorem 3, as natural-extension verdict (c). State that the quadrature error
  must be $o_P(n^{-1/2})$.
- m6, line 1577, X64(e): the grid labels the whole part "natural extension", but its learned
  mechanism weight needs a source. Split the label.
- m7, line 1578, X64(f): "no new theory" holds for the catalog row only. Each pair inherits the
  readiness of the item that holds it. CTMLE ATT, for example, is F5 regularity.
- m8, line 1545, X62(d): `evaluation=` is "no new theory" (a diagnostic), but the grid lists all of
  (d) as needing a source. Split the label.
- m9, line 1529, X61(e): F27 records the missing fold-evaluated DR-TMLE for the learned-rule value.
  Write "as F27 records for the learned-rule value". F27 says nothing about
  `targeting_scheme="fold"`.
- m10, line 1595, X65(e): `_REPEATS_REASON` objects to a coordinatewise median of influence terms.
  Add: "Each draw shares the first-order curve, so the median bound uses that curve, not a
  coordinatewise median of influence terms." X53(b) carries the TMLE point only. State that
  $\hat\sigma^2$ and $\hat\nu^2$ are each asymptotically linear with common limits.
- m11, line 1598, X65(h): state the spread-column reading at $\gamma \neq 0$ (`plugin_` names, no
  interval), as part (g) and X57(d) do.
- m12, line 1616, X66(e): add the dependency on X62(e) for continuous fits under `DRTMLE` or
  `CTMLE`. "a method that it does not cover" has an unclear "it". Write "a method that the replay
  does not cover".

## STE notes (new text only)

- "research", "needs a source" and "Until a source is read" (lines 1512, 1528-1530, 1542, 1545,
  1558): undefined status words, and a passive verb. Use the defined readiness labels (B1).
- Line 1542: "loses its base" adds no verifiable content. Write "the reduced-dimension correction
  needs $\hat g \to g_0$, which C-TMLE does not give".
- Line 1594 (X65(d)) and line 1616 (X66(e)): each request cell joins four requests in one
  sentence. Split them into rows (one idea per sentence).
- X63 and X64 have no intro sentence that names the refusing modules, unlike X60, X61, X65, X66
  and X67. Add one.
