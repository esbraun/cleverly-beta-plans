<!-- Round 3 accuracy review of collaborative-tmle.ipynb at cleverly-tmle 610fae1 -->

## Accuracy review 3: collaborative-tmle.ipynb (610fae1)

I checked the page against the diff from cbb1ab8, the stored outputs, the callback and the source. Both test runs pass: the decimal gate (`pytest tests/unit/test_documentation_runtime.py -k collaborative`, 5 passed) and the full refit with the callback (`-m "slow or not slow"`, 6 passed). I reran acc2/probe4.py at this commit. Collaborative TMLE with `PointTreatment(cluster="day")` still raises `CapabilityError: C-TMLE has no clustered result…`, and standard TMLE still accepts it (SE 0.0353). I edited no repository files.

### (1) Accuracy-2 findings: status
| # | status |
|---|---|
| A tipping wording, staffing row | **Fixed, correct.** −0.203 is now read as the gain taken as a share. At the 0.48 share the limit is 0.0277, and 0.0074 is the minimum strength ("of only"). The callback asserts 0.028 and that 0.0074 gives a lower limit of zero. |
| B 0.058 vs 0.045, share vs gain | **Not fixed.** See F2. |
| C ν² makes the bound narrow | **Fixed, correct.** 8.042 is below the population's 9.14 capped and 10.14 uncapped. The bias scales with √ν², so "slightly" and "a little" are fair. The callback does not assert it (F7). |
| D clustering | **Fixed, mostly.** It is true for this page's two methods. "Only for standard TMLE" is too broad for the library (F4). The link is fine: cross-fitting.ipynb Step 7 has `replace(patients_design, cluster="navigator_team")`, and `patients_design` is a `PointTreatment`. |
| E success-side condition | **Fixed** in At a glance and interpret. |
| F "relative rise" | **Fixed.** |
| G overlap check | **Fixed.** It omits "estimated zero support", which is a nit. |

### (2) and (3) Findings
**F1. title (At a glance), should-fix.** "while standard TMLE needs only one of its two models right"
- *Problem:* This undoes round-1 fix 6, which said "stays on target". With one model wrong, standard TMLE's point estimate stays consistent, but its interval is not generally valid. where-next relies on that point (DR-TMLE "keeps the interval valid in some such cases").
- *Suggested:* "…needs only one of its two models right to stay on target." (+3 words)

**F2. sensitivity-reading paragraph 1, should-fix.** "A weight-side strength of 0.058, about 1.3 times readiness's 0.045, pulls it to zero."
- *Problem:* The trim dropped the condition "At readiness's success-side strength", which the claim needs. The code holds cf_y at readiness's value. Finding B also remains: 1.3× holds only on the benchmark's scale. Read as shares, the figures are 0.064 against 0.043, which is 1.48× (acc-2 rerun).
- *Suggested:* "At readiness's success-side strength, a weight-side strength of 0.058 (1.3 times readiness's 0.045 as the benchmark reads it) pulls it to zero." (+9 words)

**F3. sensitivity-reading paragraph 2, should-fix.** "it is a rough guide for the collaborative one."
- *Problem:* The trim dropped "the collaborative one sits closer to zero" (round-1 fix 7, ledger row 194). That is the direction of the error: the target's population ν² is the same for both fits, but 0.148 sits nearer zero, so the margin is thinner still.
- *Suggested:* "…a rough guide for the collaborative one, which sits closer to zero." (+5 words)
- *Nit in the same paragraph:* "giving -0.203" → "giving a lower limit of -0.203".

**F4. interpret, should-fix.** "`cleverly` groups standard errors only for standard TMLE"
- *Problem:* IPTW (`estimators/iptw.py`) and C-TMLE `strategy="derivative"` also take `cluster=` (technical-reference/collaborative-tmle.md:114–123). The page also no longer says outright that collaborative TMLE refuses a grouped design, which ledger row 136 and key Q6 claim.
- *Suggested (about word-neutral):* "Standard TMLE can group them (`PointTreatment(cluster=...)`, see the [grouped-patients example](cross-fitting.ipynb)); collaborative TMLE refuses a grouped design."

**F5. assessment-reading, should-fix (low).** The trim dropped "No check tests whether the outcome model has the right form."
- *Problem:* That condition is the method's key assumption. Now the outcome AUC of 0.77 sits on the main path with no warning that it does not validate the model's form. Only "untestably" in interpret covers it. Ledger row 180 and key Q4 still say "kept".
- *Suggested:* restore the sentence (+11 words).

**F6. interpret, should-fix (ledger / Q6).** The trim removed "Nothing here tests whether staffing affects success, and one simulated sample does not show how either method performs in general."
- *Problem:* Ledger rows 174 and 214 and key Q6 still cite both points in interpret. collaborative-heading's "Staffing barely changes predicted success" invites the first misreading, and failure-reading's 0.815 invites the second.
- *Suggested:* either restore a short form, "Staffing's near-zero coefficient does not show it leaves success unaffected, and one design does not show which method is more precise in general." (+23 words), or drop both from Q6 and the ledger.

**F7. callback, nit.** "The fit slightly underestimates `nu^2`" is never asserted.
- *Suggested:* add `assert elements.nu2 < 9.14` (or a `_probe` read of the clipped truth.log value) in `_check_bound`.
- 0.0074 itself is only bounded by `staffing.cf_y < tipping_cf_y < 0.01` plus the zero-limit check. Its printed value is pinned by the decimal gate, which is enough.

**F8. interpret, nit.** "It assumes, untestably, a right outcome model…"
- *Problem:* A wrong model can sometimes be detected; it is its correctness that cannot be confirmed. "without the data being able to confirm" would be exact.

**Checked and correct:**
- **At a glance:** the definition of TMLE and weighting, including "how unlikely their option was".
- **At a glance caveat:** correct as stated. At the share reading the factor is 1.48×, and "a little more" still holds.
- **Sensitivity heading definitions:** cf_y is ΔR² over the residual variance. cf_d is (ν²_long − ν²_short)/ν²_long. ν² is the mean square of the weights, and the robustness value is the equal-strength point.
- **Robustness-value reading:** correct. The bias term |ρ|√(cf_y·cf_d/(1−cf_d)) rises in both strengths, so a confounder below the robustness value on both sides cannot erase the effect, and an unequal one still can.
- **Gain and share:** gain/(1+gain) is correct, and so is "pessimistic" in the Details.
- **New code:** the code and its comments are correct. The mixed scales (tipping_cf_d uses readiness's raw cf_y) are the same issue as F2.
- **Stress intro and reading:** correct. The largest association, 0.0122, is well inside 1/√1500 ≈ 0.026. −0.1665 is larger in size than 0.1629. The largest diagonal value is 0.0349, under 0.035.
- **"then prefer standard TMLE with flexible models":** fine. With a right outcome model the gap tends to zero whatever the treatment model, so a large gap points at the outcome model. Finite-sample noise from extreme weights is covered by the 0.038 cut-off.
- **"changes only the treatment model":** the same claim as the old "keeps the outcome model"; nothing is lost.
- **Negative-control note:** moving it to the Details is fine.

**Stale rows in key.md:**
- Row 139 still says 0.0005.
- Row 165 still says "allows for the uncertainty…" in collaborative-reading.
- Rows 193 and 194 still say "both strengths that large" and "kept: optimistic for OAT" (F3).
- Row 177 still says "Nothing needs attention".
- Row 180 (F5); rows 174 and 214 (F6).
- Row 136 and Q6 (F4).
- Q4 should say "as tied to success as readiness, and a little more to the offer".

### (4) Dropdowns and callback
- **Dropdowns:** there are four: the data equations, the stacked-interval mechanism, the placebo SE plus the negative-control note, and the strength definitions with gain vs share and the ν² population values. The main-path condition that used to live there ("bound reads narrow") is now on the main path, so no main-path explanation is left in a dropdown.
- **Callback coverage of the sensitivity reading:**
  - The decimal gate pins every narrated number to a stored output: 0.122, 0.080, 0.092, 0.013, 0.058, 0.045, 0.93, −0.203, 0.48, 0.028, 0.0074.
  - Semantics are asserted for 1.3 (ratio), 0.48 (share formula), 0.028 (`at_share`), 0.0074 (below 0.01, above staffing's cf_y, gives a zero limit), staffing's benchmark row crossing zero, readiness's row staying above zero, and need's bias of 0.
  - Not asserted: ν² below the population value (F7).

**Word budget:** F1 (+3), F2 (+9), F3 (+5) and F5 (+11) add 28 words, and F4 is about neutral. Possible cuts:
- tmle-reading: "and the `data` line records the data and version" (−9)
- interpret: "These simulated data have no day column." (−7)
- collaborative-reading: "then prefer standard TMLE with flexible models", which where-next repeats (−7)
- sensitivity-reading: "Need does not affect the offer, so it moves nothing." (−10; the printed 0.0000 shows it)

The F6 restore (+23) would need more cuts; the other option is to update Q6 and the ledger.

**Verdict:** clean (no must-fix). F1–F6 are should-fix, and F7 and F8 are nits.
