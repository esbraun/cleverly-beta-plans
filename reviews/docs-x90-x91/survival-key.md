# Reader review key: docs/user-guide/survival.md (new page, U1 of DOCS-X90-X91-plan.md)

The page is a user-guide page, not a tutorial, so the quiz is adapted to a guide page.

## Quiz and answers

- Q1. Which questions does this page help you answer? Risk of an event by each time under
  treatment plans compared (differences, ratios, RMST); with a competing event, its incidence; the
  risk had the other event been prevented; separable effects of a two-part treatment. (intro,
  section headings)
- Q2. You have one row per patient with a follow-up day, an event code and a treatment given at
  discharge. Which design and which input rules? `TimeToEvent`, code 0 = censored, declare `grid=`
  at check times, censoring times on grid times or after the last. ("One treatment at the start")
- Q3. Why is a competing-event incidence not the same as a "had death been prevented" risk? The
  incidence leaves death as it is (a treatment that raises deaths can lower readmissions); the
  prevented risk imagines a world without death, needs extra untestable conditions, and on a
  coarse grid depends on the within-step order. ("When another event can come first", its subsection)
- Q4. What must hold for the prevented-death answer, and which can the data not check? No
  unrecorded factor driving both events given history (not checkable); a real chance of staying
  free of the prevented event under each plan; a world where the event could be prevented.
- Q5. Which lines change for your data? column names in `TimeToEvent(...)`, `grid=`, `causes=`,
  the plans in `RegimeContrast`/`RegimeMean`, `horizons=`, learners.
- Q6. What should you not conclude? That an `experimental` label means a validated interval; that
  the simulated-confounding surface is a bound; that an isotonic interval at a moved risk is valid
  where the true curve is flat.
- Q7. What does `first="death"` in `Separable` mean, and why does it matter? Within one time step
  death is counted before relapse; on a coarse grid the order changes the answer, so it is part of
  the question.

## Claim ledger (from longitudinal.md sections moved here)

| source section | fate |
| --- | --- |
| "Survival outcomes" (design, risk sets, ratio/rmst table, rmst units, n_bootstrap, bootstrap label, n=1000 study, <20 clusters) | kept; risk-set sentence simplified ("people still followed and event-free"); rmst unit sentence split for TimeToEvent grid vs wide layout (both true: rmst reads grid times on TimeToEvent per the input-rules row); bootstrap label and study details moved to a Details dropdown; "percentile interval carries the support label of the fit" simplified to "unless a study covers the fit, a note says experimental" |
| "Bootstrap for sparse regimens" | stays in longitudinal.md, promoted to a level-two section with an n_bootstrap lead and the full-refit link |
| "Competing risks" intro (cause-specific recursion, prior competing events out of later risk sets) | simplified: cause incidence with other events left as they are; recursion detail left to the tech-ref link |
| "Separating a treatment's effect on two events" | kept verbatim; example now reuses `two_causes` data; adds a gloss of one-step targeting |
| "A baseline treatment and a time-to-event outcome" | kept; wide-layout paragraph moved to a Details dropdown; node -> time point / grid time wording |
| "A survival curve that never decreases" | kept; "the walk" -> "the targeting steps"; isotonic influence-curve sentence moved to a Details dropdown, the validity condition kept on the main path; studies paragraph moved to a dropdown |
| Diagnostics paragraph on simulated confounding (X91 C) | moved to "Check a time-to-event result"; longitudinal.md keeps the general sentence and links here |
| results-assessment.md E-value pair rule | repeated in the check table; source kept |
| New: eliminate= section | from technical-reference/longitudinal-tmle.md#eliminated-competing-events and scope-and-refusals (refusals: E-value, simulated confounding, generated outcomes, plasmode, SNMM) |

## Round 1 results and fixes (2026-11-09)

Persona round 1: quiz Q1-Q3, Q6, Q7 correct; Q4 incomplete (the "usual conditions" were not listed);
Q5 unanswered (no hint which lines to change). Fixes: the four conditions listed with a link to the
examples index; a paragraph after the first fit says which lines to change, what each learner does,
and to keep `cross_fit=True` on real data; reading of the printed interval; plain glosses for
grid choice, hazard, dose shift, wide-layout columns, dynamic rule, LongPanel, SNMM, targeting,
`arms=`, clusters; which interval to report; how to read the simulated-confounding surface;
"follow these rules" narration removed; repeated isotonic caveat removed.

Accuracy round 1: 2 must-fix, 5 should-fix, 3 nits, all fixed: generated-outcome refutations refuse
eliminated and separable fits (stated); bootstrap study scope (wide layout, one decision per node,
single cause, no weights; TimeToEvent and competing fits print experimental); rmst formula holds for
unit spacing, grid spacing weights stated; learned plans and separable regimens refuse eliminate=;
tech-ref link and risk-set claim restored in the competing section; wide-layout node-count and
end-of-study claims restored; longitudinal.md bootstrap section keeps the label and <20-cluster
claims; "pointwise" restored; G48 scope (in-sample and two-fold) stated.

Ledger additions: input-rules row on zero risk simplified ("nothing to vary, so no interval");
its maximum-likelihood-hazard reason and the `msm=` refusal moved to the linked
technical-reference section "A node with no event". Summary-wording sentence for eliminated fits
dropped (redundant with the printed summary).

## Rounds 2 and 3

Round 2: quiz all answered from the page (Q4/Q5 minor gaps); 7 blocking flags (pseudo_learner purpose,
censoring_learner, TMLE unexpanded, separable effect vs reference, RegimeMean vs RegimeContrast,
`.psi`, "surface" undefined), all fixed; headings renamed to predict content.
Round 3: Q1, Q3, Q6, Q7 correct; Q2, Q4, Q5 partial (event binning direction, censoring off the grid,
what goes in `baseline=`; three of the four general conditions sit behind a link). Fixed after the
round: binning rule and grid advice, `baseline=` = confounders in the code comment, learner hint,
Settings wording. The four general conditions stay on the linked examples-index section (word
budget); the uncheckable one is named on the page. Three rounds without a formal pass: reported to
Eric with the recommendation to merge (guide page, open items are budget trade-offs).
