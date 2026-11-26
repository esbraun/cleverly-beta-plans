# Implementation review of X118 part (c): `twins-causal-inference`

Reviewed: cleverly-tmle `claude/project-thread-15jvvm` at `aba76629` against `origin/main`
(commits `1f96966b`, `b6acc30e`, `aba76629`). Inputs: `plan-c.md` with its remediation,
`plan-c-review.md`, the draft body `/tmp/claude-0/body.md` (as of 12:33), the stored outputs of the
notebook, `docs/development/example-notebooks.md` (EN), `docs/development/writing-for-readers.md`
(WFR), and the library sources named below.

Checks run here (read-only): the TWINS tests (`pytest tests/unit/test_documentation_runtime.py
tests/unit/test_documentation_links.py -k twins`: 14 passed; `-k "static_only or narrated or
companion or reader_measures or own_section"`: 90 passed), `python -m tests.prose --path` on the
notebook (advisory only), `scripts/render_for_reader_review.py` (PASS, 1,983 of 2,000 main-path
words), a cell-by-cell diff of stored outputs against `origin/main`, and the stored cell times.
The execution stamp records `b6acc30e`; no code cell changed between `b6acc30e` and `HEAD`, so the
outputs belong to the committed code (`gated.code_source_sha256` covers code cells, comments
included, so any code-cell edit below needs a new 77-minute execution).

## Findings

### C-I1 (major, needs a code change and re-execution) "refitting checks" includes a check that refits nothing

- **Evidence:** `full-report` prints `refitting checks, run in their own cells: truncation_curve,
  refute, benchmark, simulated_confounding, marginal_bounds`, and `full-report-reading` says "The
  checks that refit the models do not run in this call". The list is the rows with status
  `deferred`, which means "the operation can run after the caller supplies a required choice or
  cost opt-in" (`src/cleverly/assessment.py:168`), not "refits". `truncation_curve` is declared
  `execution="retarget"` (`assessment.py:569-577`), and the page's own `overlap` cell says it
  recomputes the estimate "without refitting the models". The page thus states two contradicting
  facts about one check, and the callback pins the false label
  (`r"refitting checks, run in their own cells: (.+)"`).
- **Fix:** relabel the print, for example `checks run on request, each in its own cell:` (the
  library's own plain word for `deferred` is "on request", `_summary/vocabulary.py:2177`), or split
  by the `execution` column. Reword the reading to "The checks that need a choice of settings or
  extra computation do not run in this call; each has its own cell on this page", update the
  callback regex, and re-execute. A markdown-only fix cannot repair the printed label. If the
  re-execution runs, fold C-I11 into it.

### C-I2 (minor, markdown) The richer-treatment lesson rests on an unshown probe and keeps the fit for the estimate's sake

- **Evidence:** `richer-treatment-heading`: "Before this page was run, a probe on the full data tried
  several candidates, and none brought the slope's interval to 1." The probe lives only in the
  private plans repo (`plan-c.md`, remediation), so the reader has no source for a material claim
  (WFR: evidence for each material claim; EN:274 asks a committed probe for any number from outside
  the page). `richer-treatment-reading` ends "on this evidence it does not change the answer, so the
  page keeps its main fit", which makes the choice of library depend on the estimate, which C-P4
  ruled out. The plan's remediated wording tied the decision to the treatment model: the flag is
  not removed by a richer library. The PR body repeats the estimate framing ("the ATT moves from
  -173.3 to -172.8 g, so the main fit stays").
- **Fix:** in the heading, keep only what the cell shows ("This cell refits with one more flexible
  candidate added: a booster with deeper trees and no extra penalty"), or commit the probe under
  `reviews/notebook-review/probes/twins-birth-weight/` and link it. In the reading, put the reason
  first: "The more flexible candidate does not remove the flag, so the page keeps its main fit. The
  ATT moves from -173.3 g to -172.8 g, well inside either interval." Same order in the PR body.

### C-I3 (minor, markdown) The plasmode description stops short of the C-P1 fix

- **Evidence:** `refute-generated-heading`: "`plasmode` also resamples the pairs and redraws smoking
  from a treatment model fitted once". The blocker C-P1 is resolved (no "fitted outcome law"), but
  its fix also asked to say that the model is a logistic model limited to the fit's probability
  limits, not the page's Super Learner. The plasmode draws `A` "from a logistic model fitted once"
  clipped to the fit's `g` bounds (`docs/technical-reference/validation-methods.md:3150-3156`), here
  0.025 to 0.975. Without that, a reader can take the known smoking pattern to be the page's own
  blend.
- **Fix:** "redraws smoking from a logistic model fitted once to the real smoking records and kept
  between 0.025 and 0.975, not the page's blend, so the smoking pattern is known too".

### C-I4 (minor, markdown) The method-evidence gap sentence misses parts, and the table uses undefined words

- **Evidence:** EN:356 asks one gap sentence for each part of the page that no registered study
  covers. The page also runs the simulated-confounder surface, which has no study page
  (`grep -il "simulated_confounding" docs/technical-reference/method-evidence/*.md` finds none), and
  the gap sentence names only the learners, folds, n, the generated-outcome tests and the dose fit.
  The intro says "Each simulation study below checks one method", but each row then says "another
  law", and "ATE" (first use on the page, render report "First use of each library word") is not
  defined. Both are terms of art for the data-scientist reader (CLAUDE.md "define each technical
  term in plain words where it first appears"). Every row was checked against its study page and is
  accurate (stacked CV-TMLE: bounded continuous ATT, GLM, ten folds, lines 11-19 and 67-68;
  asymmetric Wald: no ATT row; calibration-slope warning: three-fold ATE at n = 2000;
  refuter-calibration-point: ATE, n = 2000, five folds; omitted-variable-bound SE:
  `make_linear_ate(n=1000)`, in-sample, reports the ATT; marginal bound: ATE only, n = 8000;
  E-value: `stratum` and `time_to_event` only).
- **Fix:** add the simulated-confounder surface to the gap sentence. In the intro, say once that
  "another law" means simulated data from a different process than these records, and define ATE
  as the average effect over all pairs, smokers or not.

### C-I5 (minor, markdown) The dose reading gives one reason for the near match, then a non sequitur, and leaves `df` unexplained

- **Evidence:** `dose-reading`: "They need not match exactly, because the 456 smokers with no stated
  amount enter only the binary fit. The binary ATT is therefore an average over the amounts these
  mothers smoked". The two numbers also come from two fits with their own treatment and outcome
  models (a five-level treatment model against a binary one), so the 456 pairs are not the only
  reason. The second sentence does not follow from the near match. It holds by definition: the
  share-weighted average of E[Y(k) - Y(0) | A = k] is E[Y(A) - Y(0) | A > 0], the binary ATT when
  the smoking arm's version is the amount each mother smoked. The printed `df` column has no plain
  meaning anywhere on the page (EN:258: give every printed library word a plain meaning).
  Otherwise the reading is accurate: per-level ATT semantics (`ATT.definition`), the share weights
  are the dose fit's arm counts, the `experimental` label links the owner page (WFR:81), and the
  largest move, 0.024 SE, matches the printed curve.
- **Fix:** "They need not match exactly: the 456 smokers with no stated amount enter only the binary
  fit, and each fit has its own models. By definition, the binary ATT averages the effect over the
  amounts these mothers smoked, so it describes this mix of light and heavy smokers." Add one
  clause for `df`, for example "(df, the degrees of freedom of each row's interval; a small value
  would mean few pairs carry the row)".

### C-I6 (minor, markdown, contributor page) `example-notebooks.md` drops a true fact that C-P11 kept

- **Evidence:** the new sentence reads "The TWINS notebook follows this page too, but it analyzes
  public data rather than a simulated program". C-P11 asked to keep "it is not a program tutorial",
  which the code encodes (`NOT_TUTORIALS`, `tests/unit/tutorial_semantics/__init__.py:94-95`), and
  to move it into the static-only paragraph. "Follows this page too" overstates: as a non-tutorial
  it is outside the fast-tier execution, the 60-second rule and the refit-cell budget. "Simulated
  program" also reads "program" as the page's scenario rather than the harness's tutorial class.
- **Fix:** "The [TWINS notebook](...) analyzes public data, so it has no known answer to compare
  with, and it is not a program tutorial: its data download keeps it out of the offline tiers.
  Its prose follows this page." Or move the clause to the static-only paragraph at EN:29-31.

### C-I7 (minor, markdown) The E-value reading leaves out half of Chinn's assumption and an owner link

- **Evidence:** `evalue-reading` states Chinn's assumption as "a logistic-shaped distribution in each
  group". The odds ratio is the same at every cutoff only when the two logistic distributions also
  share their spread (C-P8's fix text; `src/cleverly/sensitivity/evalue.py:32-37`). The edited first
  paragraph keeps "No simulation study checks the E-value for a continuous outcome" with no link,
  although WFR:85-88 asks the owner page in the same paragraph for a "has not run / no study" fact.
- **Fix:** "if the weights follow logistic-shaped distributions with the same spread in both groups
  (Chinn's assumption)", and link
  [E-value limit coverage](../technical-reference/method-evidence/evalue-limit-coverage.md) in the
  first paragraph.

### C-I8 (minor, PR body) Times and the "byte-identical" claim

- **Evidence:** the stored cell times are `richer-treatment` 61 s, `dose` 97 s, `marginal-bounds`
  344 s, `refute-generated` 1,108 s (was 546 s). The body says the three new fits "each take one to
  a few minutes" and gives no time for `refute-generated`. C-P12 asked the body to state the new
  fits' times. "Every stored output of the cells that existed before is byte-identical ... except
  the new prints" is true for every result, but `setup` now prints numpy 2.5.4 (was 2.5.5). The
  rest of the body checks out: 77 minutes matches the summed cell times (about 4,600 s); the
  callback list matches the code; the docs build succeeded (`/tmp/claude-0/docs.log`, 12:33); the
  14 TWINS tests pass.
- **Fix:** give the four times in seconds, add "the setup line now reads numpy 2.5.4", and apply
  C-I2's order to the richer-fit clause.

### C-I9 (nit, markdown) Marginal-bounds wording

- **Evidence:** "a confounder that changes some mothers' odds of smoking by a factor between 1.3 and
  1.5 could explain the effect away". Gamma caps the odds change of every mother, and the worst
  case uses it across the pairs (`marginal.py:1-12`), so "some" understates what the bound
  assumes. "Doubly robust" is not defined for the reader (render report, first use). The rest is
  accurate: gamma 1 is the bound's own estimate (-173.34, not -173.27); the range first holds 0 at
  1.5 and not at 1.3; the 1.3 interval [-310.42, -28.12] excludes zero; the reason it tips sooner
  (no limit on the link to birth weight) matches note [2]; note [1] reads descriptive and the ATE-only
  study page is linked.
- **Fix:** "a confounder that may change mothers' odds of smoking by up to a factor between 1.3
  and 1.5"; "the bound's own estimate of the ATT, computed another way, close to the fit's".

### C-I10 (nit, callback) Three narrated relations are not pinned

- **Evidence:** the callback has no gate that can pass for the wrong reason: every regex either
  asserts its match or asserts a count (`len(moves_in_se) == 12`, four dose rows, the gamma keys
  raise `KeyError` when missing), and the relations it pins are ones the readings state. Not pinned:
  `full-report-reading`'s "Eight checks ran" and "The five `completed` rows", and
  `marginal-bounds-reading`'s "its interval excludes zero too" at gamma 1.3. Integer words escape
  the narration test.
- **Fix:** assert eight rows in the `full-report` table, five of them `completed`, and the gamma 1.3
  interval's upper limit below zero. Markdown-free; a callback edit needs no re-execution.

### C-I11 (nit, code) The dose cell stores a warning with a local path

- **Evidence:** the stored `dose` output holds `/home/user/cleverly-tmle/src/cleverly/estimators/
  tmle.py:2112: PositivityWarning: 15.6% of units ...`, which publishes a machine path, and the
  page's next re-execution on another machine will print another path. Another notebook stores a
  warning too (`longitudinal-survival.ipynb`), and `stderr` is outside the output comparison, so
  this is cosmetic.
- **Fix:** only if C-I1's re-execution runs: catch the warning in the cell with
  `warnings.catch_warnings(record=True)` and print its message on one line (no global filter, which
  the callback forbids in `setup`). Otherwise leave it.

## Check summaries

1. **Readings against outputs and claims.** Every decimal quoted by the new and changed readings
   matches its own cell's output (the narration tests pass, and I re-read each against
   `nb3.txt`). Verified accurate: `refute-generated-reading` (bias in units of the draws' SD,
   `_readings.py:363-386`; band set at 400 draws, `DEFAULT_BAND_REPLICATES`), `balance-reading`
   (the ATT standardization by the smoking arm's SD and the weights g/(1-g),
   `sensitivity/balance.py:376-379`; 25 of 71 before, 0 after, largest 0.074),
   `model-figures-reading` (the figure plots observed rate against mean predicted probability per bin;
   a logistic slope above 1 means the predictions are too compressed, `plotting/_diagnostics.py:381-386`),
   `overlap-reading`, `marginal-bounds-reading` apart from C-I9, `evalue-reading` apart from C-I7
   (0.780 = exp(0.905 d) as `evalue.py:92`), the dose ATT-per-level semantics, the experimental
   label and its owner link, the share-weighted average apart from C-I5, `where-next` (anchor
   `#conditional-population-effects` resolves). Wrong: C-I1. Gaps: C-I2 to C-I5.
2. **Remediations.** C-P1 applied, with C-I3 left. C-P2 applied (no gradient claim; share-weighted
   average printed). C-P3 applied (`g_bounds=(0.001, 0.999)` with its reason; curve at 0.0005,
   0.001, 0.005; printed df 217 to 1,077, all above 30; moves at most 0.024 SE; the declared rule
   pinned). C-P4 applied in the code, but the reading's wording reverses it (C-I2). C-P5 applied
   (plug-in row dropped; no ATT row; in-sample linear law; gap sentences), C-I4 left. C-P6 applied
   (only rows that ran; the one full `summary()` stays in `att-fit`). C-P7 applied (finer grid,
   gamma 1 note, why it tips sooner). C-P8 applied, with C-I7 left. C-P9 applied (each figure cell
   prints what it plots; the curve figure moved into `overlap`, which prints the curve). C-P10
   applied (pinned lines updated, figure count 9, refusal scan green, `planned_refits` inside
   `refute`, no dummy fallback). C-P11 not applied as written (C-I6). C-P12: the waiver is in the
   body, the times are not (C-I8).
3. **Writing rules.** Paragraphs are at most six sentences; no em dashes; prose test clean; figures
   paired with printed values in the same cell; readings quote only their own section (the
   own-section test passes with `NARRATION_SOURCES` unchanged); no refusal shown. Findings: C-I4
   (undefined "law", "ATE"), C-I5 (`df`), C-I7 (owner link), C-I9 ("doubly robust").
4. **Callback.** Pins relations, not values the next run can move, and no gate passes vacuously.
   It pins the false C-I1 label; C-I10 lists three unpinned relations.
5. **PR body.** True except C-I8's times and numpy line, and C-I2's framing.

Verdict: revise. C-I1 needs one code edit and a new execution; the other fixes are markdown,
callback or body edits that need no execution.
