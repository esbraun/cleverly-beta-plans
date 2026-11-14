# Cross-cutting memory audit

Source-only findings at `619ce112172e11698c4774d752b4f627cad3ffda`; these are allocation analyses, not measured timings.

## Covariate ingestion

`src/cleverly/data/validate.py:631–640` stores each distinct complete column's byte string as a dictionary key while checking for duplicate columns. For distinct float64 columns this retains approximately `8 * n * p` bytes in keys, in addition to the input and conversion temporaries. At one million subjects and 100 columns, the key payload alone is 800 MB decimal (about 763 MiB). The full nonfinite mask at line 603 and the Boolean-indexed return at line 652 add allocations; even when every column is retained, Boolean indexing copies the matrix.

Recommended exact optimization: use fixed-size content fingerprints to find candidate duplicate columns, then verify byte equality for collisions. Preserve current byte-level semantics, including signed-zero distinctions. Avoid the all-columns-retained copy only after checking the container's ownership and mutability contract. This reduces allocation overhead without changing the adjustment set. Add a meaningful equivalence check with duplicate, distinct, signed-zero and forced-hash-collision columns before implementation lands.

## Assessment cache

`src/cleverly/_assessment_cache.py:43–58` packs report frames into tuples of Python scalar values and rematerializes a dataframe on retrieval. `:119–131` retains each distinct operation/argument answer in `assessment_cache`. This is inexpensive for small summaries but may grow with large grids, repeated calls with many argument settings, or large report tables. Do not assume this cache retains an n-row table for every diagnostic: inspect each caller before assigning a row-scaling cost.

Recommended follow-up: inventory retained cache payload sizes and expose a documented cache clear/budget policy; consider immutable typed arrays for large numeric tables while preserving persistence and backend-independent reconstruction. Changing storage is an engineering task; changing which assessments remain replayable requires an explicit API decision.

## Persistence already streams

`src/cleverly/estimators/serialize.py:7–16, 192–194` already streams cloudpickle through gzip when saving to disk. Recommending that it first add streaming would be redundant. `dumps()` at lines 252–256 necessarily retains the compressed bytes in memory; use file-based `save()` for large artifacts when bytes are not required. Serialization of a large retained result still incurs traversal and compression work, but no large-data persistence timings were measured here.
