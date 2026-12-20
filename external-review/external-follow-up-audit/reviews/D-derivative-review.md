# Independent review of derivative collaborative TMLE support

Library pin `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. Static review before
execution. Recheck script [derivative_review.py](../probes/D/derivative_review.py)
and [execution and decision rules](../briefs/D-derivative-review.md). No other
follow-up auditor's analysis or output was used.

**Provisional verdict.** I could not refute the evidence gap. The strongest case
is direct `RiskRatio(reference=0.0)` or `OddsRatio(reference=0.0)` on the three-arm
law, arm 1 vs 0. This changes only the target relative to the measured contrast.
A public supported interval citing `C10.multi_arm` there would warrant S1 under
sections 3 and 9. No conclusion about actual coverage or bias follows.
Independent public reproduction is pending.

## What the study actually scored

The study's main scenarios declare only `("ate",)` and filter the law's
truth dictionary accordingly (`tests/studies/canonical_ctmle_derivative.py:109-113,352-356,401-409`).
All six primary results are binary-treatment ATEs
(`tests/canonical/ctmle_derivative/performance-tests.csv:2-7`).
The separate property declaration selects
`return "ate[1.0 vs 0.0]" if self.law.k > 2 else "ate"`
(`tests/studies/ctmle_derivative_properties.py:179-181`). The estimator requests
only ATE, with reference 0 for three arms and simultaneous bands off
(`tests/studies/canonical_ctmle_derivative.py:278-296`). The property runner reads
`estimate = result[cell.estimand]` and uses only this key for both the truth
and the descriptive ordinary TMLE comparison
(`tests/studies/ctmle_derivative_properties.py:390-412`).

| Support row | Property cell | Committed properties.csv line | Scored target | Additional question to test |
| --- | --- | --- | --- | --- |
| C10.in_sample | in_sample | 11 | ATE | arm risks |
| C10.stacked | cross_fitted | 10 | ATE | arm risks |
| C10.multi_arm | multi_arm | 13 | ATE 1 vs 0 | RR, OR and arm risks |
| C10.missing_outcome | missing_outcome | 12 | ATE | arm risks |
| C10.clustered | cluster_robust | 2 | ATE | arm risks |

Each cited row of `tests/canonical/ctmle_derivative/properties.csv` has 2,400
replicates of n = 2,000 and truth 0.10144485967434824. The three-arm cell reports
0.9495833 coverage. The page expressly identifies the 1 vs 0 contrast for both
three-arm cells (`docs/technical-reference/method-evidence/ctmle-derivative.md:127,133`).
The second one, `multi_arm_treatment_correct`, is a bias check on that same
contrast (properties.csv:7). Its existence adds no relative target.

## Refutation attempts

- **Question versus shared fitted arms.** `tests/studies/ctmle_derivative_laws.py:128-142`
  computes truths for other targets. A three-arm ATE request produces two
  contrasts. Neither operation scores the corresponding intervals. For example,
  shifting both risks by the same amount preserves a risk difference while
  changing the risk ratio, odds ratio and each risk. The direct ratio code uses
  log-scale inference (`src/cleverly/inference/influence.py:5508-5550`). Arm 2 vs 0
  is an unscored instance of ATE itself. Do not rely on that instance for S1.
- **Public contract.** `docs/user-guide/reading-output.md:228-262` says a
  simulation checked the kind of interval for the kind of fit and question.
  `docs/user-guide/estimands.md:36-55` distinguishes levels, differences and relative
  effects. The C-TMLE0 construction and its ordinary TMLE inference status
  (`docs/technical-reference/collaborative-tmle.md:490-503`,
  `natural-extension-verdicts.md:62`) can justify sharing an update. They supply
  no empirical check of relative intervals. The study limitations at lines
  241-247 distinguish binary comparator evidence and other Python property
  evidence, and caution about incorrect outcome models. This probe uses the
  correct outcome model and seeks a study covering the requested quantity.
- **Alternate license or refusal.** `docs/technical-reference/evidence.md:155-163`
  separates the per-arm parametric strategy from C-TMLE0. The latter has only
  `ctmle-derivative` in these rows. The refusals in `scope-and-refusals.md:1199-1203`
  concern other combinations and failures. The hard stops for ATT and ATC
  (`hard-stop-review.md:95`) and the runtime guard for a candidate search
  (`docs/user-guide/run-time-and-memory.md:93`) do not resolve these labels.
  The support fixtures in `tests/studies/support_cases.py:334-372,381,1413-1433`
  build keys. The in-sample fixture expands ATE to include levels, but no
  coverage verdict is evaluated there. The multi-arm fixture uses ATE alone.
- **Earlier findings.** X153-F7 concerned nonconvergence on a sparse arm,
  X182-F2 unresolved cell citations, X182-F5 overly narrow bounds, and
  X182-F13/F14 cluster sizes and counts. This review uses real cells, the
  studied bounds and cluster design, and seeks successful public fits.
  The narrow-bound call is a control. No prior report found of C10 granting
  an unscored relative target.

## Where the mismatch enters

`src/cleverly/_support_rows.py:2552-2597` grants `families=("P1", "P2")`
only to C10.multi_arm among these five rows. P1 collapses levels and differences,
and P2 holds RR and OR (`src/cleverly/_support.py:1902-1909`). Subset matching
(lines 546-551) and kind licensing (3014-3032) admit a P2-only request.
The positive branch says `Row {row.id} covers this configuration.` (3503-3511).
The P1+P2 declaration also adds `derived`
(`src/cleverly/_support_rows.py:177-180,210-212`), relevant to `result.ratio()`
(`src/cleverly/estimators/base.py:1246-1263`, `src/cleverly/inference/results.py:1654`).
A direct ratio example avoids depending on this downstream rule.

A minimal repair for the relative case would remove P2 and the implicit derived
license pending calibration. The means require a distinction within P1 if
target-specific evidence is required. Check the reported interval kind against
the targets actually scored in every licensing cell. Preserve support for
the measured ATEs.

## Runtime disposition

Await the coordinator's worker record before accepting any individual public
example. Read matched support rows, intervals, reasons, limits, warnings and
both control outcomes against the brief.
