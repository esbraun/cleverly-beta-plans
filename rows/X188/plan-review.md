# X188 plan review

**Verdict: amend then implement.** Plan rev 1, read at plans commit `4a465c82`. Code read at
cleverly-tmle `ac229ecb`.

| severity | count |
| --- | --- |
| blocker | 0 |
| major | 3 |
| minor | 5 |
| nit | 0 |

The theory, the numbers and the approach are right. The amendments add missed places, repair the
mutation control and limit two rules to where they hold. "Prototype" means the plan's section 4 texts
monkeypatched into `evalue_summary` on the seeded quickstart fit.

## Verified claims

| claim | verdict |
| --- | --- |
| E 3.520173 and 3.341403, RR 2.051475 with interval [1.964694, 2.142117], drawn pair (3.002088, 4.320616), B(3, 4.5) = 2.0769, B(3, 3) = 1.8 | true (`/tmp/x188/out.txt`, first two lines; pair and RR rerun in the prototype) |
| Curve interpolated at x = 3 is 4.3256 | true (`np.interp(3, x, y)` gives 4.325675; exact 4.325611) |
| `vocabulary.py:4601`, `:4606`, `:4613`, `_summaries.py:958`, `evalue.py:1271`, quickstart 252-256 and README 130-131 | true |
| A battery cell prints the reading's first sentence and no E-value note | true (`_assessment_summary.py:53`, `:166-169`) |
| `approximate` is false for reported, derived and survival risk ratios, true for odds-ratio, risk-difference and mean-difference conversions | true (`evalue.py:1206`, `1215`, `1220`, `1237`, `1273`, `1316`) |
| `plot()` refuses unless the point E-value is finite and above 1 | true (`plotting/_evalue.py`, `evalue_curves`) |
| Rules 1 to 3 for one bounding factor, also for RR < 1 by the reciprocal | true. B increases in each argument and B(x, y) < min(x, y) for x, y > 1. For RR < 1 the paper's equation (2) uses the inverse treatment link |
| Rule 1 for a controlled direct effect | true: a product of two factors, each below sqrt(RR) |
| Paper: Result 1, equation (1), sharpness; Table 1's "always smaller than both" | true (`dv.txt:292-310`, `:395`). It also says that if one link is below the threshold "the other one must be larger" (`:500`), which backs the new clause |
| Six notebooks store the reading | true. A scan of every stored output for "confounder would need" or "to explain away" finds exact-event-times 24, point-treatment-tmle 44, population-impact 49, separable-effects 25, survey-nonresponse 41, twins-causal-inference 56 (cell indices from 0), and no other |
| The TWINS data answers | true (`curl -I` on the pinned raw URL: 200) |
| Section 7's PR hunks | true (REST file lists of #1269, #1273, #1280, #1277, #1281) |
| Width and internal terms | no finding. Prototype `assess()` and `run_all()` are at most 78 columns, and the new texts hold no `INTERNAL_TERMS` entry. The whole reading reaches both battery cells |

## Findings

1. **major. The mutation control can pass for the wrong reason.** The plan changes the semicolon to
   a period "and capital", then expects check 3's search for "a weaker link" to fail. The mutant
   says "A weaker link", so a case-sensitive search fails even when nothing is cut.
   - Evidence: in the prototype mutant, `"a weaker link" in v.summary().reading` is `False` on the
     whole, uncut reading.
   - Remediation: search for text whose case the mutation leaves alone, such as "stronger link to the
     other". In the control, assert that the mutant's standalone reading still holds it and that the
     battery's E-value cell does not. Read the E-value row alone, not the whole report.

2. **major. The library calls the E-value a "minimum" in three more public places, and the plan misses
   them.** Both capability rows for the E-value say `interpretation="minimum risk-ratio association
   needed to explain away an effect"` (`assessment.py:6786`, `:7741`).
   `SensitivityFacade.evalue`, the call every page uses, documents its return as "The minimum
   risk-ratio association that would explain the effect away" (`assessment.py:8216-8217`). That is
   EFA-004's claim: 3.52 is not the minimum of each association, since 3.002 with 4.321 does as well.
   `evalue()` in `sensitivity/evalue.py` ("The association needed to explain the estimate and the
   interval away") omits the condition too. The module docstring and the `point` and `limit` fields
   are right.
   - Remediation: change both Returns texts and both `interpretation` strings to the equal-strength
     wording that `EValue.point` uses, and add `assessment.py` and `evalue.py` to sections 2 and 7 (#1269 and #1273 edit other hunks of
     `evalue.py`).

3. **major. Two notebooks keep the false "would need" claim, and section 4 says none do.** "The other
   tutorials already state the trade-off beside the number" is false for population-impact, and the
   discharge edit covers one of two places.
   - `population-impact` cell 56: "A hidden factor would need a risk ratio of 1.40 in each of four
     links". Cell 37, the conclusion, repeats it. Neither states equal links or a trade-off. Links of
     1.2 and 2.0 in each arm give B(1.2, 2)^2 = 1.190, above the page's 1.185, with two links
     below 1.40.
   - `discharge-to-readmission` cell 35, the conclusion: "would need a risk ratio of 2.15 with both".
     B(1.6, 5) = 1.429 is above 1/0.714 = 1.401.
   - Command for the numbers: `python -c` with `B=lambda x,y:x*y/(x+y-1)`.
   - Remediation: add "if all four were equal" to population-impact 37 and 56, with the trade-off in
     56, and "if both were equal" to discharge 35. Cells 35 and 37 are on the main path, whose word
     count is gated (`test_every_notebook_passes_the_gated_reader_measures`), so keep them short.
     Correct the closing sentence of section 4.

4. **minor. Rule 2 is false for a controlled direct effect, and the plan does not say so.** Section 3
   carries only rule 1 over, but then says "The rules hold for the converted risk ratio", and
   section 4 adds "rules 1 and 2" to a reference section that covers both forms.
   - Evidence: for RR = 4, one arm with links (1.5, 9) and the other with (10, 10) gives
     1.421 x 5.263 = 7.48, above 4, although one link is far below 4 and below sqrt(4) = 2.
   - Remediation: state rule 2 for a single bounding factor only, in the plan and in
     `validation-methods.md`. Beside the per-arm table say that only "all four below the E-value"
     rules confounding out.

5. **minor. The new quickstart rule is silent on the interval.** The old sentence was about "the
   conclusion", and the new one clears a factor with both ties below 3.5. Two ties of 3.45 have
   B = 2.017, below 2.051 but above the limit's 1.965, so they move the interval to no effect. At
   one tie of 3 the limit needs 3.80, not 4.33 (prototype: `partner at limit 3.795`).
   - Remediation: add one sentence, such as "Slightly weaker ties, 3.34 each if equal, would already
     pull the interval's near end to zero." Make the same distinction in `sensitivity.md`'s pair rule
     (3.17 there).

6. **minor. Two clauses lack a witness.** No row of the section 5 table has a risk ratio below 1, and
   none checks the per-arm trade-off text.
   - A trade-off gated on `risk_ratio > 1` instead of `point > 1` would drop the clause for every
     protective effect and pass every listed test. Prototype: RR = 0.5 with (0.4, 0.7) correctly
     prints 3.41, 2.21 and the clause.
   - A per-arm reading that used the single-factor trade-off text would also pass.
   - Remediation: add RR = 0.5 as a "present" row, and assert "the pairs that both arms can share" on
     the controlled direct effect and its absence on a single-factor row.

7. **minor. `sensitivity.md` has two more definitions without the condition.** Lines 24-26 ("`evalue()`
   gives how strongly a missing confounder would need to be linked to both") and the time-to-event
   table at line 670 ("would need to be tied to both treatment and event to explain it away"). The
   plan gives this same phrase the condition in `reading-output.md`.
   - Remediation: add "if the two links were equally strong" to both.

8. **minor. The battery points to a plot the reader cannot call.** Someone who ran `assess()` holds a
   report, not an E-value, so "the E-value's plot() draws the pairs" names no object they have. The
   reading is 58 words before the 10-word conversion clause, and that pointer is its last clue.
   - Remediation: name the call, for example "`evalue().plot()` draws the pairs", in both trade-off
     texts. Every other clause read clearly in the prototype.

## Acceptance

| criterion | met by |
| --- | --- |
| equal strength explained, reader sent to the trade-off | summary texts, README, quickstart and guide pages; complete once findings 2, 3 and 7 are in |
| approximation kept where converted | `evalue_approximate`, README and quickstart text; tests 3 and the conversion row |
| the plotted pair and the 3.52 case as regressions | tests 1, 2 and 4 |
| prose, summaries and curve agree, calculation preserved | tests 1 to 4; the battery part needs finding 1's control |

## Commands

- Prototype: fit as in `/tmp/x188/confirm.py`; copy `_summaries.TEXTS` to a dict; replace the
  `verdict_evalue*` entries with a `str` subclass whose `format` fills `conversion`, `limit` and
  `trade_off` as section 4 states; print `v.summary()`, `r.assess().summary()` and
  `r.sensitivity.run_all().summary()`. Finding 6 builds `EValue("rr", "risk ratio", rr, ci, ...)`.
  Finding 1's mutant uses `". A weaker"` for `"; a weaker"` and cuts with `_READING_END`.
- Bounding factors: `python -c "B=lambda x,y:x*y/(x+y-1); print(B(1.5,9)*B(10,10), B(1.2,2)**2, B(1.6,5), 1/.714, B(3.45,3.45))"`.
- Searches: `grep -rn "minimum risk-ratio" src docs tests README.md`, and a script that joins each
  tracked file's whitespace, or each notebook's stored outputs, before it looks for the phrases.
- No test suite was run. The two scratch scripts were deleted.

## Remediation, plan rev 2

| finding | result | section changed |
| --- | --- | --- |
| 1 | adopted | 5, check 3 and the mutation control |
| 2 | adopted | 1, 2, 4 (capability rows and docstrings), 5, 7 |
| 3 | adopted | 4, notebooks |
| 4 | adopted | 3, 4 (`validation-methods.md`), 5 |
| 5 | adopted | 3, 4 (quickstart, `sensitivity.md`), 5 |
| 6 | adopted | 5, witness table |
| 7 | adopted | 1, 4 |
| 8 | adopted | 4, both trade-off texts |
