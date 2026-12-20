# B2 wide · staged capacity and sampled refutation

**Hold for independent review and the coordinator's release.** This replaces the
proposed larger assignment in [B2-wide](B2-wide.md) after its excluded
[pilot](../B2-pilot-results.md). Use pinned source
`e42b72ba6b8aea7dde178f4c02ab8eb85654a62e` and the pilot law, seed 119,
300 numeric adjustment variables, checks, bounds, learner and fold settings
unchanged. Each cell is one cold customer journey stage. No population
inference, new Monte Carlo alarm, MCSE, coverage estimate or warm timing claim.

## Decisions fixed before larger observations

1. Attempt the five primary stages at 100k, then 300k, then 1M. Advance each
   separately on that stage's checkpoints. Preserve the raw ATE refusal and
   distinct bounded analysis, named 2 vs 0 EP and external-score gain with
   2,000 half-samples, two-fold learned value and native three-candidate ranking.
   The [original stage table](B2-wide.md#fixed-inputs-and-checks) defines
   expected outputs and controls. Read every support label and warning.
2. Add the public full-default and sampled cost previews to the ATE stage
   before diagnostics and persistence. This preserves a million-row cost
   preview even if another stage cannot reach 1M. If the original arm fit
   cannot finish, its refit preview cannot be measured. Label any arithmetic
   count in its place as projected.
3. After the ATE ladder, run the self-contained sampled refutation **once**
   at the largest qualifying original n. Its initial four fits are the
   separate reference reconstruction from the pilot protocol, followed by
   all three default tests on a sample of 2,000 units. Never reuse another
   worker's model, regenerate a checkpoint or trim the draw count to fit.
4. A stage with no valid 100k checkpoint after a recorded capacity stop can
   use 30k as the smaller fallback. The same fallback is available for the
   ATE if no measured input can accommodate the full sampled refutation.
   Use it under an explicit assignment, before any main refutation begins.
   The initial forecast below puts all five 100k stages below eight minutes,
   so 30k is not a routine additional rung. A smaller size is no remedy for
   an implementation failure or a changed check. For such failures hold for
   investigation.

## Pilot-based budget

Every time below is an **extrapolation in seconds** except the two pilot
columns. The pilot records are at 10k × 300. The refutation row separates
the four initial CatBoost fits and the sampled call, which itself made 40
CatBoost fits. Only the original four fits enter the displayed fit seconds.

| Stage | Pilot wall | Pilot fit seconds | 30k fallback | 100k | 300k | 1M |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| ate plus previews | 60.31 | 48.91 | 112 | 234 | 478 | 1,103 |
| ep | 82.40 | 73.68 | 151 | 302 | 578 | 1,196 |
| rule | 61.08 | 51.20 | 112 | 226 | 446 | 972 |
| gain | 59.66 | 48.22 | 111 | 230 | 470 | 1,083 |
| rank | 110.88 | 101.54 | 206 | 417 | 804 | 1,679 |
| refute with 61 sampled refits | 517.10 | 48.51 | 2,908 | 3,009 | 3,195 | 3,618 |

The original B2 pilot has one size. The planning proxy comes from H's
binary point CatBoost learner times at 100 columns and two folds. Warm
learner medians were 9.625, 11.837, 16.979 and 32.471 seconds at
[10k](../runs/H-ladder-pilot/point-L1-10000-100.jsonl),
[30k](../runs/H-ladder-2/point-L1-30000-100.jsonl),
[100k](../runs/H-ladder-2/point-L1-100000-100.jsonl) and
[300k](../runs/H-ladder-2/point-L1-300000-100.jsonl). The all-size log-log
slope is 0.351. Use the steeper last-two slope 0.590147 for planning.
This transfers only a tentative scaling rate. Both the multiclass treatment
and the 300-column workspace differ from H. H includes prediction in learner
time. B2 times only CatBoost fit calls. The B2 remaining time includes
prediction, loading, the library, checks, plotting, serialization and
interpreter overhead.

For m=n/10,000, use `8 + F*m^0.590147 + m*(max(0,W−F−D−8)+P) + 6.1*D`.
W is pilot cold wall, F is pilot CatBoost fit seconds and D is zero
except for the 459.894563-second sampled refutation step. The eight seconds
are a fixed setup allowance inferred from the cold wall less the logged
steps. P is 0.143 s for the two added ATE plans, from the pilot refutation
previews, and zero elsewhere. Only the first primary rung and fallback use
this proxy to decide launch. For the first peak allowance use 1 GiB plus
seven complete float64 inputs. This gives 1.47, 2.56, 5.69 and 16.65 GiB
at the four tabulated sizes. These are extrapolated allowances, never
measurements of copies. H's largest cold point increment at 300k was
3.09 input equivalents, the B2 pilot peaks were under 1 GiB, and B2 also
retains the input and can serialize and reload a fit. Seven equivalents
allow room for these differences. Actual allocations can exceed this.

### Advancement and the largest refutation

The [gate](../probes/B2/wide_gate.py) computes two log-log slopes against n
for wall time, CatBoost fit time and sampled peak RSS. Use ordinary least
squares over all available primary rungs starting at 10k and separately
over the latest pair. The ATE time now includes two additional previews.
For a proposed factor m above the last completed rung, use its measured
wall times m raised to the greatest of 0.60 and the two wall exponents.
For peak use the larger of its measured peak times m raised to the greatest
of zero and the two peak exponents, or 0.5 GiB plus m times the observed
excess over 0.5 GiB. The latter allows for a fixed runtime and near-linear
matrix costs that a shallow slope might conceal. Save input sizes, slopes
and extrapolations even for a hold. Launch only when 110% of predicted
time fits within 3,450 s and predicted peak is at most 22 GiB.

For sampled refutation the smaller analysis stays fixed at 2,000, including
the same 0.7 subset fraction and learner settings. The call comprises
one sampled baseline plus 20 placebo, 20 random common cause and 20 subset
refits. The pilot used one baseline plus three draws of each. The estimate
`459.894563 × 61 / 10 = 2,805.36 s` assumes comparable time per refit.
The changed baseline fraction, worker variation and different sampled data
can affect it. The guard leaves **331.0 seconds** for common setup and the
original arm fit after the 10% allowance. Replace that setup forecast with
the measured ATE stage wall at each size minus diagnose, evalue, ovb,
forest and save_load time. Retain both previews, input and unbounded checks
in the allowance. Use the greater of that ATE peak and the refutation
pilot peak plus one extra GiB for sampled work. Apply the same time and
memory gates in descending order 1M, 300k, 100k, 30k, using only validated
ATE records. If nothing qualifies, record the hold and consider the 30k
fallback if still unused. Do not launch a second main refutation after a
partial, timeout, refusal, mismatch or failure.

## Assignment and checkpoints

The coordinator records the reviewed, pushed plans SHA, scope, budget and
expiry of each assignment on `external/follow-up-audit-2026-12-19`. Use a
fresh 8-vCPU, 32-GiB GCP worker through the private budget launcher for each
assignment. Reserve at most four hours per worker. No local runs. Run from
`external-review/external-follow-up-audit/` with the assignment's SHA.
The following are **separate assignments**. Bind each later SHA after
prior records are verified, committed and pushed. Exclude any ineligible
stage in the coordinator's assignment. No runner discretion to add stages.

```bash
bash briefs/short.sh b2-wide-a "$sha" 13900 100000 ate,ep,rule,gain,rank
bash briefs/short.sh b2-wide-b "$sha" 13900 300000 ate,ep,rule,gain,rank
bash briefs/short.sh b2-wide-c "$sha" 13900 1000000 ate,ep,rule,gain,rank
bash briefs/short.sh b2-wide-d "$sha" 13900 auto refute
```

If eligible, the smaller fallback uses a unique job name, e.g.
`bash briefs/short.sh b2-wide-e "$sha" 13900 30000 ate`.
The [supervisor](B2-wide-release.sh) accepts explicit subsets. Use a new
job suffix for each assignment. No overlap between assignments on a host.
A reservation boundary (75) leaves the remaining unstarted stages for
a new assignment. Preserve the 27 GiB available and 12 GiB scratch
preflights, 20 ms process-tree sampling, 24 GiB stop, 5 GiB reserve,
3,450-second internal limit and 3,570-second outer limit from
[the pilot brief](B2-wide.md#memory-exits-and-recovery). An external stop
does not establish library OOM.

All stages use the unchanged [governor](../probes/B2/wide.py) and
[child](../probes/B2/wide_cell.py). Validate both hashes and the pilot
versions before starting. Only for ATE, the supervisor copies both to
private scratch and places the [preview wrapper](../probes/B2/wide_preview.py)
at the child entry point. It calls the unchanged main with the same
arguments and original reporting function, then counts two public refit
plans on the same result during reporting. Each must do zero learner fits.
The frozen refutation branch already uses 20 draws above 10k.

- Require the six pilot records to validate and the synthetic mutations
  of n, terminal count, exit, missing draw, tree count, label order and
  resource budgets to be detected. Inspect the environment snapshot,
  `runs/B2-wide/release/<job>/` controls, pre and post records, plus the
  four files `runs/B2-wide/<n>-<stage>.{jsonl,time,stderr,status}`.
  A capacity hold has a pre record only. A successful shell exit does
  not mean every requested stage ran.
- Require four base fits for ate, rule, gain or refute, eight for ep and
  twelve for rank. Check counts against actual starts, finishes, plans
  and completed records. The refutation meter logs only the first twelve
  calls then every tenth. Require **248 total calls**, 60 full refits
  previewed only and 61 sampled refits with 244 actual learner calls.
  Read all three lengths, failed draws, baseline, warnings and labels.
  No claim about refutation at the original n.
- Require the same bounded input digest at each fixed size across stages.
  Compare native ATE values by arm label across ate, rank and refute within
  1e−10 absolute. Record discrepancies for investigation without changing
  that tolerance. Keep nominal arm truths separate from these equality
  checks. Reconcile every warning, expected refusal and summary. A post
  validation failure (66) preserves the original files. An upload error
  (74) requires recovery before advancing.
- Sol keeps the session active with foreground sleep and checks every
  few minutes. Never end mid-run. The supervisor saves each terminal
  snapshot plus in-flight transcript prefixes about every ten minutes.
  Verify private checksums, pin, commands, paths, statuses and clean
  source. The coordinator commits and pushes every delivered checkpoint
  and partial as it arrives. After any interruption check live workers,
  remote snapshots, in-flight prefixes, local files and the branch first.
  Preserve all started results. Only unstarted stages may be assigned
  again. Prefixes document partials and cannot resume a learner.
  Never move model files or raw synthetic data off the worker. Verify
  backups before worker and disk deletion. Sol reports raw observations.
  The auditor interprets results and any missing stages.
