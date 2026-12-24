# X323 verification

Library branch `codex/x323-cluster` @ fbced5a7923d, base f24f89524055 (X318 merge).

- Before the guard, the bootstrap cases had 41 expected failures and six controls passed.
  The other nine helpers reproduced missing-code behavior as well.
- After the guard, the two new test modules passed 83 cases. Six focused cases in the
  jackknife and replicate-weight modules passed. Targeted Ruff and mypy passed.
- In a separate process, replacing `results._missing_cluster_error` with a callable
  returning None made 72 of the initial 82 new cases fail. Each of the eleven helpers
  had a failing witness. This run preceded the final callback-order case.
- For an exact comparison, load the base version of `inference/results.py` as a sibling
  module in the same interpreter. Use [probe.py](probe.py) with its `compare` function
  replaced by one that invokes the same callback with the base and changed bindings
  on the same fitted inputs. Compare each return value with `pickle.dumps` protocol 5.
  Run first with the codes passed, then without an ID column argument and with row
  bootstrap resampling, omitting the codes. The latter checks n clusters for n rows.
  All 14 calls in each of the three fit modes were byte-identical in both runs (84
  comparisons). This compares the returned objects, including curves and carried records,
  within one environment. It makes no cross-version serialization claim.
- The change rejects an invalid direct call. It introduces no estimator, support decision,
  interval or change to a registered study. No statistical study or regeneration applies.
- Independent review repeated the mutation after the callback-order test was added. 73 of 83 cases failed with the check disabled. All 83 passed with it enabled.
