# X70 plan: hazard targeting beyond a held baseline treatment

Rev 3.0 (study note rev 2.7 below), 2026-11-13. Code cited at cleverly-tmle `main` 9246a334. Planner: thread "Add hazard
targeting beyond held baseline". Roadmap: `docs/roadmap.md` section "X70. Hazard targeting beyond
a held baseline treatment" (lines 811-830); refusals H1, H2, H5, H7, H11 in
`docs/technical-reference/scope-and-refusals.md` lines 591-620.

## Rev 3.0 (the source reading, for parts (a) and (b))

Recorded 2026-11-13 after the first-hand reading in `sources.md` (plans PR #588). Section 2.5 is
still provisional; rev 3.1 writes it in full and opens its review.

| finding | consequence |
| --- | --- |
| Stitelman et al. (2012) derive and simulate one binary baseline treatment only; the multi-node generalization sits in a technical report that was not read (`sources.md` §1(b)) | Stitelman is not the published source for part (a). Section 2.4's derivation stands on the factorization and the chain rule, and its published source becomes Rytgaard et al. (2022) |
| Rytgaard et al. (2022) treat a decision at every treatment time with dynamic regimes; the canonical gradient (Theorem 1, display (19)) is $Z_0 - \Psi + \sum_x \int h^G_t h^x_t (dN^x - d\Lambda^x)$ plus the $L$ term, with $h^G_t = \prod_{s<t} dG^*_s/dG_s$; $g$ is never fluctuated (§5.2) | on a discrete grid with no $L_k$ and a treatment at every node, only the death intensities carry a term, and $h^G_k h^d_k$ is section 2.4's inner sum (weight $q_r/\overline{gc}$ times $\kappa$). Part (a)'s EIF is the discrete-time special case. Its remainder (display (13), Remark 1) is the double-robust product section 2.4 states, and Theorem 2 gives asymptotic linearity under $R_2 = o_P(n^{-1/2})$ and a Donsker condition. Rytgaard iterates targeting until $\lvert P_n D^* \rvert \le s_n$ (§7.3), as the shipped one-step walk does |
| the roadmap's (a) wording, "a fluctuation of the treatment mechanism at each decision node", contradicts both sources: neither fluctuates $g$ | PR (a) rewrites that roadmap row: the hazards are fluctuated with the clever weight of the regimen along each path; the treatment and censoring factors enter the weight only |
| Rytgaard's regimes are deterministic or known densities; an MTP or a density-ratio weight is not treated (`sources.md` §2, "Treatment at several times") | H15 (an MTP after the first node) stays refused, with no source to lift it |
| (b): Stitelman fluctuates every discretized binary level of $L$ in one backward pass under a Markov restriction, with no theorem and coverage 0.898 in its high-informative-censoring case; Rytgaard avoids the covariate density, targeting $Z_{t,L(t)} = E[Z_t \mid \text{past without } L(t)]$ by a logistic submodel with the clever weight, beside the intensities, with Theorem 2 | rev 3.1 builds (b) on Rytgaard's form: per node, a logistic fluctuation of the regression of the next iterated outcome on the past with $L_k$ integrated out, beside the hazard fluctuation, iterated to $\lvert P_n D^* \rvert \le s_n$. That needs no model of $p(L_k \mid \text{past})$, so a continuous $L_k$ is not refused for want of a density. Stitelman's factor-by-factor form stays as the comparison in rev 3.1 |

## Rev 2.7 (wrong-learner sizing of part (c), `hazard-mtp`)

Recorded 2026-11-13 after the 200-draw pilot, before any declared cell ran. Design re-review 2
in `design-review-c.md` agreed to it with four conditions, all taken here.

| finding | consequence |
| --- | --- |
| The 200-draw wrong-learner pilot reads targeted bias/SD 0.104 on `levels` and 0.099 on `gaussian_density` (the classifier routes -0.005 and -0.021, `vector` 0.022). Read at bias + 1/sqrt(200), neither arm passes at 1,200 replicates (pass 0.51 and 0.58 against 0.99) | the wrong-learner pilot goes to 800 draws per fit (`WRONG_LEARNER_DRAWS`), cleverly-tmle `claude/x70-part-c` 5e8e33f. The margin (0.25 SD), the 0.99 pass and the +1 SE stay |
| On the `fits_differ_mechanism_correct` draws, the same levels wrong-learner fit on its own seeds, the t = 5 contrast reads bias/SD -0.027 for the hazard fit and -0.026 for the iterated-mean fit; the exact-sample limit equals the truth to 1e-7. Pooled, levels reads about 0.04 ± 0.05 | the levels reading pools those 200 draws with the 800 (1,000 in all). Undeclared scratch runs, including an oracle-mechanism run, are not pooled. The bias is read as a finite-sample effect of the wrong outcome regression, shared by both fits |
| The density route's 0.099 has no exact-sample or iterated-mean check, and a binning bias falls only like $n^{-1/6}$ | a new pilot label, `wrong_learner_gaussian_density_n8000`, runs 400 draws at n = 8,000. Rule fixed before reading: the route is a defect suspect, and the declaration stops, when its bias/SD at n = 8,000 is at least the n = 2,000 reading and more than 2 SE from zero |
| Sizing rule, fixed before the 800-draw reading | each wrong-learner positive arm (the route `mechanism_correct` arms and `levels_contrast__targeted`) takes max(1,200, the smallest multiple of 400 passing at 0.99 at the pilot's \|bias/SD\| + 1 SE), with no cap; a need above 4,000 stops the declaration for a diagnosis. `test_the_wrong_learner_arms_are_sized_by_the_pilot_rule` enforces it |
| A rerun of a label replaces its rows | draws 0 to 199 are refit on the same seeds and reproduce to within 1e-9 (checked on two draws) |

The calibration and primary counts are set from the committed calibration pilot as the design
test asks: `CALIBRATION_REPLICATES = 4_400`, `PRIMARY_REPLICATES = 2_400`. Cost of the pilot
extension: about 3 CPU-hours.

## Rev 2.6 (study of part (c), `hazard-mtp`)

Recorded 2026-11-13 after the `hazard-mtp` declaration (local branch `x70-part-c`, ea1b5d9),
its design review and re-review (`design-review-c.md`: fix then run, then run the pilots).

| change from section 5 | why |
| --- | --- |
| law (i) is the study's own `levels` law (dose 0..5, scale 2.0, logistic hazard and dropout), not the shared `dose` scenario | the shared scenario's dropout is linear on the probability scale and its no-$W$ learner's plug-in bias is about 1 efficiency SE, below the 3 SE rule |
| the density ratio route is gated on `truncated` (Gaussian dose truncated to [0, 5.5], `Shift(1, cap=5.5)`); the untruncated Gaussian law keeps a reported, ungated density row | the shipped density route bins the upper tail wider than the shift: its influence curve misses the exact EIF by 0.22 to 0.31 efficiency SDs at n = 2,000 and 0.26 at n = 20,000 (no root-n decay), against 0.02 to 0.05 at n = 20,000 on every gated route. Reported to the project for a separate fix of the shipped route |
| law (iii) cross-fits on the classifier route only | shifted-dose cross-fitting does not depend on the ratio route |
| law (iv), the arm × dose `JointPolicy`, runs at T = 1 and on the classifier route | the data container cannot hold a vector treatment over several visits; the density route's tail is the issue above |
| `ic_gap` pilot label and design test: the gap SD(IC − EIF)/bound must at least halve from n = 2,000 to n = 20,000 on every gated route (0.30 and 0.10 are loose sanity bounds set after the scratch pilot) | an exact-law witness at the study's own laws that the reported curve is the EIF |
| `mechanism_correct` cells for the cross-fitted and vector fits | the loss weights move the estimate only when the hazard is wrong |
| fits-differ reading reported, no floor; floors kept as named constants | as part (d): the two fits differ by 0.1 to 4% of an efficiency SE on every law tried, and no iterated-mean curve decreases; owner decision pending |
| convergence: each row records the final relative score; a non-converged fit with score above 1e-6 is a lost replicate under the 0.01 failure bound; a cell with more than 1% non-converged fits is a defect suspect | the shipped step search has a convergence-report floor near 1e-8 (rev 2.5), so the flag alone cannot tell a 1e-9 miss from a stall |

Cost: about 15 core-hours for the calibration pilot and about 18 for the study.

## Rev 2.5 (implementation note, part (c))

Recorded 2026-11-13 after the part (c) implementation (local branch `x70-part-c`, HEAD f83d20c)
and its review (`impl-review-c.md`: fix then merge; 4 majors, 4 minors, 3 nits, all fixed; the
reviewer matched the influence curve to the iterated-mean fit row by row to 2.7e-15). No-movement
gate at f83d20c: 11 studies, 458 rows equal at rtol 0, exit 0.

| deviation | why |
| --- | --- |
| a categorical node keeps the level state, with the policy's per-unit mixture in place of $q$, rather than slots | the same estimand and the same score; the shipped held cells apply unchanged; exact and influence-curve checks agree |
| H20 is checked before the separable-companion check | otherwise the X91 companion check catches the design first and H20 is unreachable |
| mixed nodes on one node only | a vector held over several nodes cannot be declared in the data container |
| the exact grid law replaces the statistical continuous-dose witness | stronger; the density code still runs through `exact_bins` |
| the empty- and full-cell mutation walks are capped at 1,500 steps | unheld, the walk does not converge; held, under 200 steps |
| no support row | fits read `experimental`; a row comes with the study |
| `hazard-msm` left out of the gate | unregistered at base and head, so not replayable |
| the `step_bound=` case of the settings test uses `tol=1e-7` | the shipped step search resolves only to about 1.5e-8, so the relative score drifts between 1e-9 and 1e-8 above the default `tol=1e-10` while the estimate is right; the same on every static arm of the shared walk. Not changed here (outside part (c)); a candidate fix row |
| the survival user guide gets a paragraph inside its hazard dropdown, not a new section | smallest true change |

## Rev 2.4 (study laws of part (d))

Recorded 2026-11-13. Rev 2.3's mechanism put $P(A = 1 \mid W)$ at 0.969 in the stratum
$W_1 = 0, W_2 = 3$ (untreated 0.031; $W_2$ takes four values, which rev 2.3's scan missed), and the
rework pilot read intercept coverage 0.870 with SE ratio 0.851. Scratch runs of 800 draws at
n = 2,000, fitting both the hazard fit and the iterated-mean fit of the same working model on each
draw:

| law (treatment coefficients) | $P(A=1)$ range | hazard SE ratio | iterated-mean SE ratio | hazard coverage | per-draw hazard SE / iterated SE |
| --- | --- | --- | --- | --- | --- |
| declared before rev 2.3, (-1.7, 1.5, 0.95, -0.95) | 0.154 to 0.76 | 1.005 to 1.027 | 1.004 to 1.026 | 0.948 to 0.964 | 0.997 to 1.005 |
| rev 2.3, (-2.85, 1.5, 2.1, -2.1) | 0.055 to 0.969 | 0.91 to 1.01 | 0.95 to 1.03 | 0.900 to 0.948 | 0.57 to 1.04 |
| (-2.85, 1.5, 1.6, -1.6) | 0.055 to 0.876 | 0.94 to 1.03 | 0.95 to 1.03 | 0.930 to 0.956 | 0.89 to 1.05 |

On the well-overlapped law the two fits report the same SE on every draw within 0.5%, and both
calibrate, so there is no sign of an influence-curve defect. Where the two fits differ (paired ratio
up to 0.07 on the last law, 400 draws), both fits' Wald SEs fall a few percent short for the arm
coefficient, which a calibration gate at 4,000 replicates would read as a defect suspect, though
the shortfall is shared with the iterated-mean fit.

| change | sections |
| --- | --- |
| the gated families (calibration with its controls, double robustness, targeting necessity, root-n, power, simultaneous coverage) run on the law declared before rev 2.3, `treatment = (-1.7, 1.5, 0.95, -0.95)`, with its derived quantities from the first build | 5 |
| a second law, `overlap`, the same hazards with `treatment = (-2.85, 1.5, 1.6, -1.6)`, carries the `iterated_mean_difference` reporting family at n = 2,000: the paired-difference ratio per coefficient (floor 0.05 on the largest, as rev 2.3), and for both fits the coverage and SE ratio side by side, and the unfloored decreasing share. Its pilot replaces `fits_differ` | 5 |
| the declaration states that the gated law is one where the two fits agree, why (both efficient, $o_P(n^{-1/2})$ apart), and that the roadmap's "fits differ" requirement is met by the second law | 5 |

## Rev 2.3 (study law of part (d))

Recorded 2026-11-13 after the `hazard-msm` fits-differ pilot (200 draws, n = 2,000) failed both
section 5 floors on the declared law (minimum $P(A = 1 \mid W)$ 0.15): the paired-difference ratio
was 0.010 to 0.014 and no iterated-mean curve decreased (0 of 200, 99% interval [0, 0.026]).

Why: with correctly specified parametric learners both fits are efficient, so their difference is
$o_P(n^{-1/2})$; they separate in finite samples only where overlap is limited. Scratch pilots
(200 draws each, n = 2,000, this law's hazard) by the minimum treatment probability:

| min $P(A=1 \mid W)$ | paired-difference ratio by coefficient | coverage | SE / empirical SD |
| --- | --- | --- | --- |
| 0.154 (declared) | 0.012 to 0.017 | 0.925 to 0.94 | 0.93 to 0.97 |
| 0.083 | 0.033 to 0.057 | 0.935 to 0.955 | 0.97 to 1.06 |
| 0.066 | 0.039 to 0.082 | 0.945 to 0.955 | 0.99 to 1.03 |
| 0.055 | 0.053 to 0.126 | 0.93 to 0.965 | 0.98 to 1.06 |
| 0.047 (other strata 0.18) | 0.06 to 0.52 | 0.80 to 0.93 | 0.84 to 0.98 |

The iterated-mean curve never decreased on any of these laws, nor at n = 150 or 400, nor with
rare events (hazard about 1% per visit): with parametric learners it is monotone in practice.

| change | sections |
| --- | --- |
| the mechanism of both study laws becomes `treatment = (-2.85, 1.5, 2.1, -2.1)` (minimum 0.055, in the stratum $W_1 = 0, W_2 = 0$); every derived quantity (wrong-learner and both-wrong biases, sizes, controls, power) is recomputed by the design test | 5 |
| the paired-difference floor (0.05) is read on the largest coefficient ratio, each ratio reported: a coefficient whose information comes from well-overlapped strata ($\beta_{aV}$ reads the $W_1 = 1$ arm) need not separate the fits | 5 |
| for `hazard-msm` the non-monotone share is reported with its interval and carries no floor; the floor stays for the studies of (a) to (c), whose design tests revisit it with their own pilots | 5 |

## Rev 2.2 (implementation note, part (d))

Recorded 2026-11-13 after the part (d) implementation and its review (`impl-review-d.md`: fix then
merge; 1 blocker, 3 majors, 4 minors, 2 nits, all fixed in cleverly-tmle f233082).

| deviation | why | where |
| --- | --- | --- |
| metric for coefficient targets is the full empirical covariance of the cell-centred curves, floored at $10^{-12}$ on its diagonal plus a $10^{-12}$ ridge, fixed at the initial fit; the cell walk keeps the diagonal | the coefficient scores of an intercept, a dose and a trend share most cells; the diagonal walk took 10,600 steps on the two-cause law against 21 with the full metric. A fixed metric changes only the direction: the walk stops on the relative score, which does not read the metric, and a positive definite norm is zero only at a zero score. `test_the_full_metric_changes_the_path_and_not_the_solution` reaches the same coefficients both ways | 2 (Metric), 3.1 |
| exact witnesses replace the post-hoc mutations of $w$ and $M^{-1}$ | a post-hoc mutation of the returned curve exercises no code path; the review asked for witnesses that fail when the code mishandles $w$ or $h$ | 4.1 |

## Rev 2.1

Resolves `plan-review-2.md` (rev 2: amend then implement; 1 blocker, 5 majors, 5 minors, 3 nits).
Every finding is adopted.

| finding | resolution | sections |
| --- | --- | --- |
| 1 blocker: `--same-source` in the gate | dropped; the gate records both `meta.json` heads and needs exit status 0; any A/A control runs apart and is labelled | 3.0 |
| 2 major: replay list and its rule | `eliminated-competing-events` added; the list is derived by grepping for `survival_model="hazard"`, `SurvivalCTMLE`, `SurvivalDRTMLE`, `Separable` and the hazard module's importers, and the grep is recorded in the PR; slugs space-separated | 3.0 |
| 3 major: H5 alternative | the alternative names `iterated_mean` with `isotonic=False` first and the hazard walk where the design admits one; a test follows the alternative on an MTP regimen | 1.2, 4.1 |
| 4 major: (d) wrong learner degenerate on $\beta_{aV}$ | the wrong learner keeps $W$ but misspecifies it (additive in $(k, a, W)$, no $a \times W$ term, on a law whose hazard has one); the design test requires a nonzero exact-law plug-in bias of $\beta_{aV}$ and positive pilot variance; the 4.1 sentence corrected | 4.1, 5 |
| 5 major: no hold at a dose | held and full cells keyed (node, cause) at a continuous node and (node, categorical values, cause) at a mixed node, applied to every matching slot copy; test with a node that has no event of one cause | 2.3, 3.2, 4.2 |
| 6 major: three reachable compositions | three refusals: H24 pooled hazards with an MTP regimen, H25 truncation replay of a fit with an MTP walk, H26 a tilt node after the first on a multi-node hazard fit | 1.2, 3.2, 3.3, 4.2, 4.3 |
| 7 minor: H15 and H22 reachability | H15 and its test move to PR (a); check order H22, then H21, then H15, so the kind message wins | 1.2, 3.2, 3.3, 4.3 |
| 8 minor: two (a) mutations | "copies updated apart" asserts divergence and a gap to the one-copy-per-prefix plug-in, not a miss; "shared mass" redefined as a regimen carrying mass on another regimen's duplicate slot, which must miss | 4.3 |
| 9 minor: classifier route | weight agreement per ratio route and at a mixed node; one drop-ratio mutation plus a classifier fitted with the shift sign reversed | 4.2 |
| 10 minor: cap measurement | traced peak over the whole hazard fit at `iterate="best"`; two-term prediction $a \cdot nTUJ + b \cdot nUp$; predictions deduplicated per prefix class | 2.4.3 |
| 11 minor: "fits differ" check | committed pilot module read by the design test; floor of 0.10 on the non-monotone share for the cells without isotonic | 5 |
| 12-14 nits | 2.4 wording on unmatched units; space-separated slugs; ω from the attached plans | 2.3, 2.4, 3.0 |

## Rev 2

Resolves `plan-review.md` (rev 1: amend then implement; 2 blockers, 5 majors, 9 minors, 4 nits).
Every finding is adopted.

| finding | resolution | sections |
| --- | --- | --- |
| 1 blocker: slot paths from `Plan.values` | slot paths are built from the regimen on every row, never from `Plan.values`; no point-mass collapse on this path; witness with early events, censoring and a one-hot policy reading the previous arm; mutation that builds slots from `Plan.values` | 2.4.1, 2.4.2, 4.3 |
| 2 blocker: mixed node predicted at observed components | built: the shifted design of a mixed node uses `component_design(1, values=...)`; witness, mutation and a study cell added | 2.3, 3.2, 4.2, 5 |
| 3 major: bit-identity gate too narrow | every PR runs `tests.canonical.replay_committed` at `--rtol 0 --same-source` over every registered study that runs hazard code, and extends `test_hazard_block_pin.py` with a `SurvivalCTMLE` and a `SurvivalDRTMLE` pin | 3.0 |
| 4 major: `implementation_gap` with no roadmap id | every new or narrowed refusal whose estimand the package answers through another call is `api_redirection` (it names that call); none is `implementation_gap` | 1.2 |
| 5 major: reachable compositions neither built nor refused | five new refusals (H19-H23) | 1.2 |
| 6 major: multi-node MSM without witness or study | PR (a) adds an MSM law-as-data witness and its mutation, and an MSM cell in `hazard-multinode` | 4.3, 5 |
| 7 major: held cells and slot mass | held cells per (node, prefix value); `q[r, i, u] = 0` outside regimen r's own slots; (c) maps level cells onto slot values at a categorical node and has none at a dose | 2.3, 2.4.5, 4.3 |
| 8 minor: two (d) tests unpassable | both run with the saturated hazard on law-as-data | 4.1 |
| 9 minor: control law of the node-1 mutation | control law: later treatment copies the previous arm | 4.3 |
| 10 minor: continuous witness | wrong hazard; drop-ratio mutation per ratio route, required to miss by 6 SE | 4.2 |
| 11 minor: "fits differ" not quantified | each design test declares and computes it; wrong hazard learners named with exact-law plug-in bias; isotonic leg dropped from `hazard-msm` | 5 |
| 12 minor: MTP weight | $\omega_k = w \cdot$ `plan.cumulative_numerator(data)[:, k]` / `mechanism.cumulative(data, plan, g_bounds)[:, k]`; mechanism at the MTP plan only | 2.3, 3.2 |
| 13 minor: (d) plumbing | `converged` reads the hazard record; $D^*_\beta$ carries $w$; `_rule_state` goes through the combination | 2.2, 3.1 |
| 14 minor: cap by peak memory | the cap is set from the peak memory measured in the smoke, target 2 GB | 2.4.3 |
| 15 minor: source uses | EIF of (c) cited to Díaz Muñoz and van der Laan (2012) Result 1 plus the chain rule; "Section 4" of Díaz et al. dropped; (14) for the logit link and `msm-projections.md` for the others | 0, 2.2, 2.3 |
| 16 minor: docs list | added | 6 |
| 17-20 nits | line cites fixed; the hazard factor is renamed $\kappa$; 2.4.4 wording; H17 counts $nTUJ$; law (ii) truth by quadrature | throughout |

Status of the parts in this revision:

| part | roadmap text | this revision |
| --- | --- | --- |
| (d) working model over the hazard curve | MSM coefficients over regimen and horizon cells from the targeted hazards | full design, for review |
| (c) continuous baseline treatment or modified treatment policy | hazards at the shifted dose, ratio in the clever covariate | full design, for review |
| (a) treatment at several nodes | hazard model and fluctuation at each decision node | full design, for review; the Stitelman et al. (2012) reading is a confirmation, not an input |
| (b) covariates after baseline | model and fluctuation of each later covariate | provisional outline only. Waits on the first-hand reading of Stitelman, De Gruttola and van der Laan (2012) and Rytgaard, Gerds and van der Laan (2022), requested from the local research thread on 2026-11-13. Not for review in revs 1 and 2 |

## 0. Sources

This session did not read any paper first-hand. Every source below except the two pending ones was
read first-hand by an earlier row and recorded with locators in cleverly-tmle `docs/references.md`;
this plan uses those locators and says so. The two pending sources are not cited for any claim.

| source | locator (as recorded) | what this plan takes from it |
| --- | --- | --- |
| Moore & van der Laan (2009), *J Biopharm Stat* 19(6), PMC2895464 (`references.md` 1682-1691) | Section 4, (9)-(10); Section 4.1, (11)-(16); 4.1.2 | the hazard log-likelihood, the logistic hazard fluctuation, the clever covariates and EIF of a treatment-specific survival probability under a baseline treatment, double robustness. The shipped engine follows it |
| Cai & van der Laan (2020), *Biometrics* 76(3), arXiv:1802.09479v3 (`references.md` 1692-1701) | Section 2.1 (2)-(3); Section 5 (12), Algorithm 2 | the EIF of a survival probability; the universal least favorable submodel and the one-step walk of the whole curve |
| Rytgaard & van der Laan (2024), *Biometrika* 111(1), arXiv:2107.01537v2 (`references.md` 1702-1710) | Section 3.1; 3.3 Definition 1; 3.4; Remark 2 | clever covariates of several causes; the multi-target walk; the fixed metric |
| Rosenblum & van der Laan (2010), *IJB* 6(2), DOI 10.2202/1557-4679.1238 (`references.md` 1863-1872) | (14) p. 10; (17) p. 11; pp. 12-13 | the MSM parameter as the maximiser of a weighted expected log-likelihood (a projection); its EIF; the clever covariate h·phi/g and the TMLE of the MSM coefficient |
| Díaz Muñoz & van der Laan (2012), *Biometrics* 68(2), PMC4117410 (`references.md` 49-56) | Section 3, Result 1, (5); Section 4.3 | the EIF of the shifted mean at one decision; the TMLE variance is consistent only when the mechanism and outcome fits both are |
| Díaz, Williams, Hoffman & Schenck (2023), *JASA* 118(542) (`references.md` 713-720) | Definition 1; Theorem 1; (3); Section 5.4 | the modified treatment policy, its identification (Theorem 1), the policy density of a piecewise map, the classifier density ratio. Not cited for the EIF |
| Stitelman, De Gruttola & van der Laan (2012), *IJB* 8(1), DOI 10.1515/1557-4679.1334 | read first-hand (`sources.md` §1): display (1), Appendix A displays (6)-(9), §3.1-3.3 | one binary baseline treatment only; every discretized level factor of $L$ fluctuated once, backward; the weight moved into the loss (§3.3); no theorem |
| Rytgaard, Gerds & van der Laan (2022), *Ann Statist* 50(5), DOI 10.1214/21-AOS2114 | read first-hand (`sources.md` §2): Theorem 1, displays (12)-(13), (15)-(20), Theorem 2, §7.3; arXiv v1 App. C.2 | (a): treatment decisions at every node, clever weight $\prod dG^*/dG$ times the death clever covariate, double-robust remainder; (b): targets the iterated expectations $Z$, not the covariate density |

Every new EIF below is built from these by standard steps (the chain rule, an indicator reduction,
a fixed-dimension stack, the delta method), so no part needs a new limit theorem
(`guide/science.md`, "Natural extensions").

## 1. Scope

### 1.1 What ships

The row ships as four cleverly-tmle PRs in the order (d), (c), (a), (b) (section 7). Each PR carries
its registered study and closes the refusal it delivers. The row closes after PR (b).

**(d) `msm=` with `survival_model="hazard"`, `targeting="one_step"`.** Every design the hazard
engine fits (after PR (a), multi-node designs too). Every link of `cleverly.msm.Link`; cells are
`(regimen, horizon)`; effect modifiers `V` among the baseline covariates; competing causes each get
their own projection, as on the iterated-mean MSM (`src/cleverly/longitudinal/msm.py:24-33`). In
sample and cross-fitted. The walk targets the score of the coefficient vector directly.

**(c) A modified treatment policy at the baseline decision with `survival_model="hazard"`.** On a
held design: a categorical baseline treatment (closes H7), a continuous baseline dose (closes H11,
"is continuous") and a vector with a dose under a `JointPolicy` (closes H11, "is a vector with a
dose", with the mixed-node design built from the assigned components, 2.3). Both density-ratio
routes the iterated-mean fit offers (density and classifier). Each such regimen is targeted by its
own weighted walk (section 2.3). Static arms, rules and known policies on a categorical treatment
keep the shipped shared walk.

**(a) A treatment at several nodes** (closes H1). Designs with a treatment decision at every node
and baseline covariates only. Regimens: static plans, known rules (which read `[W]` only on such a
design, `src/cleverly/longitudinal/regimen.py:22-27`), and known stochastic policies at any node
(path enumeration, section 2.4). Categorical treatment at every node. Competing causes, `node_bounds=`,
observation weights, clusters, cross-fitting, the stopping rules and `iterate=` carry over (section
2.4.5).

**(b) Covariates after baseline** (closes H2). Provisional: discrete (finite-level) time-varying
covariates, a model and a fluctuation of each covariate factor, on held and multi-node designs.
Section 2.5 is an outline until the reading lands; rev 3 replaces it.

### 1.2 What is refused, with the text

Each refusal is raised before any learner, has a test pinning type and message with learners that
raise if fitted (`tests/unit/test_hazard_refusals.py` pattern), and gets a row in the hazard
refusal table of `scope-and-refusals.md`. Ids continue the H-series. A refusal that X70 replaces
keeps its id with the new trigger, so links stay valid.

Every refusal below is `api_redirection`: the package answers the estimand through the call it
names (`survival_model='iterated_mean'`, or the other setting it names), so none marks a missing
capability and none carries a roadmap id (`src/cleverly/_refusal.py:38-46`; the
`implementation_gap` contract of `_refusal.py:76-78` and `tests/unit/test_refusal_codes.py:569-600`
does not apply). The shipped H1, H2, H7 and H11 keep `implementation_gap` with `roadmap="X70"` until
the PR that delivers each.

| id | trigger | type | message |
| --- | --- | --- | --- |
| H5 (narrowed, PR (d)) | `msm=` with `isotonic=True` | `CapabilityError`, `api_redirection` | "msm= with isotonic=True is not built. The isotonic projection moves the levels of one curve and leaves their influence curves as they were, and a working model fitted to projected levels has no influence curve this package derives." Alternative: "Fit msm= with isotonic=False (survival_model='iterated_mean'), or, where the design admits a hazard fit, with survival_model='hazard' and targeting='one_step', whose curves are monotone." |
| H14 (new, (d)) | `msm=` with `survival_model="hazard"` and `targeting="iterative"` | `MethodConfigurationError`, `api_redirection` | "msm= with survival_model='hazard' needs targeting='one_step'. A working model's cells span the horizons, and the per-horizon algorithm restarts from the initial hazards at each horizon, so no one set of hazards solves the coefficient scores." Alternative: "Set targeting='one_step'." |
| H15 (new, (a); rev 2.1 moved it from (c), where H1 fires first) | a modified treatment policy at a node after the first, with `survival_model="hazard"` | `CapabilityError`, `api_redirection` | "regimen {label!r} holds a modified treatment policy at node {k}, after the first decision. The policy reads the treatment each unit would have received at that node under the earlier intervention, so the hazard plug-in would need the law of that natural treatment as a targeted factor." Alternative: "Use survival_model='iterated_mean', which supports a modified treatment policy at every node." |
| H16 (new, (c)) | a tuned cap (`DoseQuantile`, `SupportBoundary`) with `survival_model="hazard"` | `CapabilityError`, `api_redirection` | "regimen {label!r} tunes its cap from the treatment law, and survival_model='hazard' does not build the tuner's term in the influence curve." Alternative: "Use survival_model='iterated_mean', which builds it." |
| H17 (new, (a)) | enumerated paths over the cap (2.4.3) | `CapabilityError`, `api_redirection` | "regimen {label!r} draws its treatment from a known policy at {m} nodes, which gives {u} treatment paths with positive probability. The hazard fit holds the hazards of every path for every unit and cause, and {n} units, {T} nodes, {u} paths and {J} causes exceed the limit of {limit} values." Alternative: "Use survival_model='iterated_mean', which needs no path enumeration." |
| H18 (extended, (a)) | separable regimens, `SurvivalCTMLE` or `hazard_pooling="pooled"` on a multi-node design | as the shipped refusal of each feature | each names the feature, that it is built for one baseline treatment, and the supported route. `refuse_pooled_designs` already refuses the pooled case (`src/cleverly/longitudinal/pooled_hazards.py:68-94`); the test adds the multi-node hazard trigger |
| H19 (new, (c)) | `msm=` with a modified treatment policy regimen and `survival_model="hazard"` | `CapabilityError`, `api_redirection` | "msm= with survival_model='hazard' cannot take the modified treatment policy {label!r}. Each such policy is targeted by its own weighted walk, and a coefficient score sums cells of every regimen, so no one walk solves it." Alternative: "Fit msm= with survival_model='iterated_mean', which takes a modified treatment policy cell." |
| H20 (new, (c)) | a separable regimen beside a modified treatment policy regimen | `CapabilityError`, `api_redirection` | "a Separable regimen and the modified treatment policy {label!r} cannot share one fit. A separable fit targets every regimen of the fit on the two hazard factors, and a modified treatment policy needs its own weighted walk." Alternative: "Fit the separable regimens and the modified treatment policy in two LTMLE calls." |
| H21 (new, (a)) | a modified treatment policy at node 1 on a design with a treatment at several nodes | `CapabilityError`, `api_redirection` | "regimen {label!r} holds a modified treatment policy at the first of {T} decisions. survival_model='hazard' targets a modified treatment policy on one baseline treatment held over every node, and this design has a treatment at each node." Alternative: "Use survival_model='iterated_mean'." |
| H22 (new, (a)) | a continuous or mixed treatment node after the first on a multi-node hazard fit | `CapabilityError`, `api_redirection` | "survival_model='hazard' on a design with a treatment at several nodes needs a categorical treatment at every node, and node {k} ({name!r}) {what}." Alternative: "Use survival_model='iterated_mean'." Check order on a multi-node hazard fit: H22, then H21, then H15, so a continuous or mixed later node gets the kind message even though it can only hold a modified treatment policy. The test covers a continuous later node with a categorical node 1 and with an MTP at node 1. |
| H24 (new, (c)) | `hazard_pooling="pooled"` with a modified treatment policy regimen and `survival_model="hazard"` | `CapabilityError`, `api_redirection` | "hazard_pooling='pooled' cannot take the modified treatment policy {label!r}. The pooled hazard fit predicts every regimen at its plan's treatment values and builds no design at a shifted dose." Alternative: "Set hazard_pooling='node', which predicts each shifted dose from its own design." Raised in `refuse_pooled_designs` with the regimens, before any learner |
| H25 (new, (c)) | `truncation_curve()` (and every hazard replay) on a fit with a modified treatment policy walk | `CapabilityError`, `api_redirection` | "the truncation replay re-targets the retained initial hazards of one shared walk, and regimen {label!r} was targeted by its own weighted walk, whose slot hazards and loss weights the replay does not rebuild." Alternative: "Refit with each g_bounds= value, or replay a fit without a modified treatment policy." |
| H26 (new, (a)) | a known-mechanism odds tilt at a node after the first on a multi-node hazard fit | `CapabilityError`, `api_redirection` | "regimen {label!r} tilts the declared treatment mechanism at node {k}. The hazard plug-in on a design with a treatment at several nodes needs that density at every counterfactual treatment history, and the declared mechanism gives it only at the observed history." Alternative: "Use survival_model='iterated_mean', which reads the tilt at the observed history." |
| H23 (new, (a)) | `markov_order=` on a multi-node hazard fit | `CapabilityError`, `api_redirection` | "markov_order= restricts each node's hazard to the last nodes of the history, and survival_model='hazard' on a design with a treatment at several nodes builds its paths and their hazards on the whole treatment history. Its influence curve under that restriction is not derived here." Alternative: "Use survival_model='iterated_mean' with markov_order=, or drop markov_order=." |
| H2 (until PR (b)) | unchanged | unchanged | unchanged |

The H4 message (`hazard.py:2192-2200`) says "on a survival design with one baseline treatment"; PR
(a) changes it to "on a survival design".

H1, H7 and H11 leave the table in the PRs that deliver them (H1 in (a), H7 and H11 in (c)), and
their tests in `tests/unit/test_hazard_refusals.py` become acceptance tests that the same designs
now fit. H5's `msm=` with hazard leg leaves in (d).

### 1.3 Out of scope

- A modified treatment policy after the first node (H15): it needs the natural treatment density as
  a Q factor, outside every part's source. `iterated_mean` covers it.
- Odds tilts: only `IPSI` fits them; unchanged.
- Continuous time: X91 part G and X6.
- The isotonic projection with `msm=` (H5): the hazard walk is the monotone route.

## 2. Theory

Notation as in `src/cleverly/longitudinal/hazard.py:1-60`: nodes $k = 1..T$, causes $l, j$, horizon
$t$, at-risk indicator $R_k$, events $dN_l(k)$, retention $G_k = \prod_{s \le k} c_s$, softmax
logits $\eta_l = \log(\lambda_l / \lambda_0)$, survival $S$, incidence $F_j$. Observation weights $w$
(mean one) tilt the law as everywhere in the package.

### 2.1 The shipped engine, restated as slots

The shipped state holds hazards on an `(n, T, L, J)` array, one *slot* per treatment level
(`HazardState`, `hazard.py:534-663`). Regimen $r$ is a mixture $q_r(a \mid W)$ over the slots
(`regimen_weights`, `hazard.py:788-814`). The clever covariate of target $(r, j, t)$ at slot $a$ is
$q_r(a \mid W) / (g(a \mid W) G_k(a, W))$ times the factor
$\kappa_{j,t}(k, a) = 1\{l = j\} - (F_j(t \mid a) - F_j(k \mid a)) / S(k \mid a)$ (`hazard.py:21-27`,
`direction` at 1224-1275). The score reads the residual at each unit's observed slot
(`_observed`, 1115-1124; `_score_terms`, 1127-1166).

All three new designs keep this algebra and change one of three ingredients: the per-unit
combination of primitive targets that the walk solves ((d)), the weighting of the loss ((c)), or the
slot set and the map from an observed history to its slot ((a)). Section 3 builds each as an
option of the one engine, so the shipped path stays bit-identical.

### 2.2 Part (d): a working model over the hazard curve

**Estimand.** Cells $c = (r, t)$ over the declared regimens and horizons, cause $j$. With
$\Psi_{c,j}(W) = \sum_a q_r(a \mid W) F_j(t \mid a, W)$ (after PR (a), the path-slot plug-in of
2.4), the coefficient $\beta_j$ solves

$$U(\beta) = E\Big[\sum_c h(c, V)\,\varphi(c, V)\,\{\Psi_{c,j}(W) - m(c, V; \beta)\}\Big] = 0,$$

the projection of `src/cleverly/longitudinal/msm.py:9-21` and `cleverly.msm.solve_projection`
(`src/cleverly/msm.py:1258-1300`), with $h$ and $\varphi$ known functions of the cell and $V \subset W$.
Under the logit link it is the Rosenblum and van der Laan (2010) parameter, (14); for every other
registered link it is the projection that `docs/technical-reference/msm-projections.md` defines. It
is well defined whether or not $m$ is right.

**Identification.** That of each cell's $\psi_{c,j} = E\Psi_{c,j}(W)$, which is the shipped one on a
held design (Moore and van der Laan 2009, Section 2) and that of 2.3 and 2.4 elsewhere.

**EIF.** $\beta$ is a fixed-dimension smooth function of the cell functionals and the law of $W$
(through $V$). By the chain rule (Rosenblum and van der Laan 2010, (17)),

$$D^*_\beta = M^{-1} \sum_c h(c, V)\varphi(c, V)\, w\Big[D^{(1)}_{c,j}(O) + \Psi_{c,j}(W) - m(c, V; \beta)\Big],
\qquad M = E\Big[\sum_c h\,\tfrac{dm}{d\eta}\,\varphi\varphi^\top\Big],$$

where $D^{(1)}_{c,j} = \sum_{k \le t}\sum_l h^{r,j,t}_l(k, A, W) R_k (dN_l(k) - \lambda_l(k))$ is the
hazard part of the cell's shipped EIF (`hazard.py:21-27`), $w$ the observation weight, and
$M$ = `projection.jacobian` from `solve_projection`. This is the shipped iterated-mean MSM curve
(`msm.py:997-1048`: `data.weights[:, None] * bracket`, raw scale) with the cell residual replaced by
$D^{(1)}_{c,j}$. A hazard fit has no outcome scaler, so $\Psi^*$ enters raw.

**TMLE.** A substitution estimator solves $P_n D^*_\beta = 0$ when the targeted hazards solve the
$p$ equations $P_n \sum_c h\varphi D^{(1)}_{c,j} = 0$ and $\hat\beta$ solves the empirical projection of
the targeted $\Psi^*_{c,j}(W_i)$. The second is `solve_projection(design, h, Psi*, w, link)` as on the
iterated-mean MSM (`msm.py:951-969`). For the first, the walk's targets are the $p \cdot J$
coefficient scores, not the $C \cdot J$ cell scores. Each is a per-unit linear combination of the
primitive score terms,

$$s_{j,m} = P_n\, w \sum_c C_{i,c,m}\, \mathrm{term}_{c,j}(O_i), \qquad C_{i,c,m} = h(c, V_i)\varphi_m(c, V_i),$$

so the universal-submodel direction is $\sum_{j,m} \gamma_{j,m} \sum_c C_{i,c,m} h^{c,j}$: the shipped
`direction` with per-unit coefficients $\gamma^\top C_i$ in place of global ones. Targeting the cells
instead would solve the coefficient scores only when $\varphi$ and $h$ do not vary with $V$; with a
modifier they collapse to one equation per cell (`msm.py:36-47` states the same fact for the
recursion). So the coefficient-score targets are necessary, and the mutation control in 4.1 shows it.

**Metric.** $\Sigma = \mathrm{diag}(\max(P_n \tilde D_m^2, 10^{-12}))$ at the initial fit, with
$\tilde D_m = \sum_c C_{i,c,m}(D^{(1)}_{c,j} + \Psi_{c,j} - \bar\Psi_{c,j})$ (the walked target's
cell-centred curve). Any fixed positive diagonal leaves the solution set unchanged; fixing it at the
initial fit follows Rytgaard and van der Laan (2024), Remark 2. The centring is this plan's choice.

**Per-horizon algorithm.** Refused (H14): it restarts at each horizon, and the coefficient score sums
cells of every horizon.

**Remainder.** The hazard TMLE remainder of each cell is a sum over nodes of products of the hazard
error and the error of $q/(gG)$ (Moore and van der Laan 2009, 4.1.2), and $\beta$ adds the
second-order delta-method term. **Linear-remainder verdict: no.** No reduced regression or mechanism
is fitted on an estimated index; the hazards, $g$ and $G$ are fitted on observed covariates.

**Inference.** The influence-curve variance of $D^*_\beta$, with clusters and weights as on every
hazard fit. The band over coefficients is the shipped MSM band.

### 2.3 Part (c): a modified treatment policy at the baseline decision

**Estimand.** At one decision with policy $d$ (deterministic, or a randomizer over branches $b$
with probabilities $p_b$, `Plan.policy_targets`/`mtp_assignments`, `regimen.py:720-760`),

$$\psi_{d,j}(t) = E\Big[\sum_b p_b\, F_j\big(t \mid d_b(A, W), W\big)\Big].$$

**Identification.** Díaz et al. (2023), Theorem 1 at one decision: no unmeasured confounding of
$A$ given $W$, censoring at random given $(A, W)$, and positivity of the policy:
$g^d(a \mid W) > 0 \Rightarrow g(a \mid W) > 0$, with $G_k(A, W) > 0$. The shipped MTP support checks
of the iterated-mean path apply unchanged (they run in `resolve_plans`, before the survival model is
read).

**EIF.** Two standard steps. First, at one decision the EIF of $E[Q(d(A, W), W)]$ for a smooth
functional $Q(a, W)$ of the conditional law of the later data given $(A = a, W)$ is
$r(A, W)\,\mathrm{IF}_{Q(\cdot, W)}(O)\big|_{a = A} + Q(d(A, W), W) - \psi$ with
$r = g^d(A \mid W)/g(A \mid W)$. Díaz Muñoz and van der Laan (2012), Result 1, (5), give it for
the shifted mean of an outcome; replacing that outcome regression by a smooth functional $Q(a, W)$ of
the later law is the chain rule, and the point-survival studies' exact bound already uses this form
for a modified treatment policy (`tests/studies/point_survival_common.py:9-19`). Second, $Q = F_j(t \mid a, W)$ is a smooth functional of
the hazards, whose conditional IF given $(A = a, W)$ is the shipped hazard term without the treatment
factor (Moore and van der Laan 2009, (15)-(16)). So

$$D_{d,j,t} = \sum_{k \le t}\sum_l \frac{r(A, W)}{G_k(A, W)}\,\kappa^{l}_{j,t}(k, A, W)\,R_k\,(dN_l(k) - \lambda_l(k \mid A, W))
+ \sum_b p_b F_j(t \mid d_b(A, W), W) - \psi_{d,j}(t).$$

With a randomizer, $g^d$ is the mixture density over branches (as `node_ratios` already reads it,
`src/cleverly/longitudinal/sequential.py:4040-4065`).

**Weighted submodel.** The hazards are needed at each unit's observed dose (for the residual) and at
its shifted doses (for the plug-in). The shipped engine puts $q/(gG)$ inside the covariate, which at a
shifted dose $a^* = d(A, W)$ needs $r(a^*, W)$ and $G_k(a^*, W)$. The classifier ratio
(`ratio="classifier"`, Díaz et al. 2023, Section 5.4) gives $r$ only at the observed dose, and the
density route would need the policy's inverse map at $a^*$. So part (c) moves the weight into the loss:
the covariate is $\kappa_{j,t}(k, a, W)$, computable at every dose from the state, and the loss of node
$k$ for unit $i$ is weighted by $\omega_{ik} = w_i\, r(A_i, W_i) / G_k(A_i, W_i)$ at the observed dose.
The derivative of the weighted log-likelihood along $\eta + \epsilon\kappa$ is the weighted score
$P_n \sum_k \omega_k \kappa_{j,t}(k, A) R_k (dN - \lambda)$, which is the hazard part of $P_n D_{d,j,t}$. So a
walk that solves the weighted scores solves the EIF, and the result is a substitution estimator
$P_n \sum_b p_b F^*_j(t \mid d_b(A, W), W)$. This is the weighted fluctuation Díaz et al. (2023)
use for the iterated-mean MTP and that `ltmle::UpdateQ` uses for its loss weights
(`msm.py:305-312` names the same split).

The weights differ between two policies, so one weighted loss cannot carry two of them. **Each MTP
regimen is targeted by its own walk** on its own state: slots = {observed dose} ∪ {shifted dose of
each branch}, all of one unit's own values. Every horizon and cause of that regimen share the walk, so
its curve stays monotone (the shipped argument, `hazard.py:62-68`, holds slot by slot). Static arms,
rules and known policies of the same fit keep the shared unweighted walk. A contrast between regimens
of different walks takes the difference of two substitution estimators and of their influence
curves, which is valid for each parameter separately; the band and contrasts read the stacked curves
as they do now.

`targeting="iterative"` runs the per-horizon Newton solve on the weighted scores; the same weighted
loss replaces the shipped one in its fallback (`solve_per_horizon`, `hazard.py:1372-1527`).

**The weight.** $\omega_k = w \cdot$ `plan.cumulative_numerator(data)[:, k]` /
`mechanism.cumulative(data, plan, g_bounds)[:, k]`, read from the plans after
`attach_policy_numerators` (the numerator raises at an MTP node before), the iterated-mean
convention for an MTP plan:
at a categorical node the numerator is $g^d(A \mid W)$ and the bounded cumulative holds
$g(A \mid W) G_k$; at a continuous node the numerator is the ratio $r$ and the treatment factor of
the cumulative is one, so the bound acts on the retention (`sequential.py:1450-1468`, 2080-2106). The
mechanism is evaluated at the MTP plan only, never at a shifted slot: the weighted loss needs no
mechanism at a shifted dose, and `_continuous_node_ratios` assumes every plan it sees holds a policy
at the node (`sequential.py:2127-2130`). A unit test checks $\omega$ against the clever-covariate
weight of the iterated-mean fit of the same plan.

**Held cells.** At a categorical node each slot value is a level, so the shipped `(T, L, J)` empty and
full cells (`hazard.py:1053-1061`) map onto every unit's slot values: a slot whose value is level $a$
at node $k$ takes the hold of cell $(k, a)$, and every copy of one $(k, a, W)$ shares it. At a
continuous node the cell is (node, cause) over every follower at risk, with no dose in the key: when
no follower has an event of cause $j$ at node $k$, every slot copy at that node is held at zero (and
full cells likewise). At a mixed node the cell is (node, categorical component values, cause), applied
to every slot whose categorical values match. Without these holds the clipped logit would leave a
score the walk cannot solve (`longitudinal-tmle.md:1257-1259`, `test_m_a_clipped_cell_stalls_the_walk`).

**Remainder.** A sum over nodes of products of the hazard error and the error of $r/G$, plus the
product of the hazard error and the error of the law of $(A, W)$ under the plug-in at the shifted
dose, which is exactly zero because the plug-in averages over the empirical $(A, W)$. Second order.
Díaz Muñoz and van der Laan (2012), Section 4.3: the variance estimate is consistent only when both
the mechanism and the hazards are; the study's double-robustness cells read point estimates and
report coverage only in the both-correct cells. **Linear-remainder verdict: no.** The classifier
ratio is fitted on the observed $(A, W)$ and the stacked shifted copies, not on an estimated index.

**Continuous dose, vector with a dose, and the design.** At a categorical or continuous node,
`history_design(1, treatment=..., include_current=True)` builds the design at the assigned value
(`src/cleverly/longitudinal/data.py:3387-3420`, the `dose_block`). At a mixed node it ignores the
assignment and appends the observed components (`data.py:3462-3466`), so the shifted slots of a
`JointPolicy` are built with `component_design(1, values=...)` (`data.py:2284-2307`) from each branch's
`(n, d)` block in `Plan.carry_targets(1)`, spliced into the node-1 design in place of the observed
block. A mutation that predicts the shifted slots at the observed components must miss (4.2). Predictions at the shifted doses are cross-fitted
with `cross_fit_predictions(..., predict_designs=...)` as the level predictions are now
(`hazard.py:927-940`).

### 2.4 Part (a): a treatment at several nodes

**Data and estimand.** $O = (W, A_1, C_1, Y_1, \ldots, A_T, C_T, Y_T)$ with no $L_k$
(`data.py:9-29`), categorical $A_k$. A regimen fixes a known density $q_{r,k}(a_k \mid \bar a_{k-1}, W)$
at each node: one-hot for a static arm and a rule (rules read `[W]` only here, `regimen.py:22-27`),
a known policy density otherwise. With $\lambda_l(k \mid \bar a_k, W)$ the cause-specific hazard given
the treatment history through node $k$ (the node order puts $A_k$ before $Y_k$, `data.py:21-24`), and
a treatment path $u = (u_1, \ldots, u_T)$,

$$\psi_{r,j}(t) = E \sum_u q_r(u \mid W)\, F_j(t \mid u, W), \qquad q_r(u \mid W) = \prod_{k} q_{r,k}(u_k \mid \bar u_{k-1}, W),$$

with $F_j(t \mid u, W)$ built from $\lambda(\cdot \mid \bar u_k, W)$ as in the held case.

**Identification.** Sequential randomization of $A_k$ given $(W, \bar A_{k-1})$ among those at risk,
censoring at random given $(W, \bar A_k)$, and positivity of the regimen along every path it puts mass
on. This is the g-formula of a longitudinal design without time-varying covariates, the composite
reduction that `scope-and-refusals.md:612-616` already names.

**EIF.** The likelihood factorizes into $p(W)$, the hazards $\lambda(k \mid \bar a_k, W)$ (Q factors) and
the treatment and censoring factors (g factors). The plug-in depends on the Q factors only. The
gradient along the hazard factor at node $k$ is the IPW-weighted hazard score times the derivative of
$\psi$ in that factor:

$$D_{r,j,t} = \sum_{k \le t} \sum_l \Big[\sum_{u:\, \bar u_k = \bar A_k} \frac{q_r(u \mid W)}{\prod_{s \le k} g_s(u_s \mid \bar u_{s-1}, W)\, c_s(\bar u_s, W)}\, \kappa^{l}_{j,t}(k, u, W)\Big] R_k (dN_l(k) - \lambda_l(k \mid \bar A_k, W))
+ \sum_u q_r(u \mid W) F_j(t \mid u, W) - \psi_{r,j}(t).$$

The inner sum runs over the paths that agree with the observed treatment history through node $k$.
For a deterministic regimen it has one term, with the indicator of following the regimen through $k$;
for a policy it is $q_r(\bar A_k \mid W)/(\bar g \bar c)$ times the policy-weighted mean of $\kappa$ over the
continuations, which is the clever covariate of a known stochastic intervention. On a held design
(every path constant) it is the shipped covariate. This derivation uses only the factorization and the
chain rule. Section 0: Stitelman et al. (2012) is the published source for it and the reading is
requested; rev 3 records its locators and any difference.

**Slots, prefixes and the fluctuation.** The state holds hazards on `(n, T, U, J)` over slots $u$
(paths). One hazard *function* $\lambda(k \mid \bar a_k, W)$ appears in every slot whose prefix through
$k$ equals $\bar a_k$. A fluctuation of that function must move every such copy by the same amount, or
the state is no longer one law and the plug-in is not a substitution estimator. So the direction at
slot $s$, node $k$, unit $i$ is

$$\Delta\eta(i, k, s) = \sum_{u:\ \bar u_k = \bar s_k} \sum_r \gamma_r\, \frac{q_r(u \mid W_i)}{\overline{gc}_k(u, W_i)}\, \kappa_{r}(k, u, W_i),$$

where $\kappa_r(k, u)$ is evaluated on slot $u$'s own curve (its future differs from $s$'s). Copies of one
prefix receive identical updates because the sum is the same set; a test asserts bit-equality of the
copies after a walk. The score of target $r$ reads, at each node, the observed residual times the inner
sum of the EIF. The direction is a function of the slot prefix and $W$, nonzero for every unit at every
slot; what a unit whose observed prefix matches no slot lacks is a residual in the score, and its own
unobserved-path hazard (not a slot) is never moved. Nothing zeroes the covariate by observed match.

**2.4.1 Slot set and slot mass.** Every slot is a full treatment path for every unit, built from
the regimen itself on every row, including rows that already had the event or were censored: the
plug-in $\sum_u q_r(u \mid W) F_j(t \mid u, W)$ reads every unit's counterfactual path. `Plan.values` is
never used for this: it holds code 0 off the risk set even for a static plan (`data.py:3510-3516`),
and a rule is not evaluated there (`regimen.py:428-436`). A static regimen broadcasts its labels. A
rule is evaluated on `[W]` for every row (possible because the design has no $L$). A policy regimen
contributes every path with positive probability for some unit, enumerated node by node with
pruning of prefixes of zero mass for every unit. Each regimen owns its slots: $q[r, i, u] = 0$ for every
slot $u$ that regimen $r$ did not contribute, so a path that two regimens share is two slots, each
carrying only its own regimen's mass, and nothing is counted twice. Their copies of each hazard agree
by the prefix argument above.

**2.4.2 Policy densities on counterfactual prefixes.** A policy density reads `policy_frame`
(`data.py:3310-3340`), which holds the observed earlier treatments and overwrites the density with
zero on rows off the risk set (`data.py:3326-3329`); `_resolve_plan` collapses a policy that is
one-hot on the reachable rows into a rule at the observed earlier arms (`regimen.py:1225-1229`). The
hazard multi-node path does neither. A private evaluator in `regimen.py` calls the declared density
once per enumerated prefix, on every row, with the earlier treatment columns set to the prefix's
labels and no zero overwrite, before any learner. Point-mass collapse is off on this path (the
existing `_collapse_point_masses=False` switch of `resolve_plans`); a policy that is one-hot simply
enumerates one path per unit. The covariate history passed is `[W]`.

**2.4.3 Cap.** A walk step holds the state (logits, hazards, survival, incidence), a candidate
state, the direction and the per-regimen temporaries (`hazard.py:1259-1271`, 1812), each of
$n \cdot T \cdot U \cdot J$ floats: about ten such arrays, one more state under `iterate="best"`, and the
retained initial hazards. The slot prediction designs scale as $n \cdot U \cdot p$ per node; they are
deduplicated per prefix class, since $\lambda(k \mid \bar a_k, W)$ depends on the prefix only. The
fit refuses (H17), before any learner, when the predicted peak $a \cdot nTUJ + b \cdot nUp$ exceeds 2 GB.
The constants $a$ and $b$ are fitted in the PR (a) smoke from the traced peak (`tracemalloc`, so
"traced", not resident) over the whole hazard fit at `iterate="best"`, at two fixtures that vary
$TJ$ and $p$ apart, and the constants and their measurement are recorded in the code comment and in a
test that recomputes the prediction.
Static and rule regimens do not reach it at practical $R$.

**2.4.4 Mechanism along a slot.** `Mechanism.cumulative_with_unbounded` (`sequential.py:444-489`)
reads the treatment and censoring factors that `fit_mechanism` filed under a plan's label. So each
slot is passed to `fit_mechanism` as an internal static plan whose values are the slot's codes (the
held engine does the same with `level_plans`, `hazard.py:757-786`), and the cumulative product is
then read by label. `g_bounds` apply to the cumulative product as now.

**2.4.5 Held cells and carry-over.** A held cell is (node $k$, prefix value $\bar a_k$, cause), and
its followers are the rows at risk at $k$, of positive weight, whose observed prefix equals
$\bar a_k$. When followers exist and none has an event of that cause, every copy of
$\lambda_l(k \mid \bar a_k, \cdot)$, in every slot whose prefix through $k$ equals $\bar a_k$, is held
at zero; a full cell holds every copy at all-cause one. So two copies of one hazard are held alike,
which the one-law argument needs. A prefix value with no follower holds nothing. The
`constant_node_plugin` status follows per regimen when any of its slots reads a held cell up to the
horizon. `node_bounds=`, competing causes, weights, clusters, stopping rules, `iterate=`,
cross-fitting and `truncation_curve()` act on the walk unchanged. `hazard_pooling="pooled"`,
separable regimens and `SurvivalCTMLE` stay held-only (H18).

**Remainder.** A sum over nodes of products of the hazard error and the error of the cumulative path
weight $q/\overline{gc}$. Second order; consistent if either all hazards or all treatment and censoring
factors are consistent. **Linear-remainder verdict: no.**

### 2.5 Part (b): covariates after baseline (provisional, not for review)

Expected shape, to be confirmed or replaced from the reading: discrete $L_k$ with finitely many
levels, a multinomial model $p(L_k \mid \text{past})$ per node as a further Q factor with its own
multinomial-logistic fluctuation, and slots that extend to joint $(L, A)$ paths, with rules and
policies evaluated on each enumerated covariate prefix. The clever covariate of the $L_k$ factor is
the weighted difference of the conditional future incidence across levels of $L_k$. The same prefix
argument applies to both factors. A continuous $L_k$ would need a conditional density and a
numerical integral inside the walk; whether to refuse it, and the cap on joint paths (or a Markov
dynamic program under `markov_order=`), wait on the reading. Rev 3 writes this section in full and
opens its review.

## 3. Code

All changes are in `src/cleverly/longitudinal/hazard.py` and `estimator.py` unless named. The
shipped held path keeps its code and its floats: each new behaviour is a branch taken only by a
design or setting that is refused today.

### 3.0 The no-movement gate

`SurvivalCTMLE` (`collaborative.py:82-93`), `SurvivalDRTMLE` (`drift.py:76`, 200-201, 1828) and the
separable fits (`separable.py:84`) import the hazard internals this row changes. So each PR runs, on
its head against `main`,
`python -m tests.canonical.replay_committed replay --studies <slug> <slug> ... compare BASE HEAD --rtol 0`
(the recipe of `tests/unit/test_hazard_block_pin.py:1-15`, without `--same-source`, which would let
an A/A run pass; the base side runs with `PYTHONPATH=<worktree>/src:<worktree>`) over every
registered study that runs hazard code: `canonical-ltmle-survival`, `canonical-ltmle-competing`,
`survival-node-bounds`, `separable-effects`, `canonical-ctmle-selector`, `survival-ctmle`,
`survival-dr-tmle`, `eliminated-competing-events`, `point-survival-hazard`, `point-survival-curve` and
`point-survival-curve-crossfit`. Each PR re-derives the list by grepping `tests/studies/` for
`survival_model="hazard"`, `SurvivalCTMLE`, `SurvivalDRTMLE`, `Separable` and importers of
`cleverly.longitudinal.hazard`, and records the grep. The gate records both `meta.json` heads (base
`main`, head the PR) and needs exit status 0. Any movement blocks the PR. An A/A control, if run, is
run apart and labelled. PR (d) also extends `test_hazard_block_pin.py` with one pinned `SurvivalCTMLE` value and
one pinned `SurvivalDRTMLE` value.

### 3.1 PR (d)

- `direction` (`hazard.py:1224-1275`): accept `coefficients` of shape `(R, J, H)` (shipped) or
  `(n, R, J, H)` (per unit). The per-unit branch builds `by_node` as `(n, R, J, T)`; the shipped branch
  is untouched.
- New `MSMTargets` (frozen dataclass in `hazard.py`): the `(n, C, p)` weighted design
  $C = h\varphi$ from `RegimenMSM.weighted_design` (`msm.py:295-303`), the cell → `(regimen index, horizon
  index)` map, and the causes. Methods: `scores(terms)` → `(J, p)`, `curves(terms, plug)` → `(J, p, n)`,
  `coefficients(gamma)` → `(n, R, J, H)`.
- `walk_curve` (`hazard.py:1730-1873`): optional `combination: MSMTargets | None`. With it, score,
  scale, metric and direction go through the combination; the record's `targets` are
  `(cause, term)` pairs. Without it, the shipped body.
- `target_regimens` gains `msm=`; a new `project_hazard_msm(data, model, state, inputs)` reads the
  targeted plug-ins $\Psi^*_{c,j}(W_i)$ and terms, calls `solve_projection` and builds $D^*_\beta$ as 2.2
  writes it. It returns `MSMRegimenFit` (`msm.py:513-563`) with `nodes=()` and a new optional
  `hazard: HazardFit | None` field, so the result, summary, band and `diagnostics()` code read it as
  they read an iterated-mean MSM. Each cell's `RegimenFit` is filed as now for the positivity
  diagnostics.
- `refuse_hazard_settings` (`hazard.py:2135-2222`): H5 narrows to `isotonic=True`; H14 added.
  `estimator.py` routes `msm=` + hazard to the hazard block (today it is refused before the block,
  `estimator.py:4504-4512`).
- `MSMRegimenFit.converged` (`msm.py:537-538`) reads `hazard.converged` when the hazard record is
  set, beside the projection's. The declared stopping rules (`_rule_state`) and `iterate="best"` read
  the walked targets through the combination.
- Replays: `_HazardReplay` (`estimator.py:1227-1260`) carries the evaluated `RegimenMSM`;
  `truncation_curve()` re-targets the MSM walk from the stored initial hazards.
- Support rows: two `G` rows (in sample, cross-fitted) with `msm` set, ids reserved in 3.5.

### 3.2 PR (c)

- `HazardInputs` (`hazard.py:357-455`) gains `loss_weight: FloatArray | None` (`(n, T)` $\omega$) and a
  `weighted` flag. When set, `_score_terms`, `scores`, `influence`, `direction`, `walk_loss` and
  `solve_per_horizon` use $\kappa$ (no `q/(gG)` factor) as the covariate and $\omega$ as the per-node
  weight on the residual and the loss; `q` (`(1, n, U)`) carries the branch probabilities over the
  shifted slots for the plug-in only; `observed` points at slot 0.
- New `mtp_slots(data, plan)` → the slot plans: slot 0 the observed dose, slot $b$ the branch doses
  (`Plan.carry_targets(1)` at a continuous or mixed node, the level map of `mtp_assignments` at a
  categorical one).
- `fit_hazards` (`hazard.py:845-948`) takes per-slot prediction designs instead of plans for MTP
  slots: at a categorical or continuous node, `history_design(1, treatment=slot values, ...)`; at a
  mixed node, the node-1 design with the observed component block replaced by
  `component_design(1, values=branch block)`. The observed slot reuses the observed design.
- Held cells: at a categorical node the level cells are mapped onto each unit's slot values; at a
  continuous node (node, cause) cells and at a mixed node (node, categorical values, cause) cells hold
  every matching slot copy (2.3).
- `target_regimens` splits the plans: MTP plans each run their own walk (or per-horizon solve) on
  their own inputs and state; the rest run the shipped shared walk. The returned dict is unchanged in
  shape.
- `refuse_hazard_design` (`hazard.py:2225-2318`): H7 and H11 removed; H16 added. H24 in
  `refuse_pooled_designs`; H25 in the replay entry (`_refit_bound`) before any targeting.
- `_run_hazard` and `_hazard_block` (`estimator.py:3497-3611`, 5368-5481): the mechanism is evaluated
  at the MTP plan only; $\omega$ is built as 2.3 states. H19 and H20 are checked in
  `refuse_hazard_design` with the regimens, before any learner (today H7 keeps MTP plans away from
  `target_separable`, `estimator.py:3576-3592`).
- Support rows: `G` rows for the categorical MTP, the continuous MTP (density and classifier routes)
  and the cross-fitted continuous MTP.

### 3.3 PR (a)

- `HazardInputs` gains `prefix: IntArray | None` (`(n, T, U)` prefix-class id per unit, node and slot)
  and `observed_match: BoolArray | None` (`(n, T, U)`), and `inverse` becomes `(n, T, U)` along each
  slot. `q` is `(R, n, U)` path probabilities. On a held design `prefix` is `None` and every array
  is the shipped one.
- `direction` sums the per-slot contributions within each prefix class at each node
  (`np.add.at` over the class ids, then a gather), as 2.4 writes it. `_score_terms` sums the
  observed-matching slots' terms. Both keep the shipped branch when `prefix is None`.
- New `path_slots(data, regimens)` → slot plans built from the regimens on every row (2.4.1), `q`
  with each regimen's mass on its own slots only, `prefix`, `observed_match`, with the cap check
  (H17) and the counterfactual policy evaluator of 2.4.2 (`regimen.py`). It never reads
  `Plan.values`.
- `hazard_inputs` builds held cells per (node, prefix value, cause) over the observed-prefix
  followers and applies each hold to every slot copy with that prefix (2.4.5).
- `refuse_hazard_design`: H1 removed; H15, H18, H21, H22, H23 and H26 added (order H22, H21, H15);
  `refuse_pooled_designs` unchanged; the H4 message edited.
- `estimator.py:5593` (`levels = level_plans(prepared) if hazard else ()`) becomes the slot builder.
- Support rows: `G` rows for static, rule and policy regimens on a three-node design, in sample and
  cross-fitted.

### 3.4 PR (b)

Rev 3.

### 3.5 Support-row ids and shared files

Fix-8 reserved T52-T54, C12 and G55-G57; X91 part G picks its own above G51. X70 takes **G60 to G63**
(G60 (d), G61 (c), G62 (a), G63 (b)), told to the X91 thread when PR (d) opens. Shared files
(`_support_rows.py`, `docs/references.md`, `scope-and-refusals.md`, `longitudinal-tmle.md`,
`docs/user-guide/survival.md`, `docs/roadmap.md`, the prose ledger) get X70's text in its own
section or table rows, never at a spot another open PR appends to.

## 4. Tests

Unit tests in new files `tests/unit/test_hazard_msm.py`, `test_hazard_mtp.py`,
`test_hazard_multinode.py` (and `test_hazard_time_varying.py` in (b)). Exact-law witnesses fit a
finite-support law passed as weighted data (every support point once, weight = its probability), so
an estimate that is right equals the truth to floating tolerance.

### 4.1 (d)

The shipped wrong-hazard witnesses use `abs=1e-8` at `tol=1e-10`
(`tests/unit/test_hazard_survival_law.py:206`, 336); the witnesses below use the same pairing.

- **Law-as-data witness.** Held binary $A$, binary $V = W_1$, $T = 4$, one cause; logit MSM
  $m = \operatorname{expit}(\beta_0 + \beta_1 a + \beta_2 t + \beta_3 aV)$, deliberately misspecified
  (the true curve is not in the model). Correct mechanism, a wrong hazard learner (additive logistic in
  $(k, a, W)$ with no $a \times W$ term, on a law whose hazard has one; a learner with no $W$ would give
  a plug-in $\beta_3$ of exactly zero under static regimens and uniform $h$): the targeted
  $\hat\beta$ equals the exact projection, computed by enumerating the law, within `1e-8`.
- **Mutation: cell targets with a modifier.** The walk targets the cells instead of the coefficient
  scores. On the same law the coefficient score stays above `1e-4` and $\hat\beta_3$ misses the
  projection by more than `1e-3`. On a $V$-free model (drop $aV$) the two agree within `1e-8`, the
  control that shows the mutation fails for the modifier and not for another reason.
- **Influence curve, saturated.** With the saturated hazard on law-as-data the initial score is zero
  and the walk does not move (the setting of `test_hazard_survival_law.py:1-9`). There the curve's SD
  equals the exact EIF SD of $\beta$ within `1e-10`, and the mutation without $M^{-1}$ differs by more
  than 10%.
- **Saturated equivalence.** Same saturated setting, a design saturated in regimen × horizon: the
  coefficients reproduce the per-cell estimates within `1e-10`.
- **Weights.** A weighted law-as-data fit with non-uniform observation weights gives the exact
  projection of the tilted law; the mutation that drops $w$ from the bracket of $D^*_\beta$ moves the
  SE by more than 1%.
- **Convergence plumbing.** A walk forced to stop short (`max_steps=1` through the private walk
  argument) makes `MSMRegimenFit.converged` false.
- **Refusals.** H5 narrowed, H14. The H5 test also follows its alternative: `msm=` with an MTP regimen
  and `isotonic=False`, `survival_model='iterated_mean'`, fits.

### 4.2 (c)

- **Law-as-data witness, categorical.** Three-level ordinal $A$, policy "one level up, top stays",
  dose-dependent dropout, correct mechanism, wrong hazard: the estimate equals the exact
  $E F(t \mid d(A, W), W)$ within `1e-8`, for a deterministic policy and for a randomizer with two
  branches.
- **Mutation: drop the ratio** ($\omega = w/\overline{gc}$ without the numerator) gives a bias above
  `1e-3`; **drop $1/G$** gives a bias above `1e-3`. Each control is zero-bias (within `1e-8`) on a law
  where the dropped factor is one (a policy that is the identity on the support for the ratio; no
  dropout for $1/G$).
- **Witness, vector with a dose.** A two-component treatment (a binary arm and a dose) under a
  `JointPolicy` that shifts the dose, wrong hazard. If the container accepts the dose on a finite
  support as weighted law-as-data, the estimate equals the exact truth within `1e-8`; otherwise the
  witness is statistical, on $n = 20{,}000$ draws within 4 SE of the quadrature truth. **Mutation:**
  shifted slots predicted at the observed components (the shipped `history_design` path) miss by more
  than `1e-3` (exact form) or 6 SE (statistical form). Control: the identity joint policy, where the
  two agree.
- **Continuous witness.** A Gaussian-location dose with a known density passed as a fixed density
  learner, additive shift $\delta$, a wrong hazard learner (no $W$ term): on $n = 20{,}000$ draws the
  targeted estimate lies within 4 SE of the quadrature truth and the weighted score is solved to
  `tol`. The drop-ratio mutation misses the truth by more than 6 SE on the same draws; a classifier
  fitted with the shift sign reversed misses by more than 6 SE as well (the route-specific mutation).
- **Weight agreement.** $\omega$ equals the iterated-mean fit's clever-covariate weight for the same
  plan, at a categorical node, at a continuous node on each ratio route (density and classifier), and
  at a mixed node. This ties the classifier ratio to the validated iterated-mean route.
- **Held cells at a dose.** On the continuous law with a node that has no event of one cause, every
  slot copy at that node is held, the walk converges, and the estimate is within 4 SE of the truth.
- **Held cells.** A categorical MTP law with an empty level cell at one node: every slot copy of that
  level is held at zero; the copies stay bit-equal after the walk.
- **Monotone curve.** Each MTP walk's curve is non-decreasing in floating point
  (`tests/unit/test_survival_monotone.py` pattern).
- **Refusals.** H16, H19, H20, H24, H25; the H7 and H11 tests turn into fit tests, and
  `tests/unit/test_longitudinal_mixed_node.py:466` changes with H11.

### 4.3 (a)

The base law: binary $A$ at three nodes depending on $(W, A_{k-1})$, dropout on $(W, \bar A_k)$, events
from node 1, hazard on $(W, A_k, A_{k-1})$. Regimens: always, never, a rule $d(W)$, a known policy with
$q(1 \mid a_{k-1}, W)$ depending on the previous arm, and a one-hot policy "stay on the previous arm"
(which `_resolve_plan` would collapse at the observed arms).

- **Law-as-data witness.** Correct mechanism, wrong hazard (no $A_{k-1}$ term): every estimate equals
  the enumerated truth within `1e-8`.
- **Mutation: slots from `Plan.values`.** Building the slots from `Plan.values` (zero-filled off the
  risk set, collapsed policy) misses the truth by more than `1e-3` for always and for "stay".
- **Mutation: copies updated apart.** Each slot updated by its own term only (no prefix sum): copies
  of one prefix diverge (asserted), and the reported estimate differs by more than `1e-6` from the
  plug-in recomputed from one copy per prefix. No miss against the truth is asserted: path by path
  the copies can each solve their own score.
- **Mutation: double-counted slot mass.** Regimen $r$ carries nonzero $q$ on another regimen's
  duplicate of a path it also owns, so that path's mass counts twice: $r$'s estimate misses by more
  than `1e-3`.
- **Mutation: node-1 weight only.** $\overline{gc}_k$ replaced by $g_1 c_1 \cdots c_k$: bias above
  `1e-3`. Control: a law whose later treatment copies the previous arm, so every dropped factor is one
  along the always and never paths; there the mutation agrees within `1e-8`.
- **Mutation: observed residual at a non-matching slot.** A unit that deviated contributes its
  residual: bias above `1e-3`.
- **Held cells by prefix.** A law with an empty prefix cell shared by a rule slot and a static slot:
  both copies are held, stay bit-equal, and the estimates equal the truth.
- **Held reduction.** A multi-node design whose treatment never changes after node 1, declared
  multi-node, gives the held fit's estimates within `1e-10`.
- **MSM on multi-node regimens.** `msm=` over the four static paths of two nodes with a cumulative-dose
  term and a modifier: exact projection within `1e-8`; the cell-target mutation of 4.1 misses.
- **Cap.** H17 fires before any learner at the predicted peak; the prediction test recomputes it.
- **Refusals.** H15, H18, H21, H22 (both orders), H23, H26; H1's test turns into a fit test.

## 5. Studies

One registered study per part, gated (not `reporting`), declared before its first run, with the
families of `point-survival-hazard` (`tests/studies/point_survival_hazard_properties.py:1-36`):
interval calibration with the shrunken-SE and noise controls, double robustness (four nuisance
configurations), targeting necessity, root-n and efficiency ladder, power, and simultaneous coverage.
Truths and efficiency bounds are exact sums on finite laws, or quadrature to `1e-10` on the Gaussian
dose law of (c), computed by code that shares nothing with the estimator
(`point_survival_common.py:1-20` pattern). Correct learners are parametric and correctly specified;
the correct hazard learner is additive-logistic and not saturated, so targeting moves the fit.

**Wrong hazard learners**, one per part, each with its exact-law plug-in bias computed in the design
test and required to be at least 3 efficiency SDs at the primary n, so targeting necessity and the
both-wrong DR cell have something to show: (d) an additive logistic hazard in $(k, a, W_1)$ with no
$a \times W_1$ and no $W_2$ term, on a law whose true hazard has both (the design test computes the
bias of its plug-in $\beta$ coefficient by coefficient, and requires the plug-in $\beta_{aV}$ to have a
nonzero exact-law limit and a positive variance over the pilot draws; a learner with no $W$ gives
$\beta_{aV} = 0$ in every sample); (c) a logistic hazard in $(k, a)$
with no $W$; (a) a logistic hazard in $(k, A_k)$ with no $A_{k-1}$ and no $W$. The intercept-only
learner of `point_survival_hazard_properties.py:30-34`, whose plug-in contrast is zero in every
sample, is not used.

**Where the per-horizon and the hazard fits differ** (the roadmap's acceptance). Each study adds a
`reporting` cell that fits the same draws with `survival_model="iterated_mean"` (without isotonic in
`hazard-msm`, where msm= with isotonic stays refused; with and without `isotonic=True` elsewhere) and
records, at the primary n: the share of replicates whose iterated-mean curve decreases somewhere, and
the SD of the paired difference between the two fits over the efficiency SD. A pilot module
(`tests/studies/<study>_pilot.py`) computes both on 200 draws and commits its output; the design test
reads that artifact (`tests/unit/test_eliminated_competing_events_design.py:200-212` pattern). It
requires the non-monotone share of the cells without isotonic to be at least 0.10, with its binomial
interval at 200 draws stated, and the paired-difference ratio to be at least 0.05; the declaration
states the pilot values.

Replication counts below are provisional. Each design test computes the calibration pass
probability from the SE-ratio rule (at least 0.90 per cell, arm-pooled family-wise 0.95, smallest
multiple of 400), the exact-law power of each power cell and of each control, and the declaration
fixes them. Nothing is copied from a sibling. CPU budgets are rough (to be timed in the smoke).

| study | law | primary cells | provisional R and n | rough budget |
| --- | --- | --- | --- | --- |
| `hazard-msm` (d) | held binary $A$, $W = (W_1, W_2)$ finite, $V = W_1$, $T = 5$, one cause; and a competing-risk variant at $T = 4$ | the coefficients of a logit MSM with an $a \times V$ term and a linear horizon trend; an identity-link cell | calibration 4,000 at n = 2,000; DR 1,200 per configuration; ladder 800 at 1,000/2,000/8,000 | about 15 core-hours |
| `hazard-mtp` (c) | (i) the `dose` scenario of `point_survival_common` (dose on 0..5) with "one level up"; (ii) a finite-$W$ Gaussian-dose law, additive shift, both ratio routes; (iii) cross-fitted (ii); (iv) a binary arm × dose vector under a `JointPolicy` shifting the dose | the survival difference at the last node and the curve | calibration 4,000 per law at n = 2,000; DR 1,200; ladder 800 | about 35 core-hours |
| `hazard-multinode` (a) | the base law of 4.3 at three nodes, and a five-node variant for the enumerated policy | always vs never, the rule, the policy and "stay", at each horizon; an MSM cell over the static paths with a cumulative-dose term and a modifier | calibration 4,000 at n = 2,000; DR 1,200; ladder 800 | about 30 core-hours |
| `hazard-time-varying` (b) | the `three_arm` scenario's binary Markov $L_k$ (`survival_point.py:14-16`), held $A$; and a two-node treatment variant | rev 3 | rev 3 | rev 3 |

Controls and the failure each targets: the shrunken-SE control (SE × 0.70 in `hazard-msm`) must fail calibration; the
noise control must fail; in the DR family the both-wrong configuration must show bias above the
declared margin (its power is computed); in targeting necessity the plug-in of a wrong hazard must
miss by the computed plug-in bias above.

Red-cell reading, declared now: a red calibration row is a finite-sample red only when the 99% interval
of its SE ratio contains 1, its coverage is consistent with 0.95 and the diagnosis finds no defect
(`guide/studies.md`, Red cells). Any other red row is a defect suspect and blocks the PR.

No comparator. R `ltmle` fits iterated means, `survtmle` a baseline treatment only, `lmtp` iterated
means; none fits these hazard targets, so the evidence is labelled Python property evidence with no
comparator, which never blocks (`guide/science.md`, Theory and comparators). Rev 3 checks whether
the Stitelman et al. (2012) software is a usable comparator for (a) and (b).

Runs: cloud runner threads (each study is under 24 hours on 4 cores), unless the local queue is idle
and faster. Fix-row studies keep priority.

## 6. Docs

Per PR, in the same PR:

- `docs/technical-reference/longitudinal-tmle.md`, "Hazard-based survival targeting": the design
  and regimen rows of the contract table, a subsection per part (the EIF, the submodel, the walk, the
  cap), the outputs table.
- `docs/technical-reference/scope-and-refusals.md`: the H-table rows of 1.2; the paragraph on H1 and
  H2 (lines 612-618) rewritten; the X70 tracking sentence (line 620) removed after PR (b).
- `docs/user-guide/survival.md`: one section per part (the survival guide's X91 sections are added
  by that thread; X70 adds its own sections below them).
- `docs/technical-reference/evidence.md` and `docs/technical-reference/index.md`: the new study
  rows.
- `docs/references.md`: Stitelman et al. (2012) and Rytgaard et al. (2022) locators once read.
- `docs/roadmap.md`: each PR edits the X70 table to drop its part; PR (b) removes X70 and adds it to
  the delivered page. The tier table row (line 85) and the tier sentence (line 71) are updated.
- Refusal messages that name X70 (`hazard.py:140`, `HAZARD_ROADMAP`) leave with the refusal each
  PR delivers; H2 is the last, in PR (b). The new refusals are `api_redirection` and carry none.
- `docs/architecture-invariants.md:765-771` ("requires a held baseline decision ... (H1 to H3, H7 and
  H11)"), in each PR that drops one of those ids.
- `scope-and-refusals.md:109` (the summary row) and line 597 (H4's message, PR (a)).
- `longitudinal-tmle.md:1344` ("each refusal H1 to H11") and :1376 ("refused ... `msm=` (H5)").
- The per-study `docs/technical-reference/method-evidence/<study>.md` pages and the
  `validation-grid.md` rows of each new study.
- `tests/unit/test_hazard_refusals.py`'s module docstring, and
  `tests/unit/test_longitudinal_mixed_node.py:466` (H11's vector test) in PR (c).
- Prose procedure: `python -m tests.prose`, judge, `--update`, `accepted:` reasons;
  `nox -s docs` before each handoff.

## 7. Order and dependencies

1. PR (d): needs nothing new; smallest. Study `hazard-msm`.
2. PR (c): builds on (d)'s branch only where `hazard.py` overlaps (the `HazardInputs` fields); study
   `hazard-mtp`.
3. PR (a): builds on (c); the generalized slot arrays. Study `hazard-multinode`, with its own MSM
   cell over multi-node regimens.
4. PR (b): after the reading and rev 3; builds on (a).

Each PR: implementation, Opus-medium implementation review, remediation, study declaration and design
review, smoke, runner brief, run, register, PR, green CI, admin merge. X91 part G touches different
modules; docs edits stay in separate sections.

## 8. Open questions

The rev 1 review answered each (`plan-review.md`, "Open questions"); the answers are adopted.

1. *Per-horizon algorithm with `msm=`.* Refused (H14).
2. *One walk per MTP regimen.* Adopted; `msm=` beside an MTP regimen is refused (H19).
3. *Policies at later nodes.* Enumerated with the cap (H17), paths built from the regimen on every row
   (2.4.1, 2.4.2).
4. *Cap value.* Fixed in code from the measured peak, target 2 GB (2.4.3); not a keyword.
5. *PR split.* One PR per part (accepted).
