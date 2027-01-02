# X445 remaining unit tests

Place: Google. Use the same reviewed build, locked Python 3.13 dev environment
and full local study artifacts already available on the runner. No network or
study execution is needed. Set E to the build evidence directory. From the
library root run one file per shard with the index I from 5 through 30.

```sh
bash "$E/routes.sh" "$I" "$E"
```

Keep the tests' own fixed inputs. Do not add random seeds or enable any
registered replay. Preserve the exclusions in exclusions.txt. The fifth shard
starts the memory checks again so the partial local file has one complete result.
Run serially with one numerical thread. Return the summary and failing node IDs
for every file. For failures compare only those cases on 53895661d80292e14f96c88f66a76e2ec4507fc7.
Any failure unique to the build blocks handoff. Missing study data cannot give
a verdict. Repeat the two ledger checks in static-results.txt with the named
longitudinal data present. No threshold or label change follows from these checks.
