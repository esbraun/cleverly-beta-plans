# Review of X118 part (e) implementation (`collaborative-tmle` notebook)

**Verdict: fix then merge.** Counts: blocker 0, major 1, minor 8, nit 9.

Reviewed: `git diff origin/main...HEAD` on `claude/project-thread-4abz8a` (commits `42f6499c`,
`2bfe3382` on main `3f6dea23`), against `e-plan.md` rev 1 plus "Rev 2" and `e-plan-review.md`.
I reran the notebook's code (refit cells `refutation`, `generated` and `stress` left out) in
scratch: `scratchpad/impl-review/nbcode.py`, `check1.py` and `check2.py` under
`/tmp/claude-0/-home-user/29beb2c2-c962-5b09-8d68-a53249830e66/`. I also reran
`pytest -q -n 4 tests/unit/test_documentation_runtime.py -k collaborative` (9 passed) and
`python -m tests.prose --path docs/examples/collaborative-tmle.ipynb` (advisory only). I did not
run `nox -s docs` or `tests.docs_impact`; the author's list does not name them either, so run both
before the PR.

## Verified claims (no finding)

| claim on the page | evidence | status |
| --- | --- | --- |
| declared rv 0.111 against 0.122; both shifts 0.0918; ranges [0.0565, 0.2401] and [0.0711, 0.2547] | stored output of `sensitivity`; rerun: std bias 0.0917803, col bias 0.0917968, ratio 1.00018 | holds |
| "Both bounds use that model and nearly the same outcome model" | nu^2 is identical, and sigma^2 comes from each fit's own targeted regression (`omitted_variable.py:1298`, plan-review finding 1). The page's offer law is `expit(0.5 readiness + 1.6 staffing)`, so the declared logistic model is correctly specified on this page | holds |
| the collaborative bound has no sampling limits | `ci_lower` raises `CapabilityError` (`_consistent_mechanism_limits`, `omitted_variable.py:1119-1137`) | holds |
| balance: standard 0.004 x3; collaborative staffing 1.159 -> 1.159, readiness 0.385 -> 0.256, need -0.029 -> -0.099 | stored `balance` output; `plotting.balance` dashed line at 0.1 (`plotting/_weights.py:689`) | holds |
| cross-fit 0.1482 (0.0918, 0.2032), `supported`; the label holds at five folds only | rerun: 3 folds and 10 folds read `experimental` on C11.stacked | holds |
| "With a flexible learner in place of either model, ... without an interval at any fold count" | rerun: random forest as outcome or treatment learner, in sample and at 5 folds: `generated_design_plugin`, `.ci` raises `CapabilityError` | holds |
| greedy keeps need and readiness; 872.562 -> 874.099; estimate 0.1485; no interval | stored output; `working_mechanism_plugin` (inference.md:313) | holds |
| derivative 0.1604 (0.0964, 0.2226) `supported`, rv 0.120 / rva 0.081 with no declaration; lasso treatment model | stored output; summary header "lasso logistic regression at penalty 0.00607" | holds |
| derivative is the one collaborative strategy that accepts `cluster=`, and reads `supported` when cross-fitted | `collaborative-tmle.md:132-141`; rerun with a made-up `day` (10 rows per group): in sample `experimental`; 3, 5 and 10 folds `supported` C10.clustered | holds |
| grouped standard TMLE reads supported when cross-fitted | rerun: in sample `experimental`; 3, 5 and 10 folds `supported` T10.unweighted. The label is not limited to five folds, so leaving out "at five folds" (Rev 2 item 3) is correct | holds |
| `level L2` is exact by construction for the generated outcome | `validation/_interpretation.py:11-25` (L2 = "an exact reference law ..."; exact = "a generated law with a known truth"), rows at `:1766-1807` with `exact=True` | holds |
| the cross-fit study uses this page's law; the selector and derivative studies use other laws | `outcome-adaptive-per-arm-c-tmle-parametric-crossfit.md`: `binary_active`, n = 1,500, five folds; `tests/studies/oat_per_arm_laws.py:406-411` gives `c=(-0.3, 0.3)`, `u=((0.8,-0.8),(0.8,0.8))`, `v=(…,(0.5,1.6))`, which is the page's `draw_discharges`. The selector study uses its own binary-outcome law; the derivative study uses four-covariate Python laws | holds |
| tech ref: the rv, bounds, `elements()` and `benchmark()` refuse a non-derivative fit; the declaration lifts the rv and bounds only; per-arm OAT needs `mechanism_learner=` | rerun: oat `benchmark`, `elements`, `elements(**declared)`, `robustness_value()` all raise `CapabilityError`; greedy `robustness_value(assume_consistent_mechanism=True)` gives rv 0.112 without a learner; derivative `elements` and `benchmark` run. Per-arm refusal at `omitted_variable.py:1272-1288` | holds, with one edge (minor 7) |

## Findings

### Major 1: the main-path reading drops "at most" from the declared shift

`sensitivity-reading`, paragraph 3: "so a confounder as strong as readiness shifts each estimate by
0.0918". The number is `bound.bias`, the largest shift under `rho = 1`. The printed column is
headed "largest shift", the Details dropdown says the bound assumes the worst alignment, and
paragraph 1 says "shifts the estimate by at most 0.092". As written, the sentence states a
worst-case bound as the actual shift, on the main path. The same paragraph also changes precision
from paragraph 1 (0.092 against 0.0918) for the same quantity.

Remediation: "shifts each estimate by at most 0.0918" (+2 words, main path 1,996 of 2,000).
Optionally match paragraph 1's 0.092, or keep 0.0918 in both places since that is what the table
prints.

### Minor 2: "and has no sampling limits" reads as if only the collaborative range lacks them

"the collaborative range, 0.0565 to 0.2401, sits below the standard 0.0711 to 0.2547, and has no
sampling limits." Both are point ranges, as the table header says. The contrast the reader needs is
that only the standard fit also has one-sided limits (0.012, paragraph 1). Remediation: "Neither
range includes sampling noise, and only the standard fit has limits that do", or move "point" in
front of both ranges. This costs words, so pay for it in paragraph 2 (minor 6).

### Minor 3: two borrowed label and interval facts link a page that does not own them, or no page

- `derivative-reading`: "such a fit reads `supported` when cross-fitted" links
  `collaborative-tmle.md#c-tmle0-the-derivative-covariate`. That section gives the interval status
  (`:458-460`) and says nothing about a support label. Per writing-for-readers.md "Facts a reader
  page borrows", labels belong to `_support_rows.py` and the study page or validation grid. Link
  `method-evidence/ctmle-derivative.md` (its `clustered_inference` rows) or the validation grid, as
  `interpret` already does.
- `crossfit-reading`: "The label for the cross-fitted fit holds at five folds only" and "the fit
  reports an estimate without an interval at any fold count" have no link in their paragraph. The
  first belongs to the cross-fit study page, the second to `inference.md`. The method-evidence
  paragraph links the study, but the rule asks for a link in the same paragraph.

### Minor 4: greedy's reason for no interval also describes the derivative strategy

`greedy-reading`: "Because the treatment model was chosen from the data, `cleverly` reports no
interval". The next paragraph says the derivative strategy picks its penalty "by ordinary
cross-validation", which is also choosing from the data, and it keeps an interval. The technical
reason is that the greedy choice reads the corrected outcome fit's risk, while the derivative
penalty "never reads Y or a targeted fit" (`collaborative-tmle.md`, C-TMLE0 table, "why the penalty
is not an F18 selection"). Remediation: "Because the treatment model was chosen by how well each
choice fits the outcome, ...". The derivative paragraph's "chooses nothing collaboratively" then
contrasts cleanly.

### Minor 5: "keeps standard TMLE's interval and bound" reads as the same numbers

`greedy-reading` paragraph 2 and `where-next` say the derivative fit "keeps standard TMLE's
interval and bound". Its interval is (0.0964, 0.2226), against standard TMLE's (0.094, 0.230), and
its rv is 0.120, against 0.122. The intended claim is the kind of inference: the TMLE status and the
ordinary bound with limits (`collaborative-tmle.md:458-460`). Remediation: "the same kind of
interval and bound as standard TMLE" or "standard TMLE's form of interval". Also "and its
correction step adds one extra direction, so it keeps ..." makes the extra direction the reason.
The reason is that it selects nothing collaboratively, which the paragraph's first sentence already
says.

### Minor 6: `sensitivity-reading` paragraph 2 is a 49-word run-on with a vague pointer

"... leaves the lower limit at 0.027; one that tied to the offer would need a success-side strength
of 0.0073 to pull it to zero; Details says why staffing's own row reads lower." Two semicolons
join three ideas (`tests.prose` advisory: 49 words, line 219). "reads lower" does not say lower
than what (the row's -0.204 against 0.027). Remediation: split into two sentences and say "why
staffing's own row gives -0.204". Paragraph 2 is a trim target from Rev 2 item 5, so the fix can be
word-neutral.

### Minor 7: the technical-reference sentence on the declaration is broader than the code

"A call that declares `assume_consistent_mechanism=True` gets the robustness value and the bounds
as point values". Two collaborative cases stay refused under the declaration: a fit that selects
nothing (a one-candidate `discrete` fit equal to the full set, or an empty `learners` list) keeps
its redirection to ordinary TMLE (`omitted_variable.py:1247-1249` and `:1305-1307`), and a fit
with missing treatment is refused (`:1260-1271`). The reader of this page is a statistician who
wants exact conditions. Remediation: add "except on a fit that selects nothing, which redirects to
the ordinary TMLE, and on a fit with missing treatment", or link `scope-and-refusals.md:169` for the
full list. The bold lead "refuse ... unless the call assumes a consistent mechanism" also overstates
a little, because `elements()` and `benchmark()` stay refused. The body corrects it, so that part is
a nit.

### Minor 8: two page-narration sentences and one repeated caveat in the new lessons

- `balance-reading`: "The figure draws the collaborative rows." `greedy-reading`: "and the figure
  draws the four risks with the chosen set marked." Both narrate the page (writing-for-readers
  machine-writing tells). The first carries a fact (the figure shows only one fit), so keep it as a
  clause: "..., as the figure shows for the collaborative fit". Cut the second.
- `balance-reading`: "That is why collaborative TMLE needs its outcome model right." The title,
  `collaborative-heading` and `assessment-reading` already say this, so here it is a repeated
  caveat. The preceding clause ("so the estimate leans on the outcome model to handle them")
  carries the lesson. Cut it, or fold it into that clause.

### Nits

1. `_check_balance`: `0.1 < w < 0.35 < readiness["smd_unweighted"] + 0.1`. The last comparison
   is always true (0.35 < 0.485) and reads as a gate. Write `0.1 < w < 0.35` and
   `w < unweighted` separately.
2. `assert figure_title(namespace["balance_fig"])` and `["search_fig"]` check only that a title
   exists. Assert the title strings ("Covariate balance before and after weighting", "Treatment
   model selection"), as plan item 3 intended.
3. `assert "lasso" in str(derivative.summary())` matches any "lasso" in the summary text. A
   structured attribute (the fit's mechanism source, or `derivative.extra` with no `CTMLESelection`)
   would also witness "chooses nothing collaboratively".
4. `balance-intro`: "below 0.1 is usually read as small" should say "an absolute value below
   0.1", since the table prints signed values (-0.099).
5. `generated-reading`: "true effect is known by construction, so a pass means each line's interval
   lies inside its band". The pass rule does not follow from the known truth. Two sentences, or
   "and a pass means", fixes the logic.
6. `greedy-reading` says "the outcome-adaptive fit's 0.1483" where the rest of the page says "the
   collaborative fit". The term is defined once in `collaborative-heading`, but the page's own word
   is easier for the reader.
7. The Rev 2 item 5 trim removed `identify-reading`'s "The estimate predicts each patient's chance
   of success with and without the offer and averages the difference." That was the page's only
   plain statement of what the estimate computes. Restore it if minor fixes free the words.
8. Several edited Markdown lines run past 100 characters (`sensitivity-heading`,
   `sensitivity-reading` paragraph 3, `interpret` paragraph 2, `greedy-reading`), and so does the
   technical-reference line ending "... stay refused. The working mechanism conditions on a".
   Rewrap them.
9. Rev 2 item 3 put the derivative grouped clause in both `derivative-reading` and `where-next`.
   `where-next` names the derivative strategy for its interval and bound but leaves out the grouped
   case. That is acceptable, since repeating it would be a repeated caveat. Note it as a deliberate
   deviation in the PR body.

## Plan conformance (Rev 2 wins)

| Rev 2 item | status |
| --- | --- |
| 1 nearly-same wording; ratio < 1e-3; C=0.01 mutation witness in `check_refits` only | done. The witness is real: mutated bias 0.0815 against 0.0918 (ratio 0.888) |
| 2 derivative passes no `treatment_learner`; lasso reading; no cap contrast | done. The coordinator code finding is not visible in the repo; confirm it was sent |
| 3 `interpret` keeps standard TMLE only, with its label; derivative clause in the derivative reading | done (the label holds at every fold count, so no "five folds" is needed); `where-next` see nit 9 |
| 4 standard point range printed and compared; callback lower-end order | done |
| 5 trims | done (`protocol-reading`, `identify-reading`, `tmle-reading`, `sensitivity-reading`); main path 1,994 |
| 6 need clause and witness | done (`> 2 x` unweighted) |
| 7 tech ref names only rv and bounds; `elements()`, `benchmark()` stay refused | done; see minor 7 |
| 8 each new fit's study and law | done, and correct (see table) |
| 9 S2 dropped | done |
| 10 At a glance unchanged | done |
| 11 greedy prints estimate and table only; inference status and `.ci` refusal asserted | done |
| 12 P2 waiver | PR body, not yet written |
| order; fresh names | done; `REFIT_CELLS` unchanged per the author's run of `test_the_derived_refit_cells_are_the_reviewed_ones` |

## Check-by-check summary

1. Statistical claims: major 1, minors 2, 4, 5. Everything else in the table holds.
2. Plan conformance: no finding beyond nit 9.
3. Callback: assertions are correct and in the right tier. The new non-refit cells are checked in
   `check`, and the declared bound and its mutation witness in `check_refits`, because `sensitivity`
   is a refit cell. The mutation witness is real. No assertion passes for the wrong reason. Nits
   1 to 3 are cosmetic.
4. Reader quality: minors 3, 6, 8; nits 4 to 8. Paragraphs are at most six sentences, headings
   are recognizable, and backticked tokens appear in code or outputs.
5. Technical-reference paragraph: accurate for the strategies it names; minor 7 covers the edge
   cases.
