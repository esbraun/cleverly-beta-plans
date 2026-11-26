# X121 Policy, rule and effect-curve example notebooks, one notebook per part

One part per notebook, one thread and one PR each, with X108 (e) applied.

## Parts

- **(a) `interventions`** (`reviews/ex-interventions.md`, 18). The simulated-confounder surface
  skips the outcome axis on a stale claim; refutation covers only the screen with two tests; a
  dropdown cites a private-repo path; an omitted-variable study claim is too broad; the other policy
  types in one dropdown (EC-44). Screen and nudge items can ship now; the raise section (IV-S5 and
  the raise parts of IV-U3 to U6) waits for the Fix-9 PR, which re-executes that section.
- **(b) `treatment-rules`** (`reviews/ex-treatment-rules.md`, 20). Claims and stamp (TR-1 to TR-3,
  TR-16, TR-17); sensitivity and refutation coverage (TR-6 to TR-8, TR-18); learned-rule options
  each shown once with its label (TR-4, TR-9 to TR-12, TR-15, TR-19; the optimal rule value EC-40;
  the other losses EC-41; `fold_evaluation` EC-28); the typed learned-rule contrast (TR-14, TR-5)
  waits for X123. A learned two-node regimen (TR-20) is X122 (f).
- **(c) `conditional-effects`** (`reviews/ex-conditional-effects.md`, 18). No refutation or
  sensitivity section and no study protocol; no projection fit with intervals, heterogeneity test
  or supported headline fit, though each runs in under a second (CE-M1, M2, M5, M7, S1, S4); decision
  checks on `ATE()` and the score (CE-P1 to P3, M8); held-out scoring and learned rules (CE-M3, M4,
  M6); the calibration figure (EC-21); the external-score check (EC-50). Main path 2,145 words.
  Coordinate with X122 (b) so the projection tutorial and this page do not duplicate each other.
- **(d) `dose-response`** (`reviews/ex-dose-response.md`, 15, with probe scripts). The page says the
  npcausal comparison has not reported (it has: three of six paired rows red); the default
  `nodes_per_piece` is 8, not 4; no assess, validate or influence diagnostics though the headline
  pair has an influence-curve Kish of 8 and the page's draw is atypical across seeds (run the seed
  sweep first); a refusal-only section. Influence diagnostic wording joins X95 part (a); contrasts
  between declared dose pairs are a new X95 part; the study-API route is X123.
- **(e) `msm-projections`** (`reviews/ex-msm-projections.md`, 16). No sensitivity bound on the arm
  contrasts (the low-to-medium step is the most fragile); no model checks in "Check the fit"; logit
  link, effect-modifier and over-time projections have no tutorial (the over-time projection needs
  a generator that meets the supported row, EC-45).
- **(f) `trial-with-external-data`** (`reviews/ex-trial-with-external-data.md`, 14, with a probe). Also owns X113's TR-P1 (handed over 2026-11-26): run each trial option (binary outcome, missing outcomes, controls only, `form="pooled"`, `force_arm`, custom `working_basis=`) against the known truth in the notebook's Go deeper, since a guide fence stores no output; the same PR adds one sentence under the Options table of `docs/user-guide/trial-with-external-data.md` linking that Go deeper.
  No protocol step, no `assess()` or diagnostics, no figures, no fit summary, no `force_arm` or
  flexible-learner comparison; the technical entry lacks "Validation issues special to this
  method"; a wrong mechanism claim (the records' offset does not move the pooled gap: 7.179 against
  7.211). Shares the options run with X113 (d).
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
MP-S1 (install line on all 11 pages), the interval sentence pattern (TW-S1, RP-3).
