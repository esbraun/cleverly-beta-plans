Merge after fixes — both previous findings resolved for the Wave A property factory.

0 blockers, 0 majors, 0 minors, 0 nits. Static repeat against plan §5.4 and the remediation table at plans `6243c337f074`. Reviewed library `ac0529bf3f5`, `b90cb27b9d1` and the routing in `9556743ea17`. No Python, tests, workers, fits or studies ran. This verdict covers the reviewed changes only. Design review, the final stream audit and execution clearance remain separate.

## Verified, no finding

- **Loss provenance (previous major).** For G17 primary ID 2, the record must name all six bias cells. Calibration ID 1 must name all twelve calibration and displaced cells. The harness writes the complete names and decimal seed, and the property CSV reader preserves seed text. Before shared expansion, `_validate_losses` checks the exact names, distinct group and per-arm ID, paired primary losses and stage-specific seed. The fixtures corrupt both arms with absent, altered and numeric seeds and split groups even when expanded counts survive. Shared reconciliation and reconstruction still check surviving IDs and controls.
- **Diagnosis (previous minor).** A zero middle SE yields three diagnostic positives. These pass `_PropertyFit` because it excludes declared controls. The shared numeric check reads only present columns, so `_PropertyRowCheck` reaches `_row_error`. Both replay and calibration therefore reach the invalid-result branch at row check. The collector skips failed values. Recorded fit exceptions retain the fit branch. The paired diagnosis and structural-error mutations exercise the distinction in memory.
- **Isolation and routing.** The property tests construct reports and records directly, without calling replay, generation or worker entry points. Ambient checkpoints cannot dispatch a fit. G17 at 2,000 uses 3160511 for calibration and excludes 3160503. The pilot uses injected fixtures and the primary fixture forbids workers and live draw and fit calls. The three new study test modules need explicit tier selection. ONCE matches the existing study checks. The documentation map adds all eleven new study paths to the existing longitudinal page and retains its guards. No exemption, narrowed mapping, learner change or threshold change.

## Findings

None.
