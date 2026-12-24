---
order: 284
priority: S3.1
title: [Verify Riesz sieve growth](scope.md)
status: Closed EFA-118 via cleverly-tmle #1301 at b6a1b2308b7, main CI green
owner: Codex X301
next: None.
---

## Log

- 2026-12-23: Codex X301 claimed EFA-118 from plans main 89922917fd93.
- 2026-12-23: At library e4fbbc29054e the bounded callable and mapping produced sieve and fixed kinds at 1,023 and 1,024 training rows. With a size-three cosine the fitted sizes diverged to four and three at 1,024. Plan on `codex/x301-plan` @ 7ab321dda144.
- 2026-12-23: X301 and X237 (`claude/project-thread-2p7gdd` @ 2afa15ba4ea) touch separate sections of _support.py and inference.md. First ready lands first. X301 will take earlier merges before opening its PR and handle any conflict on its side. No hold requested.
- 2026-12-23: X301 and X288 (`codex/x288-remediation` @ 9ef5743a59b) touch separate sections of _support.py and inference.md. First ready lands first. X301 will take earlier merges before opening its PR and handle any conflict on its side. No hold requested.
- 2026-12-23: X301 and X313 (`claude/project-thread-751ciw` @ 4a5c1f63a4a) touch separate sections of _inference_status.py and inference.md. First ready lands first. X301 will take earlier merges before opening its PR and handle any conflict on its side. No hold requested.
- 2026-12-23: X301 and X318 (`claude/project-thread-hp3eyb` @ 0c2d8b794b6) touch separate sections of _inference_status.py and inference.md. First ready lands first. X301 will take earlier merges before opening its PR and handle any conflict on its side. No hold requested.
- 2026-12-23: X301 and X321 (`claude/project-thread-h6frex` @ 3c19a0c6840) touch separate sections of inference.md. First ready lands first. X301 will take earlier merges before opening its PR and handle any conflict on its side. No hold requested.
- 2026-12-23: Independent review on `codex/x301-plan-review` @ f5f7d4451a57 accepted rev 1. Include the wrapped categorical boundary. No scheduled user sieve appears in registered studies.
- 2026-12-23: Tests and first docs on `codex/x301-growth` @ 70b69b9b9d3. Claims review `codex/x301-claims` @ e4fc41cc874e found one blocker, one major and one minor. All adopted.
- 2026-12-23: X210 edits only the default-band evidence paragraph in docs/technical-reference/inference.md. X237, X288, X301, X313, X318, X321 and X323 have separate sections. First ready lands first subject to existing dependencies. X210 will incorporate earlier merges before PR and resolve any conflict on its side. No hold requested.
- 2026-12-23: Library `codex/x301-growth` @ dd00d35cd45 passed 33 targeted Riesz tests, 32 selected capability, plotting, memory and replay checks, corrected registry wording checks, prose and docs impact. Repeat reviews `codex/x301-review` @ 2aba221b5aa0 closed all findings.
- 2026-12-23: Final fixture review `codex/x301-ci` @ b443414bd477 passed. Five affected fixture cases and 11 support and assessment checks passed. Docs impact passed with the evidence index waiver. Opened cleverly-tmle #1301 at 25ac957524f.
- 2026-12-23: X301 #1301 goes first on the Riesz lines in docs/technical-reference/inference.md. X323 starts from `codex/x323-cluster` @ f24f89524055 and will take the merged page before opening its PR. Its missing-code rule uses a separate section.
- 2026-12-23: Merged cleverly-tmle #1301 as b6a1b2308b7 after 28 successful checks and three inapplicable jobs. The merged tree matches the merge of X318 main f24f8952405 and `codex/x301-growth` @ 25ac957524f. Main run 51501768527 started.
- 2026-12-23: The X288 merge 90c893ccf2d includes b6a1b2308b7 and superseded the queued main run before any job ran. Following main run 51505048261. No X301 changes were lost.
- 2026-12-23: Main [CI 51505048261](https://github.com/esbraun/cleverly-tmle/actions/runs/51505048261) passed on 90c893ccf2d containing #1301, with 26 successful jobs and two exclusions. Point and regimen regressions verify declared caps, diagnostic spread, inference withholding and separate support keys. Default and saturation controls pass. No registered study used the affected schedules. No GCP resources or cost.
