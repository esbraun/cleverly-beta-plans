# X188 plan review 3

**Verdict: implement.** Plan rev 3, read at plans commit `cfdefdf0`. Code read at cleverly-tmle
`ac229ecb`. Only the 8 fixes of [review 2](plan-review-2.md) and the text they touched were reviewed.

| severity | count |
| --- | --- |
| blocker | 0 |
| major | 0 |
| minor | 0 |
| nit | 1 |

The nit can be settled while implementing. It needs no new plan revision.

## The 8 fixes

| fix | verdict | check |
| --- | --- | --- |
| 1 word budget | resolved | `measure()` on scratch copies: `discharge-to-readmission` 1,999 before and after; `population-impact` 2,000 to 1,997; `separable-effects` 1,998 before and after the "equal risk ratios" swap. Its trade-off clause is not written yet, so its final count is open; the plan caps it at 2,000 and the gate enforces that. Cells 26, 35 and 37 hold the quoted text |
| 2 plot pointer | resolved | `_default_estimand` takes `ate` before `att`, and a survival fit's row defers until it gets the pair, as the plan says. On the quickstart fit the call prints whole in `assess()` and in the narrower `run_all()` column. The new test fails if the bare call returns |
| 3 per-arm sentence | resolved | True: each arm's B is below B(E, E) = sqrt(RR), so four links below E cannot reach RR. One link below RR does not bound the other arm: links (1.5, 9) and (10, 10) give 7.48 at RR = 4 |
| 4 assertion that could not fail | resolved | The two capability rows are at `assessment.py:6786` and `:7741`. Both hold "minimum" on main, so the check fails there. The `validation-methods.md` section has no "single" beside "bounding factor" on main, so that check can fail too |
| 5 interval rule on the page | resolved | The sentence is true, and it meets section 3's own rule |
| 6 joined lines | resolved | In a prototype, `run_all()` does break "stronger link to the / other", so a raw search is `False` without a mutation. After the split, both battery rows end at "to the null." and the standalone reading keeps the phrase. The control now checks the unmutated row first |
| 7 overlap table | resolved | The GitHub hunks match: #1269 at `assessment.py` 5416 and `evalue.py` 73 and 372, #1277 at `assessment.py` 683. #1269 also has a small hunk at `assessment.py` 65, which touches nothing here |
| 8 sentence order | resolved | "For any other pair" now follows the rule it refers to. The moved sentence reads less well (finding 1) |

**Reader texts.** The quickstart fit's reading was rendered with the new text in the standalone
summary, `assess()` and `run_all()`. It is one grammatical sentence and stays within 78 columns.
The per-arm pointer was read but not rendered. No finding.

## New finding

1. **nit. The quickstart's last sentence is awkward.** "Slightly weaker ties, 3.34 each if equal, would
   already pull the interval's end nearest zero to zero" repeats "zero". It also now follows the
   sentence about the curve, so "slightly weaker" has no near comparison.
   - Remediation: "The interval gives way a little sooner: equal ties of 3.34 each would be enough to
     make it reach zero." The page check on 3.34 still holds.

## Commands

- Word counts: `measure(read_cells(path), BUDGETS.get(stem, DEFAULT_BUDGET))` from
  `scripts/render_for_reader_review.py`.
- Prototype: the quickstart fit, with `_summaries.TEXTS` replaced by a dict that holds section 4's
  texts, once as written and once with the mutation.
- Bounding factors: `B = lambda x, y: x * y / (x + y - 1)`.
- PR hunks: `gh api repos/esbraun/cleverly-tmle/pulls/<n>/files` for #1269 and #1277.
- No test suite was run. The scratch directory was deleted.

## Remediation, plan rev 4

The nit is adopted with the suggested text. No repeat review is needed.
