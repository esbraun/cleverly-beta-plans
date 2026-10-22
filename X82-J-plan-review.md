# X82 part J plan review (rev 1)

Reviewer: Opus, medium effort, 2026-10-22. Code read at cleverly-tmle main ca880889.

**Verdict: APPROVE WITH CHANGES.** The band-rank construction is the right choice. The point
pooled-permutation proof and the longitudinal induction are both correct. The rejection of the
restricted permutation is sound. Two specification gaps would bring back the #428 crash: the
vector chain-rule frame (B1) and an empty cluster intersection on the placebo history (B2).
Section 3.2 makes one false identification claim (M1). The up-front check in 3.3 runs fewer
checks than the refit does (M2). The new scope axis does not say what the committed SP and SL
cells cover (M3). Adopt B1 and B2 before code starts. Adopt the M rows in the J PR.

## Findings

| id | section | finding | required change |
| --- | --- | --- | --- |
| B1 | 3.1 vector row | A point vector component's declared support reads its chain-rule frame: the history, every categorical component, and the continuous components before it (`policy.py:2561` `_component_frame`, used by `check_component_supports` at `policy.py:3453`). In the plan, the block permutes jointly and "each component maps its own position". The plan does not say which frame the band is evaluated on. If the map uses the receiving row's observed components, the refit's support check reads the placebo components and can reject the dose. That is the #428 crash again, on vectors. | State the vector map in the same way as 3.2 step 4. Map the components in column order. Evaluate component `j`'s band on the receiving row's covariates, the donor's categorical components, and the already-mapped placebo doses `< j`. Add this case to the "doses stay in the band" witness. Use a component-2 band that reads component 1 with a nonzero coefficient. As the mutation control, map component 2 on the observed component 1 and show that the refit check fails. |
| B2 | 3.1 cluster row, 3.2 | (a) The point placebo does not draw per cluster. `_permuted_treatment` (`refute.py:905-922`) and `_drawn_treatment` (`:4420-4444`) never read `data.cluster`. Only the Markov kernel draws per cluster (`_markov_placebo.py:53-72`, `:129-135`). Parent 5.1.1 says otherwise, but the code is what holds. So the point cluster row describes a draw that does not exist. (b) For the longitudinal kernel, the intersection `[max L, min U]` is non-empty on the **observed** history only. Take a band that reads `A_{t-1}`, for example `[c_i A_{t-1}, c_i A_{t-1} + 1]` with `c_i` varying within the cluster. A placebo `A'_{t-1}` can then separate the rows' bands, and the intersection on `H'_t` is empty. No placebo dose then exists, and the refit stops on the declared-support check. | Make the cluster rule longitudinal only, and say that the point draw is per row. Evaluate the intersection on the placebo frames `H'_t`, node by node. If it is empty on any draw, refuse before any refit through the 3.3 pre-check (`IMPLEMENTATION_GAP`, `X82`), and name the cluster and the node. Add a witness: a cluster whose rows have different bands with nonzero spread, and the doses stay constant within the cluster. Add a mutation control: a per-row map breaks the constancy. |
| M1 | 3.2 "Identification on the placebo law" | "An MTP that maps every in-band dose into the band meets this" is false for this kernel. A continuous node `t >= 2` takes the node-`t` value of the donor whose previous value is nearest (`_markov_placebo.py:197-231`). In effect each placebo trajectory is a resampled observed trajectory (parent 5.1.2). Given the history, `u'_t` is a point mass, or uniform over the tied donors. So `g'(a_t \| h_t)` is degenerate, and a shifted dose has kernel probability 0. The exact null still holds, because each sequential regression is free of `a'_t` and its treatment-free extension gives `E[Q_1]`. But the density ratio of the placebo law does not exist, so the refit's targeting step is an extrapolation. The constant-dose kernel shipped today has the same property, so this is not new to J. | Replace the sentence. Say that the null holds through the treatment-free regressions. Say that the population ratio is undefined under the nearest-donor kernel, as it already is today, and that LJ1 measures the resulting size. Optionally, draw the donor uniformly among the `k` nearest previous positions. That draw is still covariate-free, so the proof holds unchanged, and it gives the transition a spread. If J adopts it, apply it to positions only, so that the constant-band draw stays bit for bit. |
| M2 | 3.3 | The point fit runs `preflight_point_policies` (`policy.py:2944-3021`). It checks R-a2, the undeclared atom R-b4 (`_refuse_undeclared_atoms`, `:2866`), R-b2 (`check_declared_atoms`), and then `check_continuous_policy` (`:2273`). `check_continuous_policy` reads more than the support: partition (`_check_partition`, `:3076`), monotonicity, collapses, ties (`:3195`) and atom images. Placebo doses take new values, so a Piece whose bounds read the frame can miss one, and a `draw` replicate can drop a rare atom (R-b2). The plan names only two of these functions, and its message covers only the support failure. A policy that passes those two checks can still crash a refit partway through the replicates. | Run the refit's full preflight on each of the `R` placebo data sets before any refit: `preflight_point_policies`, and the longitudinal regimen preflight on `H'_t`. Raise the underlying refusal, prefixed "on placebo draw r". Keep the Assumption 1 sentence for the R-a1 case. Name the `RefusalReason` of each wrapped case. Also note that the outcome depends on the seed: a policy can pass on one seed and fail on another. To make the check deterministic for monotone policies, also check every row at its band's two pooled extremes (`min u`, `max u`). |
| M3 | 5 scope axis | `CalibrationScope` (`_interpretation.py:426-480`) and the committed `tests/canonical/refuter_calibration_point/cells.csv` have no placebo-draw field. SP ran the default `permute` only. The plan says existing rows cover "`permute` and `draw` point". That widens SP rows to a draw that no cell ran, which is what scope containment (parent 4.1 item 7) forbids. The plan also does not say where the containment test reads the axis for SP and SL cells, whose `cells.csv` lacks the column. | Point rows cover `{"permute"}` and longitudinal rows cover `{"markov"}`. `draw` stays descriptive. Record the draw in `FitConfiguration` from the refute call. For SP and SL, either add the column through each study's `regenerate.py` (configuration only, no fits) and declare it result-neutral in `tests/canonical/provenance-revisions.md`, or read it from a study-level constant. Say which. Do not hand-edit recorded artifacts. Also check that the axis is needed. The treatment-kind and estimand-kind axes already keep SP and SL rows off banded MTP fits, so the axis only separates SJ rows from constant-band and `band_draw` fits. A two-value "banded" flag plus the existing mode would do the same job. Either form is acceptable if it is stated. |
| M4 | 5 SJ PJ1 | The size of PJ1 depends on whether the declared quadratic-logistic classifier can represent the log ratio of the placebo law. That law is a location-scale image of the position law, with width reading `W`, under a capped shift. The plan already names this as the main size risk (4, first row). Without a check, PJ1 can go red for a reason known in advance, and the red-cell rule (parent 8.2) forbids a rerun. | Make the design test compute the classifier's population fit on the PJ1 placebo law, on a large Monte Carlo sample, before the declaration commit. It reports the misspecification of the ratio. Alternatively, choose a position law for which the declared classifier is correct. Record the ratio route in the scope. The `ratio="density"` route bins the dose globally, and that is poor for narrow bands. The route must stay descriptive, because no cell covers it. |
| M5 | 3.1 atoms; 10 Q2 | The reasons given for refusing an out-of-band atom ("a row-dependent atom share leaks the covariates") and a mixed-finite band are wrong. The proof needs `u' ⊥ (Δ, Y) \| W`, not `u' ⊥ W`. The band already makes `A'` depend on `W`. A permutation within strata, where the stratum is a function of `W`, keeps the exact null. The zero-width rule already relies on this. Examples of such strata are the bound-type pattern, and "this row's band contains atom `k`". So valid draws exist for both cases. | Keep both refusals as `IMPLEMENTATION_GAP`, `X82`, but give the true reason: "not implemented: the stratified draw is exact but changes the atom share by row". Rewrite the 3.1 proof to state the conditional-independence form. Answer Q2 this way. |
| M6 | 6 zero-width | The mutation control "putting a zero-width row's position (defined as 0) in the pool changes the pooled law (detected by the enumeration)" cannot fail the exact-null enumeration. With the zero-width `u = 0` in the pool, `u'` is still uniform over the pool for every row, independent of `(W, Y)`, so the contrast stays 0. What it changes is the dose law: it puts mass `1/n` per zero-width row at `L(W)` on rows with positive width. That is an edge atom. Under CLAUDE.md, a mutation control must be able to fail. | Change the control so that it asserts the no-new-atom property. With the mutation, the pooled share of rows with positive width at `A' = L` is greater than 0, and the `_refuse_undeclared_atoms` check of M2 fires on an enlarged case. Keep the zero-width row in the exact-null witness law. |
| m1 | 3.2 steps 1-4 | These cases are missing. (a) The band is zero-width on `H'_t` but not on the observed `H_t`, or the reverse. (b) The band is inverted, infinite, or NaN on a placebo history that the data never recorded. A callable bound is checked only on observed frames (`Support.__post_init__`, `policy.py:536-551`, checks constants only). (c) A donor whose position at `t-1` or `t` is undefined. (d) A held continuous node (`longitudinal/data.py:964-966` copies node 1's support to every node), where the copied dose can leave a later band that reads `L_t`. | Draw positions for every unit at risk. Decide zero width on `H'_t`. Exclude donors with no defined position. Refuse inverted or non-finite placebo bands in the 3.3 pre-check. State the held rule: refuse a held node with a callable band, or map once and check every node. |
| m2 | 3 proofs | Both proofs need the callable to be a row-wise function of the frame. A closure over the observed dose, such as `lambda h: a_obs - 1`, passes the original fit and leaks `A` into the placebo in full. A function of the whole covariate column, such as a rank, is acceptable. | Add a cheap guard on the callable: evaluate it on a row-permuted frame, and refuse unless the result equals the permuted bounds. A rank stays acceptable. State the condition in the docstring. |
| m3 | 3.1 known mechanism row | The citation `_markov_placebo.py:373-375` covers the longitudinal case only (the line is in fact `:376`). The point refusal is in `data/known_mechanism.py:71` ("a treatment with no arms"). | Cite both. |
| m4 | 4 "the least dependence" | "The least any band-respecting draw can have" is false when the bands share a common interval. A draw on that common interval is independent of `W`. | Reword: band rank keeps the observed position law and its persistence, and it is not minimal. |
| m5 | 5 SJ | "Family-wise pass probability meets the parent 8.3 rule". Parent 8.3 has no family-wise rule, and 8.8 says that none exists. | Give the number: two size readings at true size 0.05 pass together with probability 0.9879² ≈ 0.976. Each power reading passes with probability 1.000 at power 0.95. |
| m6 | 5 LJ1 | "The pricing notebook's learners" fixes the learner fingerprints of the row. The timing basis (30 refits in about 2 minutes at `n = 10,000`) may be wall time on several threads. The band `[a + b e_t + c A_{t-1}, ...]` gives no width term, so the scale part of the map may go unused. | Name the learners, and prefer GLM if the notebook allows it. Probe the time on one thread in the declaration smoke. Give LJ1 a width that reads the history with a nonzero coefficient. For the stale-row control, say that a stale unit keeps its whole observed trajectory. |
| m7 | 6 constant band | The witness "drawn columns equal main's" catches a removed guard only if the test data contain a row where the transform changes a bit. | Choose the witness data so that the mutation control's row is in it. A single test then carries both the witness and the control. |
| m8 | 6 longitudinal null | The mutation that maps on the observed `A_1` is shown only as a support failure. | Also enumerate its contrast. The observed `A_1` correlates with `Y`, so the contrast is nonzero, and this shows that step 4 matters for the null, not only for validity. |

## Notes

**Point proof (Q1).** I checked the proof. Over all `n!` permutations, each pair (row `j`,
position `u_k`) occurs `(n-1)!` times. The pooled empirical law is therefore the product of the
empirical laws of `(W, Δ, Y)` and `u`. `A' = L(W) + u'(U(W) - L(W))` is injective in `u'` for a
given `W`, so `E[Y | A', W] = E[Y | W]`. The proof reads neither `Y` nor `Δ`. The pool is the set
of rows that record a dose, and that set is unchanged. The `draw` mode is exact in the same way.

**Longitudinal proof (Q1).** I checked the induction. `ū'` is independent of `O⁻`, so
`ū'_t ⊥ O⁻ | h⁻_t`. Since `ā'_t = f(h⁻_t, ū'_t)`, the parent's step 2 follows by the tower
property. Censoring and the at-risk mask are functions of `O⁻`, and `policy_frame` never holds
`A_t`, `C_t` or `Y` (`longitudinal/data.py:3056-3075`). When the band reads earlier treatments
through `H'_t`, the induction still holds. The data change the proof needs is the sequential
map, which the plan already has. M1 is about identification of the ratio, not about the null.

**Option B (Q2).** The rejection is sound on theory alone. A row's own dose is always feasible.
So in the pooled law the pair (row `i`, row `i`) has weight above `1/n` that depends on
`(A, W)`, and the product form fails. The plan check supports the claims, but only weakly
through the slope. At `h = 0.1` the restricted slopes are +0.394 (SE 0.159) and -0.169
(SE 0.060). Their signs are opposite, so the chain does not mix. The slope's MC SE is large
because a narrow band leaves little variation in `A'` given `W`. The direct measures carry the
evidence: the own-dose share is 0.093 against about 0.0025, and the position correlation is
0.177. The band-rank results agree with exact theory: own-dose share 0.002 against `1/400`, and
correlation +0.001. The j1 band-rank slope is +0.100 (SE 0.073, 1.4 SE) and the j1b slope is
+0.018 (SE 0.057). The plan states both correctly. The band-rank column of j1 shows no slope
from misspecification. The reason is that the band is linear in `W`, which the OLS model
contains. j1 therefore does not exercise the band-induced bias described in section 4. The plan
says so, and SJ must measure that bias (M4).

**Floating point.** The probe in the scratchpad mapped 2·10⁶ rows with bounds over 16 orders of
magnitude and `u ∈ {1, U(0, 1)}`. No mapped dose left `[L, U]`, and `u` computed from in-band
doses stayed in `[0, 1]`. The assertion in 3.3 can therefore stay an assertion. Keep it in the
witness.

**Policies (Q3).** An incremental or risk-ratio tilt is refused on a continuous dose
(`policy.py:2331`), so it cannot reach J. A stochastic policy with a known density is not
support-checked by `check_continuous_policy`, which returns early at `:2346`. Its support is the
original fit's responsibility. J leaves that unchanged, and J should note it. A cap that reads
the band reads the same frame as the band: the covariates on a point fit and `H'_t` on a
longitudinal fit. It is therefore consistent.

**CLAUDE.md.** J removes `_refuse_row_varying_support` outright and adds no alias. The remaining
refusals are explicit gaps. M6 and m7 are the two places where a planned mutation control could
not fail. Every other witness carries a nonzero term (the width reading `W`, the node-2 band
reading `A_1`), as CLAUDE.md requires. Add the same for B1 and B2.

**Cost.** PJ1 at about 0.5 s per classifier-ratio fit is plausible (SP's GLM ATE ran at about
0.07 s). LJ1 at 1 to 2 s is plausible if m6's single-thread probe confirms it. The parent rule
"report when above twice the line" covers the rest. One point cell and one longitudinal cell are
enough for Q4, because `band_draw` stays descriptive and the reading states its scope.
