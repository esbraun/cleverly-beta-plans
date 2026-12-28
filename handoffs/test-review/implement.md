# Brief: apply the findings of the test review

Repository: /home/user/cleverly-tmle, branch checked out, shared by four implementers at once. Findings: `/home/user/cleverly-beta-plans/handoffs/test-review/batch-NN.md` for your batches; their rules are in `brief.md` beside them. Read both, and cleverly-tmle's `docs/development/testing-strategy.md` ("Tests that do not belong") and `CLAUDE.md`.

Findings are proposals. For each one, read the test, the covering test and the code it exercises, then apply it, change it, or reject it with a one-line reason. When you doubt that a removal is safe, keep the test.

- **remove**: delete the test and helpers, constants and imports nothing else uses. If the cover lacks one assertion, move that assertion over first.
- **redesign**: test through the public seam. Prefer the smallest change. Prove a new or changed check can fail: break the behaviour (in a scratch copy or by monkeypatch, never by editing `src/`), see red, restore.
- A test that checks nothing today comes first: give it an input that reaches the claim, or remove it.
- **merge**: apply only when it clearly simplifies.

Never weaken, loosen or remove a statistical check, threshold, tolerance, seed, replication count, study declaration or budget, recomputed verdict, provenance check, exact-law or oracle comparison, deliberate-mutation control, or a refusal's behaviour. A finding that would is rejected.

Boundaries:
- Edit only test modules of your batches (list: `grep '^## ' /tmp/batches/NN.txt`). Never `src/`, `docs/`, `.github/`, `tests/tiers.py`, `tests/ci-*.json`, `tests/memory_budget.py`, or files under `tests/canonical` and `tests/studies`. If a finding needs such an edit, or a library fix, or a test of another batch, leave it and list it in your final message with the exact edit needed.
- Do not run git commands that change state (no commit, stash, checkout, reset, add). Other implementers' edits are in the same tree: touch only your files.
- Leave to the coordinator: anything on `Folds` equality, a callable `effect` in refutation, weight-warning locations, `direct_effect.describe`, `PositivityReport._bound_label`, and the copies of `test_the_module_list_holds_every_study_specific_import`.
- A deleted test may be named elsewhere: `grep -rn <name> docs src tests CLAUDE.md`, and report each reference.
- Run with `.venv/bin/python -m pytest -q -p no:cacheprovider`, no `-n`, one process at a time, commands under 100 seconds (split a slow module by `-k`, or run it with `timeout 600` in the background and check later). Run every module you edited to green, then `.venv/bin/ruff check` and `.venv/bin/ruff format` on your files.
- Do not spawn agents. Post nothing anywhere.

Write `/home/user/cleverly-beta-plans/handoffs/test-review/applied-<first>-<last>.md`: one line per finding, grouped as removed, redesigned, merged, rejected (with the reason), left for others (with the exact edit), then the modules run and their result. Final message: at most 12 lines, with the counts and every "left for others" item.
