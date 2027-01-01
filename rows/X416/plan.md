# X416 — One runner and one reader for validation studies
Rev 1, 2027-01-01

## 0. Evidence and decision

Build after independent challenge. Base tmle 30b943026fc284e62460c41dbef16d36a088a5e0.
Library paths below start in tests/studies/evidence unless qualified.

- scope.md fixes the boundaries. inventory.md maps 30 module definitions, 24 paired with payload selectors, plus other checkpoint writers and readers.
- x338-study-reading.md:28–30,46,65 and x338-audit-script-reading.md:13–20,49,69 motivate exact output identity, retained evidence, machine binding and immutable saves. The current X338 checks more than that review's version.
- plans rows/X385/replay/replay.py:30–68,131–210,212–272 binds sources and keys, checks matching sides and publishes a completion record. Keep those ideas, leave injection, SQLite, Unix locks and assertions behind.
- Plans 334bd59841c1 study-driver-sources/README.md:3–16,34–60, x313/f.sh:16–31 and x313/fdrive.ps1:54–64 concern VM orchestration. Borrow the interruption smoke and time reserve only. Some scripts are reconstructions.
- CLAUDE.md:52–113, docs/development/method-benchmarking.md:75,133,481–534,613–627,680–719 and docs/development/testing-strategy.md:192–219,400–415,452–465 govern failures, evidence, resume, migration and CI.
- Plans guide/studies.md:13–40,97–150,281–367, guide/early-challenge.md and guide/step-prompts.md §1 govern review, placement, sizing and registration.

## 1. Boundary

Ship a tests-only Python API. New studies use one finite shard plan and strict reader. New pilots, replays and audits run through its runner, also for a single shard.
Registered regeneration retains the existing driver, run key, worker retry, failure accounting, references, provenance and publication. New registered studies project their property selectors from Plan and validate before verdicts, as in §3.
No existing study moves in this change. Migrate one at its next substantive study edit, with that row's declaration and identity test. No new estimator, option, support label, reference, plotted result, public API, migration of old scratch or change to old gates.
No VM launcher, transfer service, append log, shared database, global CPU cap, adaptive scheduler, automatic stage choice or second fit engine. An extension is a new declared stage with the prior receipt digest as input.

## 2. Reading coverage

No estimand, identification, influence curve, remainder, interval formula or scientific claim changes. No linear-remainder case applies.
For N successful fits in the declared population let W be explicitly withheld, S=N−W shown, H observed hits. Failed fits remain separate.
Delivered coverage is H/N. Shown coverage is H/S when S>0. The unknown all-fit coverage if every interval had been available is in [H/N,(H+W)/N].
H/S lies in that range since H≤S. It cannot certify the hypothetical upper bound under selective withholding.
Binomial endpoints at fixed denominator are monotone in hits. Use the declared confidence procedure on the following (hits, denominator) pairs, preserving strict vs inclusive thresholds.

| Declared rule | Lower leg | Upper leg |
|---|---|---|
| forbidden | (H,N) | (H,N), refuse W>0 |
| delivered_floor | (H,N) | none |
| shown_upper | none | (H,S) |
| split | (H,N) | (H,S) |
| worst_upper | none | (H+W,N) |
| worst_band | (H,N) | (H+W,N) |
| shown_only | (H,S) | (H,S), restrict to declared legs and require a separately declared availability check |
| report | publish both rates with N,S,W,H | no verdict |

A two-sided gate needs both legs. Use split for delivered minimum plus shown ceiling. Use worst_upper or worst_band for a claim robust to arbitrary unseen outcomes. Never write imputed hits into saved rows.
No shown observations fails every coverage gate. For reporting return undefined shown rate. No survivors stops. Apply the same pairs to every loss completion in the study's failure clauses. A binary loss completion with k losses and j hits uses N+k, W, H+j for j=0..k. Keep joint completions for paired, subgroup or nonmonotone gates.
X405 independent-plan-review.md:14–51 and tests/studies/asymmetric_wald_properties.py:591–594 support split. At N=1000,W=10,H=915 the raw control <.92 passes on delivered alone but fails on shown. At H=910 shown passes and worst_upper fails. See withheld.md.
A study declares a rule per gate even when it expects W=0. No inference from the observed gap or the word “control”.

## 2a. Early challenge

1. Can it work? Before this draft faults.py reproduced NaN and infinity as 1, a silent torn append and cross-run reuse. probes/check.py then recovered after a real kill. probes/compare.py retained all rows and verdict bytes on two complete saved inputs. No oracle study is needed.
2. Folds, repeats, clusters, weights and contrasts remain study-owned. Covered as distinct request and output coordinates in test_plan. Refit sides and stored copies are covered by test_binding and test_restore. Empty plans and all-lost cells refused. Unconverged status requires an explicit adapter rule or refusal. No change to estimator behavior.
3. Hard cases include 212,994 rows, 5,992 withheld, 58 failures each affecting seven outputs, reverse shard order and process death during gzip output. See probes/results.md. The archived numeric CSVs themselves differ slightly from direct local BASE recomputation. Decisions match all 45.
4. Stop without shipping on one unexplained direct-vs-tool byte difference, undetected mutation, wrong reuse, uncertain failure mapping or partial publication. No tolerance or rerun to rescue it. An unresolved blocker after the second challenge round parks this tool for owner decision.

## 3. Code by file

### New shards.py

Use frozen dataclasses with tuples. Keep separate logical request, fit checkpoint and output identities.

- Output(family, cell, replicate, arm) uses nonempty strings except arm may be empty. Encode distinct targets, terms or sides in these fields. A label is a loop, cell in Task is the fit set. Use a distinct family for each implementation when reading paired tables.
- Task(label, cell, replicate, request, outputs, index). request is canonical JSON bytes of all key coordinates including phase, stream, seed recipe, options and side. outputs is the ordered tuple of expected Output values including derived children. index is 1-based.
- Plan(run, commit, declaration, machines, tasks, rules). run is a fresh nonempty run ID, commit the full library SHA, machines an ordered tuple of assigned stable host IDs, tasks in unsplit order. rules maps each declared gate to §2 via sorted tuples. declaration is canonical JSON bytes containing study, implementation, mode, positive cap or null, versions, input and external source hashes, external commit if used, configuration, output schema, gate IDs, thresholds, status mapping and derived mapping.
- Validate independent declaration of cell ranges against flattened outputs. Include start as well as count, noncontiguous sets as explicit IDs. Refuse duplicate outputs even across labels, duplicate checkpoint paths, inconsistent gate lists, missing rules, invalid indices, unassigned keys, empty shards, zero counts, bool or noninteger IDs, negative replicates, unsafe label components or implementation. Use POSIX relative labels, ASCII letters, digits, underscore and hyphen per component. Refuse case-fold collisions.
- Embed decoded request and declaration objects in the hash input. Canonicalize once, reject repeated JSON names, non-string keys, NaN, infinity, sets, callables and repr fallback. Use UTF-8, sorted keys, compact separators, ensure_ascii=False, allow_nan=False. SHA-256 the versioned canonical plan including assignments, ordered tasks and rules. Stream hashing by task, never include local paths, PIDs, jobs, elapsed time or the current deadline.
- Plan.keys(shard=None) returns tasks in plan order. Plan.checkpoints(shard=None) projects relative paths through replication.checkpoint_file at replication.py:302. shard is None or (index,total) with exact declared total. Provide contiguous(position,count,total) = 1 + position * total // count on 0-based positions. Other assignments are explicit data, including modulo, last-only labels and arm expansion.
- New registered property modules implement shard_payloads via keys and shard_checkpoints via the same tasks' (label,cell,replicate) triples for tests/canonical/sharded_run.py:146–161. For None construct one partition retaining the identical unsplit order. Modules on tests/canonical/primary_shards.py:203 use paths. Do not move the primary phase or change either driver.

run(plan, index, root, *, machine, seconds, execute) returns "paused" or "complete". machine comes from the brief's stable machine ID checked against the local host identity by the entry point, never read from restored data. Pin each started shard to one host. Distinct shards can have different hosts.
Verify actual clean HEAD and versions against plan on run, resume, restore and merge using tests/canonical/regenerate.py:392,410,449 locally imported at call time. Validate input hashes and external checkout too. Preserve existing declared-run guard at tests/canonical/sharded_run.py:189. Smoke has its own run and plan.
Use the provisioned machine token from a host-local file outside snapshots, read by the entry point and compared with machines[index-1]. Keep host names and private settings out of published artifacts. Use a dedicated sibling lock directory per root and tests/canonical/regenerate.py:552 host_lock for run and restore. One local owner. Require stopped old workers before relaunch. Wrap lock acquisition errors alone as the ownership refusal. No shared writable roots.
Initialize an absent root by staging identity then renaming a sibling directory. An existing root must have matching identity. Audit inventory and every existing final before new work. Never repair conflicting or corrupt finals. If sealed, verify and return, never repair. Allow missing finals only for an unsealed run.
For each nonempty label in first-appearance order call execute(label, keys, root) once under replication.checkpoints(root) and recording(implementation). It calls fit_replicates or fit_properties on those exact Task keys with the study's draw, fit, validation, cells and seed adapters. No spilled samples, substitutes or alternate checkpoint roots. Preserve existing error classification.
Specify the expected integer seed or null and ordered scenario names in each request. For a property task use the semicolon join of family/cell names including derived cells (replication.py:1189–1222). Require exactly one matching loop invocation per label. Check actual ordered tasks, implementation, label, root, scenarios and seed adapter results against declaration before dispatch. Pass immutable scope to workers, never rely on their inheriting contextvars.
No loss may vanish. Preserve the failed outcome for merge even if the core raises. A systematic prefix or all-failed loop remains fatal. For auxiliary property loops leave witness unset, retain records and stop publication on any loss. Registered witness collection remains in the original driver.

### Narrow additions in replication.py

- At 221,339,580–653 add private context manager scoped(scope) with token reset in finally and an optional field on _Plan, default None. Define the worker-side immutable binding here to avoid a circular import. Carry identity, expected loop and deadline. Keep the full task list in the parent only. Unscoped behavior and pickle format stay byte-identical.
- At 390,452 share scoped encode/decode with shards.py through functions in replication.py. Gzip content is one canonical JSON header line then the original pickled outcome bytes. Header fields are version, run, commit, plan digest, machine, index, total, implementation, label, fit cell, replicate and SHA-256 of uncompressed payload. Validate exact fields, identity, gzip EOF and checksum before pickle.loads. Refuse unwrapped, truncated or swapped files. Trusted scratch only. Hashing detects accidental damage, it does not authenticate a pickle.
- Before worker save write .started as today. Write unique temporary in destination directory, close gzip, flush and fsync underlying file, close, then publish under exclusive ownership with os.replace. Verify existing finals and reuse, never replace a survivor. Sync containing directory on POSIX. On Windows close all handles before replacement, surface sharing errors. Use the same publish primitive for identity, kill count and receipts. Clear only recognized task temporaries after owner exclusion, keep _count_kills and retry at 470–484,525–577. Never mistake a marker for a result.
- At 486–501 add a scoped branch to submit consecutive waves of max(2,jobs) through the same Parallel pool, checking time.monotonic before each wave including isolated retries. Keep isolated retry a singleton. Preserve the single call's prefix and all-failed checks at 651–676. No slicing the fit loop into independent batches.
- Set deadline on entry from finite nonnegative seconds. Drain any admitted wave, raise private Paused before another wave or label on expiry. Catch only at run boundary. Seal if all work and checks finished, otherwise leave no receipt. Zero seconds admits nothing new. This is an admission deadline. Budget for the last wave, validation, snapshot and shutdown. No assertion of a hard wall or cumulative CPU cap.

### Publication, restore and merge in shards.py

- Identity includes version, run, commit, plan digest, machine, index and total. Final receipt adds ordered relative paths and SHA-256 of each file. Write it last only after exact census and full decode, including recorded failures. Ignore only recognized scratch markers and temporaries for declared tasks. Refuse stray paths, duplicates, symlinks, bad digests and unknown versions.
- snapshot(plan,index,root,dest) copies a frozen list of verified immutable finals into a new sibling stage, never raw live temporaries. Read seal first, bind sealed state, identity, exact subset and file digests into manifest last. Rename to absent dest. A partial snapshot is resumable only. No incremental chain, concatenation or mutable progress counter. Snapshot after worker death only after normalizing markers via the core and include normalized retry counts for unfinished tasks under the lock. For live export include immutable outcomes and the atomic retry count per unfinished task, with each count file covered by the manifest. An in-flight attempt is not a known kill.
- restore(plan,index,source,dest,*,machine) requires absent destination, manifest and expected host. Verify exact inventory, hashes and each header against fresh plan, then stage verified copies, recheck and rename. Never write to source, overlay, fill a manifest gap, discard a conflict or turn partial into complete. Keep the original seal when sealed.
- merge(plan,roots) takes a sequence. Read identities without dict conversion of the sequence. Compare the multiset of (index,total) against 1..len(machines) and expected total, also for zero inputs. Then verify every identity, receipt, file set, digest and outcome. Map checksum or decode errors to Invalid checkpoint, absent receipt to Incomplete shard, and manifest differences to Checkpoint mismatch. Return ordered (Task,value,failure) triples by unsplit plan order, success XOR record. Read only, no fit, no fallback to another directory. Stream values after validation for large runs. No output publication until strict read finishes.

### New reading.py

- read(plan, rows, failures, *, identify, validate) returns Checked(rows, failures, counts) preserving raw values, types and order. For auxiliary merge keep rows grouped by originating Task until the direct-output check passes. Use read once on the complete expanded table, with the same validated failures. For saved input use the supplied frame and record table directly. identify(row) gives Output from raw typed fields. validate(row) checks study-specific target, phase, truth, status, arm, required terms and gate inputs and returns a tuple of (gate, withheld, hit) observations. Declare expected gate membership per output or a checked study predicate for subsets. For count rows such as X412 use one observation per data set and scenario, validate integer counts, 0 ≤ covered ≤ shown and failed + withheld + shown = requested in the adapter, then compute the declared flag. Do not invent per-fit rows. No gate can disappear silently.
- For merged data check each task's direct outputs locally, then run study-owned deterministic derivations and check the full multiset. For committed data check the full multiset with independently declared ranges. Require unique column names and no missing identity fields. Check types before conversion, include null groups, no coercion, filtering, join or aggregation before census. Reject duplicates in JSON at decode.
- Validate failure class, implementation, group_id, scenarios, replicate, attempt and seed against exactly one task (replication.py:363). Expand once to every expected output including derived controls. Compare successes plus expanded failures against declaration, reporting all missing, repeated including success/loss overlap, and foreign IDs with multiplicities. Reject a whole missing family, a zero-survivor cell and mismatched requested or failed stamps.
- Auxiliary callers get a diagnostic failure list but no publishable verdict on a loss. Registered readers call schema.py:120 and failures.py:340,1105,1151 for primary rows or property_failures.py:235,270,3092 for properties, retaining existing corrections, witnesses and red-cell routing. Use the original recording witness path at replication.py:952–1026,1645–1664 for registered fits. Only stamp newly generated rows. Never restamp loaded files.
- Require numeric finite 0/1 or actual boolean for every indicator. Reject strings and pandas missing values. For shown intervals require valid hit, finite truth, finite ordered endpoints when declared and equality to inclusive coverage on the declared scale. Require finite positive shown SE when applicable. For withheld require explicit known status, absent limits and absent hit or declared zero sentinel. Validate alternate reference intervals independently. Keep raw statuses, both limits and all components a verdict reads.
- legs(rule,N,W,H) returns the §2 integer pairs or no-shown failure. Apply exact study interval/threshold functions to each pair, including matching property clauses (property_failures.py:1061). Caller must use Checked counts, never truthiness at properties.py:942. Do not change that legacy conversion globally. A report-only gate emits no boolean.

### Refusals

ValueError with these sentences, interpolating paths relative to root. Sort all lists, including a count for repeated IDs. Existing core fatal exceptions propagate unchanged. IO errors stop without publication.

- “Invalid plan at {field}.” “Missing withheld rule for {gate}.” “Shard {i}/{n} is already owned.”
- “Checkpoint {path} differs in {field}: expected {want}, got {got}.” Use identity as path for root or checkout differences.
- “Invalid checkpoint {path}.” “Incomplete shard {i}/{n}.” “Restore needs an absent destination.”
- “Shard mismatch: missing {ids}, repeated {ids}, foreign {ids}.” Same sentence starting “Row mismatch” for outputs or “Checkpoint mismatch” for paths.
- “Invalid coverage at {id}: {field}.” “Invalid row at {id}: {field}.” “Invalid failure at {id}.” “No surviving fit for {cell}.” “Recorded fit failures prevent publication: {ids}.”

## 4. Tests and cost

Add tests/unit/test_study_shards.py and test_study_reading.py to ONCE in tests/tiers.py:79 alongside replication at 387. Declaration, artifact and harness behavior on locked 3.13. Use full-ci for shared evidence. No network or study draw. Use standalone ungrouped tests, one numerical thread and pytest tmp_path. Targets below are budgets, not measured CI times.

| Test | Witness and deliberate mutation that must fail |
|---|---|
| test_plan | Counts 5 and 2 over 3 shards, two labels, paired outputs, fold/repeat/cluster/weight/contrast coordinates. Change one owner or drop a derived child. Check exact ordered projections, collisions, invalid cap and empty shard. |
| test_binding | Two runs same paths. Vary each of run, real HEAD, declaration, input, seed, phase, machine, total and request independently. Remove one field comparison. Include same-name file transplant and conflicting source digest. |
| test_shards | Reverse order, drop 2, repeat 1, append 3/2, wrong total, empty list, equal-count substitution and extra file. Convert sequence to set before counting. |
| test_restore | Snapshot partial, changed member, missing middle, sealed gap, stale snapshot onto populated root, surviving final unchanged. Replace exact inventory by existence of first file. |
| test_interruption | Kill child after temp flush before publish, resume, compare with clean and verify no surviving fit reran. Write directly to final as mutation. Also inject receipt replacement failure and concurrent owner. |
| test_limit | Fake monotonic clock crosses limit during first wave, no second wave, resume. Remove pre-wave check. Compare failure prefix with uninterrupted core. |
| test_failures | One FloatingPointError among four, invalid_result, fatal draw, TypeError, all failed, 20 failed prefix, worker retry. Delete one failure or retry it on resume. Check properties with two cells plus derived control and recording. |
| test_rows | Omit whole family, shift IDs, foreign arm, duplicated key, null ID, fractional ID, overlap and invented failure. Replace multiset with length. Check full offending lists. |
| test_hits | NaN, infinities, null, missing column, string zero, 2, inverted or one missing limit, wrong target or recomputed hit. Substitute bool(hit). |
| test_withheld | §2 examples, W=0, S=0, missing rule, one lost, exact threshold. Substitute delivered denominator on upper leg. Compare every split to manual pairs, including the accounting clause. |
| test_identity | Read tests/canonical/static_arm_rr_interval/rows.parquet by law × role (one shard) and thin_node_supplement/property-replicates.parquet with property-failures.csv by cell × contiguous third (three shards). Use one audit task per block as in probes/compare.py, reverse roots and compare exact manifest.csv_text at manifest.py:481 for rows, static_arm_rr_interval.py:176 score and thin_node_supplement.py:586 gate_table. Swap two rows. Check committed decision columns too. No fixture files copied into source. |
| test_legacy | Unscoped checkpoint round trip plus scoped call followed by unscoped call after exception. Leak the scope token. Run existing tests/unit/test_replication.py too. |

Budget 30 s for synthetic checks, 90 s for both artifact checks combined on CI, under 700 MB per process by reading one study at a time and comparing CSV in ordered blocks. tests/ci-budget.json caps a unit at 1,500 s. No cap increase. Keep artifact fixtures in separate tests. Use full checkout on CI.
BASE controls are in faults.py and faults.md. For already-correct guards the mutation removes protection. Do not expect BASE to fail those controls.

## 5–6. Studies, plots and assessment

Zero study CPU-hours. All registered results unaffected because the new scope is opt-in, old selectors, readers and gates unchanged. No simulation, registration, power calculation, release-note claim, public operation, assessment, plot, capability kind or roadmap edit. No rerun reason. For later migrations apply docs/development/testing-strategy.md:452 and the study's own design review.

## 7. Documentation to insert

Plans guide/studies.md under “Design rules”:

> New studies declare one ordered shard plan and use the shared strict reader. Use the shared runner for pilots, replays and audits, including a single shard. Register every fit key and output, failed-fit rule and reading of withheld intervals per gate before drawing. Check the exact keys, a stopped and resumed shard and a bad merge in the design test. Brief the machine assignment, run ID, commits, declaration digest, time reserve, snapshot location and merge owner. Never combine checkpoint histories. Move an existing study when it is next changed.

docs/development/method-benchmarking.md under “Registration and acceptance”:

> Build both shard selectors from tests.studies.evidence.shards.Plan. Keep registered regeneration on its driver. For auxiliary runs use run, snapshot, restore and merge from that module. Resume under the same declaration, checkout and assigned host. A pause leaves only finished outcomes eligible for reuse. Only a complete set of sealed shards may be read. Use tests.studies.evidence.reading.read before summarizing saved rows. Reconcile every declared output with one success or one recorded loss. Reject invalid hits. Declare whether withholding is forbidden, reported, or judged by delivered, shown or worst-case coverage. A delivered floor counts withheld as misses. A shown ceiling uses its own denominator and interval. For a ceiling robust to arbitrary withholding test the all-covered completion too. Apply the same rule to failure accounting.

Add an area in tests/docs_map.py beside line 862 for the new evidence modules and their two tests pointing to method-benchmarking.md. No generated evidence pages change.

## 8–9. Order and questions

Independent challenge first. Then declaration and reader with failing controls, scoped core hook and runner, kill and restore tests, both identity tests, documentation and CI. Independent review of finished change before use. A rule change needs another challenge. No self-clearance.
Use strict rejection for malformed hits because a blanket miss can help a control. Use soft admission limits because abrupt termination cannot promise completion of a running fit. Use existing local scratch trust only. No unresolved owner choice or Google dependency.
