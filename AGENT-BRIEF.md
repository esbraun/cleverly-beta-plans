# Brief for every subagent on the cleverly beta effort

Repo: esbraun/cleverly-tmle (Python package `cleverly`, alpha). Read the worktree's `CLAUDE.md`
first and obey it (no backward compat, STE docs rules, numpydoc, prose ledger, provenance rules).
Then the relevant parts of `docs/roadmap.md` (the row's details section, Eligibility, Definition of done),
`docs/development/contributing.md`, `docs/development/testing-strategy.md`,
`docs/development/method-benchmarking.md`, `docs/architecture-invariants.md`.

User policy (binding):
- Be GENEROUS with natural theory extensions (roadmap "Eligibility"): when every step is a standard
  step (linearity, delta method, fixed-dimension stack, chain rule, indicator reduction, finite
  partition, cluster as unit, stacked estimating equation) the extension qualifies unless a source
  records the step as open/defective or a new kind of limit theorem is needed. Prioritize parity with
  the pinned comparators and limiting refusals. Do NOT extend into things that need new fundamental
  proofs (data-adaptive selection, fold-local update replacing pooled, growing target dimension).
- A defect whose fix moves a registered study: fix it and regenerate the study in the same PR; do not defer to the roadmap.
- Long regenerations run once, last, after all inputs settle. Declare red-cell reporting policy before a re-run; never buy a pass with budget or margins.
- Delivered rows LEAVE docs/roadmap.md (the file lists open work only); update cross-references.
- Examples/notebooks show working workflows, not refusals.

Environment traps (Windows, Git Bash + PowerShell):
- Repo clone has autocrlf=true; hashed artifacts must be written/verified as LF.
- Main checkout's `.venv` (Python 3.13) installs the MAIN checkout's src editable. If you use it from a
  worktree set `PYTHONPATH="<worktree-windows-path>/src;<worktree-windows-path>"` (from `pwd -W`, `C:/...` form)
  and assert `cleverly.__file__` is under the worktree before any run. Prefer creating/using the worktree's own venv if present.
- Bash heredocs collapse backslash escapes in generated Python; use the Write tool for code with "\n".
- /tmp differs between Windows Python and Git Bash.
- pandas comparing to committed CSV artifacts: use float_precision="round_trip".
- Never run two mutation-probing processes in one worktree; back up (hash-verified) before mutation proofs.
- Use all cores for long work, but never two parallel layers at once.
- Never use bare `git stash`.

Checks before handoff (per CLAUDE.md): `ruff format` + `ruff check` over the tree, mypy as configured,
fast suite `pytest -q -n auto --dist loadgroup`, `python -m tests.prose` (+ `--update`, judge findings
in tests/prose-report.md), `nox -s docs` when docs change.

Plan/review files live in C:/Users/erics/Documents/Projects/cleverly-beta-plans/ and must NEVER be committed to the repo.
Return to the orchestrator a SHORT summary (<= 25 lines); put detail in the files.

Each beta worktree has its OWN venv: `<worktree>/.venv/Scripts/python.exe` (Python 3.13.7, `-e .[dev,docs]`).
Use it (not the main checkout's venv). Created via `uv venv --python 3.13 && uv pip install -e ".[dev,docs]"`.

Run guard: declared study runs refuse unless HEAD equals a pushed upstream of its own name. Implementers may push their own agent/beta-* branch (never main, never open PRs) when a declared run needs it.

CI trap (found X23, PR #261): CI runs on Linux; float.hex()/exact == pins against literal values computed on Windows differ by a few ULP. Pin with rtol=1e-12 in CI; keep bit-exact checks local-only.

Memory trap (X12, 2026-10-03): the binned-density design costs ~n x bins^2 x 8 bytes; an n=100k/320-bin probe used ~81 GB and OOM'd the machine. While a study runs keep probes n <= 8k and < 4 GB RAM.

Stacked-branch trap (X8 PR #263): a branch stacked on an older copy of a row's branch conflicts with main once that row merges with later commits. Before a PR, `git merge origin/main` and confirm `gh pr view <n> --json mergeable` is MERGEABLE.

Standing permission (user-approved 2026-10-03): pushing your OWN agent/beta-* branch is allowed (`git push -u origin agent/beta-<name>`; never main, never force). Run it as a standalone command from the worktree (not chained after `cd ... &&`) so the allow rule matches. Docs builds (nox -s docs, .venv/Scripts/sphinx-build) and `python -m tests.canonical.<study>.regenerate` are allowed too. If something is still denied, stop and report; do not work around it.

Provenance clarification (X27 review): Python module hashes in manifests are NOT gated; a post-run edit to a study's Python module needs no provenance-revisions row. Only container and R-runner hashes are gated and need a row.

Power-cell sizing (F1 lesson): every power/rejection cell must have its exact-law power computed in the pre-run design test (from the declared contrast, efficiency SD and n) and must reach the declared floor before the declaration commit. Never copy a sibling study's n without recomputing.

Near-zero comparisons: never compare a possibly-zero truth/value with atol=0 (CI numpy versions differ at 1e-16). Use a small named absolute floor and keep mutation controls above it.

Privacy: never send the user's email or other identifiers to any external service (e.g. unpaywall's email parameter). Use anonymous access only; if a source needs identification, skip it and report.

RED-CELL RULE CHANGE (user, 2026-10-07; supersedes 'never change a study after a verdict'):
- Diagnose every red cell first. If it reveals a GENUINE problem -- an algorithm defect, an inconsistent
  estimator, or a test/design bug that makes the cell measure the wrong thing -- FIX it (code or test) and
  re-run under a fresh declaration commit that records what changed and why. This is allowed after a verdict.
- NEVER game: no change whose effect is to make a test less meaningful or easier to pass (moving margins,
  buying replications, weakening the law, dropping/relabelling cells, oracle substitution).
- Finite-sample reds with no defect still go to `reporting` with an owner, declared before the repeat.

CRLF trap (X12): files created on Windows can be CRLF in the worktree despite .gitattributes eol=lf; manifests then record CRLF hashes that fail Linux CI. Before any declared run: `git ls-files --eol` on every added file; normalize w/crlf to LF.

## Calibration cells need R sized for pass probability (2026-10-07)

The shipped SE-ratio rule needs the 99% bootstrap interval of the SE ratio inside [0.93, 1.07].
A perfectly calibrated cell passes it with probability of about 0.16 at R = 800, 0.80 at R = 1,600
and 0.95 at R = 2,400. Size R for every positive calibration cell so that the pass probability
under perfect calibration is at least 0.90. Compute that in the design test before declaration,
and never copy R from a sibling study.

## Reading a red calibration row (2026-10-08)

A red calibration row is a finite-sample red only when three things hold: the 99% interval of its
SE ratio contains 1, its coverage is consistent with 0.95, and the diagnosis finds no defect. It
then goes to reporting with an owner. Any other red row is a defect suspect. Diagnose it, fix a
defect and re-run under a fresh declaration, and report it only when the diagnosis finds no
defect. An unfixed defect never ends as an owner row. Declare this reading before the run.

## Check every interval against the linear-remainder pattern (2026-10-08)

Three rows found the same flaw this session: X21 (WP302), shipped DR-TMLE (R_3 and its mirror), and
X17 (condition (v)). In each, the source called a remainder second order, but the remainder is
linear in one nuisance's error. That happens whenever the estimator fits a reduced regression or
mechanism on an estimated index (g_n or Qbar_n), and the theory treats conditioning on
(index_n, index_0) as harmless. LINEAR-REMAINDER-AUDIT.md gives the pattern and the test.

Every plan and implementation that ships an interval must say whether its remainder has this form.
If it does, the interval ships only in the cases where the term vanishes (H1 or H2, or a known
mechanism). Elsewhere it takes a withholding status. A registered study needs one cell on a non-H1
law with an estimated index, so the evidence can see the term.

## Durable rules carried over from local memory (2026-10-11)

Cloud sessions do not load the local `~/.claude` memory, so these rules live here.

- **Line endings.** The local clone uses `autocrlf=true`. The repo's `.gitattributes`
  (`* text=auto eol=lf`) and `tests/studies/evidence/manifest.py`'s `write_csv` and `write_lines`
  keep hashed artifacts as LF. Verify `git ls-files --eol` before committing hashed artifacts. A
  CRLF hash passes on Windows and fails on Linux CI.
- **Notebooks.** Execute them with `python scripts/execute_notebook.py <path>`. `jupyter
  nbconvert` exits 0 without running anything. The notebook gate hashes only the code-cell
  sources, so stale outputs pass CI. Re-execute every notebook whose code or library behaviour
  changed. Notebooks show working workflows and never showcase refusals.
- **Cores.** Saturate cores for long work, but never run two parallel layers on the same cores,
  such as nested pools or a Python phase overlapping a container phase. Use
  `tests/parallel.py:available_cores()`.
- **Heredocs.** The Bash tool collapses `\` inside a heredoc, even with a quoted delimiter. Write
  generated sources containing doubled backslashes with the Write tool.
- **Windows /tmp.** On the local machine, `/tmp` in Windows Python and `/tmp` in Git Bash are
  different directories. Verify the destination after publishing a PR body from a temp file.
- **Fix the pattern, not the instance.** When a review finds a defect, hunt for the same pattern
  across sibling modules. Copied scaffolding spreads blind tests.
- **Python versions.** CI tests Python 3.11, 3.12 and 3.13. Stdlib error classes differ: for
  example, `dataclasses.replace` raises `ValueError` before 3.13 and `TypeError` from 3.13 on.
  Linux CI also differs from local floats at the last bits, so use `rtol` and never `.hex()` pins.
- **Source mutations.** Before mutating source to prove a witness, copy the file outside the repo
  and record its sha256. Restore it and verify the hash. Never run two mutation-probing agents in
  one worktree.
- **Parallel agents.** Serialize agents that share a fact (an order, a count, a name or an exact
  string), even when they edit disjoint files.
- **Plan agents are read-only.** A `Plan` subagent cannot write files. Save its returned plan
  yourself.
- **Float parsing.** Compare against committed CSV artifacts with
  `pd.read_csv(path, float_precision="round_trip")`. The default parser is off by 1 ULP.
- **Local venv trap.** Running `PYTHONPATH=.` under the main checkout's `.venv` imports the main
  checkout's `cleverly`. Use the worktree's own venv, and check `cleverly.__file__`.
- **Regenerate once, last.** Run a long study regeneration once, after every row that could move
  its inputs has landed.
- **Fix study-moving defects, don't defer them.** Implement the fix and regenerate the affected
  studies in the same work. Do not open a roadmap row for it.
- **Generous natural extensions.** These are standard steps: linearity, the delta method, a
  fixed-dimension stack, the chain rule, an indicator reduction, a finite partition, a cluster as
  the unit, and stacked estimating equations. An extension built from them qualifies unless a
  source records an open or defective step, or a new limit theorem is needed.
- **Citations.** Cite the published (DOI) version with locators someone actually read. Preprint
  and published section numbers and substance differ. Never cite unread material.
- **No backward compatibility.** Never plan a migration, backfill, re-stamp or deprecation alias.
- **Stacked merges.**
  - Deleting a merged base branch closes the next PR, so retarget it to main first.
  - Retargeting does not run CI. Merge main into the head branch and push before merging.
  - Main needs one approval; the user authorized `gh pr merge --merge --admin`.
