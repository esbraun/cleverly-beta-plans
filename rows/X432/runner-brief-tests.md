# X432 focused tests

Place: Google

Run the uncompleted unit and end-to-end cases in evidence/build/pending.txt against the patched checkout.
This is a regression check. Draw no study keys and run no registered study.
Use locked Python 3.13 dev dependencies, the library root and src on PYTHONPATH, and one numerical thread.
Keep test seeds as written. The shard membership is fixed by position modulo three.
Run `python shards.py 0`, `python shards.py 1` and `python shards.py 2` from the library root, using the script in evidence/build.
Collect each exit status, failing node IDs and final summary. A green result closes the remaining focused check.
For each failure run just that ID at 7d97554d. A new failure blocks acceptance.
An absent lean-checkout artifact is inconclusive. Do not update snapshots or study results.
