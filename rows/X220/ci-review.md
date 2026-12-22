merge after fixes

Blockers 0, majors 0, minors 0, nits 0.

## Verified, no finding

Repeat implementation review of d918454e429..51b9faddf9a on audit/x220.
Only tests/unit/test_longitudinal_mixed_node.py changed.

- CI job 157504357044 at d918454e429 flagged the unregistered reader.
  The single new entry at lines 681–684 names LongitudinalResult._static_arm
  in longitudinal/estimator.py. Lines 898–902 still reject both missing and
  stale entries by comparing the discovered readers and registry in both
  directions. No scan, threshold, refusal or existing assertion was weakened.
- Plan item 2 calls for reading levels to identify static arms. At
  estimator.py:3236–3242 the label must resolve to a Regimen covering
  the decisions before the slice. At regimen.py:2008–2045 a mixed decision
  requires a JointPolicy and rejects a static value. The four survival plans
  (natural, dose up, flag gated, random) therefore return None before the
  level read. The direct calls at test lines 226–228 exercise the reader
  even when experimental support would skip it in _qualify_restricted.
  The existing cumulative risk comparison remains in force.
- At 51b9faddf9a, four targeted tests passed (67 deselected) covering the
  survival fit, reader registry, mixed level sentinel and static refusal.
  The worktree docs impact check with rows/X220/pr-body.md passed. The diff
  changes no production, learner, plot, evidence or documentation behavior.

## Verification limits

The original failure is the reported CI witness. I verified the resulting
diff and local checks, without replaying the earlier job. A policy denial
prevented the additional mutation checks from running. The stale entry
check was inspected in source. No study or full suite was run.

## Findings

None.
