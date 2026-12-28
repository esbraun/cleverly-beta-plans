# Brief: review one batch of cleverly-tmle's tests

Library under test: /home/user/cleverly-tmle (branch checked out; READ ONLY: edit nothing there, run no state-changing git command, post nothing anywhere, start no agents). Run no tests unless one targeted run (< 60 s, no -n) settles a question.

Your batch file is a digest: per module, each test function with its line, docstring head and up to 8 checks. Read the WHOLE digest (in pages), judging every test function. Open the test's code, and the code it tests, wherever a test looks weak, duplicated or tied to internals. Skim tests that are plainly good.

The owner's standard: a test earns its place by covering a seam a user interacts with, a result a user sees, or a fundamental algorithm. Trivial tests that cause trouble later without commensurate value should go. Rules: docs/development/testing-strategy.md, "Tests that do not belong".

NEVER propose weakening, loosening or removing: a statistical check, threshold, tolerance, seed, replication count, a registered study's declaration, budget or recomputed verdict, a check that keeps a committed record honest, an exact-law/oracle comparison, a deliberate-mutation control, or a refusal's behaviour. A `*_design` module that pins a study's declared constants protects a registered study: propose removal only for a check that repeats another one exactly. Two tests that check the same claim in different regimes, designs or engines are not duplicates.

Categories:
- remove: trivial, or fully covered by another test. NAME the covering test (path::name) and say in one line why it covers it. Verify by reading both.
- redesign: a real concern tested through a private detail a behaviour-neutral refactor would break (private attribute names, call counts by monkeypatching internals, source-text greps, full message text), or via wall time / RSS. Say what to assert instead, through which public seam.
- merge: tests repeating one costly setup or one claim. Only when it clearly simplifies.
- gap: a user-facing seam or algorithm in this batch's modules' subject with no good test. Grep tests/ first to be sure. High bar.

Precision beats volume: a wrong removal is much worse than a missed one. "Uses a private helper" alone is no finding; many algorithm checks need internals. Rate each finding high or medium confidence; drop low.

Write your findings to the output path given, in Markdown, under 8 KB, plain sentences:

# Batch NN: <first> to <last>
Read: <modules> modules, <functions> test functions; opened code of <k>.
## Remove
| test (path:line::name) | why | covered by | confidence |
## Redesign
| test | problem | replacement | confidence |
## Merge
...
## Gaps
...
## Verdict
Two or three sentences on the batch's overall health.

Leave a section out if empty. Your final message: 5 lines at most (counts per category, anything urgent). No personal details, credentials or cloud ids in the file.
