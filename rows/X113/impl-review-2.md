# X113 implementation review 2: PR 2, the trial page (parts c and d)

Commit `61df2186d` on `claude/x113-trial` (worktree `/home/user/x113-trial`), against plan rev 2
sections (c) and (d). One file changed: `docs/user-guide/trial-with-external-data.md`, +79 / -25.
Line numbers below are the page at `61df2186d`.

## Verdict: fix then merge

No blocker. Every refusal, default, threshold and check description I could test is right. The
new fence runs. Three majors remain. The reading of the per-group term lists draws a conclusion
that the page's own data contradicts. The page quotes numbers from a hidden test prelude that
the reader cannot reproduce and that no test guards. The library's study result is given
without the one-setting condition it needs. Each fix is a sentence or two.

## How it was checked

- Ran every page fence with the `_TRIAL` prelude (`tests/unit/test_documentation_runtime.py:240`)
  under `/home/user/x113-trial/.venv/bin/python`, `PYTHONPATH=src`. Scripts are in the session
  scratchpad (`run1.py` to `run6.py`) and are not committed.
- `pytest tests/unit/test_documentation_runtime.py -k trial-with-external-data
  tests/unit/test_documentation_links.py`: 15 passed.
  `pytest tests/unit/test_documentation_prose.py`: 25 passed. `python -m tests.prose` gives only
  the two already-accepted rows for this page (`:9`, `:201`). I did not run `nox -s docs` or the
  full fast suite.
- Owner pages read: `technical-reference/inference.md` "Small-sample scale",
  `technical-reference/adaptive-tmle.md` "The dictionary", "Refusals" and the Karim paragraph
  (`:486-492`), `method-evidence/adaptive-tmle-selective.md`, `scope-and-refusals.md` "Adaptive
  TMLE refusals", `user-guide/assessment.md` (influence reading, `:252-268`).
- Code read: `study.py:940-1085` (`TRIAL_ROLE_REFUSALS`, `TrialWithExternalData` signature),
  `estimators/_working_basis.py` (`WorkingBasis.fit`, `minimum_support`, the two
  `supported_columns` calls at `:439-465`), `estimators/atmle.py:2058-2066` (few-treated warning),
  `inference/sparse.py` (Kish count, `variance_rel_sd`, the 0.125 trigger), `methods.py:2514-2519`.

## Claims verified

| claim (line) | result | evidence |
| --- | --- | --- |
| `trial=` defaults to 1 (`:50`) | true | signature `trial: Any = 1` |
| `population=` has no default (`:63`) | true | `TrialATE()` raises `TypeError ... missing 1 required positional argument: 'population'` |
| t interval, `df` column, skew widening, not centred (`:99-104`) | true | summary shows `df 91.6`; CI [1.39, 7.41] about 4.35 is 2.96 below and 3.06 above; `interval_scale == "skew_t"`; trial-alone fit `skew_t`, df 128. Owner prints `250+` above 250, so the column is always there for a continuous outcome |
| yes/no outcome: ordinary interval, no `df` (`:102-103`) | true | binarized `score`: `interval_scale == "identity"`, no `df` column in the summary |
| few-external-treated warning, `max(20, 1%)` (`:109-112`) | true | `atmle.py:2062-2066`, `0 < n_external_treated <= max(20, int(0.01 * n_external))`, `PositivityWarning`; owner `adaptive-tmle.md:352-354` |
| first group keeps `1` and four bias terms, last keeps 16 effect terms (`:122-124`) | true at this commit | fold 0 `('1',)`, `('1', 'risk_hinge4', 'prior_visits', 'age*prior_visits')`; fold 4 has 16 effect columns |
| `A` is the treatment; `A*age`; `age_hinge3` (`:125-128`) | true | bias dictionary `[1, A, phi, A*phi]` (`_working_basis.py:6-13`, `bias_columns`) |
| dictionary: 9-value cut, standardized value, 5 hinges, levels above the smallest, all pairs, `max(10, ceil(sqrt(n)/2))` on two group pairs, linear terms kept (`:189-197`) | true | `CONTINUOUS_LEVELS = 9`; `levels_ = values[1:]`; pairs over every varying covariate; groups `(treated, ~treated)` for the effect and `(external, ~external)` for the bias; `unscreened_` marks the linear terms |
| five roles refused at declaration, each pointing to `PointTreatment` (`:204-206`) | true | each raises `CapabilityError` ending "Fit the trial rows alone with PointTreatment(<role>=...)" |
| `CrossFitting(repeats=2)` refused (`:206-207`) | true | `MethodConfigurationError: No source combines adaptive working-model fits across repeated splits ...` |
| what each of the four checks reports (`:217-222`) | true | `AdaptiveTMLESupport`, `AdaptiveTMLEScoreReport`, `AdaptiveTMLENuisanceReport` (learners and per-fold columns), `AdaptiveTMLECorrections(passes=1, converged=True)` |
| `assess()` = four plus refused rows with reasons; `run_all()` = four plus two refused refits; neither holds `influence()` (`:224-226`) | true | `assess()` 16 rows (4 passed, `truncation_curve`, `refute` and 10 sensitivity rows `unavailable` with reasons); `run_all()` 6 rows, 0 need attention |
| 42 effective rows of 500, `noisy` (`:228-229`) | true at this commit | `kish 41.96`, `variance_rel_sd 0.148` against `SPARSE_INFLUENCE_THRESHOLD = 0.125` |
| Karim (2026) caution; arXiv 2607.02787 (`:91-94`) | true | `adaptive-tmle.md:489-492`; `references.md:1229-1230` |
| selective-enrollment study: flexible close to 95%, main-terms default form too, pooled short, control without verdict (`:94-97`) | true, but missing its condition (M3) | 0.9367 and 0.9371 (Super Learner); K6 0.9358 (cv) and 0.8650 (pooled), "a reporting row" |

## Blockers

None.

## Majors

### M1. The reading of the term lists is contradicted by the page's own data (`:122-125`)

"A short effect list beside a longer bias list **means** the effect varies little across patients
while the external rows differ in several ways." The prelude's truth has a constant effect (5 for
everyone) and an external difference of one form, `3 + 2 * prior_visits`, the same in both arms.
Yet fold 4 keeps 16 effect terms, and folds 1 to 3 keep 18 to 26 bias terms, many of them `A*...`
terms for an arm difference that does not exist. Other seeds show the same: `random_state=2`
gives effect-list lengths `[1, 1, 1, 1, 19]`, `random_state=3` gives `[16, 1, 1, 1, 1]`. So the
lists swing from group to group and say little about how the effect or the difference really
looks. The page teaches the reader to read heterogeneity off a lasso selection, and on this
data that reading would be wrong in one group in five. The plan had the weaker "is common"; the
implementation hardened it to "means".

Suggested replacement for `:122-125` up to "In the names":

> The lists differ because each group selects its own terms, and the choice can swing a lot
> between groups: on data where the effect is the same for everyone, one group in five may still
> keep a dozen or more effect terms. Read the lists to see what the fit used, not as a test of
> whether the effect varies or of how the external rows differ.

### M2. Numbers quoted from data the reader cannot see, with nothing guarding them (`:122-124`, `:228-229`)

"On this page's data the first group keeps only the constant `1` ... and the last keeps 16
effect terms" and "On this page's data it finds 42 effective rows of 500 and flags `noisy`".
The page's data is `pd.read_csv("pooled_rows.csv")`, a file the reader does not have; the numbers
come from the test prelude `_TRIAL`, which no reader sees. A Markdown guide stores no output (the
plan says so itself in (d)3), and no test checks these values, so the house rule of evidence for
each material claim ("a test, a stored output, or a stated condition") is not met. They depend on
lasso selection and a kurtosis estimate that sits close to its trigger (0.148 against 0.125), so
a library update can move them silently. The `noisy` statement carries the paragraph's advice,
so it matters most.

Suggested fix, either of:

- Drop the numbers and keep the reading general. For `:228-230`: "On a small trial it can flag
  `noisy` while `run_all()` reports nothing that needs attention, so run it yourself and read a
  `noisy` interval with caution." For `:122-124`, M1's replacement already needs no numbers.
- Or keep one number and say where it comes from ("on the simulated table the page's tests use"),
  with a narration check added to the doc runtime test. That is more work for little gain.

### M3. The library's study result is stated without its condition (`:94-97`)

"In this library's selective-enrollment study, flexible learners covered close to 95%, and so did
main-terms learners in the default form, while the faster pooled form fell short." The study is
one simulated design, at 3,200 pooled rows, for the effect averaged over all rows
(`psi`, "the trial effect over the pooled covariate distribution"), with 2,400 replications. The
page's example fits `population="trial"` with main-terms learners on 500 rows. Without the
condition a reader can take the sentence as "main-terms learners are fine in the default form",
which is the opposite of the advice two sentences earlier. R7 says a condition a claim needs stays
in the sentence. The plan's own reason for keeping "report a fit with flexible learners" is that
"the library's reading covers one law", and the page never says so.

Suggested replacement for `:94-97`:

> In this library's
> [selective-enrollment study](../technical-reference/method-evidence/adaptive-tmle-selective.md),
> one simulated design with 3,200 rows, flexible learners covered close to 95%. Main-terms
> learners did too in the default form, but the faster pooled form fell short, and the study
> records the main-terms runs as a side measurement rather than a test. One design cannot clear
> main-terms learners in general, so keep the flexible fit for the result you report.

## Minors

1. **Refusal paragraph has no owner link of its own (`:201-208`).** The five roles and repeated
   splits are borrowed refusal facts; the link to scope and refusals is in the next paragraph
   (`:213`). `writing-for-readers.md` "Facts a reader page borrows" asks for the link in the same
   paragraph. Move it: end `:208` with "[Scope and
   refusals](../technical-reference/scope-and-refusals.md#adaptive-tmle-refusals) lists each
   refusal with its message." and end `:213` at "the same thing." The ledger reason for `:201`
   names the next paragraph and would then need a refresh.
2. **Refused roles: API names and plain words are uneven (`:204-207`).** Only `strata=` gets its
   argument name; "an intermediate variable held fixed" and "repeated splits" are undefined for
   this reader. Suggested: "When you declare the design, it refuses sampling weights (`weights=`),
   clusters (`cluster=`), effects within subgroups (`strata=`), a direct effect with a middle-step
   variable held fixed (`intermediate=`) and rows with an unrecorded treatment
   (`treatment_missingness=`). Each refusal points to the trial-alone `PointTreatment` fit, which
   takes them. The method also refuses rerunning the five-group split with fresh groups and
   combining the fits (`CrossFitting(repeats=...)` above 1)."
3. **"subgroups" (departure 2).** Sound in substance: `strata=` defines stratum-specific effects
   such as `ate[S=1]` (`study.py:561-566`), and the refusal reason is that "a stratum effect would
   need its own working-model projection". But "refuses ... subgroups" alone reads as if subgroup
   columns themselves were banned, and the conditional-effects page calls the same thing "groups
   (`strata=`)" and "Effects within groups". Write "effects within subgroups (`strata=`)", as in
   minor 2.
4. **The `noisy` sentence overstates and borrows without a link (`:226-230`).** "flags the estimate
   `noisy` when the standard error is itself too uncertain for the interval to hold its level"
   asserts a miss; the code says the interval "can miss its level", the trigger 0.125 is a
   disclosed post-reading choice (`inference/sparse.py:33-36`), and the predicted coverage loss on
   this fit is 0.001. "the number of equally weighted rows that would give the same spread" is
   borrowed from `assessment.md:262`, which this page does not link. The "though ..., so read the
   interval with caution" clause also attaches the caution to the wrong half. Suggested: "It counts
   the effective rows, how many equal contributions would give the same spread, and flags the
   estimate `noisy` when the standard error is itself uncertain enough that the interval may miss
   its 95% level ([checking a fit](assessment.md) explains the columns)." Then M2's sentence.
5. **Departure 1 (dropping "fit flexible learners" for a `noisy` flag) is sound.** The trigger is
   `sqrt((kurtosis - 1) / n)` of the influence values, which more rows shrink and learner choice
   does not target. A run with random forests for the outcome and treatment on the page's data
   still flags `noisy`, with fewer effective rows (Kish 35.5, relative SD 0.162, against 42.0 and
   0.148 for the linear fit). Keep it dropped. No replacement advice is needed beyond caution.
6. **Undefined or library words on the main path.** "the ordinary interval" (`:102`): say "the
   usual symmetric interval". "without a pass or fail" (`:97`): library verdict vocabulary,
   handled in M3's text. "the fit's final adjustment step solved its equations" (`:219`): the
   assessment guide calls it "the correction step"; use one word for one meaning: "whether the
   correction step solved its equations". "the effect and the bias" (`:114`) is the first use of
   "bias" for the external difference on the main path: "for the effect and for the external
   difference (the bias)". "flexible learners" (`:90`) is now the lead advice and is never
   illustrated: "flexible learners, such as gradient boosting or the default library".
7. **Options row, `missingness_learner` (`:182`).** "fits who has a recorded outcome" reads as if
   `ModelSpec` itself fits. It sets the learner, and without it the slow default library runs
   (`methods.py:2517-2519`), which matters because the page's `fast` spec omits it. Suggested:
   "`ModelSpec(missingness_learner=...)` sets the learner that predicts who has a recorded outcome;
   without it the slow default library runs."
8. **Source comment (`:50`).** "trial rows hold the value trial= (default 1), external rows any
   other" is hard to parse. Suggested: `# 1 on trial rows (set another value with trial=), any other value on external rows`.
9. **Warning link wording (`:111-112`).** "as [refusals](...) on the technical page states" points
   a warning at a heading called refusals and reads awkwardly. Suggested: "...from few patients
   ([the technical page](../technical-reference/adaptive-tmle.md#refusals) lists this warning with
   the refusals)."
10. **Long sentences (R9, advisory).** `:91-94` (about 37 words), `:109-112` (about 45) and
    `:192-195` (about 45). Split `:192-195`: "The fit drops a bent-line, on/off or product column
    that is nonzero on fewer than `max(10, ceil(sqrt(n)/2))` rows in either of the two sets it
    compares, treated and control or external and trial. Here `n` is the number of rows the terms
    are selected on."
11. **"It always keeps the standardized values" (`:195`).** True of the support screen only; an
    exactly collinear column is still dropped afterwards (`independent_columns`), and the bias
    dictionary also keeps the arm and arm-by-linear columns. The link covers the rest. Suggested:
    "The screen always keeps the standardized values."
12. **Reflow (`:63-66`).** Lines 64 to 66 run to about 113 characters after the edit; rewrap the
    paragraph.

## Plan items (PR 2)

| item | done | note |
| --- | --- | --- |
| (c)1 TR-S1 dictionary | yes | linear terms kept, link to "The dictionary"; minor 10, 11 |
| (c)2 TR-S2 refusals | yes | link changed to the anchor; "groups" became "subgroups" (minor 3); link sits in the next paragraph (minor 1) |
| (c)3 TR-S3 Karim and study | yes | no numbers on the page, as planned; condition missing (M3) |
| (c)4 TR-S4 df and skew-t | yes | verified |
| (c)5 TR-S5 four items | yes | verified; minors 7, 8, 9 |
| (c)6 TR-S6 checks, assess, run_all, influence | yes, minus the flexible-learners clause | departure 1 is sound (minor 5); M2, minor 4 |
| (d)1 TR-U1 fence and reading | yes | fence runs; reading overclaims (M1) |
| (d)2 TR-U2 | no edit, as planned | |
| (d)3 TR-P1 | handed to X121 (f) | `rows/X121/scope.md:33` carries the handover line |
