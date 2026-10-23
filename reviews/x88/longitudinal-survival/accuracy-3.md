# Accuracy review, round 3: longitudinal-survival.ipynb

Reviewed cleverly-tmle branch claude/project-thread-rhauxq, 799c777..33fed3f. Fresh reviewer.
Summary of its report.

No major findings. Key approved with three ledger quote corrections. No estimate moved: numeric
tokens of the stored outputs are identical to round 2; against base b0a533eb the only new tokens are
the per-100 conversions and one-decimal roundings, all correct. All six round-2 findings fixed
correctly. Verified against code: the correction step and `score_equations passed`; the 0.01 floor
capping a weight at 100; the refute `statistic` readings; "or exact theory"; the hazard and
`history_effect` comments; the 20-refit default; the `risk_regimen` naming; the future-treatment and
simulated-confounding descriptions; the shortcut refusal.

Minor findings, all fixed in the next commit:

1. sensitivity-reading: the "because" named only offer confounding; each refit also changes the
   enrollment model.
2. refute-limits: the negative-control refusal is an implementation gap (`refute.py:1322-1330`), not
   impossible in principle.
3. estimate-heading: `pseudo_learner` predicts the chance of the event under the schedule, and needs a
   regression model because its target is a probability rather than a 0/1 outcome
   (`methods.py:1640`).
4. estimate-heading: the correction step removes outcome-model bias when the offer and enrollment
   models are right.
5. refutation-heading: `noise_nodes=True` adds several noise columns (`refute.py:4640-4652`).
6. failure-heading: the shortcut is a Kaplan-Meier curve of readmission with death censored, not
   Kaplan-Meier as such.
7-9. Ledger quotes updated (graph line, floor sentence, sensitivity row).
