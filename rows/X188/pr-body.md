<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_013CscbJrJhves7imeu355zq?thread=cmsg_013CscbJrJhves7imeu355zq252p5QP7g3W4FdwYnQWBXW)_

## What this changes

An E-value assumes that a missing confounder is linked equally strongly to the treatment and the
outcome. The quickstart said that a conclusion stands when no factor reaches 3.52 with both. That is
false: links of 3 and 4.33 explain the same estimate away. `assess()` and `run_all()` printed the
number without the equal-strength condition, the trade-off, or the fact that the risk ratio is an
approximate conversion.

- The E-value reading now says all three in one sentence, because a battery row prints only the
  first sentence. Start with `verdict_evalue` in `src/cleverly/_summary/vocabulary.py`.
- The README, quickstart, user guide, E-value reference and five tutorials say how to judge a pair of
  links.
- `discharge-to-readmission` used a worked factor that pushes the risk ratio the wrong way to explain
  a protective effect. It is now half as common among offered patients.

## Evidence

- No estimate, E-value, interval, support label, refusal or plot changes, so no validation study is
  affected.
- Tests tie the reading, the curve and the pages to the quickstart's fit, including the pair
  (3.002, 4.321) and the equal-strength 3.52. A mutation control splits the reading into two
  sentences and shows that the battery then loses the trade-off.
- Six notebooks are re-executed for the new reading. Only the reading and the line numbers in warnings
  changed; no printed number moved. Main has moved since, up to `6a08da3d`. The runtime tests replay
  five of them on it. For the twins notebook, which takes 95 minutes, a small fit of the same
  shape prints the same 649 lines on the code it ran on and on this branch.
- Shared test lists: `tests/tiers.py` gains `evalue_pages`, the new module of page checks, in the
  `once` tier. No threshold, exemption or allow-list changes.

## Docs

Updated: `README.md`, `docs/getting-started/quickstart.md`, `docs/user-guide/sensitivity.md`,
`docs/user-guide/assessment.md`, `docs/user-guide/reading-output.md`,
`docs/technical-reference/validation-methods.md`, `docs/development/writing-for-readers.md`, and the
tutorials.

Docs-waiver: docs/development/testing-strategy.md: it states the rule for the `once` tier and lists no module, and the new module follows that rule
Docs-waiver: docs/development/pull-requests.md: it names no module of a tier, and this change moves no tier rule or CI job

## Checks

- [x] `ruff check .` and `ruff format --check .` pass
- [x] `mypy` passes
- [ ] the fast suite: left to CI. The E-value, plotting, summary, assessment, prose and tier tests and
  the runtime tests of the edited pages and tutorials pass locally
- [x] `python -m tests.docs_impact` passes, with the two waivers above
- [x] `python -m tests.prose` has no undecided finding
- [x] the docs build passes with `-W`
- [x] no study artifact and no roadmap item changes

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4beSWaaZ7Qp1N5zmvW
