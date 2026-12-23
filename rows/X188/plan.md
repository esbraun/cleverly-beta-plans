# X188 Correct the E-value decision rule
Rev 5, 2026-12-23

Library anchors are at cleverly-tmle `ac229ecb` (main on 2026-12-23), under `src/cleverly/` unless a
path says otherwise. Write E for an E-value, RR for the risk ratio it was computed from (folded
above 1), and B(x, y) = xy / (x + y - 1).

## 0. Sources read

- EFA-004 in `external-review/external-follow-up-audit-findings.md`, [scope](scope.md) and
  `probes/A/reading.py`.
- Ding and VanderWeele (2016), read in the arXiv version
  ([1507.03984](https://arxiv.org/pdf/1507.03984)): section 2, Result 1, equation (1), and the text
  after it. The true risk ratio is at least the observed one divided by B(x, y), and the inequality is
  sharp. Table 1's text: B is always smaller than both of its arguments.
- VanderWeele and Ding (2017) was not read again: journals are blocked here. Nothing below rests on it
  beyond the formula the library already cites.

## 1. The finding, confirmed on main

`probes/A/reading.py`'s fit, rerun at `ac229ecb`:

| quantity | value |
| --- | --- |
| E, estimate and limit | 3.520173, 3.341403 |
| RR, 95% interval | 2.051475, [1.964694, 2.142117], `approximate=True` |
| drawn curve at x nearest 3 | (3.002088, 4.320616), B = 2.051475 |
| B(3, 4.5) and B(3, 3) | 2.0769 (explains it away), 1.8 (does not) |

The calculation, the curve and the standalone note (`assumption_evalue`,
`_summary/vocabulary.py:4613`) are right. These passages are wrong or incomplete:

- `docs/getting-started/quickstart.md:252-256` gives the false rule: "If no plausible unrecorded
  factor is that strongly tied to both, the conclusion stands."
- `README.md:130-131`, `verdict_evalue` (`vocabulary.py:4601`) and `verdict_evalue_per_arm` (`:4606`)
  say a confounder "would need" E with both, without the equal-strength condition.
- **The battery drops the qualification.** A battery row prints only the first sentence of the
  report's reading (`_assessment_summary.py:53`, `_READING_END`, used at `_finding`) and none of its
  notes. So `assess()` and `run_all()` show neither the trade-off nor the fact that the risk ratio is
  an approximate conversion. Whatever the reader must see has to be in that first sentence.

- `assessment.py:6786` and `:7741` (the capability rows' `interpretation`) and `:8217` (the facade's
  Returns text) call the E-value the "minimum risk-ratio association". It is not a minimum for each
  association. `evalue()`'s own Returns text (`sensitivity/evalue.py:1113`) omits the condition.

Pages with the same gap: `docs/user-guide/sensitivity.md` (24-26, 32-37, 105-108, 189-192, 212-215, 670),
`docs/user-guide/assessment.md` (135-139), `docs/user-guide/reading-output.md` (219-222),
`docs/development/writing-for-readers.md:126` (the phrase authors are told to use), and the prose of
four tutorials (section 4).

## 2. Scope

**Ships.** Corrected reading text in both summary paths, the capability and docstring text, the README, the quickstart and the pages
above, with regression tests that tie text, numbers and curve together.

**Unchanged.** `EValue`, its numbers, `to_dict()`, its repr, `_evalue_item`'s detail string, the
plot, support labels, and the notes. There is no new estimator, option, result class or support-key
value, so no plot or assessment operation changes and no study is needed.

**Out of scope.** The support-label explanation (X194) and the confidence-limit rounding (X198,
README "1.422, 1.604"). Neither passage is edited here. The survival prompt is EFA-009, a separate finding.

## 3. Theory: what a reader may conclude

For RR > 1 and x, y > 1, B is increasing in each argument and B(x, y) < min(x, y). E solves
B(E, E) = RR. Hence, on the scale the E-value uses:

1. both links below E: the confounder cannot explain the estimate away;
2. either link below RR: it cannot, however strong the other one is;
3. otherwise the pair decides: it can only if B(x, y) >= RR, that is, if it lies on or beyond the
   curve y = RR(x - 1)/(x - RR).

"Not that strong with both" is the negation of "both at least E". It leaves pairs with one link above
E, which rule 3 may admit, so it does not license the quickstart's conclusion. The limit works the
same way with its own RR and its own, smaller E. So a pair that leaves the estimate standing can still
move the interval to the null: links of 3.45 each give B = 2.017, below 2.051 but above 1.965. Any
page that gives rule 1 or 2 for the estimate says this too.

Rules 2 and 3 are for a single bounding factor. For a controlled direct effect the bias is at most a
product of one B per arm, increasing in all four links. Rule 1 becomes "all four below E", and it is
the only one that carries over: at RR = 4, links (1.5, 9) in one arm and (10, 10) in the other give
7.48, although 1.5 is below both 4 and its square root. Unequal links can trade off within and between
arms. The plot draws only the pairs that both arms share.

The rules hold on the converted scale. Where `approximate` is true the text keeps saying so.

## 4. Changes

### Summary text

In `_summary/vocabulary.py`, replace the four `verdict_evalue*` and `evalue_limit_*` texts and add
three. Each reading stays **one sentence**, joined by semicolons, so the battery row shows all of it.

| key | text |
| --- | --- |
| `verdict_evalue` | `With equal links to the treatment and the outcome, an unmeasured confounder would need a risk ratio of {point} with each{conversion}, beyond the measured covariates, to explain away the estimate, {limit}{trade_off}.` |
| `verdict_evalue_per_arm` | `With four equal links, an unmeasured confounder would need a risk ratio of {point} in each of four associations{conversion}, with the treatment and with the outcome in each of the two arms, beyond the measured covariates, to explain away the estimate, {limit}{trade_off}.` |
| `evalue_limit_reached` | `and {limit} to move the interval to the null` |
| `evalue_limit_covers` | `and the interval already includes the null` |
| `evalue_approximate` | ` (approximate, because the effect was converted to a risk ratio)` |
| `evalue_trade_off` | `; a weaker link to one needs a stronger link to the other, and sensitivity.evalue(...).plot() draws the pairs` |
| `evalue_trade_off_per_arm` | `; a weaker link needs a stronger one elsewhere, and sensitivity.evalue(...).plot() draws the pairs that both arms can share` |

`evalue_summary` (`sensitivity/_summaries.py:958`) fills them:

- `conversion` is `evalue_approximate` when `value.approximate`, else empty. This is the flag the
  header already reads, so an odds-ratio, risk-difference or mean-difference conversion says so and a
  reported, derived or survival risk ratio does not.
- `trade_off` is empty unless `1 < value.point < inf`. Outside that range `plot()` refuses
  (`plotting/_evalue.py`, `evalue_curves`), and there is no pair to trade.

The pointer names the call because a reader of `assess()` holds a report, not an E-value. The
ellipsis stands for the arguments of the request: a bare `evalue()` refuses on a survival fit, which
needs the pair of risks, and reads the ATE on a fit that also reports the ATT. `vocabulary.py:935`
uses the same form. The notes stay. Note 1 defines the E-value and note 2 names the conversion, which
the reading only flags.

### Capability rows and docstrings

- Both `interpretation` strings: "equal-strength risk-ratio associations needed to explain away an
  effect".
- `SensitivityFacade.evalue`, Returns: "The risk ratio that a confounder's associations with the
  treatment and with the outcome would each need, if equal, to explain the effect away. Unequal
  associations can trade off."
- `evalue()`, Returns: "The equal-strength associations needed to explain the estimate and the interval
  away."

### Pages

Anyone who changes a number below recomputes it from the seeded fit. Match the page's words ("tied",
"link").

- **`README.md`**: "The assessment's E-value of 3.52 is an approximate risk ratio: a missing
  confounder tied equally strongly to treatment and outcome would need 3.52 with each to explain the
  effect away. A weaker tie to one needs a stronger tie to the other."
- **Quickstart, the E-value paragraph**: "The E-value row asks the same question as a risk ratio. If
  a missing confounder were tied equally strongly to the offer and the score, each tie would have to
  be about 3.5 to explain the effect away. The number is approximate, because the package first
  converts the score's effect to a risk ratio, about 2.05 here
  ([E-value](../technical-reference/validation-methods.md#e-value)). The ties can also be unequal: 3
  with one and about 4.3 with the other would do as well. So judge the pair, not each tie alone. On
  this scale, a factor with both ties below 3.5, or with either tie below 2.05, could not explain the
  effect away. For any other pair, look at the curve that `result.sensitivity.evalue().plot()` draws.
  The interval gives way a little sooner: equal ties of 3.34 each would be enough to make it reach
  zero." Break it into two
  paragraphs. The "Sensitivity analysis covers the other checks" sentence
  stays, as its own paragraph. In the Details block, "The E-values" becomes "The equal-strength
  E-values".
- **`sensitivity.md`**: in the comparison of the two one-number answers, add that each number assumes
  the confounder's two strengths are equal. In "Run the quick analyses" and "The E-value", state equal
  strength where 3.4 is read, and replace "Ask whether any factor ... about 3.4 times as likely" with
  the pair rule: both links below 3.4, or either below 2.0, cannot; otherwise read the curve. Say that 3.17 each is enough
  to move the interval. Add the equal-strength condition to the `evalue()` entry of the opening list and
  to the time-to-event table. Update the printed battery block.
- **`assessment.md`**: the same qualification in "Read the confounding rows", and the printed block.
- **`reading-output.md`** and **`writing-for-readers.md:126`**: add "if the two links were equally
  strong" to the plain definition.
- **`validation-methods.md`, "E-value"**: add rules 1 and 2 of section 3 in one or two sentences, with
  the reason (B increases in each argument and is below both), for a single bounding factor, and "The
  confidence limit follows the same rules with its own ratio and E-value." Beside the per-arm table:
  "With one factor per arm, a confounder with all four links below the E-value cannot explain the
  estimate away. One link below the risk ratio is not enough to rule it out." The section is otherwise
  right.

### Notebooks

The new reading changes stored output of six notebooks: `exact-event-times`, `point-treatment-tmle`,
`population-impact`, `separable-effects`, `survey-nonresponse` and `twins-causal-inference`.
Re-execute each with `scripts/execute_notebook.py`, never by editing the stored text. TWINS downloads
its data from GitHub, which answers from a cloud session (HTTP 200, checked 2026-12-23). Any number
that moves is a finding to explain, not to commit silently.

Prose changes, only where the trade-off is missing or a decision rule repeats the fault:

- `separable-effects`, cell 26: "a risk ratio of 3.33 with both" becomes "equal risk ratios of 3.33
  with both", plus a short clause that one weaker link needs a stronger other, with as many words
  trimmed from the same cell.
- `discharge-to-readmission`, after the E-value cell: the same for 2.15. Its worked factor, 2 and 2,
  has the right size (B = 1.33, below 1/0.714 = 1.40 and above 1/0.784 = 1.28) but the wrong
  direction: a cause of readmission explains a protective effect only when it is rarer among offered
  patients, so "twice as common" becomes "half as common". This notebook prints no reading, so only its markdown changes. In its conclusion (cell 35), "a risk
  ratio of 2.15 with both" becomes "equal risk ratios of 2.15 with both".
- `population-impact`, cell 56: "1.40 in each of four links" gains "if all four were equal" and the
  trade-off. In the conclusion (cell 37), "a hidden factor with a risk ratio of 1.40 in
  each of four links" becomes "a hidden factor with four equal links of risk ratio 1.40".
- `twins-causal-inference`, after the E-value cell: "Only subject experts can judge whether a hidden
  factor has risk ratios near 1.9 with both" becomes a question about the pair.

Three edited cells count toward the 2,000-word budget that
`test_every_notebook_passes_the_gated_reader_measures` gates, so they replace words rather than add
them. Counts from `measure()` in `scripts/render_for_reader_review.py`: `discharge-to-readmission`
1,999 now and with the edit; `population-impact` 2,000 now, 1,997 with it; `separable-effects` 1,998
now, and at most 2,000 after its trim. Measure again after merging main.

`exact-event-times`, cell 25, asks about a pair of links, not about one tied to both "as strongly as
that". `point-treatment-tmle`, `randomized-pilot`, `survey-nonresponse` and the E-value
cell of `population-impact` (50) already state the trade-off, and `plots` draws it.

## 5. Tests

In `tests/unit/test_plotting_evalue.py`, a class on the seeded quickstart fit (one module fixture,
well under a second to fit):

1. **Curve.** The estimate's curve interpolated at x = 3 gives 4.3256 (tolerance 1e-2: the drawn
   vertices are 400 points), the vertex nearest 3 is the audited pair within 1e-3, and
   B(3, 3) < RR <= B(3, 4.5).
2. **Calculation preserved.** `point`, `limit` and `risk_ratio` equal 3.5202, 3.3414 and 2.0515 to
   1e-3.
3. **Reading and battery.** The number parsed from the reading equals `number_text(point, 2)`. The
   first-sentence cut that the battery table uses holds "equal links", "approximate" and "stronger link to
   the other", read from the E-value row alone of the rendered `assess().summary()` and `run_all().summary()`
   text, not from the template. One helper extracts the row and joins its wrapped lines on whitespace;
   the mutation control uses the same helper. No reading holds a bare `evalue().plot()`.
4. **Pages.** The README and quickstart paragraphs hold the fit's own E at their printed precision,
   and the quickstart's unequal pair is recomputed: `partner(RR, 3)` rounds to the 4.3 it prints,
   RR rounds to its 2.05 and `limit` to its 3.34. B(3.45, 3.45) lies between the limit's RR and the
   estimate's. "the conclusion stands" is absent.

In `tests/unit/test_sensitivity_units.py` and `test_evalue_part_g.py`, update the two pinned openings
and add the witnesses for each clause that can vanish:

| clause | present | absent |
| --- | --- | --- |
| conversion | an odds-ratio, a risk-difference and a mean-difference row | a reported risk ratio |
| trade-off | RR = 2, and RR = 0.5 with interval (0.4, 0.7) | RR = 1 and RR = 0 (E = 1 and infinity) |
| limit reached / covers | interval (1.5, 2.5) | interval (0.9, 2.5) |
| four associations, and "the pairs that both arms can share" | a controlled direct effect | a single-factor row |

Both E-value capability rows are read, a fitted point result's (`assessment.py:7741`) and a structural
fit's refused one (`:6786`): neither `interpretation` holds "minimum", and both hold "equal-strength".
The page check also reads the "E-value" section of `validation-methods.md` and asserts that it limits
rule 2 to a single bounding factor.

**Mutation control.** Split the reading into two sentences at the trade-off (monkeypatch
"; a weaker" to ". A weaker"). The unmutated row must hold the searched
text first. The mutant's standalone reading must still hold "stronger link to the
other", and its battery E-value row must not. The searched text keeps its case under the mutation, so
only the cut can remove it. This
is the fault that let the short assessment lose its qualification.

`population_impact.py:368` pins "each of four associations", which the new text keeps. No threshold,
allow-list or shared exemption changes.

Run: the three files above, `test_summary_contract.py`, `test_summary_coverage.py`,
`test_post_fit_assessment_battery.py`, `test_assessment_contract.py`,
`test_documentation_runtime.py -k "README or quickstart or sensitivity or assessment"` plus the seven
notebook stems (with `-m slow` for those that have refit cells), `test_documentation_prose.py`,
`python -m tests.prose`, `python -m tests.docs_impact`, ruff, mypy and `nox -s docs`.

## 6. Studies

None. No estimate, interval, label or refusal changes. `evalue-limit-coverage` reads `EValue.limit`,
not the text.

## 7. Overlap with other work

| PR or row | shared file | effect |
| --- | --- | --- |
| #1269 | `vocabulary.py`, `assessment.py:5416`, `sensitivity/evalue.py:73` and `:372`, `sensitivity.md:10-14`, `reading-output.md:284-300`, `validation-methods.md:5774` | other passages; it also changes how `_summaries.py` prints conditions, next to but not inside the reading |
| #1273 | `sensitivity/evalue.py` (support, 1271), `reading-output.md` | this row edits only the Returns text at 1113 |
| #1280 | `README.md:123-126` (the paragraph above ours), quickstart 302, `vocabulary.py` | a textual conflict in the README paragraph is likely; keep both |
| #1277, #1281 | `vocabulary.py`, other keys; #1277 also `assessment.py:683` | none |
| X194, X198 | README and quickstart, other sentences | none; they take main after this row |

Merge main before the notebooks run, so their stored output carries whatever has landed.

## 8. Order of work

1. Summary text and unit tests. 2. Pages. 3. Merge main, re-execute the six notebooks, edit the four
tutorials' prose. 4. Implementation review. 5. Docs review and PR. 6. After the merge, close the row.

## 9. Open questions

None for Eric.
