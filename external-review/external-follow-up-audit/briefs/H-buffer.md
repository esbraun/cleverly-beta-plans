# H · Do the two narrow mediation fits hold more than eight full designs?

## Question and frozen scope

This is a supplemental ownership check under [audit §7](../../external-follow-up-audit.md#7-lens-c-scale-appropriate-to-each-method). The [verified L0 readout](../runs/H-ladder-2/summary-L0.jsonl#L24-L25) at plans `5eb56819fba` reports cold RSS rises of 149,594,112 bytes for [med](../runs/H-ladder-2/med-L0-100000-20.jsonl#L3) and 167,923,712 for [imed](../runs/H-ladder-2/imed-L0-100000-20.jsonl#L3). Dividing by the largest observed dense design gives 8.130 and 9.126. RSS includes allocations for purposes other than design storage. The [old witness](../runs/H-ladder-2/controls.jsonl#L11-L14) saw two extra baseline blocks at a different size and sampled only at learner entry. Neither record can recover the live owners at the original peak.

Use [buffer.py](../probes/H1/buffer.py) on library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. One control process and exactly one **untimed first estimate** in a fresh process for each of med and imed. No timing replay, plan, warm estimate, post-fit call, inferential study or registered rerun. The existing timing records remain definitive for RSS and elapsed time. No coverage alarm, sampling distribution or Monte Carlo SE applies.

Reuse [ladder.inputs](../probes/H1/ladder.py#L104-L167) unchanged. For both routes use seed 7319, 100,000 rows, 20 numeric covariates, one binary treatment, a binary intermediate confounder and one continuous mediator. Keep two folds, one job, first-five-column L0 logistic and least-squares learners. The targets are interventional mediation and incremental mediation with odds multipliers 0.5 and 2. Replace the probe's timer decorator with a call ledger before building the wrapper classes. Never patch the library or change the fits. Require the original sequence of 20 attempted fit types and matrix sizes, the largest supplied shape 100,000 × 23, and 58 total learner calls for med or 54 for imed. Stop for drift, new warnings or missing observer events.

## What the witness measures

The [nuisance path](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/_mediation_nuisance.py#L296-L352) makes a series of designs. Its [arm buffer](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/_mediation_nuisance.py#L180-L235) can change values in place. Counting constructions, references or shapes would count obsolete designs or aliases.

1. The observer inspects **current** Python call and return events for the selected data conversion, fit, fold, design, targeting and result routines, plus line events in `fit_fold` and `fit_incremental_pseudo` and learner entry and exit. It looks at direct ndarray locals in active library frames, learner arguments, selected object fields, small list and tuple members, and returned arrays. The exact selection is in [the script](../probes/H1/buffer.py). It reads no persisted results and writes no data values.
2. At each event, require a contiguous float64 matrix (either orientation) with every baseline column in the original row order. Walk ndarray bases to an owning root, exclude allocations shared with any reference input column, and count at most one match per root in that event. Each observation discards the candidates before computation resumes. Store only counts, source locations, offsets, shapes, byte sizes and treatment/confounder labels. The only long-lived comparison arrays are views of the input columns. No frame history, array registry, copied reference matrix or cross-event address matching.
3. Report three simultaneous maxima separately. `baseline` counts extra full W blocks, each covering 16,000,000 bytes. `design` additionally requires the three preceding columns to match treatment A, confounder Z and mediator M, allowing observed or all-zero/all-one A and Z. These are full design-sized buffers of 18,400,000 bytes each. `identical` requires the same A and Z pattern across the matching designs. The design count includes identical copies and the baseline count includes the designs. Never sum the three maxima. Inspect the accompanying source sets.
4. As a separate conservative check, start [allocation tracing](https://docs.python.org/3.13/library/tracemalloc.html#tracemalloc.get_traced_memory) after input construction and before study construction. Read its high-water mark through return of the estimate across **all traced allocations**, including the observer and other Python objects. Verify [NumPy CPU allocation tracking](https://numpy.org/doc/stable/reference/c-api/data_memory.html#example-of-memory-tracing-with-np-lib-tracemalloc-domain) in the control process. Even between Python events nine newly allocated, simultaneously live, fully traced designs need at least 165,600,000 bytes, or 144,000,000 bytes for nine baseline blocks. A trace peak below the relevant floor excludes that many independent, fully traced payloads during this observation only. Above the floor the trace supplies no affirmative copy count. Use the original worker-plus-descendants RSS for the scale table. Tracing does not measure RSS.

## Controls and interpretation fixed before observation

- Plant a Fortran-order copy beside an input alias, transposed and sliced views, a partial copy, reversed rows and an unrelated same-sized matrix. Require one baseline and one design. Add a full copy with one mediator value perturbed. Require two baselines but still one design. Remove the perturbation and nonmatches, add eight C-order copies and require nine baselines, nine designs and nine identical payloads. Confirm nine matching allocation sizes in the NumPy domain.
- Drop the candidates and require all weak references to have expired **without calling garbage collection** and remaining traced bytes below one design. In another tracing window allocate and release nine full copies one at a time. Require immediate expiry every time, maximum observed count one and traced peak from one to less than two designs. These controls detect alias inflation, missing independent owners, accidental retention and cumulative allocation counting.
- On the actual fit require at least two extra baseline owners and one complete design, both fold entries, observed fold lines, both sides of every learner call and the targeting and result returns. An unexpected sequence, missing witness or failed control is inconclusive. Preserve the evidence and stop. The audit lead checks the recorded events and locations.
- Nine or more simultaneous, independently owned full designs trigger source and documentation review. Check the identical count separately before calling them replicas of the same values. More than eight baseline blocks alone require inspection, since W is smaller than the largest design. Attribute each to the library, learner or input and inspect the documented purpose before assigning a finding. A mismatch between observed lower bounds and traced capacity invalidates that comparison. Do not lower the threshold or rerun to change a result.
- Below nine observed, retain a lower bound. If the trace peak leaves room for nine, the full count remains unresolved. Even with a lower trace peak, coverage is conditional. Native or external buffers, packed allocations with multiple designs, other threads, nested containers, noncontiguous layouts, reordered or split blocks and temporaries between events can escape the exact witness. Tracing can change scheduling and object lifetimes. This experiment cannot reconstruct the timing process's RSS peak, validate memory guards, or clear other sizes and learners.

## Remote execution and checkpoints

Use the reviewed pushed plans SHA containing this brief, script and dispatcher branch. The coordinator obtains independent review before release. One fresh one-hour GCP worker with the [same locked scale environment](../runs/wave-scale2-early.txt), eight available CPUs, 32 GiB provisioned, no competing workload. The three processes have 300 seconds each as a safety ceiling. The worker requires 5 GiB free at each start and the [short helper](short.sh) maintains the 3 GiB reserve. No local execution. The assignment uses the existing two cold records and statuses as read-only inputs.

```bash
bash briefs/short.sh scale-buffer "$REV"
```

The proposed `short.sh` case uses the existing study extras for `scale*` and sets the hash seed before interpreter startup.

```bash
    scale-buffer)
        export PYTHONHASHSEED=0
        for route in control med imed; do
            file="runs/H-ladder-2/buffer-$route"
            one "h-buffer-$route" "$file" 300 probes/H1/buffer.py "$route"
            test "$(cat "$file.status")" = 0
            test ! -s "$file.stderr"
            test "$(wc -l < "$file.jsonl")" = 3
        done ;;
```

Expect `runs/wave-scale-buffer.txt` and separate `runs/H-ladder-2/buffer-{control,med,imed}.{jsonl,status,stderr,time}`. Each JSONL contains configuration, control or ownership, and done. Require status zero, empty stderr and the expected pin and route. The helper's process accounting covers instrumentation and is excluded from the timing ladder. Each process removes its hook and stops tracing in finally blocks. Process exit releases any remaining state.

Keep the runner active with foreground checks every few minutes until completion. The coordinator verifies and pushes each private checkpoint as it arrives, including partials. Preserve every started observation. On disconnect reconnect to the existing process. After interruption reconcile branch, snapshots and worker first. Resume only unstarted parts with the verified control files and a fresh reviewed dispatch prefix, never overwriting or replaying any started part. Keep the same resource gates. Confirm process exit, verified backups and removal of the worker and disk. Return only the small records and statuses for interpretation.
