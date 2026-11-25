# X109 PR A reader review: answer key and claim ledger

Page: `docs/user-guide/capabilities.md` (rewrite). Reader: data scientist. Reader view:
`render_for_reader_review.py` output, cells `L<n>`.

## Quiz (adapted for a reference page, plan rev 2) and answers

- Q1 What is this page for, and when would you open it? A: to find which kind of analysis answers
  your question and which guide page to read; open it before choosing a design and quantity (L1).
- Q2 Which page do you read to estimate the difference in 90-day risk of an event between treating
  everyone and no one? A: time-to-event outcomes (survival.md), "One treatment at the start and a
  time to an event"; ask for `RegimeContrast` with `horizons=` on a `TimeToEvent` design (row
  "What is the risk of the event by each check time...").
- Q3 Name a question the package does not answer and what tracks it. A: natural/interventional
  mediation (roadmap X5); direct Riesz learning (R1, R2); graph identification, front-door, IV,
  transport (no roadmap item, out of scope) ("What is not implemented").
- Q4 Where do you find whether a fit reports an interval? A: the guide page and the linked
  technical section of the row (L1 second paragraph); refusals via `error.refusal` and the scope
  page ("Why a request can be refused").
- Q5 What would you change to fit with your own learners? A: the row "How do I use my own scikit-learn models?" in
  "Choosing how to fit": `outcome_learner=`, `treatment_learner=` and other `ModelSpec` settings,
  methods and learners "Learner choices".
- Q6 What should you not conclude from the page? A: that a listed analysis always gives an interval
  or a `supported` label (L1); that a similarly named estimand is a workaround for a refusal
  ("Why a request can be refused").
- Q7 A pricing team wants the purchase rate at each discount from 0% to 30%, with one band that
  covers the whole range. What do they fit, and how? A: `DoseResponseTMLE` from
  `cleverly.estimators`, called directly, because the study interface does not offer it yet (row
  "How does the average outcome change across a range of doses?"); its guide section is estimands
  "A curve over a continuous dose".

## Claim ledger (old page at 49d57a71 → fate)

| old claim | fate |
| --- | --- |
| matrix is the authoritative inventory | kept (L1) |
| families list: point and longitudinal TMLE, SDR, contrasts, MTP, incremental, MSM, conditional effects, CDE, C-TMLE, DR-TMLE, cross-fitting, IC inference, sensitivity, diagnostics | kept, expanded to one map row per matrix family (41) |
| IPSI is the longitudinal incremental estimator | kept (row "odds changed at every time", `IPSIMethod`) |
| categorical incremental: one odds factor per level, point and IPSI node | simplified (row "three or more levels": `Incremental` with one factor per level); detail at estimands.md "Incremental propensity-score interventions" |
| study covers T35 (point) and G43 (over time); other such fits experimental | moved to linked pages: point-treatment-tmle.md:3064, longitudinal-tmle.md:3255 (via the theory links), estimands.md and longitudinal.md |
| AdaptiveIPTW reads mechanisms + reduced regression, no outcome regression | moved to linked page: methods-learners.md "Method presets" and adaptive-iptw.md |
| AdaptiveIPTW: point always; interval only with known mechanism; status estimated_mechanism_plugin | moved to linked page: methods-learners.md (same text), adaptive-iptw.md "When an interval is reported" |
| AdaptiveIPTW evidence label Python property evidence, comparator pending; supported/experimental rule | moved to linked page: adaptive-iptw.md:342, method-evidence/adaptive-iptw.md |
| trial: own design, TrialATE, one method AdaptiveTMLEMethod | kept (trial row) |
| trial: two-valued treatment, difference scale; interval within selected working model; all experimental; 17-setting study; second study; refusals | moved to linked page: trial-with-external-data.md, method-evidence/adaptive-tmle-trial.md, adaptive-tmle.md |
| longitudinal estimator table (reads / interval for LTMLE, SDR, IPSI, SeqGComp, SeqIPW, SNMM, ParametricGFormula) | moved to linked pages: longitudinal.md "Report the sequential baselines", "Estimate structural blips", "Simulate the parametric g-formula"; tech pages sequential-baselines.md, structural-dynamic-effects.md, parametric-gformula.md |
| baselines refuse n_folds > 1 and msm=; parametric g-formula same, accepts fixed/rule continuous dose | moved to linked page: sequential-baselines.md#refusals, parametric-gformula.md:314-315; the g-formula row keeps "a plan that fixes a continuous dose" |
| SNMM reports blips and static contrasts; refusals; comparator-backed vs EconML DynamicDML; G42 supported | moved to linked page: longitudinal.md:742, structural-dynamic-effects.md; map row keeps "effect of each treatment time" and adds engine-only |
| refusal codes table and `error.refusal` | kept unchanged |
| unimplemented: graph identification, front door, IV, mediation, transport, direct Riesz | kept, made precise: natural and interventional mediation X5, with controlled direct and separable effects shipping; Riesz R1/R2 and the `riesz_tmle` row; others no roadmap item |
| EP: ConditionalContrast without interval; sets LearnedRule(loss="ep") rule; nothing else | simplified: EP row says no interval; not-implemented says the EP learner fits no target other than a conditional effect and a learned rule |
| roadmap states evidence for a release claim | dropped: contributor content, word budget; the roadmap page states it |
| extending the package | kept unchanged |

New claims (beyond the old page), each with its check: the 41 rows' API names (exports checked by
script at implementation), `DoseResponseTMLE` and `StructuralNestedMean` engine-only (X123 (b), (c)
scope), C-TMLE risk curve reports point estimates only (survival.md "Let the data choose"),
continuous time takes the default method only (`study.py` `_continuous_methods`), trial row's
"only method" (`_trial_methods`), learned-rule contrasts exported (`__init__.py`), riesz row
(`study.py:6475-6485`, `6502-6555`, `6653-6664`).

One-row tables (trial, variable importance): kept as tables with the map's three columns so the
reader scans one shape and the tie test reads every map row from a table.

## Rounds

- Accuracy 1 (`accuracy-review-1.md`): fix then pass; all fixed (commit 772711de).
- Persona 1: quiz Q5 unsupported (no learners row), many blocking vocabulary flags; fixed by glosses,
  a learners row, the contributor section in a dropdown.
- Persona 2: Q1-Q7 correct; blocking flags on a garbled overlap sentence, the learned-cap row,
  basis/EP, the two longitudinal designs, the DR-TMLE and IPTW rows, Riesz; fixed.
- Persona 3: Q1-Q7 correct, opening gave the answer; 3 blocking flags (g-formula row grammar, the
  survival row did not say Static plans and risk difference, the evidence row gave no outcome for more
  times); all three fixed after the round. Per the guide, three rounds is the stop: the open state is
  reported to Eric in the PR body (no blocking flag left unaddressed; the fixes were not re-read by a
  fourth persona).
- Accuracy 2 (`accuracy-review-2.md`): fix then pass; majors (prose ledger, causal-conditions
  sentence) and minors fixed in 772711de.
- Retained tells: two one-row tables (trial, variable importance) keep the map's three columns so
  the tie test reads every row from a table; "a scientific boundary rather than a missing feature"
  keeps the contrast because it is the point.
