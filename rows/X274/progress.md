# X274 progress

## Current state

- **State:** implemented and reviewed ([review and two repeats](implementation-review.md), all findings fixed). The PR is open and waits
  for CI. The review found the defect of B2 in the longitudinal engine too, and this row fixes it.
- **Branches:** cleverly-tmle `claude/project-thread-qdpye1` @ 7fe29b58.
- **Open PRs:** cleverly-tmle #1295, CI running. Its body is [pr-body.md](pr-body.md).
- **Running jobs:** none. `Scratch:` none.
- **Open decisions:** none.
- **Next step:** merge #1295 as a merge commit once every CI job is green, check main, then close the row.

## Notes for the implementer

- `python requests.py <library root>` in [probe](probe/) shows the arm labels, `reports.py` the two fold-level reports and `sparse.py` the copies of a
  sparse-arm result. Set `PYTHONPATH` to the `src` of the same root.
- A worktree has no venv of its own. The venv of the main clone works with `PYTHONPATH=<worktree>/src`.
- `test_support_rows.py` takes about a minute with two workers. Run the modules of plan section 4 in parallel, not in one command.
