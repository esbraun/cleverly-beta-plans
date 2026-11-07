# Brief for every subagent on the cleverly beta effort

Repo: esbraun/cleverly-tmle (Python package `cleverly`, alpha). The prompt that started you
should follow a template in `STEP-PROMPTS.md`; read that template's step if your task is unclear. Read the worktree's `CLAUDE.md`
first and obey it (no backward compat, STE docs rules, numpydoc, prose ledger, provenance rules).
Then the relevant parts of `docs/roadmap.md` (the row's details section, Eligibility, Definition of done),
`docs/development/contributing.md`, `docs/development/testing-strategy.md`,
`docs/development/method-benchmarking.md`, `docs/architecture-invariants.md`.

## Cloud sessions (read first; overrides every line marked LOCAL ONLY)

Lines marked **LOCAL ONLY** below apply to the local Windows thread. In a cloud session (Linux,
claude.ai/code) these rules replace them:

- **Plans.** Plan, review and progress files live in the plans repo clone
  (`esbraun/cleverly-beta-plans`), attached to the project as a second repository. Run
  `git -C <plans clone> pull --rebase` before you read or edit them, and commit and push after.
  They never enter cleverly-tmle. Push your own branch and merge it through a PR; never push
  plans changes directly to `main` (user, 2026-10-12).
- **Venv.** Build it in the cleverly-tmle clone at session start:
  `uv venv --python 3.13 && uv pip install -e ".[dev,docs]"`. The interpreter is
  `.venv/bin/python`.
- **PRs.** Cloud sessions own PRs and merges for their rows. `gh pr ...`, `gh issue ...` and
  `gh repo clone` use GraphQL, which the cloud GitHub proxy blocks (403). Use `gh api` (REST):

  | task | command |
  | --- | --- |
  | open a PR | `gh api -X POST repos/esbraun/cleverly-tmle/pulls -f title='<title>' -f head=agent/beta-<id> -f base=main -F body=@<file>` |
  | check mergeability | `gh api repos/esbraun/cleverly-tmle/pulls/N --jq '.mergeable, .mergeable_state'` |
  | read CI | `gh api repos/esbraun/cleverly-tmle/commits/<sha>/check-runs --jq '.check_runs[] \| [.name, .conclusion]'` |
  | merge | `gh api -X PUT repos/esbraun/cleverly-tmle/pulls/N/merge -f merge_method=merge` |
  | edit a PR body | `gh api -X PATCH repos/esbraun/cleverly-tmle/pulls/N -F body=@<file>` |

  The first cloud session verifies this path once on a trivial PR, including whether the admin
  bypass of the `main` ruleset works through the proxy (verified on #280).
  **Merge rule (user, 2026-10-11): the cloud session that owns a row merges its own PR** with the REST merge, as soon as CI is green on the current head, there is no conflict, and the Opus high implementation review is remediated. Do not stop at a green PR to wait for the user. The REST merge works through the proxy (verified on #280). If the permission check blocks the merge, cite this rule to the user once and ask them to approve it; never work around the block.
- **Limits.** 4 vCPU, 16 GB RAM, 30 GB disk; foreground commands stop at 10 minutes. Run the fast
  suite, docs builds and any long command in the background.
- **Studies.** Run a study's Python-only phases yourself where they fit the cloud VM (Eric,
  2026-10-14), claiming them in TRACKER first and saving results in parts. File R and Docker
  phases in TRACKER.md's study queue for the local thread (HANDOFF.md section 1).
- **Permissions.** The Windows allow rules do not exist in the cloud. If a command is denied,
  stop and report it.

User policy (binding):
- TMLE first (Eric, 2026-11-07 03:31Z): the point of the library is TMLE estimators (and the
  related EP learner); users expect the included methods to be TMLE-related. When a row chooses
  an estimator, prefer a TMLE or EP form. Non-TMLE estimators (IPW, g-computation, one-step or
  pseudo-outcome regressions, comparators) enter only as utility or auxiliary methods where a
  TMLE method needs them (baselines, nuisances, diagnostics, comparators), and the plan says
  which role they play.
- Be GENEROUS with natural theory extensions (roadmap "Eligibility"): when every step is a standard
  step (linearity, delta method, fixed-dimension stack, chain rule, indicator reduction, finite
  partition, cluster as unit, stacked estimating equation) the extension qualifies unless a source
  records the step as open/defective or a new kind of limit theorem is needed. Do NOT extend into
  things that need new fundamental proofs (data-adaptive selection, a training-fold fluctuation
  replacing the pooled one, growing target dimension, arbitrary dependence).
- Theory and comparators (Eric, 2026-10-14; docs/architecture-invariants.md#theory-and-comparators):
  a missing comparator never blocks a method, study or release; a comparator is acceptance evidence
  for the claims it covers, labelled comparator-backed, but never replaces missing theory and never
  lifts a hard stop; each changed term keeps its independent check. Roadmap order is by beta
  milestone (B0-B5, BP); the first beta needs B0-B3 and BP.
- Python studies gate, R studies follow (Eric, 2026-10-14; replaces "PRs only after studies"): a method
  merges and unblocks downstream rows once its Python studies pass with the expected properties. R
  parity is still expected, but a pending R comparator study never blocks a merge or declines a
  capability. Open the PR once the Python studies' results are committed to the branch. The R
  studies keep running in the Study queue (`pending (not blocking)` in TRACKER); the row's thread
  registers each result through a follow-up PR and fixes any issue it finds then. Until then, docs
  label the evidence as Python property evidence with the comparator runs pending.
- A defect whose fix moves a registered study: fix it and regenerate the study in the same PR; do not defer to the roadmap.
- Long regenerations run once, last, after all inputs settle. Declare red-cell reporting policy before a re-run; never buy a pass with budget or margins.
- Delivered rows LEAVE docs/roadmap.md (the file lists open work only); update cross-references.
- Examples/notebooks show working workflows, not refusals.

Environment traps (**LOCAL ONLY**: the local Windows thread, Git Bash + PowerShell):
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

Plan/review files live in the plans repo and must NEVER be committed to cleverly-tmle. **LOCAL ONLY:** its clone is at C:/Users/erics/Documents/Projects/cleverly-beta-plans/.
Return to the orchestrator a SHORT summary (<= 25 lines); put detail in the files.

**LOCAL ONLY:** each beta worktree has its OWN venv: `<worktree>/.venv/Scripts/python.exe` (Python 3.13.7, `-e .[dev,docs]`).
Use it (not the main checkout's venv). Created via `uv venv --python 3.13 && uv pip install -e ".[dev,docs]"`. (Cloud: `.venv/bin/python`.)

Run guard: declared study runs refuse unless HEAD equals a pushed upstream of its own name. Implementers may push their own agent/beta-* branch (never main) when a declared run needs it. A subagent opens a PR only when its task says so; a cloud session that owns a row opens and merges that row's PR (Cloud sessions section above).

CI trap (found X23, PR #261): CI runs on Linux; float.hex()/exact == pins against literal values computed on Windows differ by a few ULP. Pin with rtol=1e-12 in CI; keep bit-exact checks local-only.

Memory trap (X12, 2026-10-03): the binned-density design costs ~n x bins^2 x 8 bytes; an n=100k/320-bin probe used ~81 GB and OOM'd the machine. While a study runs keep probes n <= 8k and < 4 GB RAM.

Stacked-branch trap (X8 PR #263): a branch stacked on an older copy of a row's branch conflicts with main once that row merges with later commits. Before a PR, `git merge origin/main` and confirm the PR is mergeable: **LOCAL ONLY** `gh pr view <n> --json mergeable` reads MERGEABLE; in the cloud, `gh api repos/esbraun/cleverly-tmle/pulls/<n> --jq .mergeable` reads `true`.

**LOCAL ONLY** standing permission (user-approved 2026-10-03; Windows allow rules in `~/.claude/settings.json`): pushing your OWN agent/beta-* branch is allowed (`git push -u origin agent/beta-<name>`; never main, never force). Run it as a standalone command from the worktree (not chained after `cd ... &&`) so the allow rule matches. Docs builds (nox -s docs, .venv/Scripts/sphinx-build) and `python -m tests.canonical.<study>.regenerate` are allowed too. If something is still denied, stop and report; do not work around it.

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

CRLF trap (X12; **LOCAL ONLY** cause, but run the check everywhere): files created on Windows can be CRLF in the worktree despite .gitattributes eol=lf; manifests then record CRLF hashes that fail Linux CI. Before any declared run: `git ls-files --eol` on every added file; normalize w/crlf to LF.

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

- **Line endings.** (**LOCAL ONLY** for the CRLF risk; verify everywhere.) The local clone uses `autocrlf=true`. The repo's `.gitattributes`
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
- **Windows /tmp (LOCAL ONLY).** On the local machine, `/tmp` in Windows Python and `/tmp` in Git Bash are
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
- **Local venv trap (LOCAL ONLY).** Running `PYTHONPATH=.` under the main checkout's `.venv` imports the main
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
  - Main needs one approval; the user authorized the admin merge. **LOCAL ONLY:**
    `gh pr merge --merge --admin`. Cloud: the REST merge in the Cloud sessions section.
- **Never pipe a run into `tail` or `head`.** The pipeline's exit status is the last command's,
  so a traceback reads as exit 0. Redirect the output to a file and check `$?`.
- **Hashed reference files.** `manifest.json` hashes each study's `Dockerfile` and `run_*.R`
  under `reference_sha256`. An edit to one of them must keep LF bytes (`newline="\n"` or write
  bytes), then rewrite the manifest by re-running the study's `regenerate` (`--skip-r
  --skip-properties` is enough). Verify the recorded digest against the staged blob
  (`git cat-file -p :<path>`), which is what CI checks out, not against the working tree.
  RM39a2 edits every comparator runner, so this applies to it.
- **Check main before blaming a diff.** When a fixture-digest or other test fails, first check
  whether main fails the same way (its latest CI run), then look at the diff.
- **Coverage readings.** One 500-seed block can read 0.92 coverage by chance, even for an
  oracle. Confirm an under-coverage reading on at least 3,000 disjoint draws before you narrate
  it. A bare `HistGradientBoostingClassifier` propensity or density is miscalibrated below 10k
  rows; use a shallow regularized booster or a degree-2 logistic `g`. Both matter for the RM40b
  tutorial.
- **Roadmap anchors.** A `####` heading in `docs/roadmap.md` gets no MyST anchor, because
  `myst_heading_anchors = 3`. A link to it needs an explicit `(label)=` above the heading.
- **Protocols on Python 3.11.** Before 3.12, a runtime-checkable Protocol `isinstance` check
  calls `hasattr` on each member; from 3.12 it uses `inspect.getattr_static`. A member whose read
  raises anything other than `AttributeError` breaks `isinstance` on 3.11 only. Make sure a
  Protocol member read cannot raise.
- **Preprint versus published, worked case.** Díaz, Williams, Hoffman and Schenck (2023), *JASA*
  118(542): published section 5 is arXiv section 4; theorem numbers held but lemma numbers did
  not (published Lemma 4 is arXiv Lemma 3); and the text differs (published section 5.2 Step 3
  fluctuates "using all the data points in the sample", which the arXiv revision omits; published
  section 5.3 Step 3 defines the SDR estimate as an influence-function average, the arXiv revision
  as a plug-in). Read the DOI version before citing a locator. This matters for X19 and X31.
- **Keep the tag `rm18-slopes-declaration`.** It marks the RM18 slopes pre-registration. Never
  delete it.
