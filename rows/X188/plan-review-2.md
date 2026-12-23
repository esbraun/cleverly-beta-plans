# X188 plan review 2

**Verdict: amend then implement.** Plan rev 2, read at plans commit `d65b6b01`. Code read at
cleverly-tmle `ac229ecb`. Only the 8 fixes and the sections they touch were reviewed.

| severity | count |
| --- | --- |
| blocker | 0 |
| major | 2 |
| minor | 4 |
| nit | 2 |

No finding needs a new approach. Findings 1 and 2 come from fixes 3 and 8.

## The 8 fixes

| fix | verdict | check |
| --- | --- | --- |
| 1 mutation control | resolved | Prototype on the quickstart fit: the mutant's standalone reading holds "stronger link to the other" and neither battery row does. The search needs joined lines (finding 6) |
| 2 "minimum" wording | resolved | Anchors `assessment.py:6786`, `:7741`, `:8217` and `evalue.py:1113` are right, and no test or page pins the old strings. Section 7 is incomplete (finding 7) |
| 3 notebook claims | partly | The cells and claims are right, but the added words break a gate (finding 1) |
| 4 per-arm limit of rule 2 | partly | 7.48 at RR = 4 is right. The sentence for `validation-methods.md` is false as written (finding 3), and the new assertion cannot fail (finding 4) |
| 5 interval | partly | 3.34, 3.17 and B(3.45, 3.45) = 2.017 are right. One page is missed (finding 5) and one sentence order misleads (finding 8) |
| 6 witnesses | resolved | RR = 0.5 with (0.4, 0.7) and the per-arm text are in the table |
| 7 `sensitivity.md` definitions | resolved | lines 24-26 and 670 are right |
| 8 plot pointer | not resolved | The named call fails or draws another estimand on some fits (finding 2) |

**Reader texts.** All 16 joined readings (single or per arm, with and without the conversion and the
trade-off, limit reached or covering) were read whole. Apart from the pointer, no finding: each is
one grammatical sentence. The rendered `assess()` and `run_all()` stay within 78 columns.

## New findings

1. **major. The notebook edits fail the word gate the plan cites.** Section 4 says the two conclusion
   edits are short enough. They are not, and a third edited cell also counts.
   - Evidence, from `measure()` in `scripts/render_for_reader_review.py` (budget 2,000):

     | notebook | now | with the edit |
     | --- | --- | --- |
     | `discharge-to-readmission`, cell 35 | 1,999 | 2,003, fails |
     | `population-impact`, cell 37 | 2,000 | 2,005, fails |
     | `separable-effects`, cell 26 (Go deeper starts at cell 30) | 1,998 | 2,007 with a 9-word trade-off, fails |

     `population-impact` 56 and `twins-causal-inference` 57 are after "Go deeper" and do not count.
   - Remediation: replace words instead of adding them. "equal risk ratios of 2.15 with both" gives
     1,999. "a hidden factor with four equal links of risk ratio 1.40" gives 1,997. In
     `separable-effects`, "equal risk ratios of 3.33 with both" leaves 1,998, so the trade-off clause
     needs an equal trim in the same cell. State the three counts in the plan, and say that three
     edited cells count, not two.

2. **major. `evalue().plot()` is the wrong call for some readers.** The text prints on every E-value,
   including one the reader asked for with arguments.
   - Evidence: on the survival fit of `test_evalue_part_g.py:647`, `sensitivity.evalue(pair)` works
     and `sensitivity.evalue().plot()` raises `CapabilityError` ("it needs the pair").
     `exact-event-times` and `separable-effects` would store that advice under such a call.
   - From the code, `_default_estimand` (`evalue.py:519`) takes `ate` before `att`. So on a fit that
     reports both, the reading of `evalue(estimand="att")` points to the ATE's curve. With several
     contrasts of one kind the bare call refuses.
   - Bare `evalue()` also names no object: the free function needs the result.
   - Remediation: use `sensitivity.evalue(...).plot()` in both trade-off texts. It renders whole in
     the narrow `run_all()` column, and `vocabulary.py:935` already uses the ellipsis, in `omitted_confounding(estimand=...)`. Add a
     test that no reading holds `evalue().plot()`.

3. **minor. "Only 'all four below the E-value' rules confounding out" is false.** Other conditions do
   so too.
   - Evidence: at RR = 4 the per-arm E-value is 3.41. Links (1.2, 9) in both arms give
     1.174^2 = 1.378, below 4, although two links are far above 3.41.
   - Remediation, for `validation-methods.md`: "With one factor per arm, all four links below the
     E-value cannot explain the estimate away. One link below the risk ratio is not enough to rule
     it out." Section 3's "the only one that carries over" is right, because it speaks of the rules.

4. **minor. The per-arm assertion in section 5 cannot fail.** "At RR = 4 the per-arm product for
   (1.5, 9) and (10, 10) exceeds 4" compares constants with the test's own formula. It reads neither
   the library nor a page, so a page that extended rule 2 would still pass.
   - Remediation: drop it, or read the "E-value" section of `validation-methods.md` and assert that
     it limits rule 2 to a single factor. Also say that the "minimum" check reads both capability
     rows, a fitted result's and the structural refusal's (`:6786`). A check of one fit reaches one.

5. **minor. The plan breaks its own rule on the interval.** Section 3 says any page that gives rule 1
   or 2 for the estimate also says that the limit has its own, smaller E. The
   `validation-methods.md` item adds rules 1 and 2 without that.
   - Remediation: add "The confidence limit follows the same rules with its own ratio and E-value."

6. **minor. Check 3 needs the row's wrapped lines joined.** In the prototype, `run_all()` breaks
   "stronger link / to the other" across lines, so a search of the raw row is `False` with no
   mutation. The positive check would then fail, but a control run alone would pass for that reason.
   - Remediation: say that the row's lines are joined on whitespace before the search, and use one
     helper for the check and the control. Have the control first assert that the unmutated row holds
     the phrase.

7. **nit. Section 7 omits `assessment.py`.** #1269 (hunk at 5416) and #1277 (683) edit it, and #1269
   also edits `sensitivity/evalue.py` (73, 372). None overlaps this row's lines.
   - Remediation: add both files to those rows.

8. **nit. In the quickstart text, "For any other pair" lost its antecedent.** It now follows the 3.34
   sentence, but it means pairs outside the 3.5 and 2.05 rule.
   - Remediation: put the "For any other pair" sentence directly after the rule and the 3.34 sentence
     last. Write "the interval's end nearest zero", as the page's Details block does.

## Commands

- Word counts: `measure(read_cells(path), BUDGETS.get(stem, DEFAULT_BUDGET))` on scratch copies of the
  notebooks with the edit applied.
- Prototype: the quickstart fit of `/tmp/x188/confirm.py`, with `_summaries.TEXTS` replaced by a dict
  that holds section 4's texts, then `assess().summary()` and `sensitivity.run_all().summary()`.
- Bounding factors: `B = lambda x, y: x * y / (x + y - 1)`.
- PR hunks: `gh api repos/esbraun/cleverly-tmle/pulls/<n>/files`.
- No test suite was run. The scratch directory was deleted.

## Remediation, plan rev 3

| finding | result | section changed |
| --- | --- | --- |
| 1 | adopted | 4, notebooks |
| 2 | adopted | 4, both trade-off texts; 5, check 3 |
| 3 | adopted | 4, `validation-methods.md` |
| 4 | adopted | 5; the arithmetic-only assertion is dropped |
| 5 | adopted | 4, `validation-methods.md` |
| 6 | adopted | 5, check 3 and the mutation control |
| 7 | adopted | 7 |
| 8 | adopted | 4, quickstart |
