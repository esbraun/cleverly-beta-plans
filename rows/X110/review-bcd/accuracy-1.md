# X110 (b)(c)(d) accuracy review, round 1

Reviewed: cleverly-tmle `bbf705bb6` (branch `claude/project-thread-p970c8`) against main
`eb46f0800`, in a scratch worktree `/tmp/claude-0/acc-bcd/wt` (removed after the review; recreate with `git worktree add` at `bbf705bb6` to rerun). Python
runs used `PYTHONPATH=/tmp/claude-0/acc-bcd/wt/src /home/user/cleverly-tmle/.venv/bin/python`.
Scratch scripts: `/tmp/claude-0/acc-bcd/scripts/`. The answer key and claim ledger are in
`key.md` beside this file.

**Verdict: fix then merge.** The split, the fence wiring, the inbound links, the roadmap edits and
almost every moved claim check out. One rendering bug hides most of `sensitivity.md` in the built
site, one new gloss on the omitted-variable bound is false, and one refutation sentence promises
behaviour that a default call does not have.

Counts: **1 blocker, 2 majors, 12 minors, 6 nits.**

Checks that passed, run at `bbf705bb6`:

- `pytest tests/unit/test_documentation_links.py tests/unit/test_documentation_prose.py
  tests/unit/test_documentation_capability_map.py`: 5486 passed (16.9 s).
- `pytest tests/unit/test_documentation_runtime.py -k "user-guide and (assessment or sensitivity
  or refutation)"`: 4 passed.
- `scripts/render_for_reader_review.py` on each page: gated measures pass. Main path:
  results-assessment 1,964, assessment 1,837, sensitivity 1,261, refutation 1,832 of 2,000.
- Every inbound anchor still resolves to a heading: `grep -rn "results-assessment.md#" docs`
  gives `reading-a-summary` (17), `read-the-support-label` (3), `persistence-and-replayability`
  (3), `confidence-intervals-the-bootstrap-and-bands` (2), `clusters` (1), all headings of page 1.
- Every named owner subsection exists as a heading: "The ambiguous default estimand"
  (`validation-methods.md:745`), "Verdicts and evidence" (`:3800`), "Generated point outcomes"
  (`:3258`), "Negative controls" (`:3685`), plus the linked h3 anchors.

## Findings

### 1. Blocker: the Details dropdown on `sensitivity.md` never closes, so the built page hides everything after it

Page: `sensitivity.md:68-74`.

Quoted text:

```text
:::{dropdown} Details

The plug-in estimate of that term, $\nu^2$, has a bias of order $1/n$, ...
of the limits is the influence variance of the uncorrected curve, because the subtraction does not
change the curve. :::
```

What is wrong. A MyST colon fence closes only on a line that holds the `:::` alone. Here the
closing `:::` sits at the end of a prose line, so the fence runs to the end of the file. In the
built site the collapsed dropdown holds the refusal paragraph, the benchmark example, and every
later section: E-value, marginal bounds, the planted confounder, and all of Go deeper. A reader
sees the page end after the plug-in example. No test catches it: the fences run (the runtime test
extracts code blocks by regex), `nox -s docs -W` raises no warning for headings inside a dropdown,
and the reader-review script ends a dropdown at the next heading, so its reader view and its word
count (216 dropdown words) do not show the problem either.

Evidence.

```text
$ python - <<'EOF'   # markdown-it with the colon_fence plugin, as MyST uses
toks = MarkdownIt("commonmark").use(colon_fence_plugin).parse(open("docs/user-guide/sensitivity.md").read())
[(t.map, t.info) for t in toks if t.type == "colon_fence"]
EOF
[67, 343] {dropdown} Details       # lines 68 to 344: the rest of the file
```

A one-page Sphinx build with `myst_parser` and `sphinx_design` (`/tmp/claude-0/acc-bcd/sph`)
puts "E-value" and "Other fits" inside the page's only `<details>` element, and builds with no
warning beyond the cross-references the isolated build cannot resolve.

Replacement: end the paragraph at "change the curve." and put the fence on its own line.

```text
of the limits is the influence variance of the uncorrected curve, because the subtraction does not
change the curve.

:::
```

Rerun the reader-review render afterwards; the dropdown should then measure about 75 words.

### 2. Major: the plain gloss of the doubly robust $\nu^2$ estimator is false

Page: `sensitivity.md:31-33`.

Quoted text: "The default estimator of it is doubly robust: it stays on target in large samples if
either the outcome model or the treatment model is right, and its one-sided limits hold for any
treatment learner."

What is wrong. $\nu^2$ is the second moment of the Riesz representer, a function of the treatment
mechanism alone; no outcome model enters it. "Doubly robust" here means the estimator is
insensitive to errors in the fitted treatment model at first order (Neyman orthogonal), not that
either of two models may be wrong. The owner says the opposite of the gloss: the estimate "needs a
consistent assignment model. On a wrong model, the doubly robust estimate of $\nu^2$ falls below
$\nu_0^2$ ... The bounds then read too narrow, and the robustness value reads too large." A reader
told that a right outcome model suffices would trust bounds that are too narrow.

Evidence. `docs/technical-reference/validation-methods.md:852-856` (needs a consistent assignment
model; too narrow on a wrong one); `:1405-1406` ("The doubly robust $\nu^2$ is insensitive to the
fitted mechanism at first order"); `:1337` (the DR curve $w(2m(O,\alpha) - \alpha^2 - \nu^2)$
reads only $\alpha$). The old page (old:944-945) said only "The default is doubly robust, and its
one-sided limits hold for any treatment learner."

Replacement:

```text
The default estimator of it is doubly robust in a narrow sense: small errors in the fitted
treatment model move it only slightly, so its one-sided limits hold for any treatment learner. It
still needs a treatment model that is right in large samples; a wrong one makes the bounds too
narrow ([omitted-variable bounds](../technical-reference/validation-methods.md#omitted-variable-bounds-robustness-value-benchmark-and-contours)).
```

### 3. Major: a default `refute()` on a level does not "still run" the other tests; it raises

Page: `refutation.md:75-80`.

Quoted text: "The call refuses `placebo` and the negative control below for such an estimate before
any refit, and the other tests still run: `random_common_cause` and `subset` keep their
descriptive readings for these targets."

What is wrong. With the default `tests`, the whole call raises `CapabilityError` before any refit;
nothing runs until the caller drops `placebo`. "The other tests still run" is true only of a
combined report (which defers the row) or of a call that names the other tests. A reader who runs
`refute()` on a `NaturalCourseMean` or `CounterfactualMean(treatment=1)` fit as the page describes
gets an error.

Evidence. `/tmp/claude-0/acc-bcd/scripts/chk1.py` (2.5 s):

```text
nc default refute raised CapabilityError diagnostic 'refute' is deferred: the placebo refutation
and refutation test(s) ['placebo'] require a fixed no-effect value on the reported scale, but
NaturalCourseMean has none. ... Drop these
nc rcc/subset ran [('random_common_cause', None), ('subset', None)]
```

`refute()` docstring, `src/cleverly/validation/refute.py:5809-5812` (`CapabilityError` "If
`refute_refusal` refuses the request. Each such refusal precedes every refit"); owner request
table rule 3, `validation-methods.md:3888`.

Replacement (keeps "the others keep their descriptive readings", which
`tests/unit/test_assessment_contract.py:2247` pins to this page):

```text
The placebo needs a known no-effect value: 0 for a difference, 1 for a ratio. A level, such as the
mean outcome of one arm or the natural course (`NaturalCourseMean`), has none. On such an estimate
a call that includes `placebo` or the negative control below raises before any refit and names the
tests to drop. `tests=("random_common_cause", "subset")` runs the other two, and they keep their
descriptive readings for these targets. In a combined report the row defers on `tests` instead
([refutation operations](../technical-reference/validation-methods.md#refutation-operations)).
```

### 4. Minor: `assessment.md` never names the "worst-case bounds" row the battery prints

Page: `assessment.md:78-80`.

Quoted text: "... and `marginal_bounds()`, which fits extra regressions on the fit's folds without
refitting the estimator."

What is wrong. The battery prints this row as "worst-case bounds" (`src/cleverly/_summary/
vocabulary.py:2164`, `"marginal_bounds": "worst-case bounds"`; the plan's `caps.py` output line 61:
`worst-case bounds  not run by default because it refits the models`). No user-guide page uses the
words (`grep -rn "worst-case" docs/user-guide`: nothing), so a reader cannot map the printed `Not
run` row to the call. The page's Q7 depends on it (see `key.md`).

Replacement: "... and `marginal_bounds()` (the "worst-case bounds" row), which fits extra
regressions on the fit's folds without refitting the estimator."

### 5. Minor: "defers on a fit that reports several" overstates the default-estimand rule

Page: `assessment.md:112-113`.

Quoted text: "A check that answers for one estimate defers on a fit that reports several, and its
next step names `estimand`".

What is wrong. A fit that reports a bare `ate` beside other estimates settles the default and runs
the check. Only a fit with no bare `ate` and two or more eligible estimates defers.

Evidence. `validation-methods.md:747-750` ("A fit that reports a bare `ate` settles the `"ate"`
default") and the table at `:772-778` (first row: "the fit reports a bare `ate` | runs the
operation").

Replacement: "A check that answers for one estimate defers on a fit that reports no bare `ate` and
two or more estimates it could read, such as a fit with three arms, and its next step names
`estimand`".

### 6. Minor: the confidence-limit E-value is described as moving the limit "nearer to no effect"

Page: `sensitivity.md:102-104`.

Quoted text: "... to explain the effect away, and how strongly to move the interval limit nearer to
no effect there."

What is wrong. The second E-value is the strength that moves the confidence limit nearest the null
to the null, not "nearer". "There" has no referent.

Evidence. `validation-methods.md:2461-2463`, `:2474-2475` (the curve "at the confidence limit
nearest the null").

Replacement: "... to explain the effect away, and a second value for the interval: how strong it
would need to be to move the interval limit nearest no effect all the way to no effect."

### 7. Minor: the plug-in refusal "when a cap on extreme weights binds" drops the near-bound case

Page: `sensitivity.md:76`.

Quoted text: "The bound withholds its limits when a cap on extreme weights binds, ..."

What is wrong. `truncation_active` also fires when no cell is clipped but a fitted logit lies within
three standard errors of a bound. A reader whose cap clips nothing would expect limits.

Evidence. `validation-methods.md:1514`; old page :985-986.

Replacement: "The bound withholds its limits when a cap on extreme weights binds or nearly binds,
when its bias correction is unstable, or when the corrected term is not positive."

### 8. Minor: the planted-confounder construction omits the yes/no outcome

Page: `sensitivity.md:147-150`.

Quoted text: "On a yes/no treatment of strength `k`, it switches the treatment of the share `k` of
rows with the highest hidden values, and on a continuous outcome it subtracts the outcome strength
times the hidden value".

What is wrong. The treatment half is right (`validation-methods.md:1623-1624`: flip when
$U \ge \Phi^{-1}(1-k_A)$). A yes/no outcome uses the same tail switch (old :1106; owner `:1625`),
and the page then reads every outcome axis as a subtraction. A `q_bounds` fit uses the logit law,
which the "Other fits" table covers.

Replacement: "..., and it subtracts the outcome strength times the hidden value from a continuous
outcome, or switches a yes/no outcome in the same tail."

### 9. Minor: the ATT/ATC three-channel reading is lost and no owner states it

Page: `sensitivity.md:333` ("Other fits", ATT row).

Quoted text: "the treated or untreated group changes with the switched treatments. Read
`surface.conditioning_arm` and each cell's `target_population_fraction`; the battery warns when the
group keeps under half its share".

What is wrong. Old :1251-1254 said a cell on an ATT or ATC surface moves through three channels
(confounding, misclassification, change of the conditioning group), that an association near zero
rules out only the confounding channel, and that `summary()` prints that guard. The ledger has no
owner for it: `grep -n -i "channel\|rules out" docs/technical-reference/validation-methods.md`
finds nothing in the stress-surface section. The page's binary reading rule (`:178-181`) points the
other way (a near-anchor association can mean misclassification), so the ATT exception matters.

Replacement, appended to the ATT row's third cell: "A cell moves through confounding,
misclassification and the change of group; an association near zero rules out only the first, as
`summary()` notes." Or route the sentence to X115 for the owner and link it.

### 10. Minor: the longitudinal row of "Other fits" understates the surface's scope

Page: `sensitivity.md:343`.

Quoted text: "`LTMLE`, `SDR`, `SequentialGComputation`, `SequentialIPW` or `ParametricGFormula` on
an uncensored end-of-study panel with no covariate measured after the first node".

What is wrong. The owner also covers a survival or competing-risk outcome with the treatment held
from baseline, censored or not (`validation-methods.md:1646-1649`), and `longitudinal.md:1066`
says so. The old page had the same narrow wording, so this is not a regression, but the row now
reads as the full scope in a table.

Replacement: "... on a panel with no covariate measured after the first node: an uncensored
end-of-study outcome, or a survival outcome with the treatment held from baseline
([survival](survival.md#check-sensitivity-to-a-missing-confounder))".

### 11. Minor: the future-treatment control's condition is cut to its timing

Page: `refutation.md:170-171`.

Quoted text: "The code cannot check when the control was measured, so the report states the
condition."

What is wrong. The owner's condition has three parts: the control is measured before the later
treatment, has no effect on it, and gets no feedback from it (`validation-methods.md:3727-3728`).
R7 keeps a needed condition in the sentence.

Replacement: "The reading holds only when the control was measured before that treatment and
neither affects it nor responds to it; the code cannot check this, so the report states the
condition."

### 12. Minor: the twins notebook sends readers to two pages for "each check" and skips the sensitivity page

Page: `docs/examples/twins-causal-inference.ipynb` (the closing markdown cell).

Quoted text: "[Check a fitted result](../user-guide/assessment.md) and [Try to break the
result](../user-guide/refutation.md) describe each check of this page".

What is wrong. The notebook runs `omitted_confounding`, `benchmark`, `robustness_value`,
`contour`, `evalue` and `simulated_confounding` (`grep -o "sensitivity\.[a-z_]*"`), which
`sensitivity.md` describes. Watch the notebook budget (1,974 of 2,000 at main, plan review nit 20).

Replacement: "[Check a fitted result](../user-guide/assessment.md), [sensitivity
analysis](../user-guide/sensitivity.md) and [try to break the result](../user-guide/refutation.md)
describe each check of this page".

### 13. Minor: "row" is undefined on page 1 after the label table became prose

Page: `results-assessment.md:206-208`.

Quoted text: "A configuration that no row covers also reads `experimental`. Where a row, a status,
or a condition makes the estimate experimental ..."

What is wrong. The old table defined a "support row" (old :262); the new sentences at `:200-203`
speak of studies, so "row" reaches the reader undefined (R3). The same word recurs at `:336` and
`:340`.

Replacement for `:200-201`: "A `supported` label means that the package holds a row for this
kind of fit, backed by a simulation study that passed; the label names the study and states its
limits."

### 14. Minor: the Edgeworth term is glossed as "a skewness correction"

Page: `assessment.md:157-158`.

Quoted text: "the coverage loss of the Wald interval that a skewness correction (the Edgeworth
term) predicts".

What is wrong. The term reads both the skewness and the excess kurtosis
(`src/cleverly/inference/sparse.py:20-23`, $q_2(z)$ has a $\kappa_e$ term and a $\hat\gamma^2$
term).

Replacement: "... that a correction for skewness and heavy tails (the Edgeworth term) predicts".

### 15. Nit: an unseeded fit has no seed to reuse

Page: `refutation.md:59-61`: "Without `random_state`, the call uses the fit's own seed and records
it". An unseeded fit draws a seed (`refute.py:5776-5779`). Replacement: "Without `random_state`,
the call uses the fit's seed, or draws one for an unseeded fit, and records it ...".

### 16. Nit: "a fit over time always draws a whole treatment history"

Page: `refutation.md:49-50`. True for panels (`refute.py:6132`, `:1211-1230`), but a
continuous-time survival fit permutes or draws its one baseline treatment and refuses `"markov"`
(`refute.py:5701-5702`). Replacement: "a panel over time always draws a whole treatment history
(`"markov"`)".

### 17. Nit: `random_common_cause` "never a pass or fail" will go stale

Page: `refutation.md:53`. The owner says descriptive "until a registered study adds a row"
(`validation-methods.md:3837`). Replacement: "and no fit gets a pass or fail for it today".

### 18. Nit: the roadmap-delivered row names an unnumbered pull request

Page: `docs/roadmap-delivered.md:10`: "Parts (b) to (d) landed in the pull request after #780".
The other rows name their commit or pull request. Fill in the number when the pull request opens.
The rest of the roadmap edit follows the format: the index row and section are removed, X111's
dependency cell reads "none", and the row links commit `eb46f080`, which holds the X110 section.

### 19. Nit: a ledger reason miscounts the paragraphs

Page: `tests/prose-report.md`, row `013147066a87`: "the status contract linked two paragraphs
above". The link is at `assessment.md:105`, three paragraphs above the sentence at `:129-130`.
Replacement: "the status contract linked at the top of this section holds the rules".

### 20. Nit: two small layout points

`refutation.md:181-182` has two blank lines before "Use bootstrap measurement error". And
`results-assessment.md:426` opens "Persistence and replayability" with "saves and loads the same
way", whose referent is now the earlier "Save and load a result" section; say "the same way as a
result".

## Dropdowns and main path

The only dropdown on the four pages is the `sensitivity.md` Details block. Its intended content
(the plug-in bias order, the second-order correction, the smooth-mechanism condition and the
standard-error source) is formula and condition, which R7 allows, and the main path keeps the
consequence in plain words (`:76-78`). Once finding 1 is fixed, no main-path explanation sits in a
dropdown. Part (d) sits first under page 1's "Go deeper", as the plan review decided.

## Claim ledger result

Every scientific claim of the old page has a fate in `key.md`. Each moved claim was read in its
owner paragraph. Two claims are lost without an owner: the ATT/ATC three-channel reading
(finding 9) and "the probabilities follow the fitted treatment-level order" (old :1178), an API
detail of a deleted example that I accept as dropped. Two old claims are rightly dropped as untrue:
"Generated outcomes apply only to identified additive contrasts for binary point treatments" (UG-06)
and the stop counts (UG-07). No simplification other than findings 2, 3, 5, 6 and 7 changes a
claim's truth.

## Claims verified against code or owner (not findings)

- Cost classes and flags (`assessment.md:72-87`): `_cost_refusal` `assessment.py:3459-3463`;
  E-value `summarize`/`retarget`/`refit` `:6499-6503`; `marginal_bounds` refit `:5681-5702`.
- `refute()` with one non-`ate` estimate defers in a combined report (`assessment.md:115-116`):
  `validation-methods.md:776-782`.
- Default tests, 20 each, about 60 fits; bands 0.20 / [0.85, 1.15] / [0.88, 0.99]; 400 draws; below
  10 refused (`refutation.md:42-44, 91-97`): `refute.py:5687-5692`; `validation-methods.md:3839-3842`.
  The default run printed three rows, all "no pass or fail", on the page's fit.
- SE ratio and coverage only when the target is constant over the rows; logit link with a nonzero
  effect reads bias only; identity link and the plasmode read all three (`refutation.md:131-140`):
  `validation-methods.md:3282-3304`; class defaults `outcome_processes.py` (Bernoulli and bounded
  `link="logit"`).
- The process table (`refutation.md:120-126`): `refute.py:5737-5751`; cross-fitted continuous
  `TMLE` must declare `q_bounds`, `estimators/tmle.py:4336-4341`.
- Which fits take a generated outcome (`refutation.md:144-154`): verdict rows
  `validation-methods.md:3826-3829`; AIPTW and withheld status bias only `:3381-3385`; held-history
  table `:3622-3627`; survival hazards with covariates bias only `:3663-3665`; plasmode refuses
  weights `:3119-3121`, `:3604`.
- Negative control: survival refuses; pre-treatment floor (`refutation.md:158-164`):
  `refute.py:5717-5728`.
- `bootstrap_stability` keeps folds and seeds, at least 2 draws, refused under `split_plan`:
  `validation-methods.md:3026`, `:3895`; `refute.py:5675-5676`.
- Planted confounder: share `k` of rows with the highest hidden value, `validation-methods.md:1623-1624`;
  seed now matches `plugin_fit` (`random_state=1`).
- Page 1 part (d): the fence runs in 3.0 s and prints `bias +0.0052`, `MC SD 0.1133`, `SE ratio
  1.045`, `coverage 0.940`; `summary(detail="full")` adds `root-n bias +0.089` and `coverage SE
  0.034` (the page's "about 3 points"); `verdict` reads three Monte Carlo and three bias standard
  errors (`simulation.py:601-607`); `n_jobs`, `checkpoint` (`:768-772`); `summarize_replications`
  (`:454-484`).
- `ParameterKey.value` and `.stratum` exist (`chk1.py` prints the key of `ate`: `value=1`,
  `stratum=None`).
- Notebook link edits: four `#sensitivity-analysis` links now point at `sensitivity.md`;
  `plots.ipynb` link text "read and save results"; only finding 12 needs a change.
- `workflow.md:256` now links `assessment.md`, which holds the `include_refits` and `arguments`
  material it describes (plan review finding 16).
