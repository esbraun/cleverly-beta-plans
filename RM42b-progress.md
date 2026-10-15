# RM42b progress

## Phase 1: the measurement (2026-10-15)

Code: cleverly-tmle `claude/project-thread-3qebl2` at 0b221d1 (G1 ffefb7b, G2a 756886c, G2b 0b221d1).
No output changes. The record switch `CLEVERLY_SUPPORT_RECORD` records each classification.

Runs:

| source | command | result |
| --- | --- | --- |
| fast suite | `pytest -q -n 2 --dist loadgroup` under the switch | 22,319 passed, 408 skipped, 1 failed. The failure was `test_ctmle_logistic_plugin` artifact hashes: the concurrent study run rewrote `inputs.csv` in the tree. Restored; the test passes. |
| notebooks | `scripts/execute_notebook.py <nb> --check`, all 10 | all ran |
| row cases | `pytest tests/unit/test_support_rows.py` | 224 passed |
| studies | each `tests/canonical/*/regenerate.py`, 2 replicates, no reference, no properties (or `--primary-only`) | 66 of 75 recorded fits. 9 stopped before the subject fit (Docker comparator images, or a missing committed replicate file); the row cases cover them. |

Deviation from plan section 8: `--replicates 1` is refused by every runner (minimum 2), and 17 runners take `--primary-only` instead of `--skip-reference`.

Full tables: `reviews/rm42b/measurement.md`. B4 draft: `reviews/rm42b/b4-draft.md`.

### Headline counts

| quantity | value |
| --- | --- |
| fits recorded (fast suite) | 12,419 calls, 954 distinct keys |
| fast-suite fits labelled experimental | 6,499 calls, 754 keys (tests exercise many unstudied shapes) |
| notebooks with an experimental fit | 9 of 10 (`point-treatment-tmle` is fully supported) |
| studies whose runner key is experimental | 2 (`longitudinal_incremental_dropout`, `npcausal_longitudinal_incremental`: IPSI shapes with no row) |
| unmapped runner configurations | 10 |
| withheld statuses shown by default | `estimated_weight_plugin` 37 calls, `few_cluster_plugin` 84 calls |
| withheld statuses kept withheld (Q1 default) | working mechanism 684, generated design 728, adaptive baseline 41, constant node 40 |
| fits whose interval moves to shown | 121 calls (default), 1,614 (Q1 alternative) |
| band built for an unstudied shape, becomes experimental | 437 calls, 106 keys |
| group-A refusal sites reached by the fast suite | 25 of 25; flagged sites 4 of 5 (`study.py` capability row excluded) |
| B4 entries | 119: 18 experimental, 38 supported with a stated limit, 63 withheld (Q1), 85 flagged |

### Eric's answers (2026-10-15)

| question | answer |
| --- | --- |
| Q1 (card, 17:55) | keep withheld: `working_mechanism_plugin`, `generated_design_plugin`, `adaptive_baseline_plugin`, `constant_node_plugin` stay point-only with their reason |
| Q4 (17:57) | the five flagged sites stay refusals |
| Q6 (17:57) | the flagged red cells are labelled experimental, with the measured number in the reason (F27 as recommended: supported inside C3, refused outside) |
| Q7 (17:57) | notebooks demonstrate working analyses: every notebook fit moves to a supported configuration with point estimates and intervals; an incidental refusal may appear but must not hinder the example |
| B4 | accepted as drafted with the answers above |

G3 starts.
