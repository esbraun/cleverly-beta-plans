# Fixed historical checks · X151 and X156

Use the [budget launcher guide](../../../guide/study-vm.md), [handoff](../handoff.md)
and pinned source at e42b72ba6b8aea7dde178f4c02ab8eb85654a62e. Two hours on one
eight-CPU worker. Use the assigned full plans SHA including this brief. From
the audit directory run `bash briefs/short.sh historical-a "$sha" f2,f11,f12,p07,p07v,p09,p09v,p16,p16v,quick,map,shift`.
Pilot timing is unnecessary for these short fixed-input checks with hard caps.
No empirical coverage, speed comparisons or study reruns. All numerical thread
limits one. Stop for insufficient memory. Interpret each printed observation,
warning and exception. Historic probes may stop at an expected refusal.

* [Replicate and sampling design](../probes/R/replicate_variants.py) runs the
  original three scripts at the [X151 paths](historical.sh) by exact blob ID.
  Preserve their seed and warning policy before checking fresh variants with
  warnings visible. For F2 require matched JK1 and BRR to work and incompatible
  declarations to fail with both 32 and 16 PSUs and both fold settings.
  F11 compares kept learners with discarded learners, plus another split.
  Inspect refit failures and compare estimates and SEs within each pair.
  F12 compares weights with duplication in sample and tests invariance to
  rescaling, including cross-fitting. Verify coverage of the *label* against
  the applicable study before treating nonconstant base weights as licensed.
  No equality of SEs under duplication or across folds is assumed.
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

Keep the session active with foreground checks every few minutes. Never end
mid-run. Archive each part with stdout, stderr, resources and exit immediately.
Coordinator verifies SHA-256 and identity, pushes each to the audit branch
and confirms worker and disk cleanup. On interruption preserve every partial,
verify active state, then assign only untouched parts with the same pin and
script versions using a fresh job suffix and explicit comma-separated list.
