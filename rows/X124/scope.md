# X124 Messages, docstrings and records that misstate the code

Code row of fix-tier e and d nature (a message, docstring, record or capability row that misstates
what the code does). No number moves. Small PRs; land the separable item before X120 (c).

## Items

- Baselines, parametric g-formula, SDR and IPSI docstrings say the bootstrap gives no percentile
  inference (`longitudinal/estimator.py:9951, 10457, 10682`; tr-longitudinal ST2).
- `TMLE` docstring reads as if a GLM-nuisance fit may take `cluster_variance`, while
  `inference.md` says `TMLE` refuses it on every fit (tr-point M2): make code, docstring and page
  agree.
- `LearnedRuleValue` docstring says the stacked report reads experimental until its study
  registers (`study.py:2591`), while `estimands.md` says supported (ug-analysis observations):
  check the label and fix the stale side.
- The identify summary of a separable plan lists methods that refuse it, and its conditions table
  omits the dismissible-component conditions (SE-S2 and the observation in
  `rows/X120/reviews/ex-separable-effects.md`).
- `TrialWithExternalData(weights=...)` raises a bare `TypeError`; give `weights=`, `cluster=`,
  `strata=` a typed refusal with its reason (TR-S2).
- `diagnostics.planned_refits()` on a projection curve or a trial result raises a refusal that
  names `refute` (ug-effects observations).
- `truncation_curve` on the dose fit of `schedules-and-intensity` is advertised but flat
  (`rows/X119/reviews/ex-schedules-and-intensity.md`): a capability row that reads available
  while it measures nothing, or a real defect; diagnose first.
- The adaptive-IPTW gate study keeps `pending_reference="drtmle"` although `adaptive-iptw-pairing`
  ran (TR-EV-04): decide which reading holds, and declare a manifest edit result-neutral in
  `tests/canonical/provenance-revisions.md`.
- `tests/e2e/test_backends_and_api.py:520-548` says it runs the README quickstart as written but
  drives the engine API (getting-started, outside the section).
- Counts that pages hard-code and no test pins: simulated-confounding fit-wide rules
  (`_FIT_WIDE_RULES`, 18) and refuter operations (`_KNOWN_TESTS`, 10). Add tests that tie the owner
  pages to the code, in coordination with X115 (a).
- `ctmle_estimand` on `CTMLE` against `selection_estimand` on the method object: keep or rename,
  then document (tr-point M3).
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
