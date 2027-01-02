---
priority: S4
title: [Refuse a second transform, and keep the split record when a pooled median is transformed](scope.md)
status: joined with main; pull request in CI; statistical
owner: local builds (build)
next: merge PR 1421 when every job is green
---

## Log

- 2026-12-31: X420 opened. Found by the [reading of X352's merge](https://github.com/esbraun/cleverly-beta-plans/blob/b380f195d0917cd15f389b2b14646808d84a9a40/rows/X352/merge-reading.md).
- 2027-01-01: the [reading](reference-reading.md) of a fix to `interval_reference` (cleverly-tmle `9a72b6c8`) finds a third misuse: for a median over repeats, passing `components` adds the hidden variance again (.3892 to .6472 in place of .4049 to .6351). No caller inside the library does it. The refusal is built with that fix, on `codex/interval-reference`.
- 2027-01-01: the fix to interval_reference is [repaired](reference-repair.md) on codex/interval-reference (c285abc5): components on a median that already holds the additions raise. Waiting for independent review, then its own pull request.
- 2027-01-02: [The two refusals](build-report.md) are built, branch codex/x420 at 54a913d4. No public route hands a pooled median to the function, so it refuses instead of carrying the markers.
- 2027-01-02: the build is [reviewed](evidence-review/README.md): 0 blockers, 0 majors, 1 minor that needs no change.
- 2027-01-02: Joined with main after PR 1392 and opened as PR 1421. The one conflict takes main's rule for private fields in the signature.
- 2027-01-02: Joined with main 23fa09e1. One test now reads a split's interval from `_repeats`. No other code changed.
