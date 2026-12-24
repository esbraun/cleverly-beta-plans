Needs another review — X316 pilot handling of the shared extractor. Primary finding 1 is resolved.

0 blockers, 1 major, 0 minors, 0 nits. The major is shared with the pilot review and needs one fix. Static repeat of the remediation table at plans `5b1d48fc64cf`, covering library `b7272489b63`, `37bcfa9f20d`, `d895409fdc6` and the affected callers at the last commit. No Python, tests, fits, draws, simulations or studies were run. No launch or merge approval.

## Verified, no finding

- **Static isolation passes for the reviewed fixtures.** No local estimator or worker is reachable in these tests at this revision. The design test checks the owner before patching its draw and fit functions. The primary autouse fixture disables ambient checkpoints, blocks Parallel, executes the uncheckpointed mapping inline and replaces real draw and fit with failures before individual mocks. The property test constructs reports and records directly without invoking fit_calibration. The pilot fixtures inject sample, fit, extraction and diagnostics into collect. None relies on one job to prevent subprocesses.
- The primary checks configuration, full fitted target set and every scored identity before numerical validation. Zero SE, nonfinite estimate, collapsed interval or nonfinite initial level on replicate 1 produce one invalid_result at row check with the original seed. Rows for 0 and 2 survive. A thrown fitting error keeps its classifier. The mixed bad SE and later withheld inference fixture still stops on the structural error.
- Under the property collector, InvalidInterval is recordable through FloatingPointError. The calibration key supplies all positive cells and their declared controls to the ledger. The synthetic G17 test checks extraction, recordability and identical gaps at ID 1 for all three controls on each visit. It constructs the failure ledger itself, so worker integration was traced statically only.
- As required by `early-fit.md`, G17.three_arm at n = 2,000 uses 3160501 + 10 for every calibration ID. Both the draw and its ledger use sample_seed. The four-word derivation is pinned for IDs 0–5 and 4799. Root 3160503 is absent from the Wave A stages. The replacement differs from resampling (+4), smoke (+9) and all other current design roots. Recheck the full roster at declaration.

## Finding

1. **Major** — `tests/studies/curve_levels_pilot.py:145–146,182–184` and `tests/unit/test_curve_levels_pilot.py:92–95` (same issue as the X316 pilot review). A returned zero SE now raises InvalidInterval, which bypasses collect's ValueError handler. The outer replication harness records plain exception text. With one such failure among successes, _vectors then calls json.loads on that text instead of a serialized failed row. Conversely a wrong target still enters the loss ledger through ValueError. Catch curves.InvalidInterval specifically at extraction, propagate structural errors, and use that numerical exception in the injected recovery fixture. Pin a separate fatal structural ValueError. Check preservation of the failed ID, warnings and diagnostics through _invalid and _vectors before closing this finding.

## Remediation for repeat review

| Finding | Library commit | Change and synthetic checks |
| --- | --- | --- |
| 1, shared with pilot finding 1 | `9c06254e86d` | The pilot catches InvalidInterval alone at extraction. Structural errors remain fatal. The mixed fixture checks the failed draw ID, clocks, warnings and diagnostics after decoding the serialized loss. An unexpected plain driver failure stops with its original context. |
| Related pilot diagnostics | `9f69648c777` | Completed fits retain the full diagnostic roster even on extraction loss. A mutation removes those diagnostics and must fail. |

Ruff formatting and lint checked both pilot files. No changes to the primary, properties or seeds. No Python execution, tests, workers, fits or runs. Independent review pending.
