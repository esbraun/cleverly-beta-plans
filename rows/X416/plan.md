# X416 — One runner and one reader for validation studies
Rev 2, 2027-01-01. Await independent reading before build.
Base ab7b9df6ae9d323ca24831803b1a2ad1e06a211b. Modules below live in tests/studies/evidence unless qualified. This revision supersedes conflicting prototype notes in tool.md and withheld.md.

## 1. Boundary

Tests only. New studies use Plan and the strict reader. New pilots, audits and replays use the shared runner even for one shard. Registered regeneration keeps its drivers, run guard, retries, witnesses, references and publication. Migrate old studies at their next substantive edit with identity tests. Only shared flag validation and the equivalent X405 extraction below touch existing readings.

Preserve every estimand, law, size, seed, stream, fold, interval, gate, margin, comparison, failure budget and red policy. No new scientific claim, public API, registration, plot, simulation or rerun. Under guide/cautions.md keep current labels, floors, warnings and withholding until X413. A caution accompanies a shown interval. No new caution, reason code or label work. A task label below names a loop.

Keep the X338 immutable evidence and X385 key checks, and the earlier drivers' interruption smoke and time reserve. No VM orchestration, database, extra fitting engine, old scratch migration or adaptive extension. A new stage binds the previous receipt digest.

## 2. One reading for every binary gate

N successful fits include W explicitly withheld and S=N−W shown. H counts shown events, k counts recorded losses, T=N+k requests. X405 calls N,k,T here M,L,N respectively. Require 0≤H≤S≤N and k≥0, all integers. A missing key or invalid observation is corruption, never a loss.

Require success on observed fits AND every allowed completion, plus every original failure bound and correction. For j hits, v withheld and k−j−v shown misses, j,v≥0 and j+v≤k, substitute (T,W+v,S+k−v,H+j) for (N,W,S,H). Never write completions into data.

| Leg | Observed | Adverse completion |
|---|---|---|
| delivered floor | H/N | H/T |
| shown floor | H/S | H/(S+k) |
| shown ceiling | H/S | (H+k)/(S+k) |
| unconditional worst ceiling | (H+W)/N | (H+W+k)/T |
| maximum withheld | W/N | (W+k)/T |
| minimum shown share | S/N | S/T |
| minimum withheld share | W/N | W/T |

Each fraction specifies integer inputs to the existing raw or confidence test. Preserve confidence, tail, strictness and precision. At fixed trials more hits increase both exact ends weakly. Adding a success raises them weakly and adding a miss lowers them weakly by binomial tail ordering. Thus replacing each lost withholding by a shown miss minimizes shown lower and by a shown hit maximizes shown upper. Delivered minimum needs j=0, worst upper j+v=k. Maximum withheld needs v=k, minimum v=0. Use endpoints only for proven monotone marginal decisions. Preserve all required witnesses. Enumerate feasible joint assignments for coupled, paired, subgroup or nonmonotone decisions, respecting common draws and unknown subgroup membership.

Declare population, indicator, status source, sentinel, legs, thresholds and rule per gate before drawing, even with expected W=0. No defaults. Apply equally to coverage, rejection and other events. Power uses delivered_floor. Size uses shown_upper for conditional size or worst_upper for unconditional protection. Availability gates count status directly using the last three rows. A ban (forbidden) fails for W+k>0, otherwise apply original legs.

Use delivered_floor, shown_upper or both (split). worst_band combines delivered_floor and worst_upper. shown_only uses specified shown legs plus a separate binding availability gate on the same population. Require an explicit positive minimum observed S for every shown leg, checked before completion. Preserve existing minima including one where only nonempty was required. S=0 fails event gates. With report publish N,W,S,H,k and delivered and shown rates, undefined shown at zero, no verdict. N=0 stops for a required cell.

H/N ≤ H/S ≤ (H+W)/N because H≤S. Selective withholding can improve a conditional result. Claim only shown performance there. Report counts and both rates even on green. Never infer the rule from a gap, apply it to another indicator by association or treat withheld zero as shown.

### X405 agreement and ownership

X416 after X405 extracts one pure binary_pairs(N,W,H,k,j,v) in tests/studies/evidence/inference.py. Validate counts and return the table's integer pairs at the specified completion, including undefined shown when its denominator vanishes. Use k=j=v=0 for observed. Apply the original S check outside the helper before any completion. reading.py selects legs. In that extraction replace X405's local F and R pair arithmetic in summaries, row_passes inputs and property clause read and candidates with calls to this function. Keep X405 judges, all j with v=0, witness names, complete-case requirement, 1% bound, no-shown failure, original zero/absent-flag delegation and all unrelated clauses. No second implementation or new gate in X405.

For split, v>0 leaves delivered unchanged at fixed j. Its shown upper is bounded by all k hits, already tested at v=0. Thus X405's witness set gives exactly the same binding decisions. This reduction cannot cover availability. Size and availability illustrate the common contract without adding X405 gates. C uses two-sided 99% Clopper–Pearson.

| Case | N,W,H,k | Both readings |
|---|---|---|
| Floor ≥.92 | 7992,8,7415,8 | low 7415/7992 .920025 → 7415/8000 .919058 fails |
| Ceiling <.92 | 7992,8,7281,8 | high 7281/7984 .919932 → 7289/7992 .920013 fails |
| Size ≤.08 | 2000,600,126,0 | high 126/2000 .078315 → 126/1400 .111483 fails |
| Withheld ≤.02 | 980,20,–,20 | raw 20/980 → 40/1000 fails |
| One lost | 99,0,90,1 | floor 90/100, shown ceiling 91/100, withheld max 1/100 |
| One withheld | 100,1,90,0 | floor 90/100, shown ceiling 90/99, withheld 1/100 |

## 3. Frozen declarations in shards.py

- Output(family,cell,replicate,arm) names one result. Use nonempty strings except optional empty arm. Distinguish implementations, terms, sides and controls.
- Task(label,cell,replicate,request,outputs,index) binds fit set, ordered direct and derived outputs and explicit shard. Request includes all coordinates, phase, stream, seed recipe, expected integer seed or null, options and ordered scenarios. Include fold, repeat, cluster, weight and contrast coordinates when relevant.
- Plan(run,commit,declaration,total,tasks,rules,losses) uses a fresh run ID, full SHA, positive total, unsplit ordered tuples, sorted gate bindings and mandatory refuse or account. Declaration covers study, implementation, mode, positive cap or null, versions, input and source hashes, external revision, configuration, schema, status and derivation maps, failure policy, gate definitions and membership. Validate output multiset against independent ranges with starts and counts or explicit IDs.
- Reject empty work or shards, duplicate outputs or checkpoint paths, inconsistent rules, invalid IDs, negative replicates and indices outside 1..total. Integer fields exclude bool. Use safe relative POSIX labels with ASCII alphanumerics, hyphen and underscore per component, one such component for implementation. Reject case-fold collisions.
- Embed decoded canonical JSON request and declaration bytes. Reject duplicate names, non-string keys, nonfinite or unsupported values, no repr fallback. Stream SHA-256 over versioned plan including assignments and rules, sorted compact UTF-8 JSON, ensure_ascii=False and allow_nan=False. Exclude local paths, process IDs, jobs, clock and deadlines.
- keys(shard=None) projects ordered tasks and checkpoints(shard=None) their replication.checkpoint_file paths. None retains unsplit order, otherwise require (index,total) with declared total. contiguous(position,count,total) = 1 + position * total // count for zero-based position. Encode other assignments explicitly. New registered shard_payloads and shard_checkpoints project these same keys and (label,cell,replicate) triples for tests/canonical/sharded_run.py, paths for primary_shards.py.

## 4. Ownership and recovery in shards.py

Use identity (version, run, commit, plan digest, index, total). Exclude hosts and machine lists from plan, digest, identity, receipts and checkpoint headers. Check the provisioned machine type against the brief. Keep a private atomic attempts.json list per root with operation, actual host, type and UTC start per restore and run invocation. Extend verified history on replacement. Include this side file by hash in snapshots only. Never publish host data.

On run, resume, restore and merge verify actual clean HEAD, versions, inputs and external checkout against declaration via call-time imports from tests/canonical/regenerate.py. Keep the sharded_run declared-run guard and separate smoke identity. One local writer with regenerate.host_lock in a dedicated sibling lock directory for run or restore. Translate only acquisition errors. No shared writable roots. Stop previous workers before takeover.

Stage new roots with identity and history beside absent destination then rename. Before reuse audit exact inventory and decode all finals. Allow gaps only before sealing. Reject symlinks, stray paths, duplicate names and unknown versions. Allow only declared scratch markers, counts and own temporary files. Seal last by atomic receipt of identity and ordered relative final paths with file SHA-256 after full census including failures. Reverify sealed roots, never repair.

snapshot(plan,index,root,dest) reads seal first. Freeze verified immutable finals and atomic history, include retry counts for unfinished keys. For live export the owning driver holds the lock, freezes the list before copying and excludes in-flight markers. An in-flight attempt is not a known kill. After death normalize markers under lock first. Stage verified copies, bind identity, sealed state, exact subset and hashes in manifest last, rename to absent dest.
restore(plan,index,source,dest) requires stopped workers and absent destination. Check manifest, exact inventory, hashes, headers and any seal against fresh plan. Stage copies, recheck, extend history and rename. Keep seal if present. Partial permits resume only. Never overlay, chain, edit source or replace surviving outcomes.

merge(plan,roots) is read-only. Compare the sequence's (index,total) multiset with 1..total before conversion to a map, even for zero roots. Verify every identity, seal, inventory, digest and outcome before streaming (Task,value,failure) in unsplit order, success XOR record. No fit or fallback. Treat bad hashes or decode as Invalid checkpoint, absent seal as Incomplete shard and inventory differences as Checkpoint mismatch.

Only in scoped loops defer replication.fit_replicates' two stops to merge. Seal even a locally all-failed shard, recording failed positions by label and cell, verified against outcomes. Across all shards in original order raise SystematicFailure for the first 20 all failed in any fit cell within a label, then RuntimeError for an entire failed label, preserving first messages and core order within each label. Never use shard prefixes. Fatal errors still propagate immediately.
For losses=refuse expose diagnostics and stop publication on any record. For account return rows and validated records for §2 and declared failure clauses. Require a predeclared loss treatment for every other statistic too. Reject incomplete accounting. Neither policy overrides the two stops, exhaustion, existing red decisions or a failed census.

## 5. Scoped execution

run(plan,index,root,*,seconds,execute) returns paused or complete. In label first-appearance order call execute(label,keys,root) once per nonempty shard label under replication.checkpoints(root), recording(implementation) without auxiliary witness and private scoped(scope) with finally reset. Require one fit_replicates or fit_properties call on precisely those tasks. Before dispatch match actual ordered keys, label, implementation, root, seed adapter and scenarios including semicolon-joined property/cell names with derived children. Keep study draw, fit, validation and failure classification. No substitute, spill or alternate root.

In replication.py extend _Plan with optional immutable worker binding, default None. Pass explicitly to workers, keep full list in parent. Preserve unscoped behavior and checkpoint bytes. Share scoped codec with shards.py. Gzip one canonical JSON header line then original pickled outcome. Header binds identity, implementation, label, fit cell, replicate and SHA-256 of uncompressed payload. Verify exact fields, gzip EOF and checksum before decoding. Trusted scratch only.

Keep .started before work. Write unique same-directory temporary, close gzip, flush and fsync underlying file, close then os.replace under exclusive ownership. Sync directory on POSIX, surface Windows sharing failures. Verify and reuse existing finals, never overwrite. Same primitive for metadata and kill counts. Clean only known temporaries after exclusion. Keep _count_kills and singleton retry. A marker is never a result.

Set deadline=time.monotonic()+seconds on entry, finite nonnegative seconds. For each scoped _pool call use one Parallel(n_jobs=max(2,jobs),return_as="generator",pre_dispatch="n_jobs",batch_size=1). Source checks monotonic time before every yield including isolated singleton retries. At expiry end the source normally. Count admissions before yielding. Consume ordered results against the task prefix without strict zip against the full sequence. Reject extra results and count mismatch after draining. Never split into waves.

Preserve _run kill detection, checkpoint reload and reduced concurrency on BrokenProcessPool. Run one ordered scoped task sequence per label without the local prefix split. Check time again before retry, pool and label. On a short prefix raise private Paused after draining, before indexing missing results. Catch only at run boundary. If all finals verify and census is complete seal even after expiry, otherwise return paused without receipt. Zero admits nothing. Reserve time for admitted tasks, checks, snapshot and shutdown. No hard wall or cumulative CPU guarantee.

## 6. Strict reading

reading.read(plan,rows,failures,*,identify,validate) returns Checked(rows,failures,counts) preserving raw types and order. Require unique columns, typed nonmissing IDs via identify(row), no duplicate JSON names. Check each merged task's direct outputs locally before deterministic expansion, then the whole table once. For saved inputs start with untouched rows and records. Never filter, coerce, join or aggregate before census.

Validate failure class, implementation, group_id, scenarios, replicate, attempt and seed against one declared fit. Expand each loss once to all children. Block audits map source records against original fit keys separately from audit tasks. Compare successes plus expanded failures to expected multiset including absent families. Refuse overlap, wrong requested or failed stamps and exhausted cells. Only stamp new data. Keep schema.py, failures.py and property_failures.py checks, corrections, witnesses and routing for registered readers.

validate(row) checks target, phase, truth, status, arm, terms and gate inputs. Return (gate,withheld,hit) tuples matching independently declared membership exactly, including subset predicates. Require explicit valid status. Shown events need valid bits, finite ordered applicable limits, finite truth, positive SE where required and agreement with the original comparison on its declared scale including existing tolerances. Withheld events require absent applicable limits and declared missing or zero sentinel only. Validate references separately. Preserve raw components. Count rows require integer 0≤covered≤shown and failed+withheld+shown=requested, one declared observation per data set and scenario. Never fabricate fits. Use Checked counts in verdicts and matching failure clauses.

In properties.py replace _flags truthiness with shared scalar validation before coercion. Accept Python and NumPy booleans and real integer or floating scalars exactly 0 or 1, return the same float array. Raise ValueError on everything else, including gaps, infinities, complex, text, pandas NA and 1−1e−12. Check both columns before any summary sum. Keep missing withheld bits out of this API, use validated counts for gates.
In tests/unit/test_evidence_framework.py set rejected[5]=0.0 in test_a_cell_summary_is_the_summary_of_the_cells_records, keeping the estimate NaN. Add test_cell_summary_refuses_invalid_flags parameterized over covered and rejected and each invalid value. Assert ValueError through cell_summary and identical valid summaries.

Raise ValueError with stable messages. Use relative paths and sorted full lists with multiplicities. Preserve core fatal errors and stop on IO failure. No publication until all checks finish.

- Invalid plan at {field}. Missing withheld rule for {gate}. Shard {i}/{n} is already owned.
- Checkpoint {path} differs in {field}: expected {want}, got {got}. Invalid checkpoint {path}. Incomplete shard {i}/{n}. Restore needs an absent destination.
- Shard mismatch: missing {ids}, repeated {ids}, foreign {ids}. Substitute Row for outputs or Checkpoint for paths.
- Invalid coverage at {id}: {field}. Invalid row at {id}: {field}. Invalid failure at {id}. No surviving fit for {cell}. Recorded fit failures prevent publication: {ids}.

## 7. Build controls after review

Add tests/unit/test_study_shards.py and test_study_reading.py to ONCE in tests/tiers.py. Standalone tests on locked 3.13 with tmp_path, one numerical thread, no network or study draws. Start with failing controls from faults.md. For existing guards remove the guard as mutation.

- test_plan projects 5 and 2 keys across three shards, two labels, paired and derived outputs and all request coordinates. Mutate owner, child, cap, path, index and empty shard.
- test_binding changes run, real HEAD, inputs, declaration, total, seed, phase, request and policy independently. Transplant same-name checkpoint. test_shards reverses, drops, repeats, substitutes, adds 3/2, mixes totals and passes zero roots.
- test_restore moves a partial shard to another host of the same type and merges with an unchanged shard, four keys total. Check history, corrupt member, missing middle, sealed gap, existing destination and wrong index.
- test_interruption kills a child after temporary flush, resumes against clean results and counts reuse. Inject receipt failure and competing owner. test_limit uses fake time mid-source, zero, retries and resume. Assert ordered prefix, drain and exact admission count.
- test_failures checks both policies, one FloatingPointError in four alone on its shard, invalid_result, fatal draw, TypeError, worker death, all failed and first 20 failed across shards. Compare unsplit, retain property records for two cells plus derived control, reject deleted or retried losses.
- test_rows drops a family, shifts IDs, injects foreign arm, duplicates, nulls, fractions, invented failure, overlap and missing gate membership. Assert complete diagnostics.
- test_hits exercises both boolean types, 1−1e−12, text, pandas NA, NaN, infinities, null, 2, missing column, wrong truth or hit, inverted or absent limit and separate hidden hit.
- test_withheld covers every §2 example, both verdict paths, W=0, S=0, minimum two versus one shown miss in 1000, equality, forbidden loss, missing rule and joint completions. Compare all splits with independent beta quantiles including edges. Test X405 absent and zero flags and unchanged witnesses.
- test_legacy checks unscoped bytes and scope reset after exceptions. Run test_replication.py too.

Add a size boundary mutation. 130/2000 gives .080514 above .08. One missing rejection skipped by sum with denominator intact gives .079965 and passes. Refuse before aggregation. Explicit withholding gives 129/1999 with upper .080004526, still red even though four decimals show .0800. A recorded loss must also test 130/2000. Never compare rounded endpoints.

Split test_identity by artifact. On one machine compare direct and tool routes byte for byte via manifest.csv_text in original order, no pinned hash or tolerance. Use probes/compare.py block audits with actual indices and reverse merge. X395 static_arm_rr_interval rows.parquet by law × role, one shard, 32000 rows and score. X353 thin_node_supplement property-replicates.parquet with property-failures.csv by cell × contiguous third, three shards, 212994 rows, 58 failures × seven outputs and gate_table. Compare all 45 committed keyed decisions separately. Archived float strings can differ. Swap two rows as negative control.

## 8. Documentation and decision

In guide/studies.md under Design rules require ordered declarations before drawing, strict reading, both selectors from Plan, auxiliary runner even for one shard, exact keys, interruption smoke and bad merge. Brief run ID, commits, digest, machine type, time reserve, snapshot location and merge owner. Migrate at next substantive edit.
In docs/development/method-benchmarking.md under Registration and acceptance describe registered driver retention, run/snapshot/restore/merge, stopped-worker replacement on same type, sealed-only merge, loss policies, read before summary, strict indicators and §2 table with conditional versus unconditional claims. No generated page changes.

guide/studies.md under Design rules must also require a separate would_cover field and reference limits for hidden-interval diagnostics, never the delivered hit. Preserve working_model_few_events today evidence this way in a future adapter. In snmm_few_rows separate attempt counts, former and kept readings. Never infer final withholding from an attempt count.
In tests/docs_map.py add a study tools area alongside “registered studies and their status” for the new modules and tests linking method-benchmarking.md.

Budget 30 seconds synthetic and 90 seconds artifact tests combined, one study at a time with ordered CSV blocks under 700 MB per process. Keep CI caps. Require full-ci on full checkout for shared validation. No study CPU or Google dependency.

After independent reading build declaration and reader with X405 parity first, then scoped core and recovery, identities, docs and CI. Require independent review before use. Stop on any unexplained route difference, changed verdict, missed mutation, wrong reuse, ambiguous failure mapping or partial publication. No tolerance or rescue rerun. Rechallenge rule changes and park unresolved second-round blockers for owner decision.
