# External review track

This folder holds independent, whole-library reviews of `esbraun/cleverly-tmle` by reviewers
outside the Claude project (for example OpenAI Codex). It sits outside the roadmap: nothing here
is a TRACKER row, and a review does not block any row, merge, or release.

It is separate from `reviews/`, which holds the per-row plan, design, and implementation reviews
written inside the roadmap process.

## Files

| file | written by | content |
| --- | --- | --- |
| `codex-deep-review.md` | the project | the brief the external reviewer follows: scope, method, severity scale, output format |
| `codex-deep-review-findings.md` | the external reviewer | the findings, one item per issue, in the format the brief fixes |
| `codex-deep-review-triage.md` | the project, after the review | one line per finding: verdict (confirmed, partly confirmed, not a defect, duplicate), owner, and where the fix lives |

## How to run a review

Point the reviewer at `external-review/codex-deep-review.md` in this repo and tell it to follow
that file. The brief is self-contained: it says how to clone both repositories, what to inspect,
what not to touch, and where to write the findings. A prompt such as this is enough:

> Clone github.com/esbraun/cleverly-beta-plans and github.com/esbraun/cleverly-tmle side by side.
> Read cleverly-beta-plans/external-review/codex-deep-review.md and carry out that review exactly.
> Write your findings to cleverly-beta-plans/external-review/codex-deep-review-findings.md.

## How the project follows up

1. A cloud thread (Opus, medium effort) triages every finding against code, tests, and committed
   study artifacts, and writes `codex-deep-review-triage.md` through a plans PR. A finding the
   reviewer marks `S1` or `S2` gets a probe or a deliberate-mutation check before it is called
   "not a defect".
2. Confirmed defects are fixed in cleverly-tmle PRs under the usual rules (CLAUDE.md, AGENT-BRIEF.md):
   a defect whose fix moves a registered study regenerates that study in the same PR; nothing is
   deferred to a new roadmap row unless the fix needs new theory.
3. Each triage line names the PR that fixed it. The review is closed when every confirmed finding
   has a merged PR or a recorded reason it stays open.

A later review run writes new files with a suffix (`codex-deep-review-2.md`,
`codex-deep-review-2-findings.md`) rather than overwriting an earlier one.
