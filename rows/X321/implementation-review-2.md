# X321 implementation review 2

**Verdict: merge after fixes.** Blocker 0, major 2, minor 4, nit 3. Both majors are one-line corrections in the docs, and need no further review.

Reviewed: `git diff 9db1c321..09791d4a`, in the context of `git diff 81c9bc73...09791d4a`, against plan rev 3 and the first review.
Study D, its page and grid row, the PR body, finding 13 and the last run of `point-treatment-tmle.ipynb` were not counted.

## Previous findings

Each mutation was applied alone in the worktree and then restored. "Caught" means that the named test failed; the unmutated code passes all 112 tests of the two modules.

| finding | state | evidence |
| --- | --- | --- |
| 1, withdrawn cells | fixed | `cde_z1` put back: `test_a_fresh_fit_of_every_cited_cell_lies_inside_its_row[ovb_limit-intermediate]` fails. Stratum 2 put back: the same test fails for `stratum`. `rr[V=2]` put back as an estimand kind: the control test fails. |
| 2, `intermediate` at Z = 1 | fixed | Both pages now agree with the code. One O2 draw at n = 2,000 is descriptive at Z = 1 (`sparse_arm_plugin`), and one at n = 8,000 is licensed. |
| 3, license at .95 | fixed | The clause is gone, and no other sentence on the page claims it. |
| 4, learned-rules guide | fixed | Both lists give `level=0.975`. |
| 5, E-value with a refit variance | partly | The printed clause is now conditional and true. Two docs statements are not: new finding 3. |
| 6, in-sample learned rule | partly | The width claim is now limited to other fits. The added reason is false: new finding 1. |
| 7, "could not be counted", "names each cause" | fixed | Both claims are limited. A small gap remains: new finding 5. |
| 8, second study | fixed | Reading the first study only, and removing the `ValueError`, are both caught. |
| 9, three rules with no witness | fixed | (a), (b) and (c) are each caught. |
| 10, docstrings on `None` | fixed | The three named places now agree. One sibling is left: new finding 6. |
| 11, 199 of 200 and 99 of 100 | fixed | The counts are gone, and the pages cite the new test. |
| 12, `interventions.ipynb` | fixed | The sentence says that the study covers a higher level. A sibling is left: new finding 4. |
| nit, two unlike things joined | fixed | `sensitivity.md:228-232` separates the study from the width. |
| nit, wrapping | partly | `validation-methods.md` has a new paragraph with a short first line. New finding 7. |
| nit, constant text in `test_marginal_sensitivity.py`; plan section 7 pages | no change needed | The summary still checks the gamma. |

## Verified, no finding

- Level: `_OVB_LEVELS` is .975 for every rule, and the E-value and marginal rows name .95. `sensitivity.md`, `learned-rules.md`, `validation-methods.md` and the four evidence pages say the same.
- Strength: .274 on the pages is `_OVB_STRENGTH`. The learned-rule event floors (390 and 420) and the E-value floors (200 and 100) agree with the code.
- An E-value refuses a learned-rule fit, so no E-value of such a fit lacks a width reading.
- The new tests can fail, as the table shows. The event floor that `_uncovered` replaces is tested against every primary draw beside it.
- ruff, the format check and mypy pass on the changed modules. No compatibility code was added.
- Targeted docs, notebook freshness, E-value, bound and summary tests: 7,679 passed, 3 failed. The failures are links to study directories in `test_documentation_links.py`. Each of the three directories exists in the full checkout, so the lean checkout is the likely cause; they were not rerun there.
- `python -m tests.docs_impact --base 81c9bc73` still lists the same six pages for a waiver in the PR body.

## Major

**1. The docs say that no study measured the limits of an in-sample learned rule. One did.**
`docs/technical-reference/inference.md:687-688`: "The limits of an in-sample learned rule are descriptive at any width, because no study measured them."
Input: cell S10 of the learned-rule limit study is an in-sample optimal rule (`cross_fit=False`), and its limits were measured and published
(`learned-rule-ovb-limits.md:54`, `:135-136`, `:175-178`). The cell reports with no verdict, since its estimate is experimental, so no row covers it (`:436`).
The conclusion, descriptive, is right.
Fix: "because no registry row covers them".

**2. The evidence page gives the wrong event floor for two rows.**
`docs/technical-reference/method-evidence/ovb-limit-coverage.md:151` says "350 (O3, O4)". The code has 325 (`_SG_OVB_CELLS`, `_interpretation.py:2757-2775`),
and so has `validation-methods.md:1989-1990`.
Input: the O3 configuration at `level=0.975`, strength .2 and 325 or 340 events is licensed; at 320 it is not. The page says that 340 is outside the row.
The number is older than this change, but the change rewrote the sentence that holds it.
Fix: 325.

## Minor

**3. Two passages still say that the limits always read the training residuals.** `docs/technical-reference/validation-methods.md:2046-2047`
("the limits read them as the estimate's own interval does") and `docs/technical-reference/inference.md:684-687` ("and of the E-value read them too").
Input: an E-value of a fit with `replicate_variance="refit"`. `inference.md:680` says that such an interval does not read them. This is the rest of finding 5.
Fix: in `inference.md`, "the E-value limits read them when the interval behind them does"; in `validation-methods.md`, name the bound's limits only or add the same condition. The
`read_limits` docstring has the same words.

**4. `treatment-rules.ipynb` gives one of two reasons.** `docs/examples/treatment-rules.ipynb`, the details "what the rule's bound holds fixed" (near line 1176).
It says that the limits are a description because the study had more outcomes of each kind in each arm. The limits it prints are one-sided 95%, which the study did not measure either, so a
reader with more outcomes would expect a license. This is the sibling of finding 12.
Fix: add "and checked 97.5% limits, not 95% ones".

**5. "It describes the nearest studied fit" is false for a rule with no row.** `docs/technical-reference/validation-methods.md:2050-2051`.
Input: `response+stratum`, or an E-value with the rule `cde`. `resolve` finds no candidate row and returns the generic descriptive sentence, which names no fit.
Fix: "it describes the nearest studied fit of the same rule, if there is one".

**6. The module docstring of `evalue.py` contradicts the corrected field.** `src/cleverly/sensitivity/evalue.py:51-54` says that the older branches "read intervals with registered coverage evidence".
The field now says that `None` there means "not assessed", and a plain fit gets a descriptive reading when it is too wide. This is the sibling of finding 10.
Fix: say that those branches have no registry row and get a reading only for a width fault.

## Nits

7. Paragraphs not wrapped again after an edit: `learned-rules.md:213-217`, `evalue-limit-coverage.md:79-83`, `validation-methods.md:2001-2002` and `:2049-2053`, and the changed
   line of `interventions.ipynb`.
8. `ovb-limit-coverage.md:161` and `validation-methods.md:1998`: "does not key the level" can be read as the confidence level, which the row does key. Write "the level of `Z`".
9. The docstring of `evalue()` (`evalue.py:1099-1101`) says that stratum and `TimeToEvent` E-values are descriptive "until a coverage study registers them". Both have rows now.
