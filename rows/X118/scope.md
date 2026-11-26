# X118 Point-treatment example notebooks, one notebook per part

One part per notebook, one thread and one PR each ("Own one notebook" in
`docs/development/example-notebooks.md`). Each part reads its review in `reviews/`, applies X108 (e)
(the word-budget decision) before adding main-path text, edits the notebook once, re-executes once
and updates its callback in `tests/unit/tutorial_semantics/`. Parts are independent and can run in
parallel. Re-execution after X108 (a) is still owed by every part that edits code cells.

## Parts

- **(a) `point-treatment-tmle`** (`reviews/ex-point-treatment-tmle.md`, 21 findings). Stored setup,
  sensitivity and odds-bound outputs no longer reproduce (PT-S1); main path 2,123 words and refit
  cells 337 s against the 5-minute rule (PT-S3, PT-S4); it never fits ATT, ATC or arm means though a
  technical page says it does (PT-S7); additions for Go deeper: `diagnostics.influence`,
  `sensitivity.run_all`, save/load and `available_methods` (EC-25, EC-36, EC-37). PT-S6 probe rerun
  is a local-queue job. Also XF-S3 from part (d): call `cross-fitting.ipynb` by its index title
  ("flexible models and shared teams"), not "the grouped-patients example".
- **(b) `randomized-pilot`** (`reviews/ex-randomized-pilot.md`, 11). No sensitivity section
  though robustness value, the omitted-confounding bound and the E-value run (RP-5); "61 of 200"
  probe count is 58 now; ATT, ATC and the risk ratio run supported and are unused (RP-7, needs a
  truth extension in `randomized_pilot_truth()`); the `drtmle` comparison is not pending (X117 (b)
  settles the record); DR-TMLE `corrections` (EC-25); links to conditional-effects and
  treatment-rules (RP-9). Also XF-S3 from part (d): call `cross-fitting.ipynb` by its index title
  ("flexible models and shared teams"), not "the shared-teams example". Survival DR-TMLE (EC-34) belongs here or in X120 (b): the X120 (b) thread
  decides.
- **(c) `twins-causal-inference`** (`reviews/ex-twins-causal-inference.md`, 18). The continuous ATT
  now gets the skew-widened t (TW-S1); E-value prose skips the sqrt(OR) step; unused checks that
  run: balance, calibration and learner plots, `assess().summary()`, `marginal_bounds`, plasmode,
  `planned_refits`; optional ATT by cigarettes per day (experimental). Its data download keeps it
  out of the offline tier, so it needs the guard of TW-P3 (X108 (d)).
- **(d) `cross-fitting`** (`reviews/ex-cross-fitting.md`, 14). Bring to the outline (XF-P1 to P4),
  then the scenario's checks: the influence figure on shared teams (EC-24), a cluster bootstrap
  beside the influence-curve interval and its figure (EC-27, EC-23), the clustered-fit sensitivity
  row.
- **(e) `collaborative-tmle`** (`reviews/ex-collaborative-tmle.md`, 18). The declared point bound
  on the collaborative fit is never run (ECT-U1); the cross-fitted per-arm interval and the
  unpenalized collaborative fit (ECT-U2, U3); balance check (ECT-U5); the learner-search figure
  (EC-22); the default `greedy` strategy (EC-29); a one-simulated-draw sentence (ECT-P1). The
  "grouped-patients example" link text (XF-S3, ECT-S3) uses the index title. The
  survival collaborative risk curve (ECT-P4, EC-33) goes to X120 (b) or X122.
- **(f) `survey-nonresponse`** (`reviews/ex-survey-nonresponse.md`, 13). Overstates when simulated
  confounding refuses (outcome-axis cells run); refutation and E-value sit under Go deeper instead
  of the main path; link the tilt study; show the effective sample size (about 930 of 3,051) that
  the hand-built weight loop hides.
- **(g) `population-impact`** (`reviews/ex-population-impact.md`, 18). Refutation runs on the ATE
  fit though it runs on the gain fit directly (EPI-S1/S2); the direct effect has no sensitivity
  check; figures and weight checks (EPI-U3, U4); ATC (EC-43); main path 2,574 words.
- **(h) `plots`** (`reviews/ex-plots.md`, 18). Gamma reading quotes 0.090 and 2.2 against stored
  0.088 and 2.337 (PL-S3); exact-curve output drifted (PL-S1/S2); the E-value cell imports a
  private helper (PL-S6; the public figure is X123); coverage of the weights, balance-over-time,
  calibration, learners, bootstrap and repeats figures (PL-M1 to M4, EC-20, EC-21); outline
  decision PL-P1.
## How to work this row

- Source: the documentation review of 2026-11-25, run against cleverly-tmle main `d30703e` (0.2.8),
  one review thread per page group or notebook. The review files sit in the `reviews/` folder named
  below. Each finding has an id, the page and line, the evidence and a proposed fix.
- Re-check every finding against current main before editing: code has moved since `d30703e`, and a
  reviewer's "guess" is not a finding until it is confirmed.
- One PR per part unless the part says otherwise. Plan, review, implement, review, then merge on
  green CI (guide/process.md). Docs-only parts need no study.
- Follow cleverly-tmle `CLAUDE.md` "Documentation writing" and the documentation procedure:
  `python -m tests.prose`, judge each finding, `--update` the ledger, `nox -s docs`, and the reader
  review for a rewritten data-scientist page. Borrow refusal, interval, label and study facts from
  their owner pages by link (writing-for-readers.md, "Facts a reader page borrows").
- Describe methods generally, keep TMLE first, and write no "alpha" or "beta".
- A finding that turns out to need a code change goes to X124 (a message, docstring or record that
  misstates the code) or X123 (an option or call the public API does not reach), not into a docs PR.

## Findings X108 discharges

X108 (delivered, see cleverly-tmle `docs/roadmap-delivered.md`) fixed these shared findings; a part of this row does not redo them:
PT-S1 (stored outputs), PL-S1, PL-S2, PL-S3, TW-S1, TW-P3, RP-3 and the matching interval note on the other pages, the install line.
