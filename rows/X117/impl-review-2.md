# X117 PR 2 implementation review (independent, adversarial)

Branch `claude/x117-nav` (commits `d8b413da4`, `0cb679f2f`) on `claude/project-thread-p970c8`.
Reviewed against the code at the branch head, plan rev 2 (part (d), PR 2), the plan review and the
draft PR body. Nothing in the worktree was edited or committed.

## Verdict

**Fix, then merge.** The mechanics are sound. The blank-cell edit is a narrow, legitimate
adaptation. The placement test places every page exactly once, ties every grid family cell to its
toctree, and its eight mutation controls are real. The rendered grid works in a headless browser.
The Sphinx `-W` build passes. No blocker. One major: the seven-step placement rule added to
`method-benchmarking.md` does not produce the placement the index uses for at least four pages, so
the next contributor who follows the rule will put a study somewhere else. Everything else is minor.

## Checks run

| check | result |
| --- | --- |
| `sphinx-build -W --keep-going -b html docs /tmp/claude-0/docsrev2` | build succeeded, exit 0, no warnings. The index renders the 13 `caption-text` spans in order. The grid header renders as `method in <code>cleverly</code>`, so its textContent is `method in cleverly` |
| Headless Chromium (Playwright) on the built `validation-grid.html` | 170 rows; the `cleverly-grid-method-cell` class lands on column 1 in every row (computed weight 600, family cell 400); 170 unique row ids such as `study-known-mechanism-sample-weights`, taken from the study link and not from the family; 170 "Studies" sidebar links labelled with the method name; a popover's `aria-label` is `"A declared treatment mechanism beside sample-reading weights: method in cleverly"`; no page errors |
| `pytest tests/unit/test_method_evidence.py -n auto -k TestTheMethodEvidenceGrid` | 1,702 passed |
| `pytest ... -k "PlacedByFamily or no_cell_is_left or every_registered_study_has_a_row or matrix_links"` | 181 passed (the new class and its 8 controls included) |
| the whole `test_method_evidence.py` module | not completed: my run hit a 900 s cap on this machine. Neither the author nor I has run the full fast suite (see m8) |
| `ruff check` / `ruff format --check` on the test module | pass |
| `python -m tests.prose` | no unjudged finding. Long-sentence notes on `index.md:30` (31 words) and `validation-grid.md:18` are advisory |
| Grid rows before and after, with the new first cell stripped | identical multisets of 172 lines (header, rule and 170 rows). No row content changed |
| Toctree count | 13 families, 175 entries, 175 registered studies, stems unique, all under `docs/technical-reference/method-evidence`. Counts match the plan table (15, 8, 9, 11, 12, 4, 18, 27, 21, 24, 8, 6, 12) |
| Extra mutations I ran against `_placement_findings` (scratch script, not committed) | duplicate caption: rule 2; two whole family blocks swapped in the grid: rule 5; two captions swapped in the index: rule 4 on every affected row; case typo `DR-tmle`: rule 4; an unregistered entry in a captioned toctree: rule 3. All caught |

## Question 1: the blank-cell test edit

Legitimate. The only change in `test_no_cell_is_left_to_the_reader`
(`tests/unit/test_method_evidence.py:3545-3556`) is `column != "family" and (...)`. The predicate
on every other column is byte-identical, so the method cell and the seven evidence columns are
checked exactly as before. The family cell is not left unchecked: rule 4 of the new class requires
it to equal the caption of its page's toctree, and rule 2 requires that caption to be non-empty.
A blank, `-` or wrong family cell fails rule 4. The one gap is that a caption of `-` with family
cells of `-` passes both tests (I confirmed it with a mutation); that is not a realistic regression.
`_grid()` still keys rows by `"method in `cleverly`"` (`:3321`), so adding the column did not
re-key any other grid test.

## Question 2: the placement test

It does place every page once and tie each family cell to its toctree. `pages` covers
`STUDIES`, `placed` covers every captioned entry, and the union is checked (`:4476-4478`), so both
an unplaced study and a stray entry are reported. Rule 4 compares every grid row's cell with the
caption of its own page. The eight parametrised mutations each edit a copy and assert that the
targeted rule number appears; I checked each by reading the edit, and my five extra mutations
above were caught too. Another test already catches a deleted grid row
(`test_every_registered_study_has_a_row_and_every_row_a_study`). Gaps are listed under minors.

## Question 3: family assignments (spot-check of 20+)

Placed sensibly and as the plan table lists: `survival-ctmle`, `survival-dr-tmle` and `hazard-mtp`
under survival (rule 2 before 4 and 5); `learned-regimen-ltmle` under learned rules (rule 3 before
6); `clustered-cross-fitted-longitudinal-tmle` and the `few-cluster-*` pages under clustered data;
`refuter-calibration-continuous-survival` under sensitivity; `isotonic-binding` (a survival-curve
projection) under fitting options by rule 1; `dose-response-npcausal` and `hazard-msm` as expected;
`projection-methods` under learned rules; `c-tmle-candidate-sequences`, `dr-tmle-foldwise`,
`calibration-slope-warning`, `separable-effects`, `parametric-gformula` and
`structural-nested-mean` as expected. The exceptions are in M1 and m1 to m2.

## Question 4: the grid script and CSS

Working (see the browser check). The script has no sort or filter, so there is nothing there to
break; its column-dependent reads were `cells[0]` for the row label and the popover label, and both
now use `methodIndex`. `rowSlug` takes the first internal `.html` link in the row, and the family
cell is plain text, so row ids are unchanged. See m4 and m5 for the silent fallback and the
JavaScript dependency of the bold rule.

## Question 5: build, links and anchors

The build passes with `-W`. The new link `../../development/method-benchmarking.md#adding-a-method-row`
resolves (the heading exists and the build raised no reference warning). Row ids, which outside
links might target as `#study-<slug>`, are unchanged because they come from the study link.

## Question 6: does a new study need only its own lines?

Yes. A new study adds one record, one toctree line at its alphabetical place, one grid row at its
alphabetical place inside its family, and one matrix link. Nothing is generated in registry order
any longer; the off-grid list in `index.md` is a generated block that `navigation.py` refills. Two
branches adding studies to the same family collide only when their names are neighbours.

## Blockers

None.

## Majors

### M1. The placement rule in `method-benchmarking.md` contradicts the placement it ships with

Step 8 (`docs/development/method-benchmarking.md:726-743`) says "Choose it by the first rule that
applies", and the plan says this is "the rule this table follows". It does not produce these
placements:

- `repeated-outcome-ipsi` ("Repeated-outcome longitudinal IPSI", an incremental propensity score
  intervention) is under "Longitudinal TMLE, SDR and baselines". Rule 5 ("a policy, incremental or
  dose-response intervention") comes before rule 6, so the rule sends it to the policies family.
  The other longitudinal IPSI pages are already there (`longitudinal-incremental-interventions`,
  `-dropout`), so the same estimator is now split across two families.
- `stochastic-categorical-longitudinal-tmle` ("Ordinary known stochastic categorical longitudinal
  TMLE") is under longitudinal, while `stochastic-point-treatment-regimes` is under policies. A
  stochastic regime is a policy under rule 5, which also comes before rule 6.
- `point-treatment-msm-projection`, `stratified-msm-identity` (point-treatment) and
  `ordinary-longitudinal-msm-projection`, `cross-fitted-longitudinal-msm-projection` (longitudinal)
  are MSM projections. Rule 3 sends "a ... projection ... target" to learned rules, which is where
  `projection-methods`, `projection-evidence` and `conditional-projection` went.

No test reads the rule (by design), so only the text can carry it, and the text is wrong for these
pages. Fix one way or the other. Either move `repeated-outcome-ipsi` and
`stochastic-categorical-longitudinal-tmle` to policies (each move is two lines: the toctree entry
and the grid cell, with the row moved to its sorted place) and narrow rule 3 to "a projection of a
conditional contrast or of a learned rule". Or state the exceptions in the rule: MSM working-model
projections stay with their treatment type, and repeated-outcome studies stay with longitudinal
TMLE. The first is better for a statistician, who will look for IPSI under incremental
interventions. The plan table caused this, so the plan's part (d) table should be corrected the
same way.

## Minors

- **m1. "Adaptive IPTW and adaptive TMLE" groups two unrelated methods by a shared word.**
  `AdaptiveIPTW` is a Horvitz-Thompson mean with a propensity targeted along $Q_r/g$, the
  `drtmle` adaptive-IPTW idea (`adaptive-iptw.md:1-15`). `AdaptiveTMLEMethod` is adaptive TMLE for
  a trial pooled with external data, with a working-model projection target
  (`adaptive-tmle-trial.md:1-10`). The caption says "and", so it does not misstate either method,
  but the family is not a family. If the plan keeps it, consider "Adaptive IPTW; adaptive TMLE
  with external data", or place adaptive IPTW with the point-treatment estimators.
- **m2. "baselines" in "Longitudinal TMLE, SDR and baselines" is ambiguous.** It means comparison
  estimators (`sequential-baselines`, parametric g-formula, structural nested mean model). A
  statistician can read it as baseline covariates. "and comparison estimators" says what it holds.
- **m3. Missing mutation controls for two rules.** No committed control duplicates a caption
  (rule 2's second half) or reorders whole family blocks (rule 5's caption-order half; the split
  control only covers contiguity). Both are caught when I ran them, so this is coverage, not a bug.
  Adding them as two more parametrised cases is cheap.
- **m4. The script silently falls back to column 0.** `Math.max(headers.indexOf("method in
  cleverly"), 0)` (`docs/_static/custom.js:170`) makes every row label the family caption if the
  header is ever renamed, and no test ties that string to `GRID_COLUMNS`. Return early (or log)
  when the header is missing, or add a one-line test that `GRID_COLUMNS[1]` with backticks removed
  equals the string in `custom.js`.
- **m5. The bold method column now needs JavaScript.** `td:first-child` was pure CSS; the class
  `cleverly-grid-method-cell` exists only after the script runs. Acceptable (the grid's other
  behaviour already needs the script), but `td:nth-child(2)` would keep the style without it and
  still move with the column. Optional.
- **m6. Rule-6 findings cascade after a rule-4 error in the grid.** In `_placement_findings`,
  `previous` resets only when the row's family is in `order` (`:4488-4496`), so one wrong family
  cell also produces a spurious "out of order" finding for the next row (seen with the `DR-tmle`
  and duplicate-caption mutations). The test still fails correctly. Resetting `previous` whenever
  `family != previous[0]` would make the messages point at the real error.
- **m7. The parser sees only backtick-fenced toctrees.** `colon_fence` is enabled
  (`docs/conf.py` MyST config). A `:::{toctree}` block is invisible to `_toctrees`; I added one
  listing `how-to-read` again and the test reported nothing. A study page in such a block would
  still fail rule 3 (it would be unplaced), so the failure direction is safe. A one-line assertion
  that `index.md` contains no `{toctree}` outside a backtick fence would close it.
- **m8. PR body.** The attribution lines sit at the top of the file
  (`pr117-2.md:1-3`); the session rule says to end the description with them. The fast suite
  (`pytest -q -n auto --dist loadgroup`) is unchecked; CLAUDE.md names it the default handoff gate,
  so run it before opening the PR rather than relying on the targeted subsets. The body also
  says, correctly, that the primary sidebar stays flat; the "Studies" list in the secondary sidebar
  is also flat (170 links, no family headings), which could be said in the same sentence.
