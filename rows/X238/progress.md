# X238 progress

## Current state

- **State:** the plan phase is done. Plan rev 4 passed its third review with the verdict "implement".
  Implementation has not started.
- **Branches:** none in cleverly-tmle with commits.
- **Open PRs:** none in cleverly-tmle. None may open until the coordinator says the 0.2.12 release PR
  is in.
- **Running jobs:** none.
- **Open decisions:** Eric: should in-sample clustered fits above 18 rows a cluster read experimental?
  Default: no, state the limit (plan section 9). The library PR does not merge before his answer. Plan
  section 3, "Switching the label rule", says what changes if he chooses yes.
- **Next step:** implement plan sections 3 and 4 on a cleverly-tmle branch from main, then the
  implementation review (`guide/step-prompts.md` section 5). The study (section 5) follows.

## Notes for the implementer

- Do not run a plain `git fetch origin` in a cloud clone: it stalls on every branch. Use
  `git fetch --no-tags origin main`.
- The site pilots run at 65 to 90 fits a second on 4 cores with one thread per process.
