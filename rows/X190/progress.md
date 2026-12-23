# X190

## Current state

- State. Plans #2203, #2209, #2222, #2242 and #2245 merged. All reviews resolved. The [29 records and tables](results.md) include 85 fit iterations, 121 matched complete reports and 36 visibly incomplete reports. The final library changes after measurement only update docs.
- Branches. Library `codex/x190-redraw` @ b3ea1bc8d4b77c2ef8a741ba4ccfd6a64302af35. Pinned measurements and driver in [results](results.md).
- Open PRs. [cleverly-tmle #1293](https://github.com/esbraun/cleverly-tmle/pull/1293), mergeable, workflows queued on opening.
- Running jobs. GitHub CI for #1293. GCP finished. Deleted the assigned VM, then verified zero matching instances, disks and reserved addresses. No local queue.
- Scratch: x190ops (private verification copy), x190-impl-cloudpickle (temporary dependency, local deletion refused).
- Open decisions. None.
- Next step. Check all three workflows on the pinned head. Fix failures, merge when green and conflict-free, verify main and close with tools/plans.py.

## Verification

- GCP measured branch. Ruff check and format passed on the tree. Mypy passed on 371 sources. Targeted assessment, learner, calibration, cache, sweep coverage, plot matrix and docs map checks passed (2,264 tests). No shared test or exemption changed.
- GCP docs. The guide, links and prose gate initially reported one failure from two new long paragraphs. Split both by topic in b3ea1bc8d4b. Rechecked the affected formatting, prose and links (7,831 passed) and built the final docs with nox and strict Sphinx. The four assessment guide checks passed before the two unrelated paragraph splits.
- Final docs impact with [the submitted body](pr-body.md) passed both routed pages without waivers. The six existing studies remain unaffected for the reasons there.
