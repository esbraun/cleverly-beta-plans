# G · Fixed RHC discrepancy diagnostic

Investigate the [original comparison](G-rhc.md) without repeating any fit,
calling the library estimator, changing an input or replacing the [original
record](../runs/G-worked/rhc.jsonl). It reports two gaps above one basis
point in each of the lower point and lower outer limit columns on a 651-point
grid. Upper gaps remain below that threshold. Both series also have inward
steps. This is deterministic arithmetic at seed 61907. No simulation,
calibration, resampling, clinical inference or row-level output.

## Reference checks

[Dorn, Guo and Kallus, §7.2](https://arxiv.org/pdf/2112.11449#page=13)
give 1.23 and 1.12 for the DVDS upper point and upper pointwise limit.
The [authors' script](https://github.com/CausalML/DoublyValidDoublySharpSensitivity/blob/26cbbf6e90dcd0648c837c0d58568375291dd522/run_DVDS_RHCExploration.R#L320-L344)
rounds the first nonnegative grid values to two decimals. Their
[archived text](https://github.com/CausalML/DoublyValidDoublySharpSensitivity/blob/26cbbf6e90dcd0648c837c0d58568375291dd522/Real_data/Results/Tabs/statistics_for_paper.tex)
reports 1.24 and 1.13, consistent with 1.238 and 1.130 in both original
series. The same file reports −5.5% with limits −7.9% and −3.1% at one,
consistent with the archived table, while the paper gives −5.4% with
limits −7.8% and −3%. Keep the prose difference visible. Record both
bracketing values, the values at the paper's two grid points and any later
negative values. No interpolation or bootstrap crossing.

The [diagnostic](../probes/G/rhc_diagnostic.py) verifies the SHA-256 of the
completed log, then checks the three public Git blob IDs from that log before
parsing each CSV in memory. Use the three successful normalized stacks
unchanged, with the original order, outcome complement and arm counts.
Independently expand [Eq. (9) and the following scores](https://arxiv.org/pdf/2112.11449#page=7)
and check [the authors' binary formula](https://github.com/CausalML/DoublyValidDoublySharpSensitivity/blob/26cbbf6e90dcd0648c837c0d58568375291dd522/simplified_dvds.R#L44-L78).
For membership t, arm probability p, fitted mean m and binary quantile q,
write c₀ and c₁ for the two slopes. They are g and 1/g for the upper side
and reversed for the lower side. For c selected by q, the arm score equals

    t y + (1−t) [q + c (m−q)] + h c (y−m),    h = t (1−p)/p.

Contrast opposite sides. Use sample SD on the paired scores for the authors'
outer limits. Require agreement to 1e−10 at the six logged anchors and on
all four maximum errors. Require the original exceedance counts [2,0,2,0].
Only the anchors and summaries survive from the first comparison. Agreement
there cannot establish bitwise equality of all intermediate cells. Check
same-side subtraction as a mutation against the correct upper contrast at
all 650 nonbaseline values. Count separations above .0001 on the risk scale.

## Localizing the discrepancies

At fixed g and fixed continuous nuisance terms, toggling q from zero to
one changes only the transformed observation in the score. The signed
arm change is h [1−c₁ + (c₁−c₀)y]. Negate for the reverse toggle and
negate again for the subtracted arm. The fitted bound on m itself is
continuous across the cutoff. This isolates the discontinuous term without
needing the authors' unarchived optimizer weights.

* At each side and grid point where either original gap exceeds .0001,
  examine every single toggle with t=1 and m within .0001 of its threshold
  (a fixed diagnostic window on the probability scale). Screen on a residual
  point discrepancy at most .000001, or .01 basis point. This is tighter
  than the original alarm and allows the smooth differences already visible
  at the anchors. Separately require that both arm means and the outer limit
  agree to the same tolerance. Report aggregate counts only. The arms
  constrain the decomposition and the limit also tests the score variance.
* Require one joint match, with the opposite sign leaving a point gap
  above .0001, and zero joint matches after adding .0002 to the reference
  limit alone. A failed control or absent or ambiguous match leaves
  attribution unresolved. Even a unique match demonstrates compatibility
  with a local switch, without identifying the historical optimizer path.
  Retain the original discrepancies regardless of outcome.
* At each adjacent step use the new g and the change in q to isolate
  the discrete term. Subtract it from the full change. Check that the
  remainder corresponds to freezing the previous q in the transformed
  observation while updating all continuous terms, to 1e−10 per score.
  Expect 13 lower increases and six upper decreases on saved stacks versus
  12 and six in the archive at the original 1e−10 reversal tolerance.
  Report the union of locations, overlap counts and any saved reversal
  remaining after freezing. Attribute a saved reversal to a switch only
  if it disappears. The archive has no saved indicators for this test.
  Do not infer population behavior from finite-sample steps.

## Execution

Coordinator dispatch only after independent review. Use one private
eight-vCPU, 32-GiB Debian 12 GCP worker, locked Python 3.13 dev environment
at e42b72ba6b8aea7dde178f4c02ab8eb85654a62e, native threads fixed at one
and 3 GiB reserve. From the clean audit directory at the approved plans
revision run `bash briefs/short.sh rhc-diagnostic "$REV"` once. Allow
420 seconds for the diagnostic in a one-hour lease. Include
`runs/G-worked/rhc.{jsonl,status}` in the checkout. No R installation.
Keep the session active with foreground polling every few minutes. Preserve
the environment and `runs/G-worked/rhc-diagnostic.{jsonl,status,time,stderr}`
via private snapshots. Have the coordinator verify checksums, inspect
status, warnings, controls and the final record, push checkpoints and
partials to `external/follow-up-audit-2026-12-19`, and confirm worker and
disk removal. If interrupted, inventory existing packets before review of
any untouched work. No repeats or threshold changes.
