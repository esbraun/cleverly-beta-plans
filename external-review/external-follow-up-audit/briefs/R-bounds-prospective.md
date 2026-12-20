# X182-F5 p13 prospective eligibility and interval checks

**Hold for independent review. The only next fit assignment proposed is
the new excluded pilot.** Library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.
Use a clean plans checkout containing this file, the full audit directory
and `external-review/library-audit-2026-12-06/evidence/X182/probes`.
Use the [study VM procedure](../../../guide/study-vm.md), dedicated
incremental private 8-vCPU 32-GiB GCP worker per job, locked Python 3.13
dev environment, editable src checkout, six native thread limits set to
one by short.sh. Record versions, CPU, OS, memory and both full SHAs.
No registered study or p12 run.

## What changes and what remains open

The [original pilot](R-bounds-pilot.md) required a supported issue in each
auto setting. It failed at plans `0390efa74a0c731b1832f2aefd92ae5638c79467`.
All 12 auto issues fell below the arm floor. The [fixed controls](R-bounds-control.md)
at `d3163b6e94e86328f1248fd1da1f72c420abcbd8` showed the automatic
supported path on both adjustment lists and isolated the floor and
truncation responses. Neither constitutes a supported p13 observation.

Preserve that failed gate, with no approval for the previous worker.
The revised design asks first how frequently the historical procedure
issues an interval, issues a supported interval, and issues an interval
covering the target. It retains both prespecified coverage groups. An
all-issued screen is feasible even if the supported group is empty.
The separate supported screen is conditional on actually reaching m≥500.
An unavailable result remains open. This prospective design does not
attempt to manufacture eligibility by changing the law, increasing n,
substituting a declared mechanism or adding draws to a selected subset.

The new gate requires a working reader on the unchanged random law and
both positive and negative controls on fixed inputs, including all
identified reasons. It permits a study of issuance and pooled performance
when support is absent. It cannot license a supported calibration claim.
See [prior evidence and exact sensitivity](../R-bounds-pilot-results.md)
and the [scope note](../R-bounds-prospective.md).

## Frozen design and new excluded pilot

Keep [the original protocol](R-bounds-main.md) for all laws, estimands,
learners, archived commands, seeds, replicates, statistical groups and
decision thresholds. The operational instructions here replace its launch
path. The 30 excluded attempts, 12 fixed checks and this new excluded pilot
never enter main, history or 4R. No pilot coverage or bias summary or decision.

Generate iid W standard normal, A given W Bernoulli with logit 2W and Y
given A,W Bernoulli with logit .5 A + 1.5 W − .8 W². Draw vectors in that
order via default_rng, n=2,000. CausalStudy, PointTreatment, ATE reference
0, cross_fit=False. For each fit use two fresh sklearn LogisticRegression
instances with C=np.inf and max_iter=500. The correct adjustment includes
W and W², the omitted version W alone for both learners. Only the outcome
model needs the quadratic. Use the original independent 64/128 order
Gauss–Legendre risk integrals with the original moment and normalization
checks. The target is 0.09311139471849311, computed at runtime without rounding.

| cell in order | bound | adjustment | history draws | excluded new | main | one conditional 4R |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| tight | (.30,.70) | correct | 200 | 40 | 4,000 | 16,000 |
| omit | (.30,.70) | omitted | 200 | 40 | 4,000 | 16,000 |
| auto | auto | correct | 200 | 40 | 4,000 | 16,000 |
| autoomit | auto | omitted | — | 40 | 4,000 | 16,000 |
| mild | (.05,.95) | correct | — | 40 | 4,000 | 16,000 |

Data and fit seed bases below each take the zero-based draw index as an
addend. Use common seeds across cells within a stage. No joint claim or
count pooling across dependent cells.

| stage | data base | fit base |
| --- | ---: | ---: |
| original history | 1,000 | 0 |
| new excluded pilot | 18,500,000 | 18,600,000 |
| main | 18,262,000 | 18,362,000 |
| confirm | 18,270,000 | 18,370,000 |

After separate pilot review and approval, run from the audit directory at
the approved full plans SHA. All new source files and both new texts must
be committed before this invocation.

~~~bash
bash briefs/short.sh bounds-next-pilot "$AUDIT_SHA"
~~~

The command runs `probes/R/bounds_next.py pilot "$AUDIT_SHA"` once,
serial, under a 150 s limit. Use one worker hour including setup and
transfer. Inspect `runs/wave-bounds-next-pilot.txt` and
`runs/R-bounds/next-pilot.{jsonl,status,stderr,time}`. Require both exits
zero, empty stderr, 202 ordered events including 200 excluded fits, correct
seeds, positive times and peak RSS per process below 2 GiB. Inspect warning
texts and reasons even where the reader expects them. Preserve all output
on failure. Do not repeat the original failed pilot.

### Mechanical eligibility gates

[The gate](../probes/R/bounds_next.py) authenticates the earlier pilot and
paired-control Git blobs, wrappers, runtime, original failed state, exact
12-case order, expected counts, labels, statuses, clipped shares, reasons,
warning pattern and every applicable mutation. It subjects those same
observations to the [revised reader](../probes/R/bounds_next_data.py)
and requires that separate mutations to label, count, status, warning,
floor marker and truncation marker each trip the relevant test. Keep
the original label and independent estimate and fit status on every draw.

For every new pilot and fresh fit, require finite raw probabilities summing
to one within 1e−10. Check configured limits against the exact fixed pair
or lower 5/(√2000 log 2000) with symmetric upper to 1e−12. Recompute each
arm count as (Σh²)²/Σh⁴ with h the inverse clipped estimate of the observed
arm probability on that arm's rows. Compare the minimum to the returned
label_count within 1e−7. Reconstruct the share of rows having either
probability outside bounds. Expect one named positivity warning showing
that share and those limits above 5%, none otherwise. Flag any extra warning.
Check T01.binary, valid issued public intervals and SEs, 95% level and
these joint conditions.

- Count <160 requires sparse_arm_plugin on this in-sample ATE, the F44
  explanation and rounded count and floor. Otherwise require influence_curve
  and no sparse explanation.
- Both fixed pairs require the actual truncation reason with the two
  consequences even when sparse. Auto must have no truncation reason.
  Only auto above or at the floor should report supported and the ordinary
  row coverage sentence. Require experimental in every other case.
- Gate the new pilot on 40/40 valid issues per cell, zero discrepancies,
  passing paired and synthetic controls and feasible resource forecast.
  No condition uses the pilot coverage or bias. Report issued and supported
  issued counts per cell with plug-in MCSE and two-sided exact 99% limits.
  Use those rates to assess feasibility prospectively. A zero count in
  40 gives upper 1−.005^(1/40), just below .125, the share needed to
  expect 500 in 4,000. It does not establish impossibility. Never promise
  supported calibration under that scenario. No filling from other cells.

## Statistical interpretation

The [frozen statistical reader](../probes/R/bounds_stats.py) computes
selection, issuance, issuance given selection, unconditional coverage
yield, both miss directions, conditional coverage and bias. Preserve every
attempt, including withholding, fit errors, malformed returns and warnings.
Resolve any discrepancy from the mechanical checks before interpretation.
No replacement or selection by warning. No support claim from invalid,
unissued or experimental results. An incorrect supported label is itself
a discrepancy regardless of the statistical denominator.

- For each of pooled and supported use only its own issued m as denominator.
  Also show experimental and unclassified descriptively. Mark whether all
  issued are experimental. If so a pooled miss describes qualified interval
  performance exclusively. For a mixed pool attribute no miss to an
  individual label without the corresponding data. State the share
  receiving support and the actual reasons. Separate warning presence from
  eligibility. The 200-draw history has no alarm or calibration decision.
- Every proportion uses its own binomial plug-in MCSE and two-sided
  Clopper–Pearson 99% limits, undefined at zero denominator. Bias MCSE
  is sample SD / √m. Keep the absolute three-MCSE bias rule on main only
  with m≥500, positive spread and both ±.05 shifts triggering in the
  intended directions. A failure of a control leaves its conclusion open.
- No coverage conclusion with m<500. A clear alarm needs U<.948 for
  the exact upper 99% endpoint, U<.948 after moving both endpoints
  75% toward psi, and at least five percentage points lost coverage
  on those same observations. For estimated coverage below .95 and
  U in [.948,.952] request one fresh 16,000-attempt run for the entire
  cell, including near cases with failed controls. Combine every trigger
  in that cell. Judge only triggering groups on confirmation, retain
  the same eligibility and control rules, report both runs separately.
  No further repetition or top-up. A second near result is inconclusive.
- Near .95, MCSE is .00975 at 500 issues, .00345 at 4,000, .00172 at
  16,000. At 4,000 issues, direct/near probabilities before controls
  are .999997/.000003 at .920, .3540/.4229 at .940, .00068/.02028
  at .950. At 500 issues direct detection of .920 falls to .4580.
  Use actual m. All screens are per comparison. No equivalence conclusion.

## No-fit smoke and release lock

After the approved new pilot is accepted, commit its complete packet
unchanged and run only the separately authorized smoke on a fresh checkout.

~~~bash
bash briefs/short.sh bounds-next-smoke "$AUDIT_SHA"
~~~

The smoke invokes `probes/R/bounds_next.py smoke "$AUDIT_SHA"` with a
150 s cap. Inspect `runs/R-bounds/next-smoke.{jsonl,status,stderr,time}`
and `runs/wave-bounds-next-smoke.txt`. Require zero exits, empty stderr,
two events, fits=0 and passed=true with released=false. It checks actual
evidence and negative examples including failed paired and pilot gates,
capacity, release fields, assignment totals, publication, malformed and
duplicate checkpoints and an invalid confirmation request. Reuse the
shared supervisor smoke for unchanged transfer logic.

Neither pilot nor smoke approves production. After independent review,
the coordinator can separately record explicit approval by committing
`briefs/R-bounds-next-release.json` beside the complete verified packets.
The file does not exist in this proposal. The exact fields are those of
`required_release` in [the gate](../probes/R/bounds_next.py). Replace all
four placeholders with the observed plans SHAs and verified transcript
Git blob IDs. Keep original_gate_passed false.

~~~json
{
  "protocol": "X182-F5-p13-prospective-v1",
  "library": "e42b72ba6b8aea7dde178f4c02ab8eb85654a62e",
  "pilot_plans": "<new excluded pilot plans SHA>",
  "smoke_plans": "<new no-fit smoke plans SHA>",
  "pilot_blob": "<next-pilot.jsonl blob>",
  "smoke_blob": "<next-smoke.jsonl blob>",
  "original_gate_passed": false,
  "review_accepted": true,
  "scope": "p13-issued-and-eligibility",
  "minimum_issued": 500,
  "stages": ["history", "main", "triggered-confirm"]
}
~~~

Freeze one reviewed production SHA containing that approval for all
assignments and recovery. The [adapter](../probes/R/bounds_next_worker.py)
checks the gate before starting the shared supervisor and
[the driver](../probes/R/bounds_next_main.py) repeats it on every fit,
verify, restore and summary. The pilot, smoke and production checkouts must
match on source, protocol and runtime. The dispatcher may receive unrelated
additional routes. Check its current bytes against its own plans commit.
Retire the old bounds-smoke and rmain-bounds-* routes. Do not route this
work through the old adapter.

## Production commands for a later authorization

Use fresh assignments with unique suffixes after release. Verify directly
against the [original history command list](R-bounds-main.md#historical-replay).
The driver invokes the three original archived processes unchanged, one
checkpoint of stdout, stderr and status per argument pair, including the
original truth approximation. Report archived and current numeric output
and labels separately. The main and confirmation reads use independent
quadrature throughout.

~~~bash
bash briefs/short.sh rmain-boundsnext-history-a "$AUDIT_SHA" 6700 84 tight omit auto
bash briefs/short.sh rmain-boundsnext-main-a "$AUDIT_SHA" 6700 84 tight omit auto autoomit mild
bash briefs/short.sh "rmain-boundsnext-confirm-$ATTEMPT" "$AUDIT_SHA" 6700 84 "targets=$INDICES" "$CELL"
~~~

For confirmation only, the coordinator supplies R_NEXT_SUMMARY as an
absolute private path outside the audit directory to the cell's complete
verified main summary JSONL, and R_NEXT_SUMMARY_SHA256 as its independently
approved SHA-256 digest. Export both. Use exactly pooled, supported or
pooled,supported from that cell's trigger list. The driver verifies the
digest, cell, full plans and environment stamp, stage, completeness and
group order, recomputes coverage and shortened decisions and rejects any
missing, extra or absent trigger. A confirmation requires separate dispatch
approval even with a valid summary. Keep the same digest on recovery.

## Capacity, monitoring and recovery

- A serial historical command is indivisible. The prior cold maximum
  .143233 s gives ceil(1.5 × 200 × .143233)=43 s. Add 14 s for two starts
  and 4 s for reference generation and file work. Baseline extrapolation
  61 s. Recompute before admission using the largest of 200 times the
  slowest observed fit across both pilots, the elapsed new 200-fit block
  and five times its slowest 40-fit cell sum. Require forecast including
  the 50% reserve and 18 s overhead ≤68 s. Hold for fresh review on excess.
- **History fit cap 76 s.** Live snapshots start at 40 s with a 28 s
  send watchdog. A second live dispatch would require at least 80 s.
  On success the final send can therefore finish by about
  max(76,40+28)+28=104 s plus polling and scheduling overhead. On timeout
  the supervisor stops the group, retains pending streams and attempts
  emergency backup. Monitor the 120 s limit, including preflight and
  transfer overhead where applicable. Disk or network loss can still
  interrupt backup. Never silently repeat an interrupted historical fit.
- Fresh checkpoints contain 50 complete attempts, 80 chunks per main cell
  and 320 per confirmation. Require ceil(1.5 × 50 × slowest fit) ≤40 s,
  initially 11 s. At seven processes and at most 84 chunks allow 12
  rounds per window. With 14 s startup and 60 s transfer allowance this
  is initially 206 s, at most 554 s under the pilot gate. Fresh fit cap
  900 s, separate verification or restore 120 s, summary 300 s. Admission
  requires at least 436 s for a history fit or 1,260 s for a fresh fit,
  plus 390 s when its summary follows. Standalone summary needs 450 s.
  Reserve two VM hours per assignment with 500 s outside short.sh.
  Recheck the actual reservation and elapsed setup before each assignment.
- Use the [shared checkpoint and restore procedure](R-release.md#resume-after-interruption).
  Output roots `runs/R-bounds-next-STAGE/main/CELL/NNNNN.json.gz`
  and `runs/R-bounds-next-STAGE/logs/rmain-boundsnext-STAGE-ATTEMPT/`.
  Validate exact ranges and identities before using any record. Preserve
  pending files outside the active root for review. Resolve partial
  outputs, holds and conflicting copies first. Restore all completed
  checkpoints in assigned ranges via R_RESTORE and R_RESTORE_SHA256.
  Never overwrite a record. CELL:START:STOP uses half-open chunk indices.
  CELL:summary requires the complete restored cell. A whole-cell command
  verifies restored records first and schedules only missing chunks.
  An issue flag blocks interpretation until reviewed. An instrument or
  fit error stops the assignment after preserving the window.
- Admission requires 8 GiB available, stop below 3 GiB. Monitor process
  group RSS and actual timings from the first command. Keep the session
  active via foreground polling every few minutes through backup, recovery
  and cleanup. The coordinator verifies each packet, hash and filename
  and commits and pushes checkpoints and partials as received. Keep the
  private spool until transfer is verified. Preserve every interrupted
  result. Check worker and disk removal after backup. No changes to
  choices, code, threshold, law, seeds or observations by the runner.
