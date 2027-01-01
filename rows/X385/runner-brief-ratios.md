# X385 final registered readings

Use the joined event revision `91b14ccb748e00da267e5aa6a2fcc1d547f8f877`
as EVENTS. Keep separate clean library worktrees for EVENTS and
its child with the pair change. Use full locked checkouts with study artifacts.
Set EVENTS to the full first commit, RESULTS to a fresh shared output directory
and DRIVER to the absolute name of `evidence/ratios-pairs-build/runner.py` in
the matching plans checkout. Work at the library root of each revision.

```sh
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 POLARS_MAX_THREADS=1
export PYTHONPATH="$PWD/src:$PWD"
git rev-parse HEAD
python "$DRIVER" list before after ratio events
python "$DRIVER" "$JOB" "$START"
python "$DRIVER" reduce pairs ratio events
```

List once on the finished checkout. Dispatch each listed pair of arguments
once, running only `before` on EVENTS. Set PYTHONPATH anew on each checkout.
Each worker writes up to 50 keys by atomic rename. Resume an interrupted part
under the same revision. Keep completed parts. Reduce on the finished checkout
only. Archive manifest, log, revision hashes, versions, part hashes and all
readings. Use one numerical thread per worker. Check progress every 20 minutes.
The original tails were estimated at 3 to 4 CPU-hours. Allow extra time for the
new hit refits and the two December readings.

* `ratio` uses 17,284 remaining RR keys and 5,651 previously screened hits.
  Keep the first five verified clean keys for shared_rare, empty_side, hidden_side
  and regimens. Finish shared_event from 2696. Overlay by cell and index on
  the ten original reads. Reuse only verified no-hit prefixes and the paired
  frozen controls. Treat loss as a miss. Compare all gates, flags, lengths and
  coverage. There is no registered OR conclusion from these cells.
* `before` and `after` each use 1,953 correlated keys plus the hazard rule at
  horizon three on ladder draw 772. Check the former digests against December,
  including lost rows. Keep both limits or an explicit loss per key. Return
  every moved interval, changed digest, family membership and all gate tables.
  Check the frozen table against its registered file before interpreting a change.
* `events` is independent. If the first review has already obtained this reading
  on identical mean code, omit it from both list and reduce and attach that
  reading. Otherwise read all 24,400 keys of the eight gated laws on the joined
  revision, including the two initial keys of each law to check status. Compare
  all horizons, failure sets, flags, controls, complete and adverse readings.
  Include the weak diagnostic visits in the review. No mean decision follows
  from a pair gate.

On a discrepancy stop that comparison, preserve the exact key and trace, and
check against the frozen row and original reader. Report every failed gate.
Never drop or substitute a key, alter a ledger or run either frozen replay here.
