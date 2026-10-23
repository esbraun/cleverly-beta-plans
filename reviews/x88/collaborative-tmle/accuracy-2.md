# Accuracy review 2 (Opus medium, full repository, verbatim; page at cbb1ab8)

## Accuracy review 2: collaborative-tmle.ipynb (cbb1ab8)

I checked the page against the stored outputs, the callback, the source and the technical reference. I reran the sensitivity cells and a clustered fit; the scripts are in /tmp/claude-0/-home-user/902ffd1e-054c-5e74-863d-f24465a61ba2/scratchpad/acc2/ (probe2.py, probe3.py, probe4.py). I edited no repository files.

### Round-1 findings: status

| # | status |
| --- | --- |
| 1 RV reading | Fixed and correct. At 0.12/0.12 the bias is 0.1605, below ψ 0.1629. At 0.080 the lower limit is about 0. The offset clause is right. |
| 2 staffing gain vs share | Mostly fixed. gain/(1+gain) is right: `cf_d = (nu2_long − nu2_short)/nu2_short`, clipped to [0, 1] (`omitted_variable.py:3106`), and the bound's factor cf_d/(1−cf_d) equals the gain when cf_d is the share. Staffing's share is 0.4829, and the tipping strength 0.00743 reproduces. Three problems remain (findings A, B, C). |
| 3 At a glance / interpret qualifier | Fixed. Finding E adds one small condition. |
| 4 F19 reason | Fixed ("no theory yet gives … its right width"). |
| 5 gap cut-off | Fixed (the right models; it holds only for this design; a small gap does not show the model is right). |
| 6 title caveat | Fixed ("stays on target if either of its two models is"). |
| 7 thinner margin | Fixed ("the collaborative one sits closer to zero"). |
| 8 "bound reads slightly narrow" | **Not done.** It is still only in the Details, and the main path now gives the opposite-direction gain caveat alone (finding C). |
| 9 where-next route | Fixed. |
| 10, 11, 12 | Fixed. |

### Findings

**A. sensitivity-reading, should-fix.** Quoted: "would need a success-side strength below 0.01 to pull the lower limit to zero (0.0005 on the benchmark's scale, 0.0074 at staffing's share)".
- *Problem 1:* "would need … below 0.01" reads as a ceiling. The strength meant is the smallest one that does it.
- *Problem 2:* The printed staffing row "[-0.2033, 0.5267]" is still never read on the main path. Staffing's own cf_y, 0.0041, lies between the two tipping values. A staffing-strength confounder therefore overturns the result only on the benchmark's scale. At the share 0.48 the lower limit stays at **+0.028** (my rerun; the callback asserts > 0). A reader who sees −0.2033 can't reconcile it with the reading.
- *Suggested:* "…a confounder tied to the offer that tightly would pull the lower limit to zero with a success-side strength of 0.0074 at staffing's share (0.0005 on the benchmark's scale). Staffing's own strength, 0.0041, falls between the two, so its row's lower limit of −0.203 holds only on the benchmark's scale; at its share the limit stays at about 0.03."

**B. sensitivity-reading paragraph 1, should-fix.** Quoted: "a weight-side strength of 0.058, about 1.3 times readiness's 0.045".
- *Problem:* This compares a share (0.058 is a direct bound input) with a gain (0.045). Paragraph 2 converts staffing to a share but leaves readiness as a gain.
- *Evidence:* Read as shares, readiness is 0.102 and 0.043. Its lower limit is then **0.020**, not 0.013, and the tipping weight-side strength is **0.064, 1.48×** (my rerun). "A little more tied" survives either way.
- *Suggested:* "…about 1.3 times readiness's 0.045 on the benchmark's scale (1.5 times if both are read as shares)." Alternatively, say once that paragraph 1's figures are on the benchmark's scale, where small gains nearly equal shares.

**C. sensitivity-reading / Details, should-fix (round-1 item 8).** The main path now carries only the "gain is pessimistic" direction. The opposing caveat, that the fitted ν² of 8.04 is below the population's 9.1 to 10.1 so the bound "reads slightly narrow", sits only in the Details. That is a condition on "about 1.3 times". The `nu^2` output line is also still unread on the main path.
- *Suggested half-sentence:* "The fit also slightly underestimates the weights' size (nu², 8.04), which makes the bound a little narrow."

**D. interpret, must-fix.** Quoted: "so real standard errors should be grouped by day, as the [grouped-patients example](cross-fitting.ipynb) shows."
- *Problem:* The headline collaborative fit cannot group them. With `PointTreatment(cluster="day")`, the page's OAT fit raises `CapabilityError: C-TMLE has no clustered result … use the ordinary TMLE (TMLE, or TMLEMethod), which has a clustered result` (probe4.py; `technical-reference/collaborative-tmle.md:114–123`, roadmap X51/F22). Standard TMLE accepts it (SE 0.0353). The linked page (Step 7) does show `cluster=` with navigator teams, not days, so the link itself is fine.
- *Suggested:* "…so real standard errors should be grouped by day. `cleverly` groups them only for standard TMLE (`PointTreatment(cluster=...)`, shown for navigator teams in the [grouped-patients example](cross-fitting.ipynb)); collaborative TMLE refuses a grouped design."
- *Key:* Q6 should add the same point.

**E. title (At a glance) and interpret, nit/should-fix.** Quoted: "a missing confounder a little more tied to the offer than readiness could pull the lower end of its interval to zero."
- *Problem:* The tipping value holds the success side at readiness's strength. A condition the claim needs is missing: a factor more tied to the offer but weakly tied to success does not do this. "Lower end of its interval" is also the bound's one-sided lower limit, not the 0.095 printed above it.
- *Suggested (word-neutral):* "…a missing confounder as tied to success as readiness, and a little more to the offer, could pull the bound's lower limit to zero."

**F. sensitivity Details, nit.** Quoted: "Staffing's weight-side gain, 0.9338, is the rise in $\nu^2$ when it joins…"
- *Problem:* It is the relative rise ((8.04 − 4.16)/4.16), not the rise.
- *Suggested:* "…is the relative rise in $\nu^2$ (from 4.16 to 8.04)…". The rest of the Details is correct: Remark 8 proxies, `omitted_confounding(benchmark=)` reads them as shares, they agree for small gains, and reading the gain as a share is pessimistic.

**G. assessment-reading, should-fix (low).** Quoted: "The automatic checks of overlap and model fit flag nothing."
- *Problem:* This is true. `collaborative.assess()` gives score_equations passed, and support and nuisance_models completed, with no warning. But the point-treatment support check grades only truncation and estimated zero support, never effective sample size (`assessment.py:3866–3880`, whose comment warns against reading a pass as a positivity clearance). Placed after the weights table, the sentence can read as overlap being fine. It is also the collaborative fit's checks only.
- *Suggested:* "The automatic checks on the collaborative fit flag nothing; the overlap check grades only how many probabilities hit the cap, so read the table above for the weights."

### New or changed persona-fix sentences: correct

- collaborative-heading, "When the outcome model is right, that prediction carries everything … so adjusting for it is enough": correct for the arm mean. E(Y | A=a, W) depends on W only through Q0(a, W), so E[Y^a] = E[Q0(a, W)]. An optional nit: "everything … that matters for the average success under that option".
- tmle code comment: correct. `CrossFitting(n_folds=5)` is valid (`enabled` defaults True, `n_folds` defaults 10), and the description of out-of-fold predictions is right.
- "This optional step does not change the estimate": correct (`CausalStudy(protocol=None)` is accepted; the fingerprint is the first output line).
- tmle-reading, fluctuation and ATT/ATC: acceptable. A nit: the ATT/ATC line is those effects' own cap. The page could say so, but nothing in it is false.
- probe table "(93%)"/"(94%)": 1,857/2,000 = 92.85% and 1,881/2,000 = 94.05%. The 93% sits about 4.4 Monte Carlo SE below 95%, which supports "less often than 95%".
- Stress heading and intro: they match the tail-flip law (`validation-methods.md` §Simulated common-cause stress surface: a binary treatment or outcome flips when U ≥ Φ⁻¹(1−k)), and the strength scale is the class-prediction change.
- where-next DR-TMLE sentence: correct. The case table gives a valid interval for some one-wrong cases (known g, H1, φ_n(g_0)), a conservative one for a correct parametric g, and "not established" elsewhere. The anchor resolves.
- Nits on At a glance: "Both methods here weight each patient by how unlikely their offer was" fits non-offered patients poorly ("how unlikely the option they got was"). "Its success model" is the only use of that term; elsewhere the page says "outcome model".

### Claim ledger (key.md): stale rows

Nothing scientific is lost. "Allows for the uncertainty in the predictions" now lives in the failure-reading Details ("stacked estimating equations … carry that term") and in method-evidence ("an interval which leaves out the noise of the outcome model's coefficients covers the truth too rarely"). It is not in collaborative-reading, where the ledger puts it. "In large samples" is dropped, which is acceptable. Rows to update:
- **collaborative-reading, stacked curve** → failure-reading Details plus method-evidence.
- **collaborative-reading, probe** → now "with data like these and the right models", plus the converse caveat.
- **plan, bias amplification** → "only 0.0005" is now "0.0074 at the share, 0.0005 on the benchmark's scale".
- **sensitivity-reading, RV** → the "both strengths that large" reading is replaced by "both below cannot erase it; one side can offset the other".
- **sensitivity-reading, refers to TMLE** → "optimistic for it" is dropped.
- **sensitivity-reading, ν²** → add a new Details row for the gain/share convention (Remark 8, share 0.48, pessimistic).
- **assessment-reading** → the wording has changed.
- **tmle-heading, in-sample** → moved to the code comment, plus the new cross-fitting advice.
- **interpret, F19 row** → now theory, in method-evidence.
- **Additions:** the staffing share 0.48 and tipping 0.0074; the ATT/ATC and fluctuation glosses; the grouped-by-day link (with finding D); the DR-TMLE description; the coverage percentages.

### Dropdowns

There are four: the data equations, the stacked-interval mechanism with the clever-covariate gloss, the placebo SE over 400 refits, and the strength definitions with the gain/share convention and ν². None holds main-path explanation, except the "bound reads slightly narrow" condition (finding C). The main path also shows two tipping numbers without saying why there are two; one clause would fix that (finding A).

### Severity summary

- **Must-fix:** D.
- **Should-fix:** A, B, C, G, and E (borderline).
- **Nits:** F, the "outcome model / success model" wording, "their offer", and the ATT/ATC gloss.

The main path is at 1,998 words, so each suggested addition needs a matching cut. The figures 0.0074 and 0.48 and the RV reading are correct as printed.
