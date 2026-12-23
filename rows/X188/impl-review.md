# X188 implementation review

**Verdict: merge after fixes.** No second full review is needed; check M1 and m1 to m3 when they are made.

Counts: blocker 0, major 1, minor 3, nit 3.
Reviewed: `git diff ac229ecb...499d9c32` against plan rev 4 and scope. No repository file was edited.

## Verified, no finding

- **Plan conformance.** Every item of section 4 is built (six templates and texts, `evalue_summary`,
  both capability rows, both Returns texts, seven pages, tutorial prose). Nothing outside it changed.
  Four notebooks were re-executed; their code cells are unchanged, and only the reading, the
  execution metadata and, in `population-impact` cells 35 and 46, the order of stdout and stderr
  moved. No printed number moved.
- **Departures.** Dropping "at least" in `population-impact` cell 50 is right, since "at least 2.09
  with both" is the false minimum. The second sentence on approximation in `assessment.md` is true.
  The `separable-effects` trim keeps the numbers and conditions, with one wording nit (n1).
- **Correctness.** Readings traced for RR 2, 0.5, 1, 1.0000001 and 0, for limits that reach and cover
  the null, for converted and unconverted ratios, and for the per-arm product. Each is one sentence.
  The trade-off clause drops at E = 1 and infinity, where `plot()` refuses. The `(...)` in the
  pointer is not a sentence end for `_READING_END`, so the battery row holds the full reading.
- **Rules.** On 1,000,000 random pairs at RR 1.1, 2.05, 4 and 20, no pair with both links below E, or
  with either below RR, reached RR. With one factor per arm, "all four below E" had no violation at
  RR 1.2, 4 and 9, and "one link below RR" did (2% to 11% of draws), as the reference says. The
  interval obeys the same rules with its own ratio.
- **Numbers.** Quickstart: E 3.5202, limit 3.3414, RR 2.0515, interval ratio 1.9647, partner of 3 is
  4.3256. `sensitivity.md`: 3.4107, 3.1699, 1.9983. The printed E-value rows of `sensitivity.md` and
  `assessment.md` match the current output.
- **Mutations** (monkeypatched, three test files): conversion emptied 24 failed; conversion always
  shown 11; trade-off emptied 8; trade-off always shown 3; per-arm clause replaced by the
  single-factor one 20; limit clauses swapped 3; "equal links" dropped 13. Unmutated: 165 passed.
- **Tests run.** The three files (175 passed), `test_summary_contract`, `test_summary_coverage` and
  `test_test_tiers` (3,818), `test_documentation_prose` and `test_assessment_contract` (175), the
  README, quickstart, sensitivity and assessment runtime tests (5), and the narration, stamp and
  reader-measure tests of the five changed notebooks (15). `tests.prose` exits 0, ruff is clean.
- **Not run:** mypy, `nox -s docs`, the slow notebook cells, the full or fast suite, Python 3.11 and
  3.12. By reading, the diff has no syntax or call that differs across 3.11 to 3.13, and each
  test tolerance is far above rounding.
- **Plots and assessment.** No field, operation, detail string, support label or plot changed. No
  exemption or allow-list entry was added.
- **Docs impact.** `python -m tests.docs_impact --base ac229ecb` passes with no waiver.

## Findings

### M1, major: the worked factor in `discharge-to-readmission` biases the wrong way

`docs/examples/discharge-to-readmission.ipynb`, cell 43 (JSON line 1354).

The effect is protective (0.714). The cell says a factor "twice as common among offered patients and
doubling the risk of readmission ... could pull the interval to no effect". Such a factor raises the
offered risk, so it hides a benefit and cannot create one. Witness: with no true effect, prevalences
of 0.50 (offered) and 0.25 (not offered) and a doubled risk give an observed ratio of 1.20. With the
prevalences swapped it is 0.83, toward 0.714. For a ratio below 1 the bound's treatment link is the
reciprocal one. The sizes are right (B(2, 2) = 1.33, between 1/0.784 = 1.28 and 1/0.714 = 1.40); the
direction is not.

The sentence predates this row. But this row edits the paragraph, its subject is what a pair of links
can do, and plan section 4 vouches for the factor ("is right ... and stays") after checking size only.

Smallest fix: "half as common among offered patients and doubling the risk of readmission". It has the
same word count. Correct the plan's sentence too.

### m1, minor: one tutorial keeps the decision question this row removed from another

`docs/examples/exact-event-times.ipynb`, cell 25: "ask whether any unrecorded factor could be tied to
the offer and to readmission as strongly as that", where "that" is 2.66 each. This is the form the
row replaced in `twins-causal-inference` cell 57. A reader who answers "no" for a pair such as (2, 5)
is wrongly reassured. The trade-off is stated two sentences earlier, so it is minor. Plan section 4
lists this notebook as already right.

Smallest fix: "ask whether any unrecorded factor could have such a pair of links to the offer and to
readmission". Make it after the running execution ends.

### m2, minor: no test holds the printed E-value rows of the two user-guide pages

`docs/user-guide/sensitivity.md` (from line 95) and `docs/user-guide/assessment.md` (from line 58).
With the trade-off clause emptied in the library, `test_documentation_runtime.py -k sensitivity` and
`-k assessment` still pass, so these blocks and the 3.4, 2.0, 3.17 and 3.5 read from them can go
stale. The scope asks that prose and rendered summaries agree. They agree today.

Smallest fix: in `TestTheReadingAgreesWithTheCurve`, assert that the E-value row of the `assessment.md`
block equals `_row(quickstart.assess().summary(), "E-value")`, and do the same for `sensitivity.md`
with its own `make_linear_ate(1000, seed=1)` fit.

### m3, minor: the page checks sit in a module of the `every` tier

`tests/unit/test_plotting_evalue.py`, the README, quickstart and reference tests.
`docs/development/testing-strategy.md` and `tests/tiers.py` put a test whose subject is a document in
the `once` tier. The module is unlisted, so these checks run on every interpreter and against the
newest releases. No gate fails, because `test_test_tiers.py` looks only at study imports.

Smallest fix: move the page tests to a small `once` module, or keep them and say in the class
docstring that they compare a page with a live library fit.

### n1, nit: `separable-effects` cell 26, "whether that is plausible"

After the trim, "that" points at the trade-off, not at a confounder of that strength. "whether such a
pair is plausible" costs one word; measure the budget again.

### n2, nit: values rounded down fall just short of "enough"

`quickstart.md:260` says ties of 3.34 "would be enough", but B(3.34, 3.34) = 1.9640 is below 1.9647.
"about 3.34" fixes it. (`sensitivity.md` says 3.17, where B = 1.8818 does reach 1.8818.) The
quickstart test pins "equal ties of ([\d.]+) each", so change both.

### n3, nit: `sensitivity.md`, "either link below 2.0 (the risk ratio itself)"

The ratio is 1.998, so a link of 1.999 with a huge partner breaks the rule as printed. "about 2.0"
fixes it.

## Pattern search

`README.md`, `docs/` with notebook markdown, and `src/` were searched for "E-value" and `evalue`.

| place | reading | severity |
| --- | --- | --- |
| `exact-event-times` cell 25 | decision question on the equal pair | minor (m1) |
| `discharge-to-readmission` cell 43 | direction of the worked factor | major (M1) |
| `discharge-to-readmission` 41, `exact-event-times` 23, `point-treatment-tmle` 43, `population-impact` 48, `separable-effects` 24, `survey-nonresponse` 40, `twins-causal-inference` 55 | the introduction omits equal strength; the next prose cell gives the trade-off | none |
| `point-treatment-tmle` 45, `population-impact` 50, `randomized-pilot` 35, `survey-nonresponse` 42, `twins-causal-inference` 57, `plots` 43 | state the trade-off or the curve | none |
| `evalue.py` module and class docstrings, `_EVALUE_FORMULA`, plot notes, `docs/api/plotting.md`, `validation-methods.md` 1329 and 3317 | state equal strength | none |

No other passage calls the E-value a minimum for each association.

## Remediation, cleverly-tmle `f7d86efa`

| finding | decision | change |
| --- | --- | --- |
| M1 | adopted | "such as frailty, half as common among offered patients"; "support at home" left out, because it does not raise the risk. Plan rev 5 corrected |
| m1 | adopted | `exact-event-times` cell 25 asks about the pair |
| m2 | adopted | both printed rows and the guide's pair rule are compared with their seeded fits |
| m3 | adopted | the page checks moved to `tests/unit/test_evalue_pages.py`, listed in the `once` tier |
| n1, n2, n3 | adopted | "whether such a pair is plausible", "about 3.34", "about 2.0" |
