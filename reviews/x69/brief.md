# X69 item brief (one thread per item)

You own one X69 item: U1, U2, T1, T2, T3a, T3b, T4, A or D. Model: Opus 5.5 medium.

1. Pull esbraun/cleverly-beta-plans and read `X69-plan.md` (rev 2) sections 1, 4 and 5, and
   `reviews/x69/coverage.md` section 4 (your gaps) and section 5 (your anchors that get all four
   checks). Read CLAUDE.md, `docs/development/writing-for-readers.md` and
   `docs/development/contributing.md#write-documentation` in esbraun/cleverly-tmle.
2. Work on a cleverly-tmle branch for your item only; touch only the files your item owns
   (plan section 4). Fix your gaps; apply the four checks (coverage, correctness, clarity,
   succinctness) to your anchors; coverage and correctness only elsewhere in your files.
3. Correctness: check claims by risk (numbers, conditions, refusal scope, support labels first),
   cite the evidence for each claim you change, remove what has no evidence. A wrong claim caused
   by wrong code is a note to the coordinator, not a doc edit.
4. Tests: every test file that names a changed page (`grep -rl <page> tests/`), the links and prose
   tests, `python -m tests.prose --update` with every new finding judged, `ruff format` if a Markdown
   Python example changes. Do not run the full suite or `nox -s docs` locally; CI does.
5. Have an independent Opus medium reviewer agent read each changed page against the four checks;
   apply or answer its findings. Open one PR (only when ready to merge); its body lists per page
   the claims corrected or removed with evidence, sentences cut, what you did not check, and the
   reviewer's findings with their fate. Before merging, merge main and rerun
   `python -m tests.prose --update` (the ledger is shared). Admin-merge on green CI, including the
   `docs` job, then tell the coordinator and the X69 thread
   (cmsg_01SGEzGjUnRawkmyRzYxJfL9X6q2ximeEXRdWggtFzHqoQ).
