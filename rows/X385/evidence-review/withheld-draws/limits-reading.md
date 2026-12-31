**Verdict — Do not apply the change as written.**

**0 blockers · 3 major · 1 minor**

## 1. The rule

**No finding** on the proposed treatment of a genuinely withheld interval. The diagnostic interval loses its t reference, while the estimate and standard error remain unchanged. Reading the draw as a miss and separately omitting it is consistent with the ruling.

See `README.md:18–31`, `influence.py:5597`, `canonical_ltmle.py:310–330`.

**Major 1 — The exception accepts differences unrelated to dropping the t reference.** `withheld.py:42–58` allows a coverage-only change, checks finiteness only on the rule-on side, and never verifies that the changed limits are the expected diagnostic limits.

Reproducer using the patched driver:

```python
from withheld import moved

a = dict(estimand="x", estimate=.5, std_error=.1,
         ci_lower=.29, ci_upper=.71, covered=1, truth=.5)
b = dict(a, covered=0)
h = {"x": "constant_node_plugin"}

print(moved([a], [b], h))
print(moved([dict(a, ci_lower=float("inf"))], [a], h))
print(moved([a, b], [b, a], h))
```

Output:

```text
['x']
['x']
['x']
```

All three should stop. The first contradicts the unchanged limits and truth. The second violates the explicit finiteness requirement. The third demonstrates the ambiguity of repeated row identities.

Changed row counts, distinct-estimand reordering, and changes to an independently named contrast absent from `held` were rejected. **No finding** on those controls.

A contrast involving a withheld and a shown estimate can itself legitimately be withheld. The library computes its own status from both operands and constructs a separately named estimate (`estimator.py:6571–6613`, `injection.diff:555–559`). Require the final contrast's own status.

## 2. The code

**Major 2 — A name does not establish which estimate supplied the row.** `inject.py:54–70` records every qualifying construction under `self.name`. Later shown constructions leave the earlier withheld entry intact.

Reproducer against the injected library:

```python
import inject
inject.install()
inject.observe(True)

import numpy as np
from dataclasses import replace
from cleverly.inference.influence import ParameterEstimate

p = ParameterEstimate(
    name="x", psi=.5, influence_curve=np.linspace(-1, 1, 50),
    variance=.02, n=50, n_clusters=50,
    inference="constant_node_plugin",
)
q = replace(p, inference="influence_curve")
print(p.supplies_inference, q.supplies_inference, inject.held)
```

Output:

```text
False True {'x': 'constant_node_plugin'}
```

A separate synthetic worker test accepted the shown estimate's changed row as withheld.

The library permits repeated names. For example, `few_cluster_floor_ltmle.py:291–297,313,389–410` fits the same target using different estimators within one property draw. I did not establish an actual collision in the three affected primary readers, which each appear to use one fit.

Bind eligibility to the final estimate supplying each row, including its fit identity. Stop on ambiguous attribution.

**No finding** on persistence for ordinary paired draws. `worker.py:119–122,159–173,237–242` clears the state before executed draws, snapshots successful rule-on results and commits them to SQLite. The rule-off process reads that snapshot. I verified this with separate Python processes.

The refusal and failure paths do not save `held`, but neither requires it for the diagnostic comparison. Skipped draws do not execute a fit. `extend.py:75–94` does not clear `held`, although it never consumes it.

**Tests**

| Check | Result |
|---|---:|
| `test_diagnostic.py` | 9 passed |
| Existing row-independent pytest cases | 61 passed |
| Additional reduction cases | 3 passed |
| `test_band.py` | Passed |
| `policy_check.py` | 8 passed |
| `test_checkpoint.py` | Blocked by Python version |

## 3. The reduction

**No finding.**

`reduce_gates.py:159–186,223–256` detects `withheld`, recovers shared closed-stream declarations, removes affected class A gates from the fixed-row shortcut and applies the appropriate exact or sampled reading.

- `sampled.py:310–320` counts flagged coverage as misses and removes the flagged replicates separately.
- `other_readers.py:259–304,314–365` takes the committed prefix first, preserves its full size for misses, removes all selected contributions for omission and reduces the required count without backfilling.
- `reduce_gates.py:269–295` suppresses stopped studies' verdicts.

I reran `test_withheld.py:160–224` with `moved`, `diagnostic_rows`, `held` and `changed=True` added to the fixture, retaining empty rule-on rows.

```text
3 passed
```

The diagnostic rows do not enter the gate calculations.

## 4. The follow-up run

**Major 3 — The two-run accounting and selection protocol is unenforced and contradicts the existing brief.**

`replay.py:69–78` validates study membership only. It does not require selected studies to have stopped previously. Repeating a name within the selector does not duplicate shards, but selecting a previously completed study in another run is possible.

`replay.py:92–124` serializes reservations within one ledger. Copying the complete, settled ledger exactly once preserves the cap if the original ledger is permanently retired.

The counterexample is straightforward. Copy a ledger charged 100 CPU-hours. Both independent ledgers can then authorize another 60 hours. Combined expenditure reaches **220 CPU-hours**.

**No finding** on mixing differently stamped shards within one checked verdict. `replay.py:48–66,169–177,193–201,244–250` and `extend.py:356–372` check stamps, digests and the reduction seal. They do not validate a subsequent manual combination of two verdict sets.

`runner-brief.md:3,30,32,37` still forbids importing the ledger, requires equality outside refusals and prohibits selectors. Amend it before dispatch to require:

1. Finish and freeze the first run, including extensions and final reduction. Record its stops, stamp and settled ledger total.
2. Use a fresh output directory. Transfer the complete ledger once, verify its total and retire the original spending authority. Transfer no shards, checkpoints, stops or verdicts.
3. Pin the revised driver and export the same reviewed `X385_STUDIES` selection for every stage. Restrict it to eligible first-run stops.
4. Run all selected studies from their first shard through final reduction.
5. Combine whole-study final verdicts only. Verify disjoint study sets, reconcile the full inventory, preserve both runs' provenance and report remaining stops.
6. Report the final cumulative ledger total once, including the transferred charges.

## 5. Other finding

**Minor — The diagnostic route omits the runtime band-observation guard.**

`worker.py:160,175–180` permits a band observation to provide the flag while checking only declared families and outputs. The refusal route additionally rejects observed bands at `worker.py:205–210`.

A synthetic two-process test produced the following results:

```text
index  held  observed_band  withheld  stop
0      True  False          True      None
1      True  True           True      None
2      True  False          True      None
```

Case 1 had an ordinary declared family and a band observation as its only flag. Reject saved rule-on band observations before invoking `moved`. I found no registered example of this metadata mismatch.

## What I could not check

- `test_red_summary` and `test_original_ids` require excluded canonical study rows. The initial pytest run reported 70 passes and those two missing-file failures.
- The checkpoint test requires CPython 3.13.7. The available interpreters were 3.12.14 and 3.13.5. I did not bypass the stamp.
- The synthetic counterexamples establish acceptance defects. I did not reproduce an actual incorrect registered verdict or rerun draw 667.
- No replay was started.

## Commands and tools

One Bash session was used throughout. The complete chronological command transcript, including inspection arguments, here-documents, setup, test failures and synthetic probes, is saved in `commands.txt` in the review directory.

The execution inventory was:

```sh
# Supplied clone, sparse-checkout, fetch, worktree and checkout sequence
# Verified all three revisions with git rev-parse HEAD

cp -r "$D" work
patch -s -d work -p4 < "$E/driver-limits.diff"
cp "$E/withheld.py" work
cp -r driver/rows/X385/{evidence-review,replay_gates.*} .
cp "$E/withheld.py" evidence-review/withheld-draws/

python -m venv --system-site-packages v
v/bin/python -m pip install --no-cache-dir -q pytest narwhals cloudpickle
v/bin/python -m pip install --no-cache-dir -q pyarrow

v/bin/python -m pytest -q work/test_{diagnostic,withheld,sampled}.py
v/bin/python -m pytest -q work/test_{diagnostic,withheld,sampled}.py \
  -k 'not red_summary and not original_ids'
v/bin/python -m pytest -q work/probe.py::test_readings
v/bin/python work/test_band.py
v/bin/python work/policy_check.py
v/bin/python work/test_checkpoint.py scratch
v/bin/python pairprobe.py on
v/bin/python pairprobe.py off
```

Additional commands and tools used were Bash built-ins, `git`, `mkdir`, `ls`, `cp`, `patch`, `cat`, `nl`, `grep`, `sed`, `awk`, `sort`, `find`, `head`, `tail`, `cut`, `wc`, `df`, `which`, `type`, `history`, Python version and import checks, and inline Python probes using NumPy, SQLite, JSON, dataclasses and mock bindings. No app, connector, browser, `gh`, push or installation outside the virtual environment was used.

## Note on the files

The transcript `commands.txt` that the report names was not kept, nor were the probes that it does not print in full.
