# Workstream A continuation

- Auditor: Codex, GPT-6 on Windows, 2026-12-19
- Library pin: `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`
- PyPI: clean `cleverly[all]` 0.2.11
- Machine and pilot details: [A.md](A.md). Free physical RAM at inventory was 6.97 GiB across the shared desktop.
- Scope: reconcile runtime checkpoints and prepare a bounded follow-up under [A-1](briefs/A-1.md). No estimates or new study runs in this continuation.

## Coverage

Both installations have the seven-page prefix (47 cells in [source](runs/A/source.jsonl) and [wheel](runs/A/wheel.jsonl)) and inference (8 cells in [source](runs/A-1/source/07.json) and [wheel](runs/A-1/wheel/07.json)). Each has 55 of 641 cells recorded. The completed page entries have no exceptions. Only notebook text receives the runner's automatic comparison, so a completed Markdown entry does not certify narrated output. The earlier signature scan does not count toward execution.

| A-1 index, inclusive | Pages per install | Cells per install | Runtime status at handoff |
| --- | ---: | ---: | --- |
| 0–7 | 8 | 55 | Recorded |
| 8–27 | 20 | 111 | User guide pending |
| 28–37 | 10 | 11 | Technical reference pending |
| 38–39 | 2 | 12 | Workflow and plotting API pending |
| 40–67 | 28 | 452 | Notebooks pending |

## Next batch for the lead

Assign **8 and 66 only** to one runner across both installations. The [bounded batch](briefs/A-1-rules.md) pairs the learned-rules guide (three examples) with the two-decision-rules notebook (12 cells). This reaches the first notebook text comparison without launching an expensive refutation or bootstrap. Both pages are unrecorded on both installs. Successful completion would leave 58 pages and 571 cells per installation. No runner was launched here. Existing runners must be checked before assigning either index because A-1 creates a checkpoint only after the child finishes.

The local untracked `walk.py` was reviewed and left alone. Its default skips refits, its worker rewrite changes examples, and it lacks A-1's checkpoint and rich display checks. Use the existing runner and retain its seed, fixtures, controls and recorded failures. For future batches, pages 20 and 45 request four workers. Keep those separate for a deliberate concurrency check. Page 13 includes the optional torch example. Page 65 needs network access. An unmet prerequisite alone is not a new finding.

## Findings

No new runtime claims or provisional IDs. [A-001 through A-003](A.md#findings) remain in the original report.
