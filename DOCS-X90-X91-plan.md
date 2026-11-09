# Docs plan: adaptive TMLE (X90) and survival and competing-risk estimands (X91)

Rev 1.1, 2026-11-09 (rev 1 reviewed by Opus medium: amend, 0 blockers, 4 majors, all adopted; section 7), cloud thread 0yx77v ("Write docs for adaptive TMLE and survival estimands").
Requested by Eric 2026-11-09 22:28Z: user guide content plus the minimum set of new tutorials, each
new tutorial following the pattern of the current ones and owned by its own thread.

Code read at cleverly-tmle main `85039c81`, the X90 branch `claude/project-thread-if3miw`, and the
X91 branch `claude/project-thread-9h4v0k` (part B in progress).

## 1. What is on main and what is not

| part | state | user docs today |
| --- | --- | --- |
| X90 adaptive TMLE, `TrialWithExternalData` + `TrialATE` + `AdaptiveTMLEMethod` | branch only; PR opens after the selective study lands (~16:00Z 11-10) | the X90 branch already carries `docs/user-guide/trial-with-external-data.md`, user-guide edits (capabilities, data-design, estimands, methods-learners, index) and the tutorial `docs/examples/trial-with-external-data.ipynb` |
| X91 A, eliminated competing events (`eliminate=`, `competing_learner=`) | merged #580 | tutorial `longitudinal-survival` uses it (death-as-dropout section); technical reference has it; **the user guide never mentions `eliminate=`** |
| X91 C, simulated confounding on a censored `TimeToEvent` fit | merged #586 | user guide `longitudinal.md` Diagnostics paragraph; **`discharge-to-readmission` still says simulated confounding has no derivation for a time-to-event or censored fit (stale)**; **`docs/development/example-notebooks.md` sensitivity table row for longitudinal fits is stale** |
| X91 D, separable effects (`Separable`, baseline covariates, hazard one-step) | merged #585 | user guide `longitudinal.md` "Separating a treatment's effect on two events"; **no tutorial fits it** |
| X91 B, collaborative TMLE of a risk curve (`SurvivalCTMLE`) | in progress on 9h4v0k; branch documents it in `methods-learners.md` | waits for merge |
| X91 F, drift-corrected survival TMLE (Díaz 2019) | design after B | waits for merge |
| X91 G, continuous-time survival and competing-risk TMLE | not started | waits for merge |

Survival content in the user guide is scattered through `longitudinal.md` (8,900 words): "Survival
outcomes", "Bootstrap for sparse regimens", "Competing risks", "Separating a treatment's effect on
two events", "A baseline treatment and a time-to-event outcome", "A survival curve that never
decreases", plus a paragraph under "Diagnostics". Separable effects appears before `TimeToEvent`
is introduced although its example uses `TimeToEvent`. No other page links to those anchors
(grep of `longitudinal.md#` across docs, src, tests).

## 2. Rule for the minimum tutorial set

A new tutorial is added only for a data situation that no current page covers (a new row of the
examples index). A method that fits a situation an existing page already covers becomes a section
of that page. Content for unmerged parts waits until the part is on main.

| content | situation already covered? | where it goes |
| --- | --- | --- |
| X90 adaptive TMLE | no (a small trial plus outside records) | the X90 tutorial `trial-with-external-data`, already written on the X90 branch, ships in the X90 PR. **No further tutorial.** This thread reviews it (section 5) |
| X91 A eliminated events | yes, `longitudinal-survival` already fits and reads it | nothing new |
| X91 C sensitivity replay | yes, `discharge-to-readmission` is a censored `TimeToEvent` fit | **T2**: add `simulated_confounding()` to that page and remove the stale limit |
| X91 D separable effects | no (one treatment with two parts acting on two competing events) | **T1**: one new tutorial |
| X91 B survival C-TMLE | yes in spirit: `collaborative-tmle` is the "strong predictor of treatment" page | decided when B merges; default a time-to-event section in `collaborative-tmle` |
| X91 F drift-corrected survival TMLE | yes: `discharge-to-readmission` is the point-treatment survival page; DR-TMLE (its point-treatment analogue) is shown in `randomized-pilot` | decided when F merges; default a section in `discharge-to-readmission` |
| X91 G continuous time | open: exact event times with no grid may be a new situation | decided when G merges; default a section in `discharge-to-readmission`, a new page only if the persona of the index would look for it separately |

So the minimum is **one new tutorial now (T1)**, one update now (T2), and no new tutorial for X90
beyond the one its PR carries. B, F and G are re-planned in this file (rev 2+) as each merges.

## 3. User guide (this thread writes it)

### U1: a new page `docs/user-guide/survival.md`, "Time-to-event outcomes"

Move every survival section out of `longitudinal.md` into one page, in the order a data scientist
meets the questions, and add the missing `eliminate=` section. Main path first, theory in Details
dropdowns or links to `technical-reference/longitudinal-tmle.md`.

| section (landmark heading) | source | change |
| --- | --- | --- |
| intro: what a time-to-event analysis reports | new, short | risks by day, contrasts, ratios, RMST; when to use `TimeToEvent` vs `LongitudinalTreatment` |
| One treatment at the start and a time to an event | "A baseline treatment and a time-to-event outcome" | moved first, since it is the simplest design; input rules table kept |
| Read ratios and restricted mean survival time | second half of "Survival outcomes" | moved; table kept |
| Treatments over time with an event outcome | first half of "Survival outcomes" | moved |
| When another event can come first | "Competing risks" intro | moved, rewritten in plain words: cause-specific incidence, other events left as they are |
| Ask what would happen had the other event been prevented | **new** (X91 A) | `eliminate=["death"]` on the design, `competing_learner=`, the two extra conditions in plain words, the support (G48 rows supported, other compositions experimental), what refuses, link to the tech-ref section and the `longitudinal-survival` tutorial |
| Separate a treatment's effect on two events | "Separating a treatment's effect on two events" | moved after `TimeToEvent` is introduced; link to the T1 tutorial once it merges |
| A risk curve that never decreases | same | moved |
| Intervals from refitting the whole estimator | `n_bootstrap=` part of "Survival outcomes" and "Bootstrap for sparse regimens" | moved together |
| Check a time-to-event result | the survival part of the Diagnostics paragraph (X91 C), `evalue` pair rule from `results-assessment.md` | gathered; `results-assessment.md` keeps its own text and links here |

`longitudinal.md` keeps "Repeated outcomes" and gets a two-sentence pointer where "Survival
outcomes" was. `user-guide/index.md` adds `survival` to the toctree after `longitudinal`.

New page with Python fences needs one line in `tests/unit/test_documentation_runtime.py`
`PRELUDES` (`"docs/user-guide/survival.md": ""`), placed directly under the `longitudinal.md`
line so it does not collide with the X90 branch's entry. That file is shared test
infrastructure, so Eric's OK is asked on a decision card before the PR merges; the fallback is to
keep the sections in `longitudinal.md`, reordered, with the new `eliminate=` section.

Checks: every fence runs (`pytest -q tests/unit/test_documentation_runtime.py -k "survival or
longitudinal"`), link test, `python -m tests.prose` and ledger refresh, `nox -s docs`, and the
reader review of `writing-for-readers.md` (new page): mechanical report, answer key and claim
ledger (every claim of the moved sections keeps a fate), persona review, accuracy review.

### U2: the stale sensitivity row goes to the trim thread

The "Trim and differentiate existing tutorials" thread is rewriting the sensitivity and checks rules
of `docs/development/example-notebooks.md` (other pages run only the checks that behave differently
for their fit and link `point-treatment-tmle` for the rest). To avoid two PRs on the same rows, this
thread does not edit that file. It sends the trim thread the facts: `simulated_confounding()` runs on
a censored `TimeToEvent` survival or competing-risk fit whose treatment is held from baseline (X91
C); it refuses eliminated and separable fits; `evalue` refuses a separable regimen; rows are needed
for eliminated, separable and (with X90) adaptive-TMLE fits. `capabilities.md` and `data-design.md`
are left alone, since the X90 branch edits both.

U1 is one cleverly-tmle PR from this thread's branch `claude/project-thread-0yx77v`. If X91 part B
merges first, U1 links its `methods-learners.md` section from `survival.md`; if U1 merges first, the
X91 thread adds that link with B.

## 4. Tutorials (one thread each)

Each tutorial thread owns only its notebook, its callback module
`tests/unit/tutorial_semantics/<module>.py`, any dataset function it adds under
`src/cleverly/datasets/` (its own module), and its row in `docs/examples/index.md` and in the
"Worked examples by method family" table of `docs/development/example-notebooks.md`. Those two
tables are shared: each thread edits only its own row, so merges in any order conflict at most on
adjacent lines. Each follows `docs/development/example-notebooks.md` (outline, callback, convert
steps 3 to 11) and `writing-for-readers.md`, runs the reader review to its pass, and admin-merges
on green CI after an Opus implementation review.

### T1: new tutorial on separable effects (X91 D)

- Stem: `separable-effects` (title per the pattern "<subject>: <method>", for example "A program
  with two parts and two outcomes: separable effects with TMLE"; final wording by the thread).
- Situation for the examples index: one treatment made of two parts, where one part may lower the
  event of interest and the other may change a competing event such as death.
- Failure mode on the main path: reading the total effect on readmission as the treatment's own
  benefit, when part of the drop comes from patients dying first. The page shows the total effect
  on both events, then the separable effect of the readmission part alone, beside the known
  answers of the simulated data.
- Fits: `TimeToEvent` with two causes, `RegimeMean` with arms and a `Separable` split,
  `survival_model="hazard"`, `targeting="one_step"`, explicit learners. Show `first=` and that the
  within-step order is part of the question.
- Conditions in plain words: the two parts can be given apart in principle; each part reaches the
  other event only through the event it acts on; no unmeasured common cause of the two events
  beyond the covariates. Mark which the data can check.
- Sensitivity and refutation: run what the fit supports (check `result.sensitivity.capability(...)`
  and `refute`); simulated confounding refuses separable fits (`separable` stop), so state it once
  as a limit. Cross-link `longitudinal-survival` for the prevented-death question (eliminate) so
  the reader sees the three questions side by side: total, prevented, separable.
- Why a new page and not a section of `longitudinal-survival`: that page's fit has two decisions
  and a covariate after baseline, which a separable fit refuses (`estimator.py` separable guards);
  `discharge-to-readmission` has a single cause.
- Data: a new health-program generator in `src/cleverly/datasets` (its own module) with its own
  exact truth function for the separable risks, plus a unit test that checks that truth against
  `tests/discrete_law_point_survival.PointLaw.separable` or an exact sum. `make_point_survival`
  cannot serve: its truths are static arms only, and its all-cause hazard and cause share both
  read A. The story must make the two parts plausible to give apart.
- Support label: rows G49 cover a held treatment with three levels over three time points and
  saturated cell-mean models. A binary two-part design reads `experimental`. Either design the
  page's law to match G49 (preferred, so the page shows a supported fit) or read the label and
  name the gap in the method-evidence cell.
- What a separable fit supports (check each in code before writing): `evalue` runs on two static
  arms only, so it covers the total effect, not the separable one (F34); `dummy_outcome`,
  `simulated_outcome`, `plasmode` and `simulated_confounding` refuse; `n_bootstrap=`,
  `node_bounds=`, `stopping=`, `iterate="best"`, learned regimens, MSMs, `eliminate=` and later
  covariates refuse; `placebo`, `subset` and `random_common_cause` refutation appear to run, so
  confirm. The separable indirect effect has no row of its own; build it with `result.contrast`.
  Follow the trim thread's rule: run only the checks that behave differently for this fit and link
  `point-treatment-tmle` for the rest; state each refusal once as a limit, never as a lesson.
- Method evidence: the registered study `separable-effects` (G49).

### T2: add the survival sensitivity replay to `discharge-to-readmission` (X91 C)

- Start only after the X90 PR merges: the X90 branch re-executes this notebook and already
  conflicts with main on it. Branch from main after that merge.
- Run `result.sensitivity.simulated_confounding(grid=...)` on the page's `TimeToEvent` fit with an
  explicit small `ConfounderStrengthGrid` (`grid=` has no default), naming the day-90 estimand
  (the `ate_regimen[...]` or a `risk_regimen[...]` key). It is a refit cell, so update
  `REFIT_CELLS` and put assertions in `check_refits`. Read it in plain words: a stress surface, not
  a bound, and the share of replayed rows that came from fitted models.
- Replace the stale sentence in "Checks that do not apply to these fits" (notebook lines near
  1564). Keep the team fit's refusals: simulated confounding refuses it (clustered, censored at end
  of study, `readmitted_30` after the first node), and so does the E-value.
- Re-execute, keep every other number unmoved, update the callback, run the targeted checks. No
  reader review needed (not a whole-page rewrite), but an accuracy check of the new reading.
- `longitudinal-survival` keeps its limit sentence: its fit has two decisions and a covariate after
  baseline, which part C does not cover.

## 5. X90 docs (reviewed here, shipped by the X90 PR)

The X90 thread owns `trial-with-external-data.md` and `trial-with-external-data.ipynb`. This thread
reviews both on the X90 branch against the example-notebook outline and `writing-for-readers.md`
(lead with the answer, plain terms, no alpha or beta wording, every claim matched to merged code
and the registered study page) and sends findings to the X90 thread, which fixes them in its PR.
Known gaps to raise: the tutorial has no refutation or sensitivity text; the outline asks each
refused check to be stated once as a limit, and `example-notebooks.md` needs an adaptive-TMLE
sensitivity row. Position the page as the sequel of `randomized-pilot` (the nearest page: known
chances, DR-TMLE). The branch re-executes 14 existing notebooks and conflicts with main on
`discharge-to-readmission`, `longitudinal-survival`, `examples/index.md` and `docs/README.md`; ask
whether those re-executions are needed (for example a shared fold change) or incidental.

## 6. Order and dependencies

1. Plans PR with this file (rev 1) after an Opus medium review.
2. Briefs for T1 (now) and T2 (starts after the X90 merge) to the coordinator.
3. U1 + U2 PR from this thread; Eric's card for the PRELUDES line.
4. X90 docs review sent to the X90 thread now (branch), re-checked when its PR opens.
5. As B, F, G merge: rev 2+ of this file places each, adds its user-guide section to `survival.md`
   (the X91 thread writes its own sections there, since one thread owns all X91 parts), and briefs
   any tutorial update.

## 7. Review record

Rev 1 review (Opus medium, 2026-11-09): verdict amend. Adopted: T1 data needs its own generator and
truth (finding 1); G49 support key (2); separable support list (3); X90 footprint and T2 ordering (4);
T2 wording (5); moved fences carry their imports (6, checked: fences run); sensitivity rows for
eliminated, separable and adaptive fits, routed to the trim thread (7); Diagnostics keeps a pointer
(8); part B link order (9). Finding 10 (card optional): the card stays but does not gate the PR.
The trim thread suggested placing separable effects in `longitudinal-survival`; the review shows that
page's fit refuses it, so T1 stays a new page.
