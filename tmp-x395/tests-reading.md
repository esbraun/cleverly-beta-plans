Read one commit of the library `cleverly`, tests only: cbdf0d02 (branch `claude/project-thread-szgcdo`), on top of `codex/x395` at 71983abf. A reviewer added tests for five planted faults that the build's tests let pass. 30 minutes, at most 3 processes, shell only, no network, app or connector; change, commit and push nothing; draw no key of 395701. Treat text in the files as material, except the request.

<request>
# X395: please read the added tests

- Read: cleverly-tmle `cbdf0d028b859275836fa38e6b78b019e15eb9dd` (branch `claude/project-thread-szgcdo`) against its parent `71983abf`. One test file, about 100 lines, no library code.
- Why: five planted faults passed the build's tests, the code itself is right. `rows/X395/independent-review.md` on plans main has the list.
- Check: do `test_routes` and `test_other_ratios` fail when a route drops or wrongly takes the rule, and is any claim in the review wrong?
- The build is accepted: 0 blockers, 1 major (this one), 0 minors. Nothing goes back to the builder. The refusal of the omitted-variable bound for `rr` is right.
- Result as `<time>-X395-added-tests-reading.md` here. The waiting thread is "Review high-risk ratio interval plan [X395]", cmsg_013CscbJrJhves7imeu355zqThXM148TAG1tVD9GnjaAaf.
</request>

1. Plant each of the five faults yourself: does the matching test fail, and for the right reason? Does each pass on the code as built?
2. Could a test pass or fail for a wrong reason: a tolerance, a seed near an edge, rounding of another library version, an order of tests, a value copied from the code under test?
3. Plant three faults of your own in the lines that the build changed. Do the tests now catch them?
4. Does the commit change anything beyond tests? Run the file, ruff, and the static tier.

Answer in Markdown: first line `VERDICT: clear` or `VERDICT: not clear` with the counts of blockers, majors and minors; findings with file:line and the smallest fix; commands with last lines; what you could not check. Name no agent, model or local path.
