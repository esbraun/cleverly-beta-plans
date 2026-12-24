---
order: 284
priority: S3.1
title: [Verify Riesz sieve growth](scope.md)
status: S3 EFA-118 implementation, review passed with one test addition
owner: Codex X301
next: Refresh both repos and start the regression tests on codex/x301-growth.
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
