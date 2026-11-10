# E3 implementation review (branch e3-local, 9064fe95)

Reviewer: Opus medium, 2026-11-07. Scope: `git show 9064fe95` (TWINS notebook sources and stored
text, `tests/unit/tutorial_semantics/twins_causal_inference.py`), the two stored PNGs, plan
`X92-examples-plan.md` sections 2 and 4, `example-notebooks.md` (overlap and omitted-variable
reading rules), `writing-for-readers.md`, precedent `e2a-impl-review.md`.

**Verdict: APPROVE WITH PROSE FIXES (markdown only, no re-execution).** Both figures earn their
place and the code follows the plan. Every quoted decimal is printed by a stored output, and the
contour is read in the correct direction. `bound="upper"` on the negative ATT (-173.27) maps
psi + |bias| at rho = 1. The bold "No effect" line is where that point bound, without sampling
error, reaches zero, and the diamond sits on it at the printed 0.0827. `birth_order` (0.019,
0.0145) and `alcohol` (0.1822, 0.0000) sit in the region where the bound stays negative. The
figure footnote confirms that the triangles are read at rho = 1, which matches the reading and the
dropdown. The overlap reading went from 2 to 4 sentences, not 5. That fits plan rule 4 (two to
four added sentences), but the added text spends its first sentence on the figure's encoding,
which the figure already labels. It also drops the one thing the plan wants the figure for: where
smoking mothers have few non-smoking counterparts. Code: figures are bound to names
(`overlap_fig`, `confounding_fig`), no cell ends in a bare expression, `plotting` is imported as a
module, the contour uses the facade's `.plot()`, and the setup reading states `cleverly[plot]`
once. `pytest -q tests/unit/test_documentation_runtime.py -k twins`: 6 passed.

## Findings

### 1. Medium: `overlap-reading` describes the encoding and omits the right tail

Evidence: the figure labels its groups ("Smoking mothers" above, "Non-smoking mothers" below) and
its dotted lines in the key, so sentence 1 restates what is on the figure. The removed code
comment said what to look at ("the range where only smoking pairs appear: there, non-smoking
counterparts are scarce"), and the new reading has no replacement. In the PNG the non-smoking
bars die out near 0.5 while the smoking bars run to about 0.85. `assessment-reading` already
prints that thinning (1% of non-smoking mothers above 0.563, 5% of smoking mothers above 0.745).
For the ATT, this right tail is the overlap that matters, and the pairs at the lower limit are
the ones that do not. Sentence 4 is required by rule 4 / `example-notebooks.md`. Keep it, shorter.

Replace the whole cell with (4 sentences, about the same length, every number printed):

> The figure shows the treatment model's predicted probability that the mother smoked (the blend
> of logistic regression and boosted trees fitted above). Almost all pairs raised to the lower
> limit, the left dotted line, are non-smoking pairs, which count for little in the ATT, and the
> estimate moves only from -173.38 g to -173.06 g across the five pairs of limits. Toward the
> right, smoking mothers continue where non-smoking mothers thin out: these are the scarce
> counterparts that the overlap check flagged above. The model sees only the recorded facts, so
> it cannot show pairs that an unrecorded factor sets apart.

If a 3-sentence version is preferred, drop the third sentence. That is the shortest version that
still meets the rule, but it leaves the figure's main use unread.

### 2. Low: `sensitivity-reading` paragraph 1, a 55-word last sentence and an undefined "range"

Evidence: "the upper end of the estimate's range" uses a term that no output on this page prints
(the cell prints "largest shift" and "one-sided 95% limits"). The last sentence packs two
benchmarks and the alcohol explanation into one sentence. Content is accurate.

Replace paragraph 1 with:

> The robustness value is 0.0827 (0.0757 for the interval): a confounder weaker than that on both
> sides cannot erase the effect, although one that is strong on a single side still can. In the
> figure, across is the smoking-side strength (`cf_d`) and up the birth-weight-side strength
> (`cf_y`). The bold line marks where the estimate, moved toward zero by the most such a
> confounder allows, reaches zero without sampling error, and the diamond on it is the robustness
> value. Both benchmarks sit below the line: `birth_order`, the strongest on the birth-weight
> side, at 0.0145, and `alcohol`, the strongest on the smoking side, at 0.1822. Alcohol use is far
> more common among smoking mothers, though it explains almost none of birth weight.

(5 sentences, within the six-sentence limit.)

### 3. Low: paragraph 2, the side names and the tipping point against the line

Evidence: paragraph 1 now says "birth-weight-side", and paragraph 2 still says "outcome-side". The
bisection holds `cf_d` at alcohol's 0.1822 (`strongest_d`), which the reading does not say. A
reader who looks above `alcohol` sees the bold line near 0.03, not at 0.0278. That gap is correct,
because the 95% limit reaches zero before the point bound does, but the reader is not told why.

Replace the second sentence of paragraph 2 with:

> At alcohol's smoking-side strength, pulling that limit to zero would need a birth-weight-side
> strength of 0.0278, 1.9 times birth order's; the bold line leaves out sampling error, so above
> `alcohol` it sits a little higher.

If length matters more, keep the current sentence and change only "outcome-side" to
"birth-weight-side".

### 4. Low: `check_stored` pins code strings but not the grid's coverage

The two new assertions are correct, and they are the most a stored-only check can do. A title
assert (plan rule 8) is impossible without executing the notebook, so the code-string pins stand
in for it. The count check (3 PNGs) does not say which cells hold them. The test also does not pin
that `grid_bounds=(0.25, 0.1)` keeps the diamond and both triangles on the map. A networked
rerun that moves the robustness value above 0.1 would silently drop the diamond while the
reading still points to it. Suggested addition, in the sensitivity block after `rows`:

```python
rv = _number(sensitivity, r"robustness value: (\S+);")
assert rv < 0.1, "the contour's cf_y extent (0.1) holds the robustness diamond"
assert max(float(row[2]) for row in rows) < 0.25, "the cf_d extent (0.25) holds alcohol"
assert max(float(row[1]) for row in rows) < 0.1, "the cf_y extent holds birth_order"
```

Also consider asserting that the PNGs sit in the `gestational-age`, `overlap`, and `sensitivity`
cells rather than counting them.

### 5. Nit: wrapping and whitespace

- `setup-reading` is one 146-character line. Rewrap at about 100: "Another version of these
  libraries can print slightly different numbers. The figures on this page need matplotlib:" /
  `` `pip install "cleverly[plot]"`. ``
- `sensitivity-reading` now has two blank lines before the `:::{dropdown}`. Remove one.
- The stored `sensitivity` output lost the blank line before "cf_y that pulls ...". It is harmless,
  and no test reads it.

### 6. Note for the build thread (not this PR)

The contour axes read "Treatment-side"/"Outcome-side" and the overlap x-axis reads "Predicted
probability of the arm: Smoking mothers" ("arm" is library vocabulary). There is still no
`treatment_label=`/`outcome_label=` on the contour (precedent e2a finding 7).
