# Study build evidence

Use the library checkout as the working directory. Put its src and root first
on PYTHONPATH and set PYTHONDONTWRITEBYTECODE=1. Keep BLAS and OpenMP at one
thread. Set E to ../plans/rows/X334/evidence/studies-build. Local checkpoints
are in ../scratch. Keep the boundary checkpoint files unchanged. Only
tests/studies/mtp-boundary-pilot.md describes the handoff. The two legacy
boundary workers pilot.py and partition.py are historical sources.

## Review without fitting

* audit-screen.csv is the 549-group screen joined by study and group.
  readings.csv gives the 428 rows of registered-margins.csv, including
  slopes. overview.csv groups those rows by study. over-budget.csv gives
  each deferred group separately. The column rev15_probe_only is a screen
  measurement. A blank factor means no full factor was calculated.
* Each cost- file records diagnostic timing. Each read- file is a replay
  of the registered rule. The files named by study, key digest and position
  hold keyed fits. Several cells can come from one fit. Each slope- file
  includes both the positive rungs and the extra control from small-.
  In readings.csv a slope's count and factor are for the additional rung.
  ledger.csv links the settled notes to their original manifest hashes.
* pilots.csv reports descriptive statistics. Pilot tables named by label
  hold the actual draws, including the two initial boundary files. Columns
  se and lower/upper remove T. Columns reported and lo/hi keep the shipped
  rule. The gated option normal is formed separately from se. The two
  ablation files hold the counterfactuals on matching keys.
* mtp-smoke.csv measures the original two-draw phases. costs.csv includes
  the later declaration smokes where available. shards.csv distributes
  each fit set's measured time over the actual shard residue classes.
* Each chance- file includes the last line for the joint or available
  subset. examples- names a wrong rule beside each chance. resolution.csv
  checks the smallest-rung disjunction at every possible count.

```sh
python "$E/describe.py"
python "$E/streams.py"
python "$E/table.py"
python "$E/chance.py" correlated-contrast-interval hazard-time-varying-multinode mtp-policy-variance
python "$E/gate_examples.py"
python "$E/overview.py"
```

The design can also be run from the unit test as described in
tests/studies/x334-declarations.md. To incorporate the remaining boundary
sample put the completed table in a separate input directory with the
other pilot tables. Use its original filename and set X334_PILOTS to this
directory. Keep a dedicated X334_DESIGN_CACHE for the revision under review.
The archived 373-draw file remains the handoff record.

## Provenance of the saved fits

The original pilot entry points were correlated.py, hazard.py and pilot.py
with the pricing and boundary labels, then mtp_smoke.py. auxiliary.py ran
with indices 0 through 3 for the other hazard gates. mutations.py reads the
graded and tied pilot keys. checkpoint.py validates the initial boundary
files against local raw checkpoints. smoke_check.py reads local smoke
checkpoints and the earlier saved phase samples.

The audit entry points were audit.py cost and audit.py fit with the study
slugs in that script. AUDIT_INCLUDE selected subsets of fit sets for the
interrupted longitudinal run. verdicts.py reads their Parquets with the
registered tables and accepts study slugs. ladder.py reads positive rungs
and fills the control rung for canonical-ltmle, canonical-ltmle-crossfit,
weighted-ltmle, weighted-ltmle-crossfit and stochastic-categorical-ltmle.
ledger.py writes the settled notes. None of these commands launches the
new registered declarations.

