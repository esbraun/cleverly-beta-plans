# Independent review of derivative collaborative TMLE support

Library pin `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.
Recheck script [derivative_review.py](../probes/D/derivative_review.py)
and [execution and decision rules](../briefs/D-derivative-review.md).
The independent evidence review, design and worker adjudication preceded
comparison with the auditor's packet.

**Verdict.** S1 confirmed under sections 3 and 9 for direct three-arm
`RiskRatio(reference=0.0)` and `OddsRatio(reference=0.0)` on arm **2 vs 0**.
The prespecified arm 1 vs 0 control failed its support expectation. F44
correctly marks that arm experimental, including both derived ratios.
Individual level intervals also exceed the study's target list under the
audit's estimand-specific rule. These are claims about the evidence behind
labels. This check cannot estimate coverage or bias.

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

## Independent runtime adjudication

Plans input `17bcf91ce17d1663dcf62d0f80755703b774a18b`, results
`09b80f3a40b`. The [worker](../runs/wave-derivative-review.txt) used Debian 12,
8 CPUs, 31 GiB reported RAM, Python 3.13.18, cleverly 0.2.11 from source,
NumPy 2.5.4, SciPy 1.18.1, pandas 3.1.1 and scikit-learn 1.9.1. Exit 0,
empty stderr, 33.32 seconds. All 14 [requests](../runs/D-derivative-review/recheck.jsonl)
returned estimates with intervals. No replacement draws or retries. Line numbers
below refer to that JSONL.

**Control inspection.** The measured 1 vs 0 ATE on seed 420613 failed its
positive control on line 1. It returned a finite MOVER interval with
`sparse_arm_plugin` and `experimental`. The mean on line 5 isolates arm 1
as the one with about 65 effective rows, below 160, despite 640 observations.
The floor applies to the minimum over the arms each estimate reads
(`src/cleverly/_inference_status.py:222-229,1635-1653`,
`docs/roadmap.md:2810-2817`). At the studied bounds, every tested estimate
using arm 1 is experimental. Direct and derived 1 vs 0 results agree on RR
1.232448 and OR 1.532187 and their intervals. Both derive from risks
0.563220 and 0.456993. Exclude those examples from the finding. No derived
2 vs 0 comparison was run. The supported 2 vs 0 ATE on line 1 is unscored
and cannot replace the failed positive control or trigger the finding.

The control failure is specific to the arm 1 branch. Both arms of **2 vs 0**
carry ordinary influence-curve status individually and together. The brief
independently specified both direct contrasts and a supported RR or OR as
the trigger. Lines 2 and 3 satisfy it with no warnings or limits and only
the generic learner-rate condition. Both name `C10.multi_arm` and cite
`ctmle-derivative`. At the same seed and bounds (0.025, 0.975) the risks
0.637263 and 0.456993 give the reported ratios to rounding.

| Direct 2 vs 0 target | Estimate | Pointwise 95% interval | Expected | Observed |
| --- | --- | --- | --- | --- |
| RR | 1.394469 | 1.262673–1.540021 | experimental | supported |
| OR | 2.087477 | 1.679215–2.595000 | experimental | supported |

Both negative controls behaved as declared. Narrowing the bounds to (0.1, 0.9)
on line 4 made both RRs experimental on truncation with a positivity warning.
The binary RR on line 7 was experimental with no matching row. The measured
ATE controls on lines 6, 9, 11 and 13 were supported with the expected C10
rows, finite intervals and the correct study citation.

**Levels.** Lines 5, 8, 10, 12 and 14 give ten supported means of eleven.
The counterfactual risks in arms 0 and 2 on the three-arm draw and both
risks for all four binary designs cite the ATE study. The intervals use
`range_logit` except for clustered `identity`. The in-sample coverage note
and equal-cluster limits say nothing about missing target-specific checks.
Only the arm 1 level of the three-arm design carries F44. Keep these P1
examples separate from the stronger P2 licensing error. Even accepting a
family-level license for means and differences would leave the entire P2
family unmeasured.

## Comparison with the original packet

After judging the independent output, I compared the first seven records of
[arm-scope.jsonl](../runs/evidence/arm-scope.jsonl). The auditor used
`CTMLE.fit` on seed 78021 with the study's law generator and requested
ATE and levels together. Here the public study requests were separate and
the laws were reconstructed. The original three-arm draw shows the reverse
sparsity pattern. ATE, RR (1.388402) and OR (1.914866) for 1 vs 0 all read
supported, as do the levels for arms 0 and 1. Arm 2 has about 89 effective
rows and its level and 2 vs 0 contrasts read experimental under F44. The
original warning concerns the unused treatment learner. The four binary
designs again support both levels alongside their measured ATEs.

The two packets independently demonstrate that eligible direct relative
intervals can carry C10.multi_arm. The original packet also isolates the
change in target on the exact arm pair the study scored. The independent
packet does **not** reproduce that particular pair at its own seed.
No additional run is needed to substantiate the direct P2 or level-label
finding using the independent witness. If the published S1 reproduction
retains the **original seed 78021, 1 vs 0** example, section 2.1 still calls
for a separate reviewer replay of that exact fixed example before describing
it as independently rerun. Retain both F44 dispositions. Do not substitute
seeds or repeat any of the 14 completed calls.

## Final disposition after fixed-seed replay

**S1 confirmed.** The coordinator's separate [replay](../runs/review-witness/arm.jsonl)
at `9b8eba9cebe` exited 0 with empty stderr. Its complete output and the
[original](../runs/evidence/arm-scope.jsonl) are byte-identical, Git blob
`2638a4587f8b786b51e501b669067355f2d55f36`. The section 2.1 replay is complete.
Seed 78021 reproduces support for 1 vs 0 on the measured ATE and on both
unmeasured direct ratios, RR 1.388402 (95% CI 1.238520–1.556422) and OR
1.914866 (1.524553–2.405106). F44 correctly flags 2 vs 0 on this seed.
The independent seed 420613 retains the opposite arm pattern. The replay
also reproduces all ten supported level intervals in the original C10 records,
a separate within-P1 evidence gap. No further replay is needed.
