# X127 implementation review

**Verdict: merge after fixes.** M1 to M3 are contained fixes in `tests/docs_impact.py`, each with a test. M4 is map edits. Nothing needs a redesign. Re-run this file's checks afterwards (the 60-merge script below) rather than a full re-review.

Reviewed: `git diff 02e5581b...f6a073bc9` on `claude/project-thread-35vhvh` (14 files), against plan rev 2 (section 10 governs), `plan-review.md`, and the uncommitted plans guide edits.

| severity | count |
| --- | --- |
| blocker | 0 |
| major | 4 |
| minor | 8 |
| nit | 6 |

## Verified, no finding

- **Plan conformance.** Every rev-2 row is built: M1 (`see_also`), M2 (`all` covers routed pages only, and the summary shows each waived page's reason), M3 (`PUBLISHED` plus the API-page test, with two learners modules taken out of `INTERNAL`), M4 (`--no-renames`, and a `git mv` test), M6 (with the `grid` control), M7, M8 (union of the two maps, and `map_changes` printed), M9, the "default"-line rule, m1 to m9, and n1 to n3. Nothing outside the plan changed. `tests/prose-report.md` needed no refresh: `test_documentation_prose.py` and `test_documentation_links.py` pass (5495).
- **Git behaviour on a GitHub `pull_request` checkout.** HEAD is the synthetic `refs/pull/N/merge` commit, and `origin/<base>` exists with `fetch-depth: 0`. `git merge-base origin/main HEAD` returns `M^1`, the base tip. If main moves between the creation of the merge ref and the checkout, it still returns `M^1`. `diff M^1 M` is exactly the PR's change applied to the current base, so the check behaves right. The base map is read at the base tip.
- **Partial clone (`filter: blob:none`).** Unchanged files share blob ids between the base tip and the merge commit, so git lazily fetches only the base side of changed files. `actions/checkout` persists credentials, so that fetch works. HEAD's blobs are present after checkout.
- **Whitespace rule.** Checked empirically: `--numstat -w --ignore-blank-lines` prints nothing for a change that only touches whitespace or blank lines. A deleted page counts as edited.
- **Renames and deletions.** A rename routes both paths. A deleted module's head text is `None`, and the moved names are filtered out by the head package surface.
- **Waiver parsing and evaluation.** Handled correctly: `\r`, fences, HTML comments, backticked targets, `./` prefixes, bullets, unknown pages versus stale waivers, and `all` with nothing routed.
- **CI safety.** The workflow has `permissions: contents: read`. The body is read from `GITHUB_EVENT_PATH`, and the base ref goes through `env`. stdout is wrapped in a random `::stop-commands::` token, and waiver reasons go only to the step summary. I ran it locally under `GITHUB_ACTIONS=true` with a CRLF body in an event payload, and it behaved as intended.
- **Standard library only.** `python3 -I` importing `tests.docs_impact` and `tests.docs_map` loads no third-party module, and `tests/__init__.py` is empty.
- **Python versions.** The code uses no syntax newer than 3.11 (checked with `ast.parse(feature_version=(3, 11))`), and `check()` runs under `python3.11` on real history.
- **xdist safety.** Each test gets its own `tmp_path` repository, and `monkeypatch` scopes the `PUBLISHED` patch. The temporary `sys.modules` entry is per process.
- **Tooling.** The targeted tests pass (33 in 3.2 s). Ruff check and format are clean. `mypy` does not cover `tests/` (`files = ["src/cleverly", "scripts"]`).
- **Timing.** The check took 0.5 to 5 s per merge over 60 historical merges, with no errors. The workflow's "about a minute" is dominated by setup.
- **This PR in CI.** The workflow runs on this PR, because pull_request events use the merge commit's workflow files. It passes with an empty body: the only routed pages, `docs/development/pull-requests.md` and `docs/architecture-invariants.md`, are both edited, and there are no removed, default or added findings. **The PR body must carry no `Docs-waiver:` line** for anything else, because such a line would be stale and would fail.
- **Docs.** CLAUDE.md, pull-requests.md, contributing.md, the template, the roadmap Definition of done and the roadmap-delivered row match the code. The new text has no em dash, every paragraph has at most six sentences, and the links pass.
- **Mutation controls in `test_docs_map.py`.** They are real: each doctored input goes through the same function as the live assertion.
- **Mutations of `docs_impact.py`.** I backed the file up and checked its sha256, which was restored to `134f9cd8...`. Dropping the "default"-line rule fails `test_a_changed_default_...`. Dropping the stop-commands line fails `test_ci_output_never_echoes_the_body`.

## Findings

### M1 (major): `quoted()` matches prose between two code spans

`tests/docs_impact.py:431-436`. The pattern `` `[^`\n]*?NAME[^`\n]*?` `` cannot tell an opening backtick from a closing one. It therefore matches from the end of one span to the start of the next.

- **Failing input:** `quoted({"starts"}, {"p.md": "The \`0.2.N\` series starts at \`0.2.0\`."})` returns a hit.
- **Real history:** at merge `30ab66ea3` (the glmstar removal), the removed name `starts` gated six pages, which `all` cannot waive. Five of the six hits were prose between spans, for example `releases.md:48` and `results-assessment.md:794` ("`run_all()` never starts it. ... `elements()`").
- **Fix:** tokenise the spans left to right with `re.finditer(r"(`+)([^`\n]+?)\1", line)` and search each span's content for `(?<![\w-])NAME(?![\w-])`. Keep the `cleverly.<name>` branch as it is. Add a test with two spans on one line and the name between them. `stale_defaults` already uses `findall`, which pairs spans correctly, so it is unaffected.

### M2 (major): "published" means every public-looking name of a `PUBLISHED` module, not its `__all__`

`tests/docs_impact.py:382-387` (`published()` takes `surface(source).names`, which includes every non-underscore top-level def plus all members and parameters) and `:685`. Plan M3 and M7 define the published surface by the modules' `__all__`, and the function's own docstring says "export".

- **Failing input:** over 60 historical merges, 6 of the 20 "added" findings are helpers that are not in `__all__`. These are `msm.py`'s `tuple_level_refusal` and `reads_numeric_levels` (`01ee72022`), and `assessment.py`'s `family_simulated_refusal`, `projection_evalue_refusal`, `curve_sensitivity_record` and `curve_sensitivity_rows`. Each one needs a waiver by name.
- **Second gap:** `surface()` and `test_docs_map.exported()` read only `ast.Assign`. They miss `__all__ += [...]` at `src/cleverly/interventions/__init__.py:83`, so `DoseQuantile`, `LinearQuantileRegression` and `SupportBoundary` are absent from the published set and from the `INTERNAL` guard.
- **Fix:** add a helper `exports(source)` that reads the `Assign`, `AugAssign` and `AnnAssign` forms of `__all__`. Set `published()` to the union of `exports(src)` over `PUBLISHED`. The `only=` filter at `:685` then keeps members and parameters of exported classes and functions only. Use the same helper in `test_docs_map.exported()`. Add a test: a public `def helper()` added to a `PUBLISHED` module but left out of its `__all__` gives no "added" finding.

### M3 (major): `Literal` options in module-level aliases are invisible

`tests/docs_impact.py:287-296, 329-369`. `_literals` reads only annotations written inline. `src/cleverly` has 88 module-level aliases, such as `MSMLink = Literal["identity", "log", "logit"]` (`msm.py:162`, used by `link: MSMLink`), `TargetingLabel` and `BootstrapKind`. About 198 `Literal[...]` uses are inline. Removing `"log"` from `MSMLink` is not detected, although plan M5 lists `Literal` options in the surface.

- **Fix:** in `surface()`, for each top-level `Assign`, `AnnAssign` or `TypeAlias` whose value contains a `Literal[...]`, add its string options to `names`. Restrict this to aliases that a public annotation in the module references, or accept all aliases: the removal path is filtered by the head package surface anyway. Add a test that removes an option from an alias while a page quotes `` `link="log"` ``.

### M4 (major): the map gates frequent changes on pages that history almost never edits

Run over the 60 first-parent merges before `02e5581b`, using `check(M^1, "", head=M)`. The numbers are routings and edits. Each routing that went unedited would now need a waiver.

| page | routed | edited |
| --- | --- | --- |
| `docs/api/study-design.md` | 11 | 0 |
| `docs/user-guide/data-design.md` | 11 | 0 |
| `docs/api/methods.md` | 10 | 0 |
| `docs/user-guide/reading-output.md` | 10 | 0 |
| `docs/api/estimands.md` | 11 | 1 |
| `docs/user-guide/sensitivity.md` | 11 | 1 |
| `docs/user-guide/settings.md` (guarded) | 10 | 1 |
| `docs/user-guide/capabilities.md` (guarded) | 10 | 1 |
| `docs/api/index.md` (a 25-line toctree) | 3 | 0 |

The `docs/api/*.md` pages are mostly autosummary lists. Their content is already covered by the removed-name and added-name scans. The area for `study.py`, `protocol.py`, `_declarations.py` and `bases.py` gates four pages, and `study.py` changes in roughly one merge in six.

Separately, `tests/docs_map.py` sits in the "pull request workflows and template" area, which gates `docs/development/pull-requests.md` (`tests/docs_map.py:676-685`). The honesty test makes every PR that adds a module edit the map. Every such PR must therefore waive pull-requests.md, so the framework generates its own boilerplate waiver. This is the architecture-invariants *reconsider-when* condition.

**Fix:**

- Move `API + "study-design.md"`, `"estimands.md"`, `"methods.md"` and `"index.md"` to `see_also` in their areas. The name scans cover their lists.
- Move `UG + "reading-output.md"` to `see_also` for the summary internals, or gate it on `_summary/vocabulary.py` only.
- Give `tests/docs_map.py` its own area with pull-requests.md as `see_also`.
- Re-run the calibration and record the new median in the plan.

Keep `data-design.md`, `estimands.md` and `settings.md` gating if the owner wants them as review prompts. I would note in the plan that "0 edits in 11" may be drift, not irrelevance.

### m1 (minor): test gaps; three mutations survive

- Changing `blanket_ok=True` to `False` for routed findings (`:555`) still passes, because no test shows `all` satisfying a routed page.
- Disabling the `all`-with-nothing-routed problem (`:584`) still passes.
- Deleting `"-w"` (`:163`) still passes, because the whitespace test adds blank lines only.
- Missing tests: a positive witness for a removed *parameter* (only the "lives on elsewhere" control exists), a removed `Literal` option, the `--worktree` path with an untracked file, and an assertion in the rename test that the moved names give no "removed" finding.
- **Fix:** add one test for each.

### m2 (minor): generated pages and the roadmap count as documentation for the name scans

`tests/docs_impact.py:404-428`. Generated study pages under `docs/technical-reference/method-evidence/` are searched for removed names. `30ab66ea3` flagged `clustered-few-cluster-tmle.md`, which cannot be fixed by hand. They also count as "mentions" of an addition, as does `docs/roadmap.md`, where planned work is described.

- **Fix:** exclude `^docs/technical-reference/method-evidence/(?!how-to-read)` in `doc_pages()` and `doc_texts()`, with the same regex as `GENERATED_PAGES` in `test_docs_map.py`. Consider excluding `roadmap.md` from `mentioned()`.

### m3 (minor): removed names from private modules count as public

`tests/docs_impact.py:679-691`. `starts` was a top-level function of `learners/_glmstar.py`. A public-looking name in an underscore module is not part of the API that the docstring and pull-requests.md describe ("public name").

- **Fix:** keep a lost name only if it belonged to the *base* published surface (via the M2 helper on the base sources) or is a member or parameter of an exported object.

### m4 (minor): a `|` in a waiver reason breaks the step-summary table

`tests/docs_impact.py:629-631`. The status cell embeds the raw reason, so `Docs-waiver: docs/a.md: x | y | z words` shifts the columns.

- **Fix:** escape `|` as `\|` in `status` and `why` (and in `guards` for symmetry).

### m5 (minor): the architecture-invariants paragraph contradicts the one above it

`docs/architecture-invariants.md:1027` says the check "is the one documentation check outside the fast tier". The previous paragraph (`:1001`) describes the `docs` job's `-W` build, which also runs outside the fast tier.

- **Fix:** "It is the one documentation check that reads the pull request's diff and body; ...".

### m6 (minor): the "targeting step" area gates no page

`tests/docs_map.py:323-327`. `cleverly.fluctuation` is in `PUBLISHED`, and `docs/api/results-assessment.md:25-73` documents `Fluctuation`, `FoldFluctuation` and `TMLEResult.fluctuations`. Yet a change to `fluctuation/*.py`, `estimators/targeting.py` or `utils/bounds.py` routes no gating page, and `api/results-assessment.md` is not even in its `see_also`.

- **Fix:** add `API + "results-assessment.md"` to its `see_also`, and gate one page, for example `TR + "point-treatment-tmle.md"` as the docstring rule "shared internals gate one page each" says.

### m7 (minor): plans guide uses `{DRAFT_BODY}` with no producer

`guide/step-prompts.md:309`: section 5 runs `--body-file {DRAFT_BODY}`, but section 4's `<verify>` (`:263`) says only "drafting a waiver" and names no file.

- **Fix:** section 4 says "write the draft PR body, waiver lines included, to rows/{ROW}/pr-body.md and run `--worktree --body-file` on it". Section 5 then reads that path.

### m8 (minor): the documentation tests are not in `IN_SCOPE`

`tests/docs_map.py:63-79`. Plan §2A includes "the documentation tests (-> the development pages that describe them)", and rev 2 did not drop them. `tests/unit/test_documentation_*.py` changes route nothing, although testing-strategy.md and writing-for-readers.md describe them.

- **Fix:** add `tests/unit/test_documentation_*.py` with `see_also` on those pages, or record the drop in plan section 10.

### n1 (nit): the docstrings overstate the "no body text" claim

`render()` (`:612`) and the workflow comment say no body text is echoed, but `Problem:` lines echo waiver *targets*. This is safe: targets cannot contain `:` or start a line, and stop-commands is active.

- **Fix:** say "no waiver reason is echoed".

### n2 (nit): a tautology in pull-requests.md

`docs/development/pull-requests.md:26`: "A page that quotes a **removed** public name (...) still quotes it." The sentence says nothing.

- **Fix:** "A **removed** finding is a page that still quotes a public name (...) the change removed."

### n3 (nit): wrong or unused `type: ignore` comments

Under mypy (not gated for `tests/`): `docs_impact.py:227` has an unused `type: ignore`, and `test_docs_map.py:96` gives the wrong code (`[misc]` is needed, not `[attr-defined]`).

### n4 (nit): `load_areas` rebuilds `Area` positionally from the running class

`:227`. A future PR that renames or drops an `Area` field breaks the base-map load with a `TypeError`.

- **Fix:** use `getattr(a, f.name, f.default)` over `dataclasses.fields(Area)`.

### n5 (nit): some waiver-line forms are silently ignored

`:80`. Waiver lines in numbered lists (`1. Docs-waiver: ...`), task-list checkboxes and blockquotes are ignored, not reported. They fail loudly as MISSING, so this is safe, but a problem line would explain the failure.

- **Fix:** let `WAIVER_KEY` find `docs-waiver` anywhere after list or quote markers.

### n6 (nit): two docstring lines exceed 100 characters

`tests/docs_map.py:15` (110) and `:167` (105). Ruff does not flag them (E501 is off), but the surrounding text wraps at 100.

## Calibration script used

`/tmp/claude-0/-home-user/0f6519a6-df66-5ad6-82ef-6645896fb3cf/scratchpad/tab.py`. It runs `docs_impact.check(M+"^1", "", worktree=False, head=M)` over `git log --first-parent --merges -n 60 02e5581b` and tallies routings and edits per page, plus the removed, default and added findings. Run it with `PYTHONPATH=.` from the repo root.

## Remediation

| finding | resolution |
| --- | --- |
| M1 | `quoted()` pairs backticks left to right (`SPAN`) and searches inside each span; `cleverly.x` matched outside spans; test with two spans on one line |
| M2 | one `exports()` helper reads `__all__ =`, `+=`, `.extend(...)`; `published()` and `test_docs_map.exported()` use it |
| M3 | module-level `Literal` aliases contribute their options; test removes an option from an alias |
| M4 | API autosummary pages, `reading-output.md`, `settings.md` and `capabilities.md` moved to `see_also` (the last two are read row by row by their guard tests); `tests/docs_map.py` has its own area with no gating page; documentation tests their own see-only area (they change with every new `PRELUDES` entry). Recalibrated on 60 merges: library-code merges route a median of 3 gating pages (max 18). `data-design.md`, `estimands.md` and `sensitivity.md` stay gating: they were among the pages the 2026-11-25 review found drifted, so "rarely edited" reads as drift |
| m1 | tests added for `all` on routed pages, `all` with nothing routed, indentation-only edits, a removed parameter, a removed alias option, a removed unpublished helper, rename gives no removed finding, worktree with untracked file, `|` escape; the three surviving mutations now fail |
| m2 | generated study pages excluded from the name scans; `roadmap.md` does not count as a mention |
| m3 | removed names come from the base published surface only |
| m4 | `|` escaped in table cells |
| m5 | "the one documentation check that reads the pull request's diff and body" |
| m6 | targeting step gates `point-treatment-tmle.md`, lists `api/results-assessment.md` |
| m7 | step-prompts section 4 writes `rows/{ROW}/pr-body.md`; section 5 reads it |
| m8 | `tests/unit/test_documentation_*.py` in scope, routed to see-only pages |
| n1 | docstring says no waiver reason is echoed |
| n2 | sentence rewritten |
| n3 | the unused `type: ignore` lines are gone with the rewrites |
| n4 | `load_areas` builds `Area` by field name with defaults |
| n5 | `WAIVER_KEY` accepts numbered, checkbox and quote markers, so a malformed line there is reported |
| n6 | lines wrapped |
