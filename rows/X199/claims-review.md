Verdict — needs another review

Blocker 1 · Major 2 · Minor 1 · Nit 0

X199 plan rev 2, audit/x199, fbfcb13694e...885493dc1b7. The test-only follow-up d2ea7d44900 leaves the reviewed prose unchanged. This review covers documentation, claims and support. The separate evidence-impact review determines study neutrality.

## Verified, no finding

* The per-feature test, eligibility by factor with cells formed on completed products, rank on the declared span, training-complement checks and full-sample-only floor agree with structural.py. The two-group example distinguishes nonidentification from low information. Additivity can supply the missing direction. The new text makes no coverage inference from three observations. The ratio is learner-dependent and columnwise. A clean diagnostic cannot establish overlap.
* The primary cell-floor artifacts confirm the six laws, sample sizes, three gated arms, selected floor 5, 72 passes across the two named bands and range 0.934 to 0.960. Product at 500 with in-sample GLM has 2,651/3,000 covered on confirmation, rounding to 0.884, with Bonferroni upper bound 0.9024.
* The structural study evidence page records 61 primary targets and 21 paired comparisons confined to S2, S3, K, C and M, descriptive Markov results and 237 passing gated property cells. The repeated study states no comparator. G42 limits retain that separation. Support keys are unchanged. The four nuisance checks pass. Diff search found only descriptive learner mentions and test setup, no new learner, tracking, exemption or certification. Both pages direct readers to validation.
* The worktree docs-impact check with rows/X199/pr-body.md passed. Both routed pages changed. The sole waiver matches technical-reference/index.md line 48, including both reporting studies. No map or provenance change, compatibility path or interpreter-sensitive numerical gate in this scope.

## Findings

1. **Blocker** — docs/technical-reference/structural-dynamic-effects.md:552–553 misstates the replication counts. Aggregating tests/canonical/snmm_cell_floor/primary/cells_final.csv by band and kept count gives 70 cells at 2,400 and **two** at 10,400. Both are additive, n = 2,000, [5,10), GLM in sample and ten-fold respectively. Both 9,765/10,400 and 9,767/10,400 round to 0.939. Report both extensions. No sibling copy found.
2. **Major** — docs/technical-reference/structural-dynamic-effects.md:299–300 and docs/user-guide/longitudinal-estimators.md:254–255,299–317 contradict the G42 transfer clarified at technical lines 373–374. An otherwise eligible drawn two-fold fit on 600 independent units with 13 splits reads supported, despite neither 13 splits nor 600 units being measured. The technical page also still says repeated fits read experimental. Remove the blanket sentence, describe matching a support row in the guide, and distinguish the measured 11 splits and sample sizes from the odd-count and size ranges covered by theory. See _support_rows.py:6835–6845 and TestARepeatedFitKeysItsSplits.
3. **Major** — src/cleverly/longitudinal/structural.py:198–203 still describes CELL_INFORMATION_FLOOR using a saturated propensity Jacobian, ordinary inverse and minority-count approximation without conditions. With unequal weights the Kish proxy can differ from the score Jacobian. With dependent columns the inverse need not exist. With three varying additive patterns and a deterministic fourth, the fourth contrast can even pass with zero minority rows. Match _cell_measure and the corrected technical page by naming the effective-count proxy and pseudoinverse and limiting the binary simplification to separate group contrasts with effective counts.
4. **Minor** — docs/technical-reference/structural-dynamic-effects.md:557–558 should identify the extended cell-floor pilot for 0.91. Its cells_extended.csv gives minimum 0.9115 at n = 500, GLM [6,12). The primary floor run omitted two-fold arms. The separate few-fold primary gives 0.919722 at n = 500, which rounds to 0.92. Naming the extended pilot preserves the number and makes the source unambiguous.

## Remediation

| Finding | Fixed in | Reason |
| --- | --- | --- |
| 1 | e5ae7332661 | The primary CSV gives 70 cells with 2,400 kept fits and two with 10,400. Both additive GLMs at n = 2,000 in [5,10) round to 0.939. |
| 2 | 6eedadca783 | Both pages now separate the measured 11 splits and size ladder from the theory behind other matching configurations, including 13 splits at 600 rows. |
| 3 | 288e517d16f | The constant now documents the effective-count proxy, its pseudoinverse and the separate binary contrast condition. Python AST comparison found no executable change. |
| 4 | 2c18aabd1a1 | The extended pilot gives 0.9115 for a single two-fold GLM split in [6,12) at 500 rows. The page identifies that pilot. |

CSV aggregation and assertions passed for both primary extensions and the pilot minimum. Ruff check on structural.py and Ruff format --check on all three touched files passed. python -m tests.prose flagged a long paragraph, split in 6eedadca783. python -m tests.prose --update left the ledger unchanged.
The targeted command `python -m pytest -q tests/unit/test_documentation_prose.py tests/unit/test_structural_support.py::TestARepeatedFitKeysItsSplits` passed all 40 tests.
