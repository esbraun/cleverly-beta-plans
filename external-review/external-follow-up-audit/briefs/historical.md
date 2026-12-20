# Fixed historical checks · X151, X152 and X156

Use the [budget launcher guide](../../../guide/study-vm.md), [handoff](../handoff.md)
and pinned source at e42b72ba6b8aea7dde178f4c02ab8eb85654a62e. This revision
supersedes the unstarted assignment at fc095021685 following the
[preflight corrections](../reviews/R-open-0406.md#corrections-before-dispatch).
Hold both commands for independent review and coordinator release at a full
plans SHA including this revision. Use a fresh eight-CPU worker for each
command, two hours each, and the same reviewed `sha`. From the audit directory
run only the assigned line.

```bash
bash briefs/short.sh historical-a "$sha" f2,f11,f12,p07,p07v,p09,p09v,p16,p16v,quick,map,shift
bash briefs/short.sh historical-b "$sha" bins20,insample,classifier
```

The [dispatcher](historical.sh) caps each f part at 480 seconds, each p part
at 360, quick at 420 and each other policy part at 1,800. Respect its 6,750 s
reservation boundary. Output prefixes are `runs/R-fixed/<part>` with separate
`runs/wave-<job>.txt` environment records. A zero exit alone never clears a case.
Pilot timing is unnecessary for these short fixed-input checks with hard caps.
No empirical coverage, speed comparisons or study reruns. All numerical thread
limits one. Stop for insufficient memory. Interpret each printed observation,
warning and exception. Historic probes may stop at an expected refusal.

* [Replicate and sampling design](../probes/R/replicate_variants.py) runs the
  original three scripts at the [X151 paths](historical.sh) by exact blob ID.
  Preserve their seed and warning policy before checking fresh variants with
  warnings visible.
* F2 uses the seven original 32-PSU in-sample calls, then 21 individually
  caught variants (32 cross-fitted, 16 in sample, 16 cross-fitted). The
  original final JK1-as-BRR loop can stop on its first refusal. Judge it
  separately. Both cross-fitted panels declare p09's common fixed-input
  `q_bounds=(min(Y)-1, max(Y)+1)` for every pairing. This exercises the
  declaration check only and makes no claim about population outcome bounds.
  Both in-sample panels retain the helper's default scale.
  Require finite positive SEs for matching JK1 and BRR in each panel.
  Inspect the original printed SEs and refusal text directly. Expect
  `CapabilityError` naming the deletion pattern for BRR as JK1 and for
  JK1 as BRR with and without strata. Check the stratum deletion rule
  for BRR as JKn and the adjusted-weight reason for JK1 as Fay.
  Variants also check `invalid_declaration` and the method-specific reason.
  A generic refusal or failed positive makes the comparison inconclusive.
  An issued SE for a mismatch warrants investigation regardless of label.
* F11 compares kept learners with discarded learners, plus another split.
  Inspect refit failures and compare estimates and SEs within each pair.
* F12 keeps the original in-sample weighted, duplicated and rescaled outputs.
  The additional eight readouts compare plain, constant 2, integer and
  7.3-times-integer weights under both splitting choices. Two in-sample
  calls reuse the original inputs to expose the classification omitted by
  tpw. Read psi, SE, label, row, full reason and saved options. Require
  two-phase weighting with declared sampling. Check the range among C=1
  rows and expect `user_weights=non_constant` and an experimental label for
  both varying columns. Require the option absent in both plain and constant
  controls. An unrelated arm floor can already give an experimental label.
  Compare point estimates and SEs within each scale pair at fixed splitting.
  Duplication is descriptive. It supplies no label criterion, and no SE
  equality is assumed across duplication or splits.
* Retrieve the [X152 probes](https://github.com/esbraun/cleverly-beta-plans/tree/e2b419737f913130ea5f384d7ad322b08d76e279/rows/X152/probes)
  from immediately before archival and verify each blob against that tree.
  Use unmodified p07, p09 and p16 without the pre-fix monkeypatch. Compare
  [variants](../probes/R/extension_variants.py) on the same exact law.
  Check F1 for zero fits and mean equality, including unequal weights. For F2
  hold the actual intermediate value fixed under a non-unit spacing and a
  reversed string sort. Compare each against the original 0/1 target and
  reject an absent level. For F4 expect all six original refusals, plain
  control success and refusals within strata and under zero-weight respondents.
  Treat output precision in the original script as a reporting limit.
* [Policy checks](../probes/R/primary_policy.py) use the fixed X156 cases and
  seeds in [R-primary](../R-primary.md). Compare one-policy refusals and
  two-policy controls, classifier rejection before fitting and binary controls.
  Compare shift directions, sizes, bins, folds and map kinds against evidence.
  Record slow or failed cases without changing inputs or retrying.

## X156-F8 supplement and joint readout

The [p08 grid](../../library-audit-2026-12-06/evidence/X182/X156-repros/p08_supported_labels.py)
has 28 cases. Keep historical-a's eight map and five shift records.
Five map calls plus the first two shift calls cover the seven principal
policies on 40 bins. The other three map calls cover uncapped +0.5 on each
negative setting. The remaining three shift calls are separate three-fold
variants at +0.5, −0.5 and +3.

Historical-b adds six calls per part on the same 3,000 rows (draw and
outcome seed 8), bounds, quadratic regression, booster and seed 4 as
historical-a. This reconstructs the p08 grid with the audit's explicit
booster seed. Each part checks +0.5 capped at 1.5, uncapped +1 and −0.5,
Scale(1.2), Piecewise and the declared doubling map. Check actual splitting,
fold count and classification options alongside the row, reason, psi and SE.
Expect experimental labels for 20-bin cross-fitted density (`bins20`),
40-bin in-sample learned density (`insample`) and the default continuous
classifier route (`classifier`). Preserve missing, refused and timed-out
calls as such. Require all 31 named observations for a complete comparison.

Check the three positive shifts on the principal path against
`T-point-shift-learned-density`. A failed positive cannot clear the map test.
Require the three non-shift maps to lose support for the map reason on that
path. Assess negative direction and large additive shifts separately against
the measured settings. Compare any new label discrepancy with EFA-033 and
EFA-035 on the known-density T21 row before proposing a separate finding.

## Checkpoints

Keep the session active with foreground checks every few minutes. Never end
mid-run. Archive each part with stdout, stderr, resources and exit immediately.
Coordinator verifies SHA-256 and identity, pushes each to the audit branch
and confirms worker and disk cleanup. On interruption preserve every partial,
verify active state, then assign only untouched parts with the same pin and
script versions using a fresh job suffix and explicit comma-separated list.
