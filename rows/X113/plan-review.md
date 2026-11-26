# X113 plan review (rev 1)

Reviewer: independent plan review, 2026-11-26. Code at cleverly-tmle `1e98b68c4` (local branch
`x113-plan`, clean). Runs used the `_CONDITIONAL` and `_TRIAL` preludes with
`LogisticRegression(max_iter=1000)` and `LinearRegression`, `outcome_by_arm=True`,
`random_state=0` (CE) or `Runtime(random_state=1)` (TR). The scripts are in the session
scratchpad and are not committed. The page tests pass at base (`-k "conditional-effects or
trial-with-external-data"`, 20 passed).

## Verdict: revise

No blocker. Section 0 holds up. I reproduced every verdict I checked: CE-S1 to CE-S4, CE-U2,
CE-U4, CE-U5, CE-N1's list of rows, CE-N2, TR-S1, TR-S2, TR-S5, TR-S6, TR-U1 and TR-U2. All four
code items are real misstatements. Ten majors remain, though. Six of them are sentences the plan
would put on a page that are false or overclaim. Four are gaps in scope or checks: the plan body
was not updated after decision 6.1, one code finding is missing, and two code fixes are only
partly specified. Each fix is local, so rev 2 needs no change of scope. Re-review only the
changed items.

## Blockers

None.

## Majors

**M1. The plan body still says "docs only" after decision 6.1 moved four code fixes into PR 1.**
Line 3 says "Docs only. No code, study or prelude change". §2 describes PR 1 as "one page, one
prose-ledger refresh, one runtime test". §3 lists no code checks, and §4.4 says "Nothing in X113
waits on them". Rev 2 should give each code item its fix, its tests and its checks:
- Item 3: `tests/unit/test_curve_assessment.py:83` and `tests/unit/test_projection_refutations.py:392`
  assert `row.refusal == CURVE_REFUTE_REFUSAL`. A refusal resolved per curve, which item 3 needs
  (see M4), breaks both. Add a nonzero witness: a curve on `age` names `cate_projection[age]`,
  and a log-ratio curve names `log_crr_projection[...]`. CLAUDE.md "Scientific changes" asks
  for one.
- Item 1: `tests/unit/test_stratified_targets.py:224` matches "also be adjustment covariates".
  Keep that prefix, or update the test.
- Items 2 and 4 change docstrings. Follow the numpydoc rules in CLAUDE.md (`name : type`; the
  `Examples` section of `EffectCurveResult.plot` must still run). Run
  `pytest tests/unit/test_documentation_api.py`, mypy and `ruff check`.
- PR 1's body and title must say that it changes messages and docstrings in `src/`.

**M2. CE-N1 overclaims: the confounding bound runs only on difference-scale coefficients without
strata.** On a `scale="log_ratio"` fit, `omitted_confounding`, `robustness_value`, `elements`,
`benchmark` and `contour` all raise `CapabilityError` ("a log-ratio coefficient is not linear in
the outcome regression ... X82"; the run's `fit2.assess()` rows 6 to 10). The reference Refusals
table also refuses the bound on a stratified projection (`technical-reference/conditional-effects.md:836`).
`benchmark` refuses a modifier (`:837`), and on the page's fit the only modifier is `age`.
`refute` prints "3 tests, no pass or fail" (run; reference `:704-705`: "every reading prints
`passed = None`"). As written, (a)5 implies the checks run on any projection fit. (a)6's
deletion of "checks of how much hidden confounding would move the coefficients" would leave the
page saying nothing about the refusals on the log-ratio scale and with strata. Fix: in (a)5,
say the checks run on difference-scale coefficients of a fit without `strata=`, and that the
refutation tests report readings without a pass or fail. In (a)6, replace the deleted clause
with "the hidden-confounding checks on the log-ratio scale or with groups". Both carry the
existing owner link.

**M3. Missing code finding: `curve.plot()` hard-codes "experimental" for the band.** The plan
adds `curve.plot(modifier="age")` to the page (b)1. On the page's fit,
`cleverly.plotting.notes(fig)` reads "...No registered study measures its joint coverage, so it
is experimental". `curve.summary()` note [2] on the same curve reads "A registered study
measures its joint coverage in this kind of fit". The source is
`src/cleverly/plotting/_curves.py:2459-2465`, which ignores `band.support`. The summary reads it
(`_summary/vocabulary.py:4691-4699`). The page would therefore show two outputs that disagree,
and CE-N2's sentence ("the supported band is the curve's grid band") would conflict with the
figure. This is the same kind of item as the four in-row fixes. Add it as item 6 under decision
6.1: read `band.support` the way the summary does. Update `tests/unit/test_plotting_curves.py:1760`,
which asserts the hard-coded text, and add a measured-band witness. If the coordinator says no,
the page should at least not point the reader to the plot's band note.

**M4. Item 3's fix needs more than the coefficient name.** `CURVE_REFUTE_REFUSAL` is a module
constant used in the static capability tuple (`assessment.py:478-486`, `:918-925`). On an EP
curve the same row tells the reader to "Run refute on the fit that produced the curve, naming a
coefficient such as 'cate_projection[W1]'" (run `ce7.py`). An EP curve's producing fit has no
such coefficient. The EP curve's own sensitivity rows instead redirect to the `method="tmle"`
projection on `curve.model.basis` (`assessment.py:5955-5965`). The fix should resolve the row
per curve: use `_projection_coefficient(curve)` on a projection curve (`assessment.py:5971`),
and redirect an EP curve to the projection, as its sensitivity rows do.

**M5. Item 1's fix must work on both routes.** `causal_data.py:608` is reached from
`CausalData.from_frame(covariates=...)` (public as `cleverly.data.CausalData`;
`user-guide/data-design.md:254` documents that route), where `covariates=` is correct, and from
`PointTreatment(strata=...)`, where it is wrong. Specify a message that is right on both, for
example "add ['S'] to the adjustment set (`adjustment=` on `PointTreatment`, `covariates=` on
`CausalData`)". "Leave covariates=None" has no `PointTreatment` equivalent either: `adjustment`
defaults to `()`.

**M6. TR-S1's screen sentence is false for the linear terms.** (c)1 says "The screen keeps a
column only if at least `max(10, ceil(sqrt(n)/2))` rows are nonzero in each group". The owner
says "The constant, $A$, the linear terms and their products with $A$ always pass the screen"
(`technical-reference/adaptive-tmle.md:120-123`). The code agrees: `unscreened_` marks the linear
terms (`_working_basis.py:113-128`, and `WorkingDictionary` docstring `:345-350`). The screen also
counts only treated rows for a column that carries `A`. Fix: "...drops a bent-line, on/off or
product column unless...", and keep the link to `#the-dictionary`.

**M7. TR-S4's df and skew sentence holds only for a continuous outcome.** On a binary trial
outcome (the Options row `outcome_family="binomial"`), the summary prints no `df` column and
`interval_scale` is `identity` (run `tr2.py`). The owner gives the skew-widened t only to
`outcome_family == "gaussian"` (`technical-reference/inference.md:98-108`). Fix: "For a
continuous outcome, the interval uses a t distribution...". A second point: "Compare the
trial-alone interval on its width, not on its centre" conflicts with the page's next paragraph
(`:134-135`), which compares the two estimates. The trial-alone fit is also skew-t (run:
`interval_scale == "skew_t"`, df 128). Drop the sentence, or say that neither interval need be
centred on its estimate.

**M8. TR-S5(d) wrongly says no owner page states the warning.** The owner is
`technical-reference/adaptive-tmle.md:352-354` ("A fit with external treated rows at or below
$\max(20, 1\%)$ of the external rows warns that the bias of those rows is learned from few
observations"). Link it (`adaptive-tmle.md#refusals`) instead of citing the code's message.

**M9. TR-S6's "`result.assess()` runs them all" is false for `influence()`.** On the page's
fit, `assess()` has 16 rows (4 checks, `truncation_curve`, `refute`, 10 sensitivity rows) and
`run_all()` has 6. Neither includes `influence()` (run `tr1.py`, `tr3.py`). On the page's own
data, `influence()` also flags the estimate `noisy`: "the variance estimate is itself noisy
(relative SD 0.148 ...), so a Wald interval can miss its level". `run_all()` reports "0 need
attention" for the same fit. Fix: say that `assess()` collects the four checks and the refused
rows, and that `influence()` is called on its own. Consider one clause on what a `noisy` flag
means, since the page's own output shows one. Clarify `corrections()` too: it reports the
trial-membership adjustment passes and whether they met the stopping rule (run: `passes=1,
converged=True`).

**M10. TR-S3 leaves out the library's own contrary reading.** (c)3 says that another paper
found main-terms intervals undercover, and that "this library's study ... reports the main-terms
fit without a pass/fail verdict", and it rules out quoting K6. K6, main-terms nuisances on the
S6 draws, covered 0.936 in the default cross-validated form and 0.865 in the pooled form
(`method-evidence/adaptive-tmle-selective.md:76-77`, `:106-107`). Written as planned, the
paragraph implies that the library's study confirms the caution. In the default form it does
not. A reader page need not quote numbers, but it must not mislead. Say that the library's
default form with main-terms learners covered close to 95% in that study, and that the pooled
form fell short. Keep the advice to report flexible learners, since the outside paper's
condition stands. Link Karim (2026) through its `references.md` entry, if there is one, rather
than `adaptive-tmle.md#studies`.

## Minors

1. **CE-S3 (a)4.** The band is withheld when a fraction *below 100%* has no interval. q = 1
   never has one, yet the band prints (run: `grid=[0.2, ..., 1.0]`, note [2] "over the 4 grid
   points below the whole population"; `natural-extension-verdicts.md:74` "at each grid point
   below 1"). Once the fence passes `grid=`, the prose at `:301` ("10%, 20%, up to 100%")
   describes the default rather than the example. Reword it. The output still reads
   `experimental` (fewer than 200 rows), which the page already explains.
2. **CE-U1 (b)1.** The rug draws every row only up to 20,000 rows per panel
   (`plotting/_curves.py:308-315`). For a `Linear` basis the interval widens with distance from
   where most rows sit (leverage), not with local thinning of the ticks; the prelude's age is
   uniform. Reword to "is widest where few rows sit, at the ends of the range".
3. **CE-U2 (b)2.** Until item 2 lands, the `UserBasis` row should say that the function receives
   a mapping from column name to array (run: `<class 'dict'>`; a docstring-style
   `len(frame)` raises a shape error). Item 2 should also fix the `__post_init__` message
   "takes a callable frame -> (n, p) array" (`bases.py:1500`).
4. **CE-S1 (a)3.** `stratum=` takes the label form, such as `stratum="S=1"`. `stratum=1` raises
   "not a baseline stratum ... its strata are ['W3=0', 'W3=1']" (run). The page's example name
   `cate_projection[W1][S=1]` (`:341`) should read `cate_projection[age][S=1]` to match the
   page's fit.
5. **Paragraph length.** "Check the curve" `:133-143` already has about seven sentences, and
   one is 58 words (`python -m tests.prose`, longest at `:133`). Edits (a)5 and (b)5 add about
   four more, so split the paragraph.
6. **§1(b) fences.** `_headless_matplotlib` is called only for notebooks
   (`test_documentation_runtime.py:945`), not in `_run_document` (`:746-775`). `gain.plot()`
   already runs on this page, so the new line is safe. The stated reason is wrong.
7. **Handover.** The X121 (f) scope line (`rows/X121/scope.md:33`) does not say that X121 adds
   the guide's Go deeper sentence, which (d)3 and open question 2 rely on. Add it.
8. **§0, X116 note.** `adaptive-tmle.md:486-492` describes S6 and Karim; it does not say S6
   ran. Only the study page does. The `:517` "pending" row is still the stale one.
9. **TR-U1 (d)1.** Say that `A` in term names stands for the treatment column (`program` on
   this page).
10. **TR-S2 (c)2.** The sentence restates the owner's row nearly in full. That is acceptable
    because it is one row and the link stays, but keep it to the roles plus "repeated splits",
    and let the owner carry the bootstrap, band and `n_jobs` cases.

## Checked and correct

- CE-S2: `fit.summary()` prints no status line on a supported fit. An experimental fit (pooled,
  `cross_fit=False`) adds a `support` column and note [1]. `curve.summary()` prints `Status:`.
- CE-N2: `fit.summary()` bands note [1] reads experimental. `curve.summary()` note [2] reads
  measured. The owner is reference `:917-922`.
- CE-S1: `repeats=3`, `strata` (6 rows), the in-sample missing treatment, and the in-sample
  bootstrap (`bootstrap_support` supported) read supported. The cross-fitted bootstrap reads
  experimental, and a missing treatment with cross-fitting refuses (X53).
- CE-S4: the continuous-treatment refusal text matches the plan.
- CE-U2: `interactions(...)` gives 4 supported terms. `UserBasis` refuses with `basis_kind=None`
  and fits with `"known"`. `Constant()` gives one supported row.
- CE-U4: the EP `final_learner=GradientBoostingRegressor(max_depth=2, n_estimators=50)` reads
  experimental in 0.16 s. EP with `model=Linear` reads supported. Fixed `size=3` with
  `model=None` reads experimental.
- CE-U5: with `include_retargets=True`, `truncation_curve` reads completed (21 rows). `influence()`
  redirects to `curve.fit.diagnostics.influence()`.
- TR: `df` 91.6 and note [2]; the F40 refusals of all five roles; the `repeats`, `n_folds=2`,
  `n_bootstrap`, `simultaneous` and `n_jobs` refusals; `TrialATE()` raises `TypeError`; the
  per-fold term lists match the plan; the dictionary pairs few-valued covariates (`site*visits`,
  `risk*site`).
- All link targets exist as headings: `#status-and-evidence`, `#targeting-curves`,
  `#assessing-a-projection-fit`, `#refusals`, `estimands.md#a-curve-over-a-continuous-dose`,
  `#learned-treatment-rules`, `results-assessment.md#read-the-support-label`,
  `inference.md#small-sample-scale`, `scope-and-refusals.md#adaptive-tmle-refusals` (H3),
  `adaptive-tmle.md#the-dictionary`, and `#go-deeper` in the notebook. The inbound anchors are
  kept.
- Word counts: 3,238 (CE) and 1,385 (TR, outside the dropdown) reproduce.
