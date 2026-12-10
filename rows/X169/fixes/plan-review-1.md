# X169 plan review 1 (F1 and F2 remediation plans)

Reviewer: fresh Opus 5.5 medium session, 2026-12-10, against cleverly-tmle `4b50873d`. Recorded by
the row thread from the reviewer's text report (the reviewer had no write access). Verdicts on
Rev 1: F1 revise, F2 revise. Both plans are now Rev 2 with every finding applied.

## Checked and correct

M = 2w + 1 (g1 pool w moves, g2 pool w + 1, `collaborative.py:1149-1152`); pairs per path
1 + M(M+1)/2 exact (`:1300-1311`, `:1371`); solves at most 1 + M(M+1) (one restart per step,
`:1103-1116`); paths = distinct arm levels x horizons x (selection_folds + 1) (`:2296-2311`); the
R0 figure 4,872,480; bootstrap and `repeats` refused (`:1940-1946`).

## Findings and disposition

| # | sev | plan | finding | disposition in Rev 2 |
| --- | --- | --- | --- | --- |
| 1 | major | F1 | Outer folds do not repeat the selection; `n_folds` only cross-fits mechanism fits (`_splits`, `:820-850`). | Problem rewritten; the factor applies to mechanism fits only. Wording in the finding, X140 evidence and R0 record corrected too. |
| 2 | major | F1 | Distinct mechanism fits (the g2 cost) uncounted; cached per (branch, term set), so data-dependent. | Counted as a per-branch range times the outer splits. |
| 3 | major | F1 | `PlanBuilder.search` has no minimum; `PlannedFits.exact` reads rows only; `_plan_hazard_block` gets no builder (`estimator.py:8794`, `drift.py:1892/1928`). | Searches schema extended (pairs, solve and mechanism-fit ranges, printed in `summary()`); `exact` stays about learner fits; builder passed at all three call sites. |
| 4 | major | F1 | Price model mismatched: g2 fit spans every node; builds are O(nTL); "floor" unproven; w 100 extrapolated. | Three priced terms calibrated in isolation, w 100 cell at n 2,000, sampled positions at 32k x 50, labelled an estimate range; p05 after F2. |
| 5 | major | F1 | X138's check fires only on default-library slots and uses `os.cpu_count()`. | Plan names three X138 extensions (non-learner priced term, learner-independent trigger, cores 1) and the best-case wall formula; agreed with the X138 thread before it merges. |
| 6 | major | F1 | Summing `result.selection` double-counts regimens sharing an arm; full product too slow. | Dedupe by (arm level, horizon); pairwise design, about 12 fits, budget stated in the PR. |
| 7 | minor | F1 | M source; mutation controls by hand; calibrate after F2. | All applied (`baseline_names`, committed mutation tests and always-worse table, order). |
| 8 | blocker | F2 | Aliasing tolerance is 1e-11 (`glm.py:54`), not 1e-7; near-tolerance tests sat on one side. | Tests at 1e-10 and 1e-12 and norm ratio 1e6; the band around 1e-11 documented as not guaranteed equal; weight <= 0 rows dropped before `sqrt`. |
| 9 | major | F2 | The pooled 1M line does not apply to the default `hazard_pooling="node"`; 1.3 stacks is about 14 GB at 1M. | Preferred option adopted: the stack is never built; row blocks generated from the baseline and node masks. About 0.4 GB at R0, about 4 GB at 1M. |
| 10 | major | F2 | Guard calibrated on g2 alone; `_retention_guard=True` predicts LTMLE's whole call. | SurvivalCTMLE's own prediction (hazard + g2 vectors + selection state), calibrated and tested on whole fits. |
| 11 | major | F2 | One seed cannot rule out a flipped near-tie; `provenance-revisions.md` is the wrong ledger. | Rerun every replicate's selection old vs new; regenerate if any move differs; else state it in the PR body; no ledger row. |
| 12 | minor | F2 | Skipped-last-block mutation should be committed; blocked equals dense at size 7. | Applied as the nonzero witness. |
| 13 | nit | F2 | Full-set fit cached per branch, not per path. | Wording fixed. |
| 14 | nit | F1 | `max_memory_bytes` refusal is in `__init__` (`:1813`). | Test describes construction. |

## Order

F2 lands before F1 item 2 (calibration depends on the g2 cost). F1 item 1 and the docs land first;
F1 items 2 and 3 wait on X138 part A with the extensions agreed. Speedups stay with X140.
