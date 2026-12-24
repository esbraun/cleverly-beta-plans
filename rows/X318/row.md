---
order: 214.5
priority: S1
title: [Give clustered SNMM intervals a reference for the clusters that decide them](scope.md)
status: S1 fix, merged in cleverly-tmle #1300 (f24f8952)
owner: thread "Implement clustered SNMM interval fix [X318]"
next: none, closing.
---

## Log

- 2026-12-23: X318 opened.
- 2026-12-23: Claimed for the plan phase.
- 2026-12-23: Plan phase finished after three reviews. Released for the implementation phase.
- 2026-12-23: Claimed for the implementation phase; cleverly-tmle #1277 is in main through #1285 (6a08da3d).
- 2026-12-23: Implemented and reviewed. Study snmm-clustered-thin declared, reviewed and ready to run.
- 2026-12-23: X318 goes first in inference/results.py (cleverly-tmle #1300, `claude/project-thread-hp3eyb` @ 0c2d8b794b66). X323 will build on that merge and preserve its smooth and median contrast changes. No action needed by X318.
- 2026-12-23: X301 and X318 (`claude/project-thread-hp3eyb` @ 0c2d8b794b6) touch separate sections of _inference_status.py and inference.md. First ready lands first. X301 will take earlier merges before opening its PR and handle any conflict on its side. No hold requested.
- 2026-12-23: X210 edits only the default-band evidence paragraph in docs/technical-reference/inference.md. X237, X288, X301, X313, X318, X321 and X323 have separate sections. First ready lands first subject to existing dependencies. X210 will incorporate earlier merges before PR and resolve any conflict on its side. No hold requested.
- 2026-12-23: The same first-ready order covers tests/unit/test_method_evidence.py. X210 adds a survival check near the joint controls, separate from X318 #1300 (`claude/project-thread-hp3eyb` @ 0c2d8b794b6), X313 and X237. X210 takes earlier merges before PR.
- 2026-12-24: snmm-clustered-thin passed all 74 gates. Registered and reviewed; cleverly-tmle #1300 opened.
- 2026-12-24: cleverly-tmle #1300 merged as f24f8952, every job green in the full profile.
