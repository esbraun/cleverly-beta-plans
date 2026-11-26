# Review of X118 part (d) plan (`cross-fitting`)

Plan reviewed: `rows/X118/plan-d.md` as of 2026-11-26, against cleverly-tmle main `3f6dea23`.
Read: the plan, `reviews/ex-cross-fitting.md`, `scope.md` part (d), EC-23, EC-24 and EC-27 in
`rows/X122/reviews/ex-coverage.md`, and the 2026-11-25 decision. In cleverly-tmle: the
`example-notebooks.md` sections the brief names, the notebook, the callback,
`tests/unit/tutorial_semantics/__init__.py`, `validation-methods.md`, `inference.md` (clusters,
bootstrap), the six method-evidence pages, and the reader-measure gate in
`tests/unit/test_documentation_runtime.py`.

**Verdict: revise, then implement.** I found no blocker. One major finding (D-R1) and a few minor
ones change what the implementer writes, and each fix is small. Once the plan takes them, it can
go to implementation without another review.

## Probes run (2026-11-26, `3f6dea23`, the page's team law and learners)

The probe scripts were scratch files and are deleted. Each takes seconds to rerun from the calls
named below.

- Team bootstrap, `replace(simple, inference=replace(simple.inference, n_bootstrap=200,
  bootstrap_resampling="cluster"))`, run twice. The point estimate is `0.12563271619255534` in
  both runs, exactly `==` the clustered fit's. The standard error is identical too. Bootstrap SE
  0.02815, percentile interval 0.07535 to 0.181459, `bootstrap_support` `experimental`, run time
  6.6 s and 7.4 s. Both runs print the same digits, so `--check` reproduces them. The summary note
  reads "No validation study covers the bootstrap interval of ate for this kind of fit, so cleverly
  marks it experimental." `plotting.bootstrap(result)` and `plotting.influence(result)` both draw.
  `diagnostics.influence()` gives `effective clusters=110.9`.
- Team `robustness_value()`: rv 0.115, rva 0.072. Its `summary()`, and the first fit's (0.419 and
  0.398), mark neither limit as descriptive, and the object carries no `limit_licensed` attribute.
  So the reading cannot borrow a "descriptive" label from the output. The prose must state it.
- Overlap of the first fit: `plotting.overlap` for the out-of-fold fit and for the in-sample fit,
  plus a scikit-learn approximation of the two treatment models (D-R1).
- Main path today: 1,804 of 2,000 words (`render_for_reader_review.py`), as the plan says.

## Answers to the five checks

1. **Coverage.** XF-P1 to P4, EC-24, EC-27/EC-23 and the clustered-fit sensitivity row each have
   an item. XF-S1 is correctly marked done, and XF-U1, U3, U4, U5, U6, P5, S2 and S3 are handled.
   XF-U2's open question (a shuffled offer on the team fit) gets no decision (D-R6). Leaving
   XF-S3's link texts to the other owners is consistent with "Own one notebook"
   (`example-notebooks.md:519-525`): the only edit allowed in another notebook is retargeting a
   link after a heading rename, and these are link-text edits. The handoff route is weak, though
   (D-R5).
2. **Statistics.** It is correct to read the team rv as a bound and the team rva as descriptive.
   The plan's stated reason and one citation need fixing (D-R4). The proposed table row is right
   once D-R4's wording goes in. The bootstrap reading is correct: whole teams are redrawn, each
   drawn copy becomes its own cluster, and every replicate reruns the split, both models and the
   targeting (`inference.md:1131-1133`, `:1146`). The label is experimental because no support row
   lists the `bootstrap` kind for a clustered or cross-fitted point fit (`inference.md:551`,
   `:940-952`). The probe confirms that the two point estimates are equal, so the planned `==`
   assertion holds.
3. **Rule fit.** Making "Try to break the result" the first Go-deeper lesson satisfies the outline
   ("may open 'Go deeper'", `example-notebooks.md:117`, `:133`) and the 2026-11-25 decision. That
   rule sets no condition on `interpret`; the condition applies only to moving the sensitivity
   section. The method-evidence plan mostly meets "How we know the method works" (D-R7 lists the
   gaps). Skipping the calibration figure is acceptable: the slope and its SE are printed,
   `plots.ipynb` owns the figure tour, and the checks rule admits a further output only when it
   changes the reading. The same argument applies to the second overlap figure (D-R1).
4. **Test mechanics.** `n_bootstrap` calls none of `REFIT_CALLS`
   (`tests/unit/tutorial_semantics/__init__.py:224`), so `team-bootstrap` is an ordinary cell. It
   runs in the fast tier at about 7 s, under the 60 s rule. EC-27's line "a slow-tier cell" is
   superseded by the derivation (`example-notebooks.md:38-40`). Moving the refutation lesson
   changes no code order, so `NARRATION_SOURCES` needs no new entry for it. One hazard remains: the
   level-two Go deeper heading sits inside the cell the plan rewrites (D-R2). Two smaller hazards
   are the percent literal 94.5 (D-R3) and the names that refit cells leave bound (D-R8).
5. **Budget.** The estimate is plausible. The association split adds about 20 to 40 net words, the
   one-draw sentence about 30, and the overlap sentence about 25, which gives roughly 1,880 to
   1,900. That is tight. D-R1's fix removes most of the overlap sentence. Measure after the
   main-path edits and before writing the Go-deeper lessons.

## Findings

### D-R1 (major): the in-sample overlap figure does not show the effect the reading attributes to it

Evidence: plan:57-61 (item 3) adds `plotting.overlap` for both fits and the sentence "the
in-sample probabilities sit closer to each patient's actual offer". In the probe, the two figures
are almost indistinguishable. The in-sample extremes are actually less extreme: the smallest
predicted probability is 0.037 in sample against 0.024 out of fold, and the largest is 0.813
against 0.865. The overfit is real but small. A scikit-learn approximation of the same treatment
model gives these numbers:

| | mean probability among offered | mean probability among not offered | ESS ratio, treated / control |
| --- | --- | --- | --- |
| in sample | 0.524 | 0.405 | 0.90 / 0.92 |
| out of fold | 0.511 | 0.417 | 0.83 / 0.90 |

The printed effective sample sizes already carry the point. A reader asked to see "closer to the
actual offer" in two near-identical histograms sees nothing, or sees narrower in-sample tails. This
is the "further output only when it changes the reading" case (`example-notebooks.md:335-341`).

Fix: draw `plotting.overlap(cross_fitted)` only. That is the first overlap figure on the page, and
its printed companions exist. Keep the in-sample comparison in printed numbers. If the reading
needs a number for "closer to each patient's actual offer", print the mean predicted probability of
the arm each patient received, for both fits, in `assessment`, and quote it. Drop the in-sample
figure and its sentence.

### D-R2 (minor): the level-two "Go deeper" heading lives in the `method-evidence` cell

Evidence: `docs/examples/cross-fitting.ipynb:960`. Cell `method-evidence` opens with
`## Go deeper` and then `### How we know the method works`. Plan items 7 and 9 move the refutation
lesson ahead of "How we know the method works" and rewrite `method-evidence`. If the refutation
cells go above that cell as written, they land on the main path, about 220 more words. The gate
(`tests/unit/test_documentation_runtime.py:1344-1378`) would catch it as an over-budget failure,
so it cannot pass silently, but the plan does not say where the heading goes.

Fix: say it in item 7. Move `## Go deeper` into the top of `refutation-heading`, above
`### Try to break the result`, or into a new `go-deeper` markdown cell before it. Leave
`method-evidence` with only its level-three heading and table. Keep exactly one level-two Go
deeper heading after `interpret`.

### D-R3 (minor): "94.5" is not read from the plasmode print by the narration test

Evidence: plan:149-150 says the plasmode reading "quotes 94.5% from its own print, which the
narration test reads directly". It does not. `narration_mismatches`
(`tests/unit/tutorial_semantics/__init__.py:663`) matches a literal at its written precision with
no percent conversion. Only a `DERIVED_DECIMALS` entry applies the `"percent"` derivation (`:808`,
`:824-858`), and that path reads stored outputs, so a refit cell's output works. The current
`UNPRINTED_DECIMALS["94.5"]` reason names the stacked study (`cross_fitting.py:61`), and item 9
removes that quote.

Fix: replace the `UNPRINTED_DECIMALS` entry with
`DERIVED_DECIMALS["plasmode-reading: 94.5"] = ("team-plasmode", "0.9450", "percent")`. Then prune
all four registered-cell coverage assertions in `_assert_unprinted_sources` (`cross_fitting.py:132-141`),
since no quote of 0.5225, 0.945, 0.9475 or 0.84125 remains.

### D-R4 (minor): the reason the team rva is descriptive, and one citation

Evidence: plan:33-37 and item 11 (plan:114-122) give the reason as "no study measures its
coverage". The source says more. Theorem 4's DML result "uses independent rows", and the cluster
sum "use[s] the same row curve, but the registered study does not measure their coverage"
(`validation-methods.md:1376-1377`). So the clustered limit lacks both a theorem and a study. The
first fit's limit has the theorem, under rate conditions, while its study covers correct GLMs only
(`:1371-1374`). Neither summary marks its limit as descriptive (probe). A team reading that says
only "no study" therefore implies, by contrast, that the first fit's 0.398 is study-backed. The
plan also cites "Reference distribution" for bounds on clustered fits. That paragraph
(`validation-methods.md:2763-2767`) belongs to the marginal sensitivity model bounds, not the
omitted-variable bound.

Fix: in the team-sensitivity reading and the new sensitivity-table row, state the reason in plain
words. The theory behind the limit assumes independent patients; on team data the same formula is
summed by team, and neither a proof nor a simulation study covers it, so read the 0.072 as
descriptive. Cite only `validation-methods.md#standard-error-of-the-omitted-variable-bound`. The
point value as a bound needs nothing more: Theorem 2 is a population identity, and the team
treatment model matches the law. Do not quote the first fit's 0.419 in the team reading unless
`NARRATION_SOURCES` names `sensitivity` for it.

### D-R5 (minor): the XF-S3 handoff goes where the other owners will not read it

Evidence: plan:132-136 leaves the link texts in `point-treatment-tmle`, `collaborative-tmle` and
`randomized-pilot` to parts (a), (b) and (e), "noted in `progress.md`". Each part plans from its
own review file and `scope.md`. ECT-S3 (`reviews/ex-collaborative-tmle.md:71-77`) covers part (e).
The point-treatment and randomized-pilot reviews carry no such item, and `progress.md` has only the
row-opened line.

Fix: in the plans PR, add one clause to the part (a) and part (b) lines of `scope.md`, such as
"rename the link text to `cross-fitting.ipynb` to the index title (XF-S3)". Point part (e) at
ECT-S3.

### D-R6 (minor): XF-U2's question about a shuffled offer on the team fit is left open

Evidence: the review asks to "Decide whether the shuffled offer on the team fit is worth a refit
cell" (`reviews/ex-cross-fitting.md`, XF-U2). Items 8 and 11 add the placebo on the boosted fit
and assess plus rv on the team fit, but they record no decision on refuting the team fit.

Fix: record the decision in the plan in one line. Either decline it, for example because the
placebo reads the treatment model and the team treatment model is the boosted fit's simpler twin,
so it would not change the reading, or add it to `team-plasmode`'s `tests` tuple. The second
option costs a few seconds on logistic models.

### D-R7 (minor): gaps in the method-evidence table plan

Evidence: plan:92-100 (item 9) against `example-notebooks.md:354-359`. Four parts are missing:

- The required "section" column is not mentioned.
- The first fit's robustness value has no row or gap sentence. The nearest studies,
  `omitted-variable-bound-standard-error` and `ovb-limit-coverage`, use other laws and in-sample
  GLMs (`validation-methods.md:1246-1262`).
- The bootstrap row reads a bare "no study". The full-refit bootstrap study exists and measured
  only in-sample `LTMLE` with cell-mean nuisances, including one clustered draw
  (`inference.md:935-955`).
- The placebo's nearest calibration cell is `refuter-calibration-point` T3, depth-2 boosting on
  the binary law (`refuter-calibration-point.md:33`). This page's fit differs: it has a continuous
  outcome and a boosted regressor.

Fix: add the section column. Add a row for the first fit's bound that links the nearest study and
says "another law". Make the bootstrap row link the full-refit study with "another estimator
(in-sample longitudinal); none covers a cross-fitted point fit". Make the refutation row name T3
as the nearest placebo cell and what differs. As planned, check every row against its study page
at implementation.

### D-R8 (minor): names that refit cells leave bound

Evidence: the derivation (`tests/unit/tutorial_semantics/__init__.py:443-461`) makes any later cell
that reads a refit-bound name a refit cell. `fold-check` binds `refute`,
`BernoulliAdjustmentOutcome`, `fold_check`, `columns`, `test`, `label` and `value`.
`team-plasmode` binds `team_plasmode`, `plasmode` and `reading`. The new `team-influence`,
`team-bootstrap` and `team-sensitivity` cells come after both. If one of them reads `label`,
`value`, `columns` or `reading` before binding it, the fast tier skips it, and its `check`
assertions raise `KeyError`. Separately, `plotting` is first imported in `repeated-folds`, so the
D-R1 overlap call in `assessment` must import it there.

Fix: use fresh names in the new cells, or bind the name before reading it. Keep the planned run of
`test_the_derived_refit_cells_are_the_reviewed_ones` by name.

### D-R9 (nit): XF-P5 root

Evidence: plan:63-67. The callback evaluates the bound with `rho=1.0` (`cross_fitting.py:333-352`).
`omitted_confounding` takes `*args, **kwargs`, so its default is not visible in the signature.

Fix: pass `rho=1.0` in the `brentq` objective so that the cell and the callback compute one
function. scipy is a core dependency (`pyproject.toml`), so the import is fine.

### D-R10 (nit): XF-U4 comment wording

Evidence: plan:53-56 says "with no learners `CrossFitting()` uses 10 outer folds and a Super
Learner with 5 inner folds". `CrossFitting()` defaults to `n_folds=10, learner_folds=5`. The
Super Learner comes from `ModelSpec()` with no learners (`methods-learners.md:320-324`).

Fix: word the comment so that the folds belong to `CrossFitting()`, and the Super Learner to
leaving the learners out of `ModelSpec`.

## No finding

- XF-P4 numbers and the probe sentence, XF-P1 wording, XF-U1 placebo, XF-U5/EC-27 placement, and
  XF-U6 link.
- The cv-tmle.md sentence, and editing `example-notebooks.md`. It is a file the change needs and
  not one of the shared files (`example-notebooks.md:529-533`).
- The callback relations, apart from D-R3. The team rv window 0.10 to 0.13 holds against 0.115,
  the bootstrap SE ratio 0.94 is inside 25%, and kish 110.9 is below 200.
- The checks list.
