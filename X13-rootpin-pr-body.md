## What this changes

PR #270 exports `TimeToEvent` from the package root, as its plan states. The estimator contract
test still expected the old root set, so the `tests` jobs on main fail. This adds `TimeToEvent` to
the expected set at `tests/unit/test_estimator_contract.py`. Read that file first.

## Evidence

No implementation changes. No registered study reads this test, so no study applies.

`pytest -n 2` over the API, contract and documentation tests
(`test_estimator_contract.py`, `test_assessment_contract.py`, `test_documentation_*.py` and three
other contract files): 2433 passed.

## Checks

- [x] `ruff check .` and `ruff format --check .` pass
- [ ] `mypy` passes (no source change)
- [ ] `pytest -q -n auto --dist loadgroup` passes (CI runs it)
- [x] `python -m tests.prose` findings are fixed, or carry `accepted: <reason>` in `tests/prose-report.md` (no document changed)
- [ ] `nox -s docs` passes, if a document or a docstring changed (none changed)
- [ ] `python -m build`, strict Twine validation, archive checks, and clean install checks pass
- [ ] regenerated artifacts carry matching manifest hashes and line-feed endings (none regenerated)

🤖 Generated with [Claude Code](https://claude.com/claude-code)
