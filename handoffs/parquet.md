# Handoff: study row files to Parquet (2026-10-17)

Thread: "Fix fast-suite memory use" (cmsg_01SGEzGjUnRawkmyRzYxJfL9QPSAU4GGvb78DqMenE6tpP). Eric chose "Both" on the
cache-vs-Parquet card at 15:58Z: caching is merged (#371), the Parquet conversion is this work.

## Done and merged
- #369 (1b7dfb7e): per-study xdist grouping now applies (tryfirst), evidence caches hold one study; full suite
  -n 3 peak worker RSS 1.88 GB (was 4-5 GB); `available_memory` caps by cgroup headroom.
- #371 (66943e86): evidence tests read each study's artifacts once; module time 8,849 s -> 7,147 s summed.

## In progress: Parquet conversion
- Repo esbraun/cleverly-tmle, branch `claude/project-thread-9u2qds`, HEAD `f21f9e02` ("wip parquet",
  on main 88a94e4c). No PR yet. Not yet tested as a whole: the full-suite run was stopped.
- Scope: `replicates.csv.gz`, `property-replicates.csv.gz`, `property-failure-witnesses.csv` (183 files)
  -> `.parquet`. Everything else stays CSV (summaries, failure records, `nu2-replicates.csv.gz`, other
  .csv.gz, scratch caches, R outputs).
- Verified before conversion: all 183 files round-trip CSV -> Parquet -> `to_csv(index=False,
  lineterminator="\n")` byte-identical (read with `float_precision="round_trip"`).
- Design: helpers `write_rows` / `read_rows` / `csv_text` in `tests/studies/evidence/manifest.py`
  (pyarrow, no index, schema metadata dropped, zstd). Seed-repair receipts
  (`composite_property_csv_sha256`, `carried_property_rows_sha256`) keep their recorded values and are
  checked against `csv_text(read_rows(...))`. Manifest `sha256` keys renamed in place with the Parquet
  file hash. `.gitattributes` has `*.parquet binary`.
- The WIP commit converts all 183 files, updates 89 manifests and ~60 readers/writers, and touches
  ~50 docs pages.

## Next steps
1. Review the WIP diff: `git diff 88a94e4c -- '*.py' '*.md' .gitattributes`. Check
   `tests/studies/evidence/seed_repair.py:59` (an old->new name map; remove it if it is only
   backward-compatibility code, per CLAUDE.md) and `tests/canonical/repair_property_seeds.py`
   (reads historical git artifacts as CSV, which is expected).
2. Finish the planned test: every committed row file reads with `read_rows`, and the
   `csv_text` -> `pd.read_csv(round_trip)` -> `write_rows` round trip gives identical Parquet bytes.
3. Docs: `python -m tests.prose`, then `--update`, and record accepted reasons in
   `tests/prose-report.md`; sphinx-build -W (only `python:` intersphinx warnings expected in cloud).
4. Gate: ruff, mypy, `pytest -q -n 3 --dist loadgroup` (about 95 min on 4 cores), and
   `pytest -q -n 3 --dist loadgroup tests/canonical/property_differential.py`.
5. Squash into one commit ("Store the study row files as Parquet"), open the PR, Opus-medium review,
   admin-merge when CI is green. Then tell the coordinator, so threads with study branches
   (X32, X39, X40) merge main before their next push.
