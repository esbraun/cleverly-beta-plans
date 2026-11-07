# E1 implementation review (branch claude/project-thread-4kufof, e5f8a7bb)

Reviewer: Opus medium, 2026-11-07. Scope: `git diff origin/main...HEAD`, the four rendered PNGs,
plan `X92-examples-plan.md` sections 2-4 and 6.

**Verdict: REVISE (small).** One test gap (finding 1) and one inaccurate, verbose reading
(finding 2). The rest is low-severity polish. Code cells follow rule 3, 5 and 6 (each figure is
bound to a name, nothing is drawn on top of a library figure, `.plot()` or `from cleverly import
plotting`). Ran `pytest -q tests/unit/test_documentation_runtime.py -k "<four stems> or figure or
memory_address"`: 54 passed. `python -m tests.prose` reports no new finding on the four pages.

## Findings

### 1. Medium: the cross-fitting figure is asserted only in the slow tier

`repeated-folds` is not in `cross_fitting.REFIT_CELLS` (`sensitivity-benchmarks`, `fold-check`,
`bounded-truth`, `team-plasmode`, `team-surface`), yet the new title assertion sits in
`check_refits` (tests/unit/tutorial_semantics/cross_fitting.py:369). The fast gate never runs it,
so deleting `repeats_fig = plotting.repeats(repeated)` passes the fast suite. Plan rule 8 puts
only refit-cell plots in `check_refits`.

Fix: move the assertion into `check`, next to the `repeat_spread` checks (around line 269):

```python
    assert (
        figure_title(namespace["repeats_fig"])
        == "Does the estimate depend on how the data were split?"
    )
```

### 2. Medium: collaborative-tmle reading points at marks the figure lacks, and restates the table

Evidence: the figure draws the dotted cap at about 0.018 and 0.982 ("Limits for the average
effect") and prints "0.5% below" and "0.5% above". It draws nothing at 0.1 or 0.9. The reading says
"the tails past 0.1 and 0.9 are the 0.0680 and 0.0687 in the table", which a reader cannot find
on the figure. Those two numbers are printed one cell up and walked through in the paragraph
above. "The collaborative model prints 0.0000 in both rows, so its figure would show no such
tails" repeats "Collaborative TMLE keeps every probability within 0.1 to 0.9" from the first
paragraph. That makes four added sentences, the largest growth in E1. The figure's real link to
the table is the `share at the cap` row: 0.5% + 0.5% = 0.0100.

Fix: replace the whole new paragraph with:

> The figure draws standard TMLE's treatment model: offered patients' predicted chances pile up
> toward 1 and the others' toward 0. The dotted lines are the cap from the summary, and the 0.0100
> of patients beyond it is the `share at the cap` row. The model sees only the recorded
> characteristics, so it cannot show a confounder the data lack.

(0.0100 is printed in the `failure-mode` output. The cap values were already quoted in
`tmle-reading`.)

### 3. Low: cross-fitting sentence restates the figure's own note

"In the figure each dot is the estimate from one split" repeats the figure's footnote ("each point
is the estimate from one fold split"). The paragraph is now at the six-sentence limit.

Fix: replace "In the figure each dot is the estimate from one split, and the three sit in a sliver
of the reported 95% interval." with:

> In the figure the three split estimates sit in a sliver of the reported 95% interval.

(The claim is accurate. The shaded span 0.146 to 0.167 is the printed `ci_lower`/`ci_upper`
0.1459/0.1674, and the points span about 0.156 to 0.157.)

### 4. Low: duplicated constant and a private import in the shared test code

`_FIGURE_REPRS` is defined twice, in tests/unit/tutorial_semantics/__init__.py:515 and
tests/unit/test_documentation_runtime.py:515. The runtime test already imports the private
`_output_text` from that package. Fix: delete the copy in test_documentation_runtime.py and add
`_FIGURE_REPRS` to the existing `from tests.unit.tutorial_semantics import (...)` list, so the
two checks cannot drift. `figure_title` wraps `cleverly.plotting._core.title_text`, a private
helper. That is acceptable for tests, but it is worth a note to the build thread if PR-6 exposes a
public one.

The other test changes are correct and well aimed. The unit test
`test_a_figure_repr_is_not_a_cells_last_line_and_a_memory_address_is_found` kills both mutations
of `_output_text`: dropping the `has_image` guard breaks its second assert, and dropping the skip
breaks its first. It also pins the regex both ways. The address test scans only `data` payloads,
not stream `text`, which matches plan section 3 ("stored `text/plain`"). The numpydoc sections are
complete.

### 5. Low: unwrapped lines in three readings

The edited lines in `estimate-reading` (conditional-effects), `sensitivity-reading`
(survey-nonresponse) and `repeated-folds-reading` (cross-fitting) run to about 150 characters,
while the rest of each cell wraps at about 100. Fix: rewrap those paragraphs (source only; the
rendered text is unchanged).

### 6. Low: install sentence placement is inconsistent

conditional-effects puts the sentence on its own line in `setup-heading`, directly after "Every
fit sets its seed..." (that renders as one paragraph, which is fine). cross-fitting gives it a
separate paragraph in `setup-heading`. survey-nonresponse and collaborative-tmle append it to
`setup-reading`. Every placement is in the setup prose and appears once, so rule 9 holds. No
change is needed unless uniformity is wanted.

### 7. Note for the build thread (not this PR)

- cross-fitting: the x axis reads "Difference in mean transition_score". `plotting.repeats` takes
  `units=` but no `outcome_label=`, so the notebook cannot follow rule 7 here.
- conditional-effects: the title "Conditional effect by age" is not a question, and the
  subtitle and footnote say "EP learner".
- collaborative-tmle: `overlap` hard-codes "Units with ...", while the page says "patients".

## Accuracy checks that pass

- conditional-effects: the curve crosses zero at about age 72 to 74 ("a little after 70"). It is
  above the true column through 60 (0.274 vs 0.239 ... 0.057 vs 0.033) and below at 70 (0.008 vs
  0.011). The rug covers 18 to 80 without gaps. No overlap claim is made, so the
  model-and-blind-spot rule does not apply.
- survey-nonresponse: 0.1478 is printed. The points fall more slowly beyond gamma 2 (slope about
  -0.042 per unit, then -0.023, then -0.003) and stay above 0 (0.0037 at 8). "Lowered" is right for
  `arm_gamma={0: 0.0, 1: -1.0}` (Details dropdown), although the figure's footnote phrases the sign
  generically. The net growth is zero sentences.
- cross-fitting: 0.1567, 0.0055 and 0.0679 are printed. The figure subtitle's 0.000371/0.00546 are
  not quoted.
- collaborative-tmle: "offered lean toward 1, others toward 0" matches the histogram. The reading
  names the model (standard TMLE's treatment model) and what it cannot see.
