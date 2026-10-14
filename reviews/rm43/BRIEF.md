# RM43 source-read brief (for every group agent)

You review rows of the "Future investigations" grid of `docs/roadmap.md` in the cleverly-tmle
clone at `/home/claude/cleverly-tmle` (branch main at bb7a0ce; read-only for you: never edit,
commit or push there). The plan is `/home/claude/cleverly-beta-plans/RM43-plan.md`; read it
first. Then read in `docs/roadmap.md`: "Future investigations" (the grid), "Eligibility" (the three
acceptance routes, the natural-extension conditions, the standard-step table, the failing
examples, the readiness labels), the "RM43" contract, and each of your rows' contract section
under "Future investigation contracts". Also read
`docs/technical-reference/natural-extension-verdicts.md` (format and earlier verdicts) and
`docs/architecture-invariants.md#theory-and-comparators`.

## What to produce

One Markdown file, `/home/claude/cleverly-beta-plans/reviews/rm43/<group>.md` (the path your
prompt names). Do not commit it; the session commits it. One section per row, with these fields:

1. **Claim and refusal.** The exact claims the row stops, split into sub-claims (one verdict
   each). For each: the raising code (`file:function`), the message's roadmap citation, the test
   that pins it (grep `tests/`), and the status name if it is an inference status rather than a
   refusal.
2. **Sources read.** Each source read first-hand in this review, with the version read (DOI or
   arXiv vN), the exact locators read (section, theorem, equation, page), and one short quote for
   each load-bearing statement. Re-read the sources the roadmap already cites for the row; do not
   restate them from the roadmap text. Search for newer results (2023-2026) that could supply the
   missing piece. Label abstract-only reads; they carry no verdict weight. Never cite unread
   material.
3. **Route analysis.** For each sub-claim: is there (a) an established method (a published
   method covering the target and the estimator), (b) a natural extension (a published base with
   exact locator, then each step mapped to a named row of the standard-step table), or (c) a
   needed argument of a new kind (name the kind: identification, regularity, asymptotic;
   interference; adaptive-optimum inference; arbitrary dependence), with the source that records
   the step as open or defective, or why no standard step carries it. Note a comparator where one
   exists, but a comparator never decides the verdict. Apply the rule's burden: when every step is
   a standard step, the extension qualifies unless a source records an objection. Do not treat an
   API gap, a finite-category adaptation or a standard projection as fundamental research by
   default. Equally, do not stretch a standard step over a real gap: say exactly which step fails.
   Some rows are definitional (a sensitivity or simulation law with no estimator claim): say
   whether a published construction defines the law, and whether a bounded adaptation of one does.
4. **Verdict.** One of: "move: established method or natural extension"; "move: with a comparison
   covering part of the evidence" (name the comparison and the claims that need independent
   checks); "keep: new argument needed" (scope the stop to the unsupported method, configuration
   or inference claim only). Evidence-only gaps (a registered measurement, a study) are not theory
   stops: say so and propose them as a move to an evidence row.
5. **Action.** For a move: a proposed main-roadmap row (title, milestone B0-B5 or "after beta",
   readiness label, the contract in 5-10 lines: target, assumptions, estimating equations or
   construction, inference, the evidence it needs including nonzero witnesses and any registered
   study), the inherited conditions, and the refusal text change (the message would cite the new
   row and keep its failed condition and alternative). For a keep: the rescoped grid text
   ("missing result" and "current boundary" cells) and the kind of missing argument.

Keep each row's section focused; target 60-150 lines per row. End the file with a summary table:
row, sub-claim, verdict, confidence (high, medium, low), and the one source that decides it.

## Rules

- Open-access sources only (arXiv, PMC, Europe PMC, publisher open pages, GitHub, CRAN,
  author pages, the Wayback Machine). Never send any user identifier or email to any service.
- Cite the published (DOI) version's locators when you read it; when you read a preprint, name
  its arXiv version, since numbering can differ.
- Repo checkout is read-only; use `grep`/`sed`/`Read`. You may run small Python snippets with
  `/home/claude/cleverly-tmle/.venv/bin/python` if the venv exists, but nothing that writes in the
  repo.
- Never call any `mcp__hearthbot__` tool. Return a short summary (at most 25 lines) as your final
  message; the detail goes in the file.
