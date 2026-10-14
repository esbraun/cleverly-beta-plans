# RM43 group E: estimands and compositions (F3, F6, F17, F27)

Review of cleverly-tmle `main` at `bb7a0ce`, read-only. Reviewer: group E agent, 2026-10-14.
The brief and the coordinator's addendum apply (verbatim refusal text with `file:line`, a search
log behind every "no source found", a step table, a reconciliation with `docs/references.md`, the
F27 split and red-cell coupling, and no new reason codes or statuses).

## How the sources were read

Direct `curl` to arxiv.org, ebi.ac.uk and other hosts was refused by the egress proxy (HTTP 403,
policy). Every first-hand read below went through the WebFetch tool. That tool extracts the text of
the page or PDF and answers questions about it. The quotes are the strings that the tool returned
from the document text. Each one is short. The synthesis step should spot-check the decisive
quotes (marked **decisive**) against the PDF before the verdict page cites them.

One read failed: PMC8536652 (an article found by a search for separable effects with time-varying
covariates) returned a reCAPTCHA page, and its Europe PMC mirror returned HTTP 429 with an
instruction not to retry. Its contents are unknown, and nothing below rests on it.

| short name | source | version read | used for |
| --- | --- | --- | --- |
| Young 2020 | Young, Stensrud, Tchetgen Tchetgen & Hernán, *A causal framework for classical statistical estimands in failure-time settings with competing events*, Stat Med 39(8):1199-1236, DOI 10.1002/sim.8471 | arXiv:1806.06136v3 (7 Nov 2019) | F3 (a) |
| Stensrud 2022 | Stensrud, Young, Didelez, Robins & Hernán, *Separable effects for causal inference in the presence of competing events*, JASA 117(537):175-183 | arXiv:1901.09472v2 (4 Nov 2019) | F3 (b) |
| Stensrud 2021g | Stensrud, Hernán, Tchetgen Tchetgen, Robins, Didelez & Young, *Generalized interpretation and identification of separable effects in competing event settings* | arXiv:2004.14824v1, **abstract only** | F3 (c), no verdict weight |
| M&S 2023 | Martinussen & Stensrud, *Estimation of separable direct and indirect effects in continuous time*, Biometrics 79(1):127-139 | arXiv:2008.13126v1 (30 Aug 2020) | F3 (b), comparator and continuous-time EIF |
| Wang 2025 | Wang, van der Laan (L.), Petersen, Gerds, Kvist & van der Laan (M.), *Targeted maximum likelihood based estimation for longitudinal mediation analysis*, J Causal Inference 13(1), DOI 10.1515/jci-2023-0013 | arXiv:2304.04904v1 (11 Apr 2023; the only version listed) | F3 (b) base |
| Díaz 2024 | Díaz, Hoffman, Hejazi & Williams, *Causal survival analysis under competing risks using LMTPs*, LIDA 30:213-236 | arXiv:2202.03513v3 | F3 (a) objection search |
| D&H 2020 | Díaz & Hejazi, *Causal mediation analysis for stochastic interventions*, JRSSB, DOI 10.1111/rssb.12362 | arXiv:1901.02776v2 (24 Jun 2019) | F6 (b) |
| Hejazi 2023 | Hejazi, Rudolph, van der Laan & Díaz, *Nonparametric causal mediation analysis for stochastic interventional (in)direct effects*, Biostatistics, DOI 10.1093/biostatistics/kxac002 | arXiv:2009.06203v4 (11 Jan 2022) | F6 (b) |
| Kennedy 2019 | Kennedy, *Nonparametric causal effects based on incremental propensity score interventions*, JASA 114(526) | arXiv:1704.00211v3 | F6 (b) |
| vdL&L 2015 | van der Laan & Luedtke, *Targeted learning of the mean outcome under an optimal dynamic treatment rule*, JCI 3(1):61-95 | NIH author manuscript PMC4517487 | F27 |
| L&vdL 2016 | Luedtke & van der Laan, *Statistical inference for the mean outcome under a possibly non-unique optimal treatment strategy*, Ann Statist 44(2):713-742 | IMS reprint arXiv:1603.07573 (section numbers; journal pagination differs) | F27 (1) |
| Hubbard 2016 | Hubbard, Kherad-Pajouh & van der Laan, *Statistical inference for data adaptive target parameters*, IJB 12(1):3-19, DOI 10.1515/ijb-2015-0013 | publisher HTML (De Gruyter Brill, "Article Publicly Available"), OCR-garbled in places | F27 (1) |
| Fava 2026 | Fava, *Cross-fitting under nonregularity: normality and inference via locality* | arXiv:2610.02944v1 (2 Oct 2026) | F27 (1), newer result |

### Reconciliation with `docs/references.md`

| source | entry in `docs/references.md` | action for the synthesis |
| --- | --- | --- |
| Young 2020 | present (line 1633), without locators, cited by a tutorial | add the locators read here: Section 4.1, Equations (5)-(6); Section 5; Section 6.1, Equations (20)-(23); Section 8.1, Equations (36)-(37); Section 7 |
| Stensrud 2022, M&S 2023, Wang 2025, D&H 2020, Hejazi 2023, Fava 2026 | absent | add an entry for each one that a moved row or a kept row cites, with the version read |
| Stensrud 2021g | absent | add only when it is read first-hand (abstract-only here) |
| Díaz 2024 | present (line 1486), arXiv v3 | none |
| Kennedy 2019 | present, arXiv v3 | none |
| vdL&L 2015 | present (line 589), PMC4517487 | none; this review agrees with its Theorem 6 summary |
| L&vdL 2016 (Annals) | present (line 632) | add Section 5.5 and Theorem 5 (the value of the rule estimated on all rows) as read here |
| Hubbard 2016 | present (line 1174), read in the eScholarship manuscript | add: Theorem 1 needs the split-specific influence curve to converge to a limit |
| Scharfstein, Rotnitzky & Robins (1999) | present (line 1820), with no locator and no first-hand read recorded | not read in this review either (JASA, not open access). F6 (a) does not rest on it; see that row |

---

## F3. Additional longitudinal estimands

### Claim and refusal

The grid row stops "target-specific identification, influence function, targeting construction,
and inference conditions" for "competing-event interventions and other longitudinal estimands".
No refusal in `src/` cites F3 (`grep -rn "F3\b\|f3-additional" src/` returns nothing). The one
refusal of a competing-event intervention calls itself a different question, not an F3 stop:

`src/cleverly/longitudinal/estimator.py:378-385`, the `"eliminate"` entry of `_REFUSED`:

> "eliminating the competing events is a different estimand, not a setting on this one. What is
> reported here is the cause-specific cumulative incidence with the competing causes left alone,
> so a competing event is part of the history and enters the clever covariate's indicator.
> Removing it would make it an intervened node: a further factor per node in the denominator, and
> its own no-unmeasured-confounding and positivity assumptions to state"

Pinned by `tests/unit/test_refusals.py:161` (`Row("eliminate", "a different question", ...)`) and
`tests/e2e/test_ltmle.py:989` (`("eliminate", "different estimand")`). It is a refusal, not an
inference status. `docs/technical-reference/scope-and-refusals.md:323` lists it under "A different
question".

| sub-claim | what is stopped |
| --- | --- |
| F3 (a) | the risk of one cause under an intervention that eliminates the competing events (Young 2020's "controlled direct effect"), discrete time |
| F3 (b) | separable direct and indirect effects (Stensrud 2022) with baseline covariates, discrete time |
| F3 (c) | separable effects with time-varying common causes |
| F3 (d) | "other longitudinal estimands", a catch-all with no named claim |

The non-absorbing repeated outcome under a tilt is already X32, so it is not a sub-claim here.
The total effect (the cause-specific cumulative incidence with competing events left alone) ships.

### Sources read

- **Young 2020** (arXiv v3). Section 4.1, Equations (5)-(6): the risk under elimination of
  competing events, Pr[Y^{a,d=0}_{k+1} = 1], and "The contrast (6) is a (controlled) direct
  effect". Section 4.2, Equations (7)-(8): the total effect. Section 5: **decisive** "For these
  estimands, Dk+1 is a censoring event because, for individuals who experience a competing event by
  k + 1,". Section 6.1: exchangeability (20) for censoring and the competing event jointly given
  $L_k$ and the past, positivity (21), consistency (22), and the g-formula (23) conditional on
  $C_{k+1} = D_{k+1} = 0$; IPW forms (24)-(25) with weights $W^C_k \times W^D_k$. Time-varying
  $L_k$ is allowed (Section 2). Section 8.1, Equations (36)-(37): parametric g-formula and IPW for
  the direct effect, and **decisive** "with double-robust properties follow from previous work by
  treating competing events like loss to follow-up". Section 7: the direct effect "is only
  well-defined ... if there exist sufficiently well-defined interventions to eliminate losses to
  follow-up and competing events". Section 9.2: "elimination of the competing event is impossible,
  which makes these effect estimates ill-defined" in the prostate-cancer example.
- **Díaz 2024** (arXiv v3), objection search. Section 1: "identification of the marginal
  cumulative incidence entails considering interventions that eliminate the competing event", and
  "This assumption is not required to identify the cause-specific cumulative incidence, which is
  the focus of this work." Section 2.1 "extends the identification result of Young et al. (2020)".
  The paper records no defect of the censoring treatment; it chooses the other estimand.
- **Stensrud 2022** (arXiv v2). Section 5.1: identifiability conditions, including the dismissible
  component conditions $\Delta 1$ and $\Delta 2$. Section 5.2, formula (5): "Under the
  identifiability conditions in Section 5.1, we identify" $\Pr(Y^{a_Y, a_D}_{k+1} = 1)$ as a
  g-functional with the event hazard at $A = a_Y$ and the competing-event hazards at $A = a_D$.
  Section 5.4, formula (7): censoring. Section 6 and 6.1: a parametric g-formula ("we can
  consistently estimate (7) using a parametric g-formula estimator") and two IPW estimators, with
  bootstrap intervals (Section 6.2, Appendix F). No influence function or efficient estimator. The
  stated future work: "In future work, we will generalize our approach to allow for time-varying
  covariates." Covariates are baseline only.
- **M&S 2023** (arXiv v1). Section 3, before Equation (3): "We impose no structure on P and show in
  the Appendix that the efficient influence function is" (Equations (3), (4), (6); derivation in
  Section 8.1, Equation (18)). Baseline covariates only, continuous time, one-step estimator
  (Equation (7)). Section 3.1: "consistent if two out of the three possible working models are
  correctly specified". Section 4.2 gives an expansion "under appropriate conditions" without a
  numbered theorem, and recommends the bootstrap: "Instead we recommend using the non-parametric
  bootstrap procedure to estimate the variance". No discrete-time version.
- **Wang 2025** (arXiv v1). Section 2.1: the mediator is forced "to follow the distributions of the
  control intervention counterfactuals", $Z_t \sim \Gamma^{\bar a'}_t$, the conditional law of
  $Z_t$ given its parents $(\bar R_t, \bar Z_{t-1}, \bar L_{t-1})$ under $\bar a'$. Theorem 3.1,
  Equation (2): the identified g-formula, with the $L_t$ and $R_t$ factors at $\bar a$ and the $Z_t$
  factors at $\bar a'$. Section 2.3: competing risks as event-type counting processes inside
  $L_t$ ("Suppose $Y_t \in L_t$"). Theorem 3.2 (Section 3.4): "Efficient influence curve (EIC)".
  Section 5.3: TMLE, "Asymptotic linearity of $P_n^*$ is achieved for" conditions (B1)-(B2), (B3)
  for efficiency. Discrete time, time-varying covariates.
- **Stensrud 2021g** (abstract only, no verdict weight): weaker conditions that "allow for
  time-varying common causes of the event of interest, the competing events and loss to
  follow-up", with "semi-parametric weighted estimators".

Search log. (1) "separable effects competing events efficient influence function discrete time
targeted maximum likelihood multiply robust estimator" (extended): found Wang 2025, the
illness-death paper of Breum et al. (LIDA 2024, PMC10764601, not read), and continuous-time
competing-risk TMLE papers (Rytgaard et al.), none on separable effects in discrete time. (2)
"separable effects time-varying OR discrete time semiparametric efficient estimator influence
function competing events 2023-2025": found Stensrud 2021g and PMC8536652 (unreadable, above). No
search found a discrete-time separable-effects TMLE stated for that target by name.

### Route analysis

**F3 (a), eliminated competing events.** Identification is published (Young 2020, Section 6.1,
Equation (23)). The identifying functional is the censoring g-formula with the competing event as
a censoring event (Section 5). The estimator is the package's own censored LTMLE, applied to the
composite censoring indicator $\tilde C_t = 1\{C_t = 1, D_t = 0\}$. Young 2020, Section 8.1, names
exactly this route for doubly robust estimators. The shipped test
`tests/unit/test_influence_gateaux_competing.py:498-528` already builds this recoding and shows that
it moves the estimate by more than $10^{-2}$ from the total effect.

| step | standard-step row | note |
| --- | --- | --- |
| identification of the eliminated-event risk | none needed: Young 2020, Section 6.1, Equation (23) | exchangeability and positivity for the competing event are new *assumptions*, not a new argument |
| the competing event as a censoring node | an indicator reduction to the composite $\tilde C_t$ | Young 2020, Section 5, and Section 8.1 |
| the estimator and its interval | the shipped censored LTMLE base (Díaz, Williams, Hoffman & Schenck 2023, Theorem 3, as the longitudinal contract cites it) | no change of argument |

Objection search: Díaz 2024 chooses the total effect and records no defect. Young 2020, Sections 7
and 9.2, records an *interpretation* concern (the elimination may be ill-defined). That is a
statement about the meaning of the target in an application. It is not an identification,
regularity or asymptotic gap, so it goes in the contract text, not in the verdict. Comparator: R
`lmtp` (pinned 1.5.4) can fit the recoded censoring data. That comparison is a related-component
comparison only, because it checks the censoring machinery, not the recoding.

**F3 (b), separable effects, baseline covariates.** Identification is published (Stensrud 2022,
Section 5.2, formula (5)). The identified functional has the event-of-interest factors at $a_Y$
and the competing-event factors at $a_D$. That is the g-formula of Wang 2025, Theorem 3.1, with
$Z_t := D_t$ (the competing event as the "mediator"), $\bar a := a_Y$ held over the nodes,
$\bar a' := a_D$, $R_t$ empty, and $Y_t \in L_t$. Wang 2025 gives the EIC (Theorem 3.2) and a TMLE
(Section 5.3). M&S 2023 gives the continuous-time EIF of the same target and confirms the
robustness structure. So the target and an estimator are published; the remaining work is a
matching of constructions, which is the "source audit" readiness label. The match has three
checks: (i) Wang 2025's within-node order puts $Z_t$ before $L_t$, so $D_t$ before $Y_t$, which is
the order of Young 2020 and Stensrud 2022; (ii) the conditional law $\Gamma_t$ conditions on the
event-free history, as formula (5) does; (iii) the asymptotic-linearity conditions (B1)-(B2) of
Section 5.3 are stated for HAL-based fits and must be restated for the package's learners.

| step | standard-step row | note |
| --- | --- | --- |
| identification of $\Pr(Y^{a_Y, a_D}_{k+1} = 1)$ | none needed: Stensrud 2022, Section 5.2, formula (5), under $\Delta 1$, $\Delta 2$ | the dismissible-component conditions are untestable assumptions |
| the identified functional as a Wang 2025 g-formula | an equality of functionals, checked term by term (source audit) | not a standard-step row: it is a match of a published method to a published identification |
| EIC and TMLE | none needed: Wang 2025, Theorem 3.2 and Section 5.3 | |
| the contrast over $(a_Y, a_D)$ and over horizons | linearity; a fixed-dimension stack | |

Comparators: Stensrud 2022's IPW estimators (Section 6.1) and g-formula, as a different estimator of
a shared target; M&S 2023's one-step on a fine grid, as a related target (continuous time).

**F3 (c), separable effects with time-varying common causes.** Stensrud 2021g gives the
identification (abstract only here). A candidate route treats the components of $L_t$ that act
through $A_D$ as further "mediator" nodes of Wang 2025. This review did not read Stensrud 2021g
first-hand, so it cannot map the identification formula to Wang 2025's g-formula. No verdict rests
on an abstract. The honest reading is "pending source read", not "new theory".

**F3 (d), the catch-all.** "Other longitudinal estimands" names no target. A grid row with no
claim cannot be reviewed, and it keeps nothing out of the package that a named row does not.

### Verdict

| sub-claim | verdict |
| --- | --- |
| F3 (a) | **move: established method** (Young 2020 identification; the shipped censored LTMLE estimator) |
| F3 (b) | **move: established method**, readiness "source audit" (Stensrud 2022 identification; Wang 2025 EIC and TMLE) |
| F3 (c) | **keep, provisional**: pending a first-hand read of Stensrud 2021g. The grid text must say "pending source read", and the next review reads it. No objection is recorded |
| F3 (d) | **remove from the grid**: no claim. A future estimand enters as its own row |

### Action

New row, F3 (a): **"Risk under eliminated competing events"**, milestone after beta (or B5 if a
beta analysis needs it), readiness "published support".
- Target: $\Pr(Y^{a, \bar d = 0}_k = 1)$ for each cause, regimen and horizon, and its contrasts.
- Assumptions: Young 2020, Section 6.1, Equations (20)-(22), with the competing event in the
  exchangeability and positivity conditions; the ordering $C_t, D_t, Y_t$ inside a node.
- Construction: `LTMLE(..., eliminate=...)` (or a cause list) composes
  $\tilde C_t = 1\{C_t = 1, D_t = 0\}$ and fits the shipped censored recursion. The contract states
  the interpretation caution of Young 2020, Sections 7 and 9.2.
- Inference: the shipped LTMLE interval and its conditions, applied to the composite censoring.
- Evidence: an exact-law truth for the eliminated risk in `tests/discrete_law_competing.py` (the
  g-formula with the competing hazard set to zero); a Gateaux witness of the curve; the existing
  nonzero witness (eliminated minus total effect, more than $10^{-2}$); a mutation control that
  drops the $D_t$ factor from the censoring product and fails; a registered study.
- Refusal change: `_REFUSED["eliminate"]` names the new row until it ships. The two pins
  (`tests/unit/test_refusals.py:161`, `tests/e2e/test_ltmle.py:989`) change their expected text.

New row, F3 (b): **"Separable effects of a baseline treatment"**, milestone after beta, readiness
"source audit".
- Target: $\Pr(Y^{a_Y, a_D}_k = 1)$ for the four $(a_Y, a_D)$ pairs; the separable direct and
  indirect effects by linearity.
- Assumptions: Stensrud 2022, Section 5.1, with $\Delta 1$ and $\Delta 2$; baseline covariates only;
  positivity of both arms given $W$.
- Construction: the Wang 2025 TMLE with $Z_t := D_t$. The audit records checks (i)-(iii) above.
- Evidence: an exact-law truth from formula (5); a witness with $a_Y \neq a_D$ whose value differs
  from both total-effect arms; a mutation that evaluates the competing hazard at $a_Y$ and fails; a
  registered study, with Stensrud 2022's IPW as a different-estimator comparison.
- No current refusal names it, so the change adds a refusal only if a keyword is added.

Rescoped grid text for F3 (c): missing result "a first-hand read of the identification of separable
effects under time-varying common causes (Stensrud et al., arXiv:2004.14824), and its mapping to an
efficient estimator"; current boundary "baseline-covariate separable effects once the F3 (b) row
ships; the total effect and the cause-specific incidence ship now". Kind: identification (pending
source read; possibly no gap).

---

## F6. MNAR and incremental-intermediate compositions

### Claim and refusal

| sub-claim | refusal (verbatim, `file:line`) | pin |
| --- | --- | --- |
| F6 (a) the MNAR missingness tilt on a continuous-dose shift fit | `src/cleverly/sensitivity/missingness.py:158-172`, `_refuse_continuous`: "missingness_tilt is written for the arm-indexed estimands; this fit declared a continuous dose with policies= and reports ey_policy/ate_policy. The tilt re-mixes the targeted Qbar at each arm under a moved missingness mechanism, and a shift's plug-in is Qbar at the dose the policy assigns rather than at an arm -- so the tilt would have to move pi at that dose too, and whether the tilted parameter is still the shift parameter under a non-ignorable mechanism has not been derived here. ..." | `tests/unit/test_capability_row_predicates.py:120` (`"shift+missing": "continuous"`) and `TestTheTiltRowsReadTheCallsPredicate`. Both capability rows read `unavailable` with this sentence |
| F6 (a') the MNAR tilt on an incremental fit (adjacent; not cited to F6) | `missingness.py:175-189`, `_refuse_incremental`: "... Whether the tilted parameter is that alternation's fixed point has not been derived, so reporting a curve would be guessing. ..." | `test_capability_row_predicates.py:121` |
| F6 (b) `incremental=` with `intermediate=` (controlled direct effect under a tilt) | `src/cleverly/estimators/tmle.py:2822-2829`, `_check_incremental`: "incremental= and intermediate= are not combined. A controlled direct effect under a tilt of the treatment mechanism is a parameter this package has not written down, and reporting one would mean guessing at its influence function. docs/roadmap.md F6 tracks it." | `tests/unit/test_refusals_before_the_nuisance_fit.py:388-389` (cites `F6`) |

Note: neither tilt sentence cites F6 although the roadmap's F6 contract says "Both tilt rows of a
shift fit read `unavailable`". The synthesis should make the citation consistent with the outcome.

### Sources read

- **The shipped tilt** (`src/cleverly/sensitivity/missingness.py:1-60`;
  `docs/technical-reference/validation-methods.md:1657-1690`). The law is
  $E(Y \mid \Delta = 0, A = a, W) = \operatorname{expit}\{\operatorname{logit} \bar Q(a, W) + \gamma\}$,
  so the full-data regression is
  $\bar Q_\gamma(a, W) = \pi(a, W)\bar Q(a, W) + \{1 - \pi(a, W)\}\operatorname{expit}\{\operatorname{logit}\bar Q(a, W) + \gamma\}$.
  The module docstring: "the confidence intervals on the curve treat $\gamma$ as known and reuse the
  MAR standard error". The curve away from $\gamma = 0$ is a plug-in that reuses the targeted
  $\bar Q^*$ (validation-methods.md:1677-1679). The tilt is a sensitivity *law* with a plug-in
  sweep. The package claims no influence function for it, even on the arm axis.
- **Scharfstein, Rotnitzky & Robins (1999)**: not read (not open access), and not read first-hand
  by the package either (references.md:1820 has no locator). F6 (a) does not need it, because the
  step below reuses the package's own pointwise law.
- `_mechanism_designs` and `_mechanism_columns` (`src/cleverly/estimators/_nuisance.py:1087-1127`):
  on a shift path the missingness mechanism is already predicted at the observed dose and at each
  shifted dose ("On a shift path it is the observed dose **and** each shifted one").
- **D&H 2020** (arXiv v2). Equation (5) splits $E\{Y(A_\delta) - Y\}$ into population intervention
  direct and indirect effects with a *natural* mediator; Example 2 and Corollary 1 cover the binary
  incremental tilt; Theorem 2 gives the EIF; no mention of controlled direct effects or MNAR.
- **Hejazi 2023** (arXiv v4). Section 2: "appropriate for incremental interventions on the
  propensity score for binary A". Equation (6): stochastic *interventional* direct and indirect
  effects, with the mediator drawn from a distribution ("we term stochastic interventions on the
  mediator Z interventional"). Theorem 2 (EIF), Lemma 3 (binary incremental), Theorems 3 and 4
  (one-step and TMLE), conditions (C1)-(C4). No controlled direct effect.
- **Kennedy 2019** (arXiv v3). Appendix 8.1, Lemma 1, takes a "general stochastic intervention in
  which treatment at time t is randomly assigned according to distribution function
  $Q_t(a_t \mid h_t)$"; Lemma 2 "Suppose Q is a known stochastic intervention not depending on P";
  Lemma 3 "Suppose Q depends on P". Section 3.2, Assumptions 1 and 2: consistency and
  $A_t \perp Y^{a_T} \mid H_t$. Section 6 lists no mediation item.
- **Shipped verdict (s)** (`natural-extension-verdicts.md`, row (s)), with
  `longitudinal-tmle.md:1032-1243`: tilt nodes beside label nodes in one `IPSI` plan ship
  ("`DynamicRegimen("tilt then stop", (Incremental(2.0), 0))`"); `IPSI_POINT_REFUSAL`
  (`src/cleverly/methods.py:82-85`) says "or pass a one-node panel", so a short panel is accepted.
  The intermediate $Z$ is binary (`src/cleverly/data/causal_data.py:20`, `encode_binary`).

Search log for F6 (a): "sensitivity analysis outcome missing not at random modified treatment policy
OR stochastic intervention OR incremental propensity score influence function" (extended). Results:
unmeasured-confounding sensitivity for stochastic and incremental interventions (arXiv:2411.14285,
arXiv:2601.17779), and generic MNAR tutorials. None treats a missing-not-at-random *outcome* under
a shift. So no published composition was found. The route below does not need one.

### Route analysis

**F6 (a), the MNAR tilt on a shift.** This row is definitional: the tilt is a sensitivity law and a
plug-in sweep, with no inference claim beyond the shipped "MAR standard error at fixed $\gamma$"
caveat. The question is whether a bounded adaptation of the shipped law defines the shift curve.
It does. The shipped law states $E(Y \mid \Delta = 0, A = a, W)$ for every $a$, so it defines the
full-data regression $\bar Q_\gamma(a, W)$ at every dose. The shift parameter is identified by
$E\{\bar Q_{\text{full}}(d(A, W), W)\}$ (the modified-treatment-policy g-formula that the package
already fits), which needs the full-data regression at the shifted dose only. So under the tilt
the parameter is $\psi_\gamma = E[\bar Q_\gamma(d(A, W), W)]$. That answers the refusal's open
question: the tilted parameter is the shift parameter of the tilted full-data law. The refusal's
other point, "the tilt would have to move pi at that dose too", is an implementation statement,
and the package already predicts $\pi$ at each shifted dose.

| step | standard-step row | note |
| --- | --- | --- |
| the pointwise law at each $a$ | the shipped definition (no new law) | `missingness.py` docstring |
| evaluation at $a = d(A, W)$ and averaging | the chain rule (a known smooth map $h_\gamma(\bar Q, \pi)$ inside the MTP g-formula) | point curve only |
| contrasts between policies | linearity | |
| the interval columns | the shipped caveat, unchanged: $\gamma$ known, the MAR standard error reused | no new claim |

`arm_gamma=` has no meaning on a dose; a dose-indexed direction would be a new modelling choice and
should refuse. The same reading covers F6 (a'): the incremental parameter under the tilt is
$E\{\sum_a q_\delta(a \mid W)\bar Q_\gamma(a, W)\}$, and $q_\delta$ reads $g$ only, which the tilt
does not move. The plug-in reads the targeted $\bar Q^*$ and $g^*$ of the $\gamma = 0$ fit, as the
arm tilt does. "Whether the tilted parameter is that alternation's fixed point" is not a question
for a plug-in sweep, which does not retarget at each $\gamma$.

**F6 (b), a controlled direct effect under a tilt.** The target is $E\{Y(Q_\delta, z)\}$: draw $A$
from $q_\delta(\cdot \mid W)$ and set $Z = z$. With no intermediate confounder (the package's
point-treatment CDE assumes none), it is the mean of a two-node plan on the panel
$(W, A_1 = A, A_2 = Z, Y)$: a tilt node at $A_1$, then a label node $Z = z$ at $A_2$, with
$H_2 = (W, A)$. Kennedy 2019, Lemma 1, admits a node-specific $Q_t$; Lemma 2 covers the known label
node and Lemma 3 adds the mechanism term at the tilt node only. Verdict (s) already ships exactly
this plan in `IPSI`. Identification: Kennedy 2019, Assumption 2 at both nodes, which is the
package's CDE exchangeability for $Z$ given $(A, W)$; positivity at the label node
$P(Z = z \mid A, W) > 0$; none at the tilt node.

| step | standard-step row | note |
| --- | --- | --- |
| the point-treatment CDE under a tilt as a two-node plan | none: it is the shipped verdict (s) estimator on a two-node panel | API redirection |
| a `TMLE(incremental=, intermediate=)` path, if wanted | the chain rule with a known weight at the label node (the clever covariate gains the factor $1\{Z = z\}/P(Z = z \mid A, W)$), on top of the shipped incremental TMLE | the mechanism term is unchanged, because $q_\delta$ reads $g(A \mid W)$ only |
| missing outcomes (`delta=`) beside it | the censoring factor of `IPSI` (Kim et al. 2021) | as shipped |

Objection search: D&H 2020 and Hejazi 2023 define natural and interventional mediation under a
tilt and do not mention the controlled effect; they record no objection. A natural or
interventional (in)direct effect under a tilt is a *different* estimand, published by Hejazi 2023
(Lemma 3, Theorems 3-4), and it belongs to X5, not to F6.

### Verdict

| sub-claim | verdict |
| --- | --- |
| F6 (a) MNAR tilt on a shift | **move: natural extension** (definitional; a bounded adaptation of the shipped law; no new inference claim) |
| F6 (a') MNAR tilt on an incremental fit | **move: natural extension** (same reading; the refusal cites no F row today) |
| F6 (b) CDE under a tilt | **move: established method via the shipped `IPSI` two-node plan** (verdict (s)); readiness "no new theory" for the redirection; "natural extension" for a `TMLE` path |
| natural or interventional mediation under a tilt | not an F6 claim: **X5** owns it, with Hejazi 2023 added to X5's sources |

### Action

New row, F6 (a)+(a'): **"Missingness tilt on shift and incremental fits"**, milestone after beta,
readiness "natural extension".
- Target: $\psi_\gamma = E[\bar Q_\gamma(d(A, W), W)]$ for each declared policy, and
  $E\{\sum_a q_\delta(a \mid W)\bar Q_\gamma(a, W)\}$ for each tilt; their linear contrasts.
- Assumptions: the shipped tilt law at every dose in the support of $d(A, W)$; response positivity
  at the shifted dose; for the tilt, a shared $\gamma$ (refuse `arm_gamma=` on a dose).
- Construction: `_tilted_psi` reads $\pi$ at the shifted-dose columns that `_mechanism_columns`
  already holds; the incremental branch mixes with $q_\delta(g^*)$.
- Inference: none new. The spread columns keep the shipped caveat (MAR standard error at fixed
  $\gamma$).
- Evidence: $\gamma = 0$ reproduces the fit exactly; an exact-law truth at $\gamma \neq 0$ from
  `tests/discrete_law_shift.py` with a missingness mechanism that depends on the dose; a mutation
  that reads $\pi$ at the observed dose instead of the shifted dose and fails (the nonzero witness
  for "move $\pi$ at that dose").
- Refusal change: rules 5 and 6 of `fit_wide_tilt_refusal` cite the new row until it ships; the pin
  in `test_capability_row_predicates.py` keeps the rule names.

Redirection for F6 (b): the `_check_incremental` message (`tmle.py:2822-2829`) names the fit that
works now: `IPSI(regimens=[DynamicRegimen("tilt, Z=z", (Incremental(delta), z))])` on a two-node
`LongitudinalData` panel with treatment `[A, Z]`, and keeps its failed condition for the `TMLE`
path. If a `TMLE(incremental=, intermediate=)` path is wanted, a new row (after beta, "natural
extension") states the clever covariate above, with an exact-law witness on a law where
$P(Z = z \mid A, W)$ varies with $A$ and a mutation that drops the $Z$ factor. The pin at
`test_refusals_before_the_nuisance_fit.py:388-389` changes its expected citation.

---

## F17. Joint point-treatment parameter axes

### Claim and refusal

| sub-claim | refusal (verbatim, `file:line`) | pin |
| --- | --- | --- |
| F17 (a) two intervention keywords in one `TMLE` (`interventions=`, `policies=`, `incremental=`) | `src/cleverly/estimators/tmle.py:974-983`: "{keywords} each declare what this fit's counterfactuals are -- a regime assigns a distribution over the arms from W alone, a shift moves the dose the unit actually received, and an incremental intervention tilts the odds of the mechanism that was already there -- and one fluctuation cannot solve their score equations at once. Fit them separately. docs/roadmap.md F17 tracks this stop." | `tests/unit/test_intervention_kind_refusals.py:354` (`test_the_constructor_refuses_a_mixed_keyword`); `tests/unit/test_ipsi_fit.py:110-112` |
| F17 (b) `msm=` with an intervention keyword | `tmle.py:997-1017`: "msm= and {other} cannot be combined. A working model summarises the counterfactual means with p score equations, one per term, and {other} replaces what those means are; one fluctuation cannot solve both. A working model over declared regimes is a coherent estimand and is not implemented -- its design would have to be indexed by regime rather than by arm. docs/roadmap.md F17 tracks this stop." (plus the one-node `LTMLE` redirect for `policies=`) | `tests/unit/test_ipsi_fit.py:114-123`; `tests/unit/test_ctmle.py:1364` |
| F17 (c) a typed estimand set holding two kinds | `src/cleverly/interventions/base.py:574-580`, `refuse_mixed_interventions`: "... One fit estimates one intervention kind, and docs/roadmap.md F17 tracks a joint request." | `test_intervention_kind_refusals.py:119-175, 317-337` (every row expects `F17`) |
| F17 (d) `learned_rule=` beside `policies=`, `incremental=` or `msm=` | `src/cleverly/interventions/learned.py:363-367`: "Another parameter axis (...) needs a fit of its own, because one fluctuation cannot solve the score equations of two axes (F17 in docs/roadmap.md)" | `tests/unit/test_learned_rule_refusals.py:172-177` |

All four are refusals before any learner. None is an inference status.

### Sources read

F17 cites no source. The decisive steps are rows of the standard-step table, which "needs no
further source". The per-axis bases are already in the shipped contracts: the regime and shift
TMLEs (Díaz, Williams, Hoffman & Schenck 2023, Theorem 3); the incremental TMLE (Kennedy 2019,
Theorem 2, read above); the MSM projection (`msm-projections.md`); the learned-rule CV-TMLE (vdL&L
2015, Theorem 6, read below). The shipped redirections were read in code:
`IPSI_POINT_REFUSAL` ("or pass a one-node panel", `methods.py:82-85`), the `LTMLE` one-node MSM
over modified treatment policies (`tmle.py:1012-1016`), and verdicts (l) and (x) (cross-fitted
longitudinal `msm=`, and `IPSI` with `msm=` over the plan set). Objection search: the grid row and
contract name no source that records a defect. A search of `docs/` found no source cited for "one
fluctuation cannot solve both". `docs/references.md:418-420` records, from Zheng & van der Laan
(2011), Section 2, page 3, that a $d$-variate parameter has a $d$-variate canonical gradient and
that one fluctuation of dimension $d$ solves every equation under the span condition. This review
did not re-read Zheng & van der Laan; the point is recorded only to show the objection is about one
*scalar-per-axis* fluctuation design, not about theory.

### Route analysis

The objection "one fluctuation cannot solve both" is an implementation-design statement. Two
standard constructions answer it. First, fit each axis with its own fluctuation on the same rows
and the same initial nuisances. Each estimate is asymptotically linear under its own theorem, and
the fixed-dimension stack gives the joint law and covariance from the stacked curves. Second, one
fluctuation whose covariate spans every axis's clever covariate solves every score equation at
once. The first one reduces exactly to each standalone fit, which the F17 contract requires.

| sub-claim | steps | standard-step rows | failure or caveat |
| --- | --- | --- | --- |
| (a) two intervention keywords | per-axis TMLE, stacked; cross-axis contrasts | a fixed-dimension stack; linearity | a regime needs arms and a shift needs a dose: a regime beside a continuous shift is ill-posed and keeps a data refusal. The incremental axis keeps its mechanism fluctuation; it must not share $g^*$ with a regime axis, or the regime curve is evaluated at a tilted $g$ (stack separate fits) |
| (b) a working model over declared regimes, shifts or tilts | the stack of (a), then a projection over the declared finite set | a fixed full-rank projection (the table's own example, "an MSM over declared policies") | a working model over a continuum of $\delta$ or shift sizes is a growing target dimension and stays refused (a listed failing example) |
| (b') a working model over arms beside another axis | the MSM fit and the other fit, stacked | a fixed-dimension stack | none |
| (c) a typed set of two kinds | the API form of (a) | as (a) | none |
| (d) the learned-rule value beside another axis | vdL&L 2015 Theorem 6 (fold-local curves) stacked with the other fit's curve | a fixed-dimension stack; linearity | inherits C3 (limiting rule). This is the same argument as X11 part (c), which already holds the contrast with a regime or an arm |

The burden then falls on an objection, and none was found. The `msm=` message itself calls a
working model over declared regimes "a coherent estimand". Two of the compositions already run
through shipped redirections: a working model over modified treatment policies (one-node `LTMLE`
with `msm=`) and over tilts (one-node `IPSI` with `msm=`, verdict (x)).

Comparators: none exact. The standalone fits are the reduction check, which is stronger than a
comparator for the point estimates.

### Verdict

| sub-claim | verdict |
| --- | --- |
| F17 (a), (c) | **move: natural extension** (fixed-dimension stack; linearity) |
| F17 (b) | **move: natural extension** (fixed full-rank projection over a declared finite set); the continuum stays refused as a growing dimension |
| F17 (b') | **move: natural extension** (stack) |
| F17 (d) | **move: natural extension, merged into X11 (c)** (stack under C3) |

### Action

New row: **"Joint point-treatment parameter axes"**, milestone after beta (B5 for part (d) with
X11), readiness "natural extension".
- Target: a fixed finite vector of standalone parameters from two or more axes on one data set,
  their linear contrasts, and a working model over a declared finite set of interventions.
- Assumptions: each axis's own identification and rate conditions; a full-rank realized design for a
  projection; a fixed finite set.
- Construction: one fluctuation per axis (shared initial nuisances; the incremental axis keeps its
  own mechanism update), stacked curves, then the projection's stacked estimating equation.
- Inference: Wald intervals and a simultaneous band from the stacked covariance.
- Evidence: an exact reduction to each standalone fit (to $10^{-12}$); a nonzero cross-axis
  covariance witness on an exact law (for example regime against tilt), and a mutation that zeroes
  the cross block and fails a band-coverage check; a registered study for any simultaneous band.
- Refusal change: the three messages (`tmle.py:974-983`, `tmle.py:997-1017`, `base.py:574-580`) cite
  the new row and keep "Fit them separately" as the alternative; the two-kind-and-continuum refusal
  keeps the growing-dimension reason. `learned.py:363-367` cites X11 (c). The pins listed above
  change their expected citation.

---

## F27. Learned-policy value outside the published conditions

### Claim and refusal

`refuse_learned_rule_composition` (`src/cleverly/interventions/learned.py:482-530`) runs before any
learner; `CausalStudy.identify` runs rows 3 to 9; the capability rows read `unavailable`. The grid
row's table is split here into its sub-requests.

| id | request | refusal (verbatim, `file:line`) | pin |
| --- | --- | --- | --- |
| 1 | an interval at an exceptional law (C3 fails) | none: the interval is reported, and the boundary study measures it (`learned-rule-cvtmle-boundary.md`) | the red cell `cleverly-learned-rule-cvtmle/exceptional/...` in `tests/studies/evidence/red_cells.py:464-470` |
| 2 | the interval at the `weak_blip` law | none, as row 1 | red cell `.../weak_blip/...`, same lines |
| 3 | `repeats` above 1 | `learned.py:468-472`: "the learned-rule value needs one split (repeats=1). Each split defines a different target, and no source aggregates over targets (F27 in docs/roadmap.md)." | `tests/unit/test_learned_rule_refusals.py:147, 547` |
| 4 | the full-refit bootstrap | `learned.py:473-478`: "... Each resample relearns the rules, so each draw has a different target (F27 in docs/roadmap.md)." | `test_learned_rule_refusals.py:148, 548` |
| 5 | a continuous treatment | `learned.py:388-393`: "a learned rule over a continuous treatment is refused. No reviewed source defines a learned rule over a dose for the learned-rule value (F27 in docs/roadmap.md). The learned-rule value needs a binary treatment" | `test_learned_rule_refusals.py:133, 216-218` |
| 6 | `intermediate=` | `learned.py:407-411`: "a learned rule with intermediate= is refused. No reviewed source gives a learned rule for a controlled direct effect (F27 in docs/roadmap.md)" | `test_learned_rule_refusals.py:136` |
| 7 | `weights=` | `learned.py:412-416`: "... Van der Laan and Luedtke (2015) treat unweighted iid rows (F27 in docs/roadmap.md)" | `:137` |
| 8 | `id=` | `learned.py:417-421`: "... Van der Laan and Luedtke (2015) treat iid rows, and no source gives a grouped-split learned-rule result (F27 in docs/roadmap.md)" | `:138` |
| 9 | `strata=` | `learned.py:422-426`: "... No reviewed source gives a stratified learned-rule fluctuation (F27 in docs/roadmap.md)" | `:139` |
| 10 | `CTMLE`, `DRTMLE` | `learned.py:329-335`: "{label} does not estimate the learned-rule value. No collaborative or doubly robust learned-rule result was reviewed (F27 in docs/roadmap.md). ..."; `study.py:3196` (method list) | `test_learned_rule_refusals.py:157-163, 569-575` |
| 11 | sensitivity analyses (E-value, omitted-variable bound, simulated confounding, tilt) | `learned.py:83-88`, `LEARNED_RULE_SENSITIVITY_REFUSAL`: "no sensitivity derivation for the learned-rule value was reviewed (F27 in docs/roadmap.md). The target averages the values of rules learned inside each training fold, and a refit relearns those rules, so a refitted or perturbed fit estimates a different target"; used by `omitted_variable.py:422-428` and `missingness.py:128-138` | `test_learned_rule_refusals.py:610-624` |
| 12 | `refute` | `learned.py:91-95`, `LEARNED_RULE_REFIT_REFUSAL`, via `assessment.py:575-582` | `test_learned_rule_refusals.py:590` |
| 13 | a missing treatment (composite) | `src/cleverly/estimators/composite.py:426-430`: "... no composite derivation for a rule learned from the fit is written here, and the value is cross-fitted (roadmap F27)." | the composite refusal tests in `test_refusals_before_the_nuisance_fit.py` |

Red-cell coupling: `tests/studies/evidence/red_cells.py:67-75` hard-codes the owner `"F27"` with the
anchor `f27-learned-policy-value-outside-the-published-conditions`, and lines 464-470 assign both
boundary-study cells to it; `docs/technical-reference/method-evidence/red-cells.md:46, 81, 162-163`
print the owner. The owner id must stay while row 1 stays in the grid. If the synthesis moves the
`weak_blip` cell (row 2) to an evidence row, it changes `red_cells.py:466-470` and `red-cells.md`
in the same change. If the F27 heading text changes, the anchor in `_OWNER_ANCHORS` changes too.

### Sources read

- **vdL&L 2015** (PMC4517487). Section 1: "For the sake of presentation, we focus on two time point
  treatments in this article"; Section 2: $O = (L(0), A(0), L(1), A(1), Y)$, with a rule for $A(1)$
  that is "only a function of $(A(0), V(1))$"; "Let D be the set of all such rules" (a constant
  rule at the second time point is in this set; the paper does not say so in words). Section 7:
  "our target parameter $\tilde\psi_{0n}$ is defined as the average across these J target
  parameters". Theorem 6: the fold curves converge in $L_2(P_0)$ to $D^*(d_1, Q_{d_1}, g)$ "for
  some $d_1$ ... and possibly misspecified $Q_{d_1}$ and $g$"; Section 7.2: "$d_1$ in the above
  theorem need not be the same as the optimal rule $d_0$". Section 1: "identically distributed
  observations". No observation weights, clusters or strata.
- **L&vdL 2016** (arXiv:1603.07573). Section 4.2: inverse weighting by a standard-deviation
  estimate, a martingale structure, and "We can then apply a martingale CLT for triangular arrays
  to obtain a limiting distribution for our estimator." Section 5: an online one-step estimator of
  the *optimal value* over growing subsets, Theorem 2, condition (C5) $R_{2n} = o_P(n^{-1/2})$.
  Section 5.5 and Theorem 5: coverage for $\Psi_{d_n}(P_0)$, "the data adaptive parameter which
  gives the value of the rule estimated from the entire data set", under (C6)-(C7). No fold-average
  target.
- **Hubbard 2016** (publisher HTML). Theorem 1 (Section 2): $\sqrt n(\psi_n - \psi_{n,0})$ is
  asymptotically normal with variance $(1/V)\sum_v \sigma_v^2$, under the condition that the
  split-specific influence curve converges to a limit, "IC_υ(P0) is a limit influence curve that
  can still be indexed by the split υ". **Decisive** for row 1: the general data-adaptive CV result
  needs a limit too.
- **Fava 2026** (arXiv:2610.02944v1). Example 2 (Section 2): "the estimand $\theta_{\hat\eta}$ is the
  average value of the two learned rules". Theorem 1 (Section 3): asymptotic normality of the
  standardized cross-fit score under a locality condition, Assumption 1(iv), "$\mathrm{Cov}[r_1,
  r_2] \to 0$", without a fixed limit. Section 4, Equation (7) and Theorem 3: an interval with a
  resampling-based correction $\hat\rho_n$ for the dependence between folds. The rule example uses a
  known-propensity IPW score, "in a randomized experiment with known treatment probability"; no
  TMLE, no outcome regression; locality "can fail for parametric models", and the rule learners of
  Example 2 are not verified against Assumption 1. A one-version preprint, twelve days old.

Search log for row 1: (1) the roadmap's sources (vdL&L 2015, L&vdL 2016) re-read; (2) Hubbard 2016
read; (3) "inference value of estimated treatment rule cross-fitting exceptional law non-regular
without convergence of rule studentized confidence interval 2023 2024 2025 arXiv" (extended) found
Fava 2026 and older optimal-value papers. For rows 5, 9, 10 and 11 no further search was run: the
analysis below does not rest on a "no source found" for them.

### Route analysis

The target is data-adaptive: $\tilde\psi_{0n} = V^{-1}\sum_v \Psi_{d_{nv}}(P_0)$. Each step must
keep that target fixed. The useful fact is that, given the training rows, $d_{nv}$ is a known rule,
so every frozen-rule result applies fold by fold under C3.

| id | route | standard steps or the failed condition | verdict |
| --- | --- | --- | --- |
| 1 | an interval without C3 | fails "no new fundamental argument": Theorem 6 and Hubbard 2016, Theorem 1, both need a limit curve; L&vdL 2016 applies its tools to the optimal value and the full-sample rule, not to this target; Fava 2026 covers this target only for a known-propensity IPW score and under an unverified locality condition. A conditional CLT for the targeted, pooled-fluctuation CV-TMLE without a limit is an asymptotic argument of a new kind | **keep: new argument needed** (adaptive-optimum inference). Fava 2026 is the candidate base for a later reading; it also predicts a cross-fold covariance term that the shipped variance omits, consistent with the measured SE ratio 0.82 |
| 2 | `weak_blip` | within C3; Theorem 6 covers it. A finite-sample shortfall at n = 2,000 | **not a theory stop: move to an evidence row** (a registered study at larger n, or a finite-sample variance note) |
| 3 | `repeats` above 1, with the *mean* over a fixed number $S$ of splits | each split $s$ is asymptotically linear for its own $\tilde\psi_{0n,s}$ (Theorem 6 under C3); the mean of $S$ fixed estimates minus the mean of the $S$ targets has the averaged curve | a fixed-dimension stack; linearity. Target: $S^{-1}\sum_s \tilde\psi_{0n,s}$. The *median* over splits has no defined target and stays refused | **move: natural extension** (mean only) |
| 4 | the full-refit bootstrap | each draw relearns the rules; what the bootstrap law approximates for a data-adaptive target is not given by any read source, and the Wald interval already exists | fails "no new fundamental argument" (bootstrap consistency for a data-adaptive target) | **keep: new argument needed** (asymptotic); low priority |
| 5 | a continuous treatment | a deterministic dose rule $d(W)$ gives $E\,\bar Q(d(W), W)$, the value of fixed doses: the listed failing example (not pathwise differentiable) applies to each frozen fold rule | fails "no new fundamental argument" | **keep** (regularity). A learned modified treatment policy is a different target class that no request reaches; it is not assessed here |
| 6 | `intermediate=` | a learned rule at $A$ and the static $Z = z$ at the second node is a two-time-point rule pair of vdL&L 2015 (Section 2, the rule set $D$; Theorem 6 at two time points). Identification is the package's CDE exchangeability | none needed beyond the published two-time-point result; the rule learner must target the blip $\bar Q(1, z, W) - \bar Q(0, z, W)$ | **move: established method**, readiness "source audit", tied to X11 (b) (the two-time-point read) |
| 7 | `weights=` | fixed known weights define the target on the weighted population; each frozen fold rule's curve becomes $w D$ | the chain rule with a known weight (as verdict (u) for `IPSI`) | **move: natural extension** |
| 8 | `id=` | clusters as the iid units; whole-cluster outer folds; cluster-summed fold curves; the fold-evaluated cluster centring of verdict (g) | a cluster as the unit | **move: natural extension**, with the few-cluster rules (F28) |
| 9 | `strata=` | the learned-rule value inside each of a fixed number of baseline strata, with the rule learned on the training fold | a finite partition | **move: natural extension, blocked on X28** (fold evaluation with strata is not shipped) |
| 10a | `DRTMLE` | `DRTMLE` itself refuses `cv_evaluation=True` and every regime keyword (`drtmle.py:741-752`): "cv_evaluation=True would need the corrected parameter and influence curve derived under fold-wise evaluation. Neither follows by looping over the pooled reduction." The learned-rule value needs both | fails "a published base": no fold-evaluated DR-TMLE result was read; the package's own refusal records the gap | **keep**, re-scoped to the fold-evaluated DR-TMLE (asymptotic); the stacked report route is X11 (e) |
| 10b | `CTMLE` | the selector and outcome-adaptive paths have no interval for any target (F18, F19) | inherits F18 and F19 | **keep, re-cite F18/F19** (no F27-specific gap) |
| 11a | omitted-variable bound | with the fold rules frozen, the value is a linear functional with Riesz representer $1\{A = d_i\}/g$; the bound for a known regime is X9's open work (`omitted_variable.py:414-416`: "well posed and unimplemented") | linearity over folds, once X9 covers the known regime | **move: natural extension, dependent on X9** |
| 11b | simulated confounding and `refute` | freeze the fold rules ($d_i$ stored in `result.nuisance.regimes`) and replay as a frozen regime, which the regime replay already supports (`_simulated_confounding_fixed.py:203-206`: "A frozen regime holds fixed arrays") | definitional: a bounded adaptation of the shipped frozen-regime replay; the target stays the same fold-average value | **move: natural extension** (definitional) |
| 11c | the E-value | the E-value reads a contrast on a ratio scale; the learned-rule value alone is a mean | needs the contrast of X11 (c) first | **move after X11 (c)**: then the shipped E-value of a contrast applies |
| 11d | the missingness tilt | unreachable: a learned-rule fit refuses missing outcomes first (F21) | none | **re-cite F21**; no F27 content |
| 13 | missing treatment (composite) | needs a cross-fitted composite fit, which waits on F21 (`scope-and-refusals.md:50`) | inherits F21 | **re-cite F21** |

### Verdict

Rows 1, 4, 5 and 10a stay (scoped). Row 2 is evidence-only. Rows 3, 6, 7, 8, 9, 11a, 11b and 11c
move. Rows 10b, 11d and 13 move their citation to F18/F19 or F21 and need no F27 text.

### Action

Proposed moves (all extend X11's contract, milestone B5, the learned-rule value's existing
conditions C1-C5 inherited; each needs its own witnesses and registered study, as X11 already
requires). Readiness labels: row 6 "source audit"; rows 3, 7, 8, 9, 11a, 11b "natural extension";
row 11c follows X11 (c).

| new X11 part | target and construction | inherited conditions | evidence |
| --- | --- | --- | --- |
| (i) split-averaged value, `repeats` = S with the mean | $S^{-1}\sum_s \tilde\psi_{0n,s}$; mean of the fold-evaluated estimates; covariance from the stacked per-split curves | C3 in every split; fixed $S$ | an exact reduction at $S = 1$; a registered study at a C3 law |
| (j) a learned rule with a controlled intermediate | rule learned from $\bar Q(1, z, W) - \bar Q(0, z, W)$; clever covariate $1\{A = d_i, Z = z\}/\{g(d_i \mid W)P(Z = z \mid d_i, W)\}$ | C3; CDE exchangeability and positivity of $Z = z$ | a witness where $P(Z = z \mid A, W)$ varies with $A$; a mutation that drops the $Z$ factor |
| (k) weights and clusters | weighted curves; whole-cluster folds; cluster-summed curves | known bounded weights; independent clusters; F28's few-cluster rules | a weighted exact law that moves the rule; the shipped few-cluster floors |
| (l) baseline strata | stratum-local values with the fold rule | as (i), and X28 | after X28 |
| (m) frozen-rule sensitivity and `refute` | replay with $d_i$ frozen; the omitted-variable bound after X9; the E-value after part (c) | the shipped replay and bound conditions | a check that the frozen replay at zero strength reproduces the estimate exactly |

Refusal changes: each moved row's message cites its new X11 part and keeps its alternative. Rows
10b, 11d and 13 cite F18/F19 or F21. The pins in `test_learned_rule_refusals.py` (rows 133-148 of
the expectation tables and lines 547-548, 569-575, 610-624) change their expected citations.

Rescoped F27 grid row: missing result "an interval for the fold-average learned-rule value at a law
where the fold rules have no fixed limit (Hubbard 2016, Theorem 1, and vdL&L 2015, Theorem 6, both
need a limit; Fava 2026 covers a known-propensity IPW score only); bootstrap consistency for a
data-adaptive target; a fold-evaluated DR-TMLE; and a learned deterministic rule over a dose, which
is not pathwise differentiable". Current boundary: "the CV-TMLE learned-rule value under C3; the
boundary study measures under-coverage at an exceptional law". Kinds: adaptive-optimum inference
(row 1); asymptotic (rows 4 and 10a); regularity (row 5). The owner id F27 stays for the
`exceptional` red cell.

---

## Summary

| row | sub-claim | verdict | confidence | deciding source |
| --- | --- | --- | --- | --- |
| F3 | (a) eliminated competing events | move: established method | high | Young 2020, Sections 5, 6.1 (Eq. 23) and 8.1 |
| F3 | (b) separable effects, baseline covariates | move: established method (source audit) | medium | Stensrud 2022, Section 5.2 (formula 5), with Wang 2025, Theorems 3.1-3.2 |
| F3 | (c) separable effects, time-varying common causes | keep, provisional (pending source read) | low | Stensrud 2021g (abstract only) |
| F3 | (d) catch-all | remove from the grid | high | none (no claim) |
| F6 | (a) MNAR tilt on a shift | move: natural extension (definitional) | high | the shipped tilt law (`missingness.py`) and the MTP g-formula |
| F6 | (a') MNAR tilt on an incremental fit | move: natural extension (definitional) | medium | as (a) |
| F6 | (b) CDE under a tilt | move: established (shipped `IPSI` two-node plan; redirection) | high | Kennedy 2019, Lemmas 1-3; verdict (s) |
| F6 | mediation under a tilt | not F6; X5 | high | Hejazi 2023, Lemma 3, Theorems 3-4 |
| F17 | (a), (c) two intervention kinds | move: natural extension | high | standard step: fixed-dimension stack |
| F17 | (b) MSM over a declared intervention set | move: natural extension | high | standard step: fixed full-rank projection |
| F17 | (b') arm MSM beside another axis | move: natural extension | high | fixed-dimension stack |
| F17 | (d) learned rule beside another axis | move into X11 (c) | medium | vdL&L 2015, Theorem 6, with the stack |
| F27 | 1 exceptional-law interval | keep: new argument (adaptive-optimum inference) | high | Hubbard 2016, Theorem 1; vdL&L 2015, Theorem 6 |
| F27 | 2 `weak_blip` | evidence row, not a theory stop | high | vdL&L 2015, Theorem 6 |
| F27 | 3 `repeats` > 1 (mean) | move: natural extension | medium | stack and linearity over Theorem 6 |
| F27 | 4 full-refit bootstrap | keep (asymptotic) | medium | none supplies the argument |
| F27 | 5 continuous treatment | keep (regularity) | high | the Eligibility failing example (fixed dose) |
| F27 | 6 `intermediate=` | move: established (source audit, with X11 (b)) | medium | vdL&L 2015, Section 2 and Theorem 6 at two time points |
| F27 | 7 `weights=` | move: natural extension | high | chain rule with a known weight |
| F27 | 8 `id=` | move: natural extension | high | a cluster as the unit |
| F27 | 9 `strata=` | move: natural extension, after X28 | high | a finite partition |
| F27 | 10a `DRTMLE` | keep (fold-evaluated DR-TMLE) | medium | `drtmle.py:741-752` records the gap; no source read gives it |
| F27 | 10b `CTMLE` | re-cite F18/F19 | high | F18, F19 |
| F27 | 11a omitted-variable bound | move after X9 | medium | linearity over frozen rules |
| F27 | 11b simulated confounding, `refute` | move: natural extension (definitional, frozen rules) | medium | the shipped frozen-regime replay |
| F27 | 11c E-value | move after X11 (c) | medium | the shipped contrast E-value |
| F27 | 11d tilt; 13 missing treatment | re-cite F21 | high | F21 |
