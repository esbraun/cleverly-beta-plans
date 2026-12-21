# X199 deterministic evidence audit
Rev 2, 2026-12-21

PRIORITY: fix study

Awaiting independent repeat design review. This implements section 5 of the approved plan at 37f5e6e36c0e. Its output is an impact check for the library PR. No learner, estimate, outcome reading, verdict update, sampling claim or new calibration. Study compute stays zero. Allow 1.5 CPU hours for verification, three workers on an isolated checkout. Do not start until review clears both the design and any remediation.

## Decision

Compare the change from fbfcb13694e to 47393417cc9bdc690abc7b8f79da4bee347ff203 (guard implementation cafeaf9023e). Before release the reviewer must verify the diff preserves the ordinary path used below, including the data parser, mask, rank attribution, exception classes and classifier strings, fold policy, learners and RNG. All references below are to tests/studies at the base unless qualified. The verifier checks sufficient conditions, so any exception or discrepancy is **unresolved**. Identify its first unit, draw, route and split, and compare exact old and new checks there before deciding impact. Never discard a discrepancy, reroll, weaken a bound, or infer equality from its probability. If a change can affect evidence, stop the PR, amend the plan, review the affected study design and rerun through the normal study process.

A passing census plus the source review proves the same decisions by induction. Any split previously stopped by an earlier check remains stopped. Every old success retains the feature span on the same rows, hence the same rank test. Every downstream learner gets identical data, seed and split, hence the change cannot alter which learner failure consumes the next replacement. This covers every reachable assignment without estimating the frequency of failed fits. Same full decision, same helper float and same failure category imply the same exact half-open band membership, crediting, stopping, retained seeds and verdicts. This is a differential against the base on the same platform. It does not claim byte reproduction of historical fits across library versions.

## Panels and proof obligations

* snmm_cell_floor.py 492–584, 674–789, 1570–1600 and snmm_cell_floor_run.py 183–218, 223–250, 417–428, 747–781. Every grid draw (1,068 units × 200), 24 thick design draws, pilot 22,960, extension 90,380, primary 149,760, top-up 13,720 and boundary confirmation 8,140. Check contiguous chunk names against units.csv. Use the stored generation value, stream and zero-based draw index. Include the in-sample design, both learner classes and a superset of the actual cross-fit arms on extensions. Tuning has no folds.
* snmm_few_folds.py 427–441, 463–483, 535–570 and snmm_few_folds_run.py 250–278, 337–390. The slim layout commits counts by generating unit and arm in refusals.csv. Sum every status, including crashes and refusals, and reconcile with the checkpoint chunks in sizing.json and decision.json. Pilot 23,520 draws and 282,240 arm attempts, primary 402,400 and 2,810,000. These consume all 1,176 and 20,120 chunks of 20. Draws within each stream start at zero. No leftover stream. Match the runner's pandas read of the original tuning file. Deduplicate arms only for identical split specifications on a shared draw. Both panels include out-of-band and failed draws. Helpers consume all draws before arm selection.
* Both six-law panels turn off the fit floor. Their node 1 has only an intercept. On every complete panel the old node-1 training check requires both A1 levels. This preserves the A1 term and the zero product pattern. The raw test already requires product one. Three-level has only intercepts. Additive has patterns 00, 01, 10 only. The raw check forces 01 and 10, leaving 00 to verify on every candidate. Frozen stratification uses the runner's pooled labels and make_folds directly. A missing active treatment level is rejected before the new rank check. No censoring, clusters or weights occur here.
* canonical_structural_nested_mean.py 390–425, 527–546, 633–656, 874–980, structural_nested_mean_properties.py 224–260, 386–470, structural_nested_mean_repeated.py 265–278, 372–423 and its properties module 186–225. Inventory both primary scenario grids and every FIT_SETS range, including failed indices and the unclustered S2C control. Check requested counts against successful plus failed records. Include comparator K pilot indices 5000–6499 and the repeated pilot streams (structural_nested_mean_repeated_run.py 139–180, 252–263) with every recorded arm. Paired properties use their original sample_seed, including the repeated study's unpaired tails. Paired comparators and asymmetric interval captures reuse the original samples. Base scratch design pilot totals in tests/unit/test_structural_nested_mean_design.py lack draw keys. They are historical sizing inputs, never used as registered replicate rows. No claim of replay for those aggregates.
* structural_nested_mean_laws.py 347–620, 828–878. Dose nodes skip these checks. Intercept-only and cluster assignments have no direction to lose. P inherits A1 support. H and SP require W zero in training. With W one forced by the raw check and W zero retained, passing old node 1 requires variation in A1 for each W. Thus all four patterns occur at node 2. L requires S2 zero, VB requires W zero. Include all model-check splits, even after a failure, via structural.py 1159–1169, 4098–4110, 4224–4227. Repeated candidates use the estimator's planned and replacement seed methods (1958–2019), all 11 + 22 per repeated plan, never just the successful seeds. Frozen reuses need no additional random stream.
* blip_projection.py 1011–1042, 1095–1107, 1339–1368, blip_projection_properties.py 248–263 and tests/discrete_law_blip.py 706–745. Only snm_s and snm_p0 use this estimator, each 400 m4 pilot and 4,400 property draws. Use each scene's own source mapping and fit seed, including s_cf. Verify W zero, L3 zero and all four L2,A1 patterns in training, sufficient for rank three. Other scenes including the ladder and the learned smoke fits use other estimators.
* An ordinary row partition cannot remove a group larger than ceil(n/K). Otherwise directly require that its rows have at least two distinct assignment labels. This shortcut is never used for stratification or clusters. See src/cleverly/learners/crossfit.py 1320–1364. Clustered S2C is intercept-only. refuter_calibration_longitudinal.py 57–84, 550–560 uses complete, unweighted law E, binary intercepts, including placebo, negative control and subset refits. All have more than 36 rows. The intercept proof below applies to every assignment, even after treatment replacement.

## Numerical checks

Review src/cleverly/longitudinal/structural.py 2818–3109 and 3363–3441 against the candidate. Every eligible column is already 0/1. Ordering and ordinary accumulation are unchanged. For binary intercept with integer counts a,b a tie requires (a−5)(b−5)=25, hence at most 36 observations. Otherwise the gap is at least 1/n, far outside the candidate decision window for these sample sizes (even at 200,000 the scalar relative window is below 2e−9). An absent level fails earlier or produces no table. K and all active modifier tables are checked separately. For S2W verify both arm sizes ≥44 with weights between 0.5 and 2. Kish is at least count times min/max, hence ≥11 even after normalization. Exact population fits use one fold, the floor off and positive finite law probabilities far above the tiny-square cutoff. Confirm this independently in the law definitions. No study weights approach that cutoff.

For active floors, at least 11 observations per pattern and arm imply information ≥5.5. A saturated contrast has reciprocal variance 1/(1/a+1/b), also for any nonreference level in a multinomial cell. Restricting to additive contrasts can only decrease variance by weighted projection. For smaller counts compare the base function extracted by git show to the candidate helper and floor decision, including exact arithmetic, with full counts in lexicographic order. Synthetic groups repeat each unit weight exactly. No tolerance for a changed decision.

In the floor-off panels verify the helper separately. Positive counts everywhere give the same floating calculation. In binary cells the scalar contributions lie between 1/2 and n/4. The largest design is the three-row additive matrix with squared condition number below 14, so the Jacobian condition number is at most 7n, below the exact-fallback trigger even at thick n. Multinomial intercept information has inverse diag(1/n_j) + 11'/n_0 of norm at most three, and information norm at most n. Zero pattern counts or zero arm counts invoke a direct old/new helper comparison on the observed table, including singular and dependent designs. A single observed treatment level yields no table. Only the value enters the helper, never its attribution tuple. The disabled floor cannot change a tie. A helper difference, even one bit, stops the audit.

## Controls and execution

Run test_impact.py from the library root with its venv. It uses synthetic cases only. A last-replacement loss, an equality at fold capacity, a changed helper and an altered floor decision must all be caught. A supported capacity case, an exact tie, a deficient helper and the distinct seed-pool size must pass. No sampling power, ladder or false-red calculation applies to a census.

Synthetic resume also must reuse a completed batch only on the same stack. The checkpoint and summary record platform, Python, NumPy, pandas, PyArrow, SciPy and scikit-learn. The fingerprint combines these with the script bytes, library commit and unit list. Stop on drift. Do not install, pin or change packages.

### Local Windows runner brief

After independent clearance, the owner supplies the approved plans SHA in $PLAN and absolute path of its clean detached checkout in $P. Use the isolated library worktree below. Dedicated run-only thread, all panels above once, no fits, smoke, study, edits or public output. Only the owner interprets discrepancies. Set $Resume to $false first time, $true only after an infrastructure interruption and confirmation the original process and workers have stopped. Never retry a discrepancy. Keep the original output and checkpoint worktree on resume. If the worktree was lost, the owner first clears stale Git worktree registration and restores a clean worktree at the last pushed checkpoint branch tip. If only output was lost the commands restore the pushed progress. A lost exit status or existing summary requires owner reconciliation before relaunch.

Run the following block in one native PowerShell session with the three inputs set. Keep the session active until exit, polling its command session in the foreground at most 180 seconds apart using write_stdin if it yields. Idle cloud machines can restart and kill jobs. Stay local. Each bounded wait pushes changed progress, and the last push includes the summary only on success. Batch size is at most 1,000. The snapshot allows Windows to replace the open file atomically. Separate logs and exit records survive each attempt.

~~~powershell
$ErrorActionPreference = 'Stop'
if ($PLAN -notmatch '^[0-9a-f]{40}$' -or !$P -or $Resume -isnot [bool]) { throw 'Missing runner inputs' }
$LIB = '47393417cc9bdc690abc7b8f79da4bee347ff203'
$L = 'C:\Users\erics\Documents\Projects\cleverly-tmle-x199-impact'
$P = (Resolve-Path -LiteralPath $P).Path
$C = Join-Path $HOME 'x199-impact-checkpoint'
$O = Join-Path $HOME 'x199-impact'
$branch = 'audit/x199-checkpoint'
$rel = 'rows/X199/checkpoint'
$D = Join-Path $C $rel
$python = Join-Path $L '.venv\Scripts\python.exe'
$scriptPath = Join-Path $P 'rows\X199\impact.py'
Set-Location -LiteralPath $L
function Invoke-AuditGit($repo) {
    $lines = & git -C $repo @args
    if ($LASTEXITCODE -ne 0) { throw "Git failed $LASTEXITCODE $args" }
    $lines
}
function Get-CheckpointTip {
    $line = Invoke-AuditGit $P ls-remote --heads origin "refs/heads/$branch"
    if ($line) { ($line -split '\s+')[0] }
}
function Confirm-AuditTree($repo, $sha) {
    if ((Invoke-AuditGit $repo rev-parse HEAD) -ne $sha -or
        (Invoke-AuditGit $repo status --porcelain)) { throw "Wrong or dirty tree $repo" }
}
Confirm-AuditTree $L $LIB
Confirm-AuditTree $P $PLAN
$tip = Get-CheckpointTip
if (!$Resume) {
    if ($tip -or (Test-Path $C) -or (Test-Path $O)) { throw 'Existing run' }
    Invoke-AuditGit $P worktree add -b $branch $C $PLAN
}
if ((Invoke-AuditGit $C branch --show-current) -ne $branch -or
    (Invoke-AuditGit $C rev-parse --show-toplevel).Replace('/','\') -ne $C) { throw 'Checkpoint path or branch' }
Invoke-AuditGit $C merge-base --is-ancestor $PLAN HEAD
if (!$tip) { $tip = $PLAN }
Confirm-AuditTree $C $tip
if ((Test-Path "$D/summary.json") -or (Test-Path "$O/summary.json")) { throw 'Reconcile summary' }
if (!(Test-Path $O)) { New-Item -ItemType Directory -Path $O | Out-Null }
if ($Resume -and !(Test-Path "$O/progress.json") -and (Test-Path "$D/progress.json")) {
    Copy-Item -LiteralPath "$D/progress.json" -Destination $O
}
New-Item -ItemType Directory -Path $D -Force | Out-Null
function Save-AuditCheckpoint([bool]$success) {
    if (!(Test-Path "$O/progress.json")) {
        if ($success) { throw 'Missing progress' }
        return
    }
    $source = [IO.File]::Open("$O/progress.json",'Open','Read','ReadWrite, Delete')
    try {
        $dest = [IO.File]::Create("$D/progress.json")
        try { $source.CopyTo($dest) } finally { $dest.Dispose() }
    } finally { $source.Dispose() }
    Invoke-AuditGit $C add -- "$rel/progress.json"
    if ($success) {
        Copy-Item -LiteralPath "$O/summary.json" -Destination $D
        Invoke-AuditGit $C add -- "$rel/summary.json"
    }
    if (Invoke-AuditGit $C diff --cached --name-only) {
        Invoke-AuditGit $C commit -m 'X199 save impact checkpoint' -- $rel
        Invoke-AuditGit $C push origin "HEAD:refs/heads/$branch"
    }
    $head = Invoke-AuditGit $C rev-parse HEAD
    Confirm-AuditTree $C $head
    if ((Get-CheckpointTip) -ne $head) { throw 'Remote checkpoint mismatch' }
    "Verified $head"
}
$env:OMP_NUM_THREADS = $env:OPENBLAS_NUM_THREADS = $env:MKL_NUM_THREADS = '1'
$env:VECLIB_MAXIMUM_THREADS = $env:NUMEXPR_NUM_THREADS = '1'
$env:PYTHONDONTWRITEBYTECODE = '1'
$log = "$O.$([guid]::NewGuid())"
[Environment]::ProcessorCount
$job = Start-Process -FilePath $python -WorkingDirectory $L -WindowStyle Hidden -PassThru `
    -ArgumentList "-u `"$scriptPath`" `"$O`" $LIB --workers 3" `
    -RedirectStandardOutput "$log.stdout.log" -RedirectStandardError "$log.stderr.log"
"PID $($job.Id) logs $log"
while (!$job.WaitForExit(150000)) {
    Get-Content -LiteralPath "$log.stdout.log" -Tail 1
    Save-AuditCheckpoint $false
}
$code = $job.ExitCode
if ($null -eq $code) { throw 'Missing exit status' }
Set-Content -LiteralPath "$log.exit" -Value $code
"Exit $code"
Save-AuditCheckpoint ($code -eq 0)
if ($code -ne 0) { throw "Report first error from $log.stderr.log" }
Confirm-AuditTree $L $LIB
Confirm-AuditTree $P $PLAN
Get-Content -LiteralPath "$log.stdout.log" -Tail 1
~~~

On permission denial stop and report immediately. On other checkpoint failures keep monitoring any live process in the original session using the bounded wait above and retain logs, exit and output. For server commit_refs failure use the Git data API in guide/environment.md and verify the remote files before any further push. Reconcile a dirty or unpushed checkpoint with the owner before resume. On resume check the first stdout count for reuse of the recorded batches. Report both approved SHAs, checkpoint tip, PID, logs, exit, fingerprint and totals or first error to the owner. Never dump data. Only the owner incorporates results through a plans PR.

Scratch: $O, $C and the exact $log.stdout.log, $log.stderr.log and $log.exit paths for each attempt. After verified final push and handoff the owner removes the checkpoint worktree with git worktree remove from the plans checkout, checks its exit, removes only those recorded scratch files and output directory after verifying resolved paths, then retires both isolated source worktrees. Leave the remote checkpoint until registration.
