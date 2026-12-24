# X190

## Current state

- State. Plans #2203, #2209, #2222, #2242, #2245, #2247, #2266 and #2276 merged. All reviews resolved. The [29 records and tables](results.md) include 85 fit iterations, 121 matched complete reports and 36 visibly incomplete reports. The final library changes after measurement only update docs and two shared tests.
- Branches. Library `codex/x190-redraw` @ aa7636196f93c3c5d1ba6f70bc9d79f97669eeb5. Pinned measurements and driver in [results](results.md).
- Open PRs. None. [cleverly-tmle #1293](https://github.com/esbraun/cleverly-tmle/pull/1293) merged as 3bbcf89e829fe9148efa4b65cd0c46d04b1e8150 after CI, verification and docs impact passed.
- Running jobs. None. Passed [main CI](https://github.com/esbraun/cleverly-tmle/actions/runs/51462593611) on the merge. GCP finished. Deleted the assigned VM, then verified zero matching instances, disks and reserved addresses. No local queue.
- Scratch: x190ops (private verification copy), x190-impl-cloudpickle (temporary dependency, local deletion refused).
- Open decisions. None.
- Next step. Main verified green. Archive with tools/plans.py. See the review and check records below.

## Verification

- GCP measured branch. Ruff check and format passed on the tree. Mypy passed on 371 sources. Targeted assessment, learner, calibration, cache, sweep coverage, plot matrix and docs map checks passed (2,264 tests). The later shared reader change is covered below. No exemption changed.
- GCP docs. The guide, links and prose gate initially reported one failure from two new long paragraphs. Split both by topic in b3ea1bc8d4b. Rechecked the affected formatting, prose and links (7,831 passed) and built the final docs with nox and strict Sphinx. The four assessment guide checks passed before the two unrelated paragraph splits.
- Final docs impact with [the submitted body](pr-body.md) passed both routed pages without waivers. The six existing studies remain unaffected for the reasons there.
- CI on b3ea1bc8d4b exposed an invalid cross-representation equality in the shared vector treatment reader check. [Independent review](vector-review.md) confirmed exact separate width and family pins, identical other fields and no lost coverage. Both classifier and density cases passed under Agg. Ruff and docs impact passed after the change. No library or study change.
- The vector shard passed on 2709488f488. The competing-risks plotting fixture sometimes produced identical weights for its two causes. Fixed the inner fold seed in aa7636196f9 and retained every assertion. The witness and mutation control passed. [Independent review](plot-review.md), Ruff and docs impact clear. No production or study change.
