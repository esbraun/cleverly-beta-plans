# X127 plan review (rev 1)

Reviewed 2026-11-26 against cleverly-tmle main `02e5581b`. Read only, apart from this file.

## Verdict

**Implement after changes.** The design fits the goal and the invariants. It adds a routed,
required step that reads paths and stated reasons, never prose, and it puts the rule in sensible
homes. Nothing blocks it. Two things need changing before implementation. The checker has a
diff bug and an escape hatch. The scope rule contradicts the package layout. Most importantly,
the plan has no calibration against real PRs, and the shared modules touched by about half of
recent merges make waiver fatigue the likely failure mode. The removed-name scan also misses the
drift kinds the audit and the invariants actually record (methods, attributes, option values,
defaults, additions).

| severity | count |
| --- | --- |
| blocker | 0 |
| major | 9 |
| minor | 9 |
| nit | 3 |

## Major

**M1. No calibration; the map will flag dozens of pages on ordinary PRs.** Plan 2A
"Granularity", 8 step 2, 9 Q4. Of the last 40 first-parent merges on main, 15 touched five or
more top-level areas of `src/cleverly`, and 10 included `_summary/` or `_support_rows.py`, which
the plan routes to reading-output and the results guide. Shared modules (`_summary`, `inference/`,
`estimators/` base, `fluctuation/`, `validation/`) feed nearly every page. With per-subsystem
areas, a typical cross-cutting PR will list 15 to 40 pages. The result is `all` waivers, or the
token-edit sweep that `architecture-invariants.md` (Prose is reported, never gated) records as
the damage a gate does. *Fix:* add an acceptance step before the PR. Run the checker over the
last 40 merges (`git diff --no-renames --name-only M^1 M`) and record the distribution of
affected-page counts in the PR body. Set a target, for example a median of 8 or fewer pages and
no area with more than about 12 gating pages, and split areas until the target holds. Give `Area`
two page tiers: `pages`, which gate, and `see_also`, which are listed but never MISSING. Shared
internals and tutorials usually belong in `see_also`. Touching a tutorial notebook means
re-execution, stamping, freshness checks and the word budget. Its outputs are already gated by
X108 freshness and the runtime gates, so a gating tutorial row would be waived every time.

**M2. `Docs-waiver: all` is a one-line bypass.** Plan 2C, waiver syntax. Combined with M1, `all:
pure refactor ...` becomes boilerplate pasted on every PR, and nothing distinguishes it from a
reviewed waiver. *Fix:* `all` must not satisfy pages added by the removed-name scan, because a
quoted removed name is never refactor-neutral. Each waived page should be listed individually in
the step summary, so the reviewer sees what `all` covered. Add a line to step-prompts section 5,
check 8: "an `all` waiver lists more than N pages: read at least the top-listed pages".

**M3. Rule B5's "public module" test contradicts the package layout and plan 2A.** Plan 2B.5
says a module without a leading underscore needs a page. 133 of 266 tracked files under
`src/cleverly` have no underscore component, including all of `utils/`, `inference/`,
`fluctuation/` and `validation/`. Plan 2A itself proposes `utils/` for `INTERNAL`, which B5 then
forbids. The repository marks public surface through `__all__`. 225 of 264 modules define one,
internal modules included, so neither the underscore nor "has `__all__`" separates public from
internal. *Fix:* define public by reachability. A module is public if any name in
`cleverly.__all__`, or in the `__all__` of a namespace published under `docs/api/` (for example
`cleverly.learners`, `cleverly.plotting` or `cleverly.datasets`), is defined in it. Resolve this
with `ast` over `from .x import y [as z]`, or with an import inside the fast test. Every other
module may be `INTERNAL` with a reason.

**M4. `git diff --name-only` hides the old path of a renamed file.** Plan 2C Input, 3
`changed_paths`. Git's rename detection is on by default, and `--name-only` then prints only the
new path. A moved module therefore drops its old area and skips the removed-name scan of the old
path, which is exactly the "renamed public name" case. `property-differential` gets away with it
only because its patterns are prefixes. *Fix:* use `git diff --no-renames --name-only -z
<merge-base> HEAD` (and `--no-renames` for the worktree diff). Treat a deleted file's head
version as empty. Add a temp-repo test with a `git mv` plus a removed name.

**M5. The removed-name scan misses the API surface that docs quote most.** Plan 2C, "Removed-name
scan". It reads top-level `def`/`class`, `__all__`, top-level function parameters and dataclass
fields. The drift the repository records is mostly elsewhere:

- methods, properties and attributes of public classes. `architecture-invariants.md` ~line 963
  records two pages broken on a renamed attribute and two calling `.summary()` on reports that
  expose `to_frame()`. X113 CE-S2 and X120 SE-S5 are the same kind;
- `Literal[...]` option values and string defaults, such as `variance="policy_weighted"`,
  `bootstrap_interval='bca'` (X120 (a)) and `cluster_variance="jackknife"`;
- changed defaults. X115 S7 (`nu2_estimator` default `"auto"`) and the band defaults in S4 are
  the commonest "stale statement" in the audit.

*Fix:* extend the same `ast` diff to the members of public classes (key `Class.member`, quoted
in a doc as `` `.member` ``, `` `member(` `` or `` `Class.member` ``), to `Literal` string values
in signatures and fields, and to default values (search for `` `kw=old` `` and `` `"old"` ``).
All of these stay standard library and cost well under a second. The settings defaults are
already pinned on `settings.md` by `test_documentation_settings.py`, so the scan adds coverage for
the *other* pages that quote those defaults. Say so in `guards`.

**M6. The keyword scan will flood on generic names.** Plan 2C, "Renamed keyword arguments", and
4 "Keyword rename witness" (flags `` `old` ``). Parameters such as `grid`, `alpha`, `weights`,
`n_jobs`, `seed`, `horizon` and `page` sit on many callables. Removing one from a single function
would flag every page that quotes the bare word. *Fix:* apply the same rule as for names. Flag a
keyword or member only if no public callable or class in head still has it. Otherwise match only
the qualified forms (`` `func(old=` ``, `` `Class(old=` ``, `` `old=` `` inside a fence that calls
the changed callable). Add a control test: a removed `grid` that still exists on another public
callable produces no hit.

**M7. Additions, the plan's own first example, are only routed.** Plan section 1 names "a new
option the user guide never mentions" first, and X114 and X122 are wholly coverage gaps. Root
exports are already forced into the API pages (`test_documentation_api.py:275`), but a new keyword,
field, method or `Literal` value is not. *Fix (cheap, same diff):* list each added public keyword,
member or option value that appears in no doc source under its own heading in the report. Make it
MISSING unless a page is changed or a waiver names it (`Docs-waiver: name <X>: <reason>`). This
catches the most common coverage drift with no new registry.

**M8. The PR's own map decides what the PR must update.** Plan 2C ("Affected pages"), 2B.5,
review Q4. The checker reads `tests/docs_map.py` at HEAD, so a PR can move its module into
`INTERNAL`, or drop a page from its area, and pass. The honesty test only checks that the map is
well formed. *Fix:* compute affected pages from the union of the base map and the head map (load
the base map with `git show <merge-base>:tests/docs_map.py` and `exec` it in an empty namespace,
which needs only the standard library). Print any map diff (globs moved into `INTERNAL`, pages
removed) at the top of the step summary. Add "map changes are justified" to step-prompts
section 5, check 8.

**M9. Study changes are out of scope, but they are what make reader status claims stale.** Plan
2A ("Study code ... is out of scope"). The generated method-evidence pages are gated, but the
hand-written claims about a study's status are not. Examples: "no study covers three offer
levels" (X119 (b)); "experimental until X125 registers a study" (X114 (a)); "the `drtmle`
comparison is pending" (X117 (b), X118 (b)); "S6 has a result" (X116 (a)); "47 verdict rows"
(X115 S5). *Fix:* add an area for the study registry and declaration files (whatever
`tests/studies/evidence/document` reads to list studies and their status) with the hand-written
status pages: `technical-reference/index.md`, `evidence.md`, `scope-and-refusals.md` and
`capabilities.md`. Keep the per-study code out of scope. Even as a `see_also` tier, this puts the
pages in front of the agent.

## Minor

**m1. Waiver parsing robustness.** Plan 2C waiver syntax, 4 `parse_waivers`. GitHub stores PR
bodies with `\r\n`, so strip `\r`. The template uses `<!-- -->` comments
(`.github/pull_request_template.md:1-27`), and 4's last bullet expects example lines in a comment
to parse to nothing, but `parse_waivers` is specified to skip only fences. Skip HTML comments as
well. Also accept a backticked path, a leading `./`, and a case-insensitive key, and use `-` or
`*` bullets. Report a waiver naming a non-existent page as "unknown page", distinct from "stale".

**m2. Stale-waiver semantics.** Plan 2C. Define the case of `all` when nothing is affected
(recommend: pass, with a note). A waiver that went stale because a later commit reverted the code
change will fail and force a body edit. That is acceptable, but say so in pull-requests.md, so it
is not read as a bug.

**m3. Base version for the AST diff.** Plan 3, `removed_public_names(base, path)`. Read the base
blob at `git merge-base <base> HEAD`, not at `<base>`. Locally, with an `origin/main` fetched
after branching, names added on main look "removed". "Not still exported anywhere" has to scan the
whole head package and resolve `from .x import y as z` aliases, not only the changed files.
Locally, tell the user to `git fetch` first, or the three-dot diff includes main's commits since
a stale `origin/main`.

**m4. Process placement in plans.** Plan 2F. The new step sits "between implementation review and
PR", but studies (process.md step 5) and sync with main (step-prompts section 10) come in between.
Both can change what is affected. Study regeneration changes status labels (M9). Put the step in
step 6 (PR) as a precondition, and re-run it after section 10's sync. In cleverly-tmle, the roadmap
Definition of done (`docs/roadmap.md:395`, "reader-facing behavior ... updated") is the condition
pull-requests.md defers to. Link the checker from that bullet (one clause), and keep the procedure
in pull-requests.md.

**m5. Workflow hardening.** Plan 2D.

- Add `permissions: contents: read`.
- Read the body from `$GITHUB_EVENT_PATH` with `json`, which needs no template expansion at all
  and always holds the edited body. Pass `base_ref` through `env` rather than interpolating it
  into the shell, even though only maintainers can name a base branch.
- Do not echo waiver text to stdout. A body line starting with `::` is a workflow command, and
  `::error`/`::stop-commands::` annotations are possible. Write reasons only to
  `$GITHUB_STEP_SUMMARY`, escaped.
- The clone is 1.55 GiB (`git count-objects -vH`). Use `fetch-depth: 0` with `filter: blob:none`
  (actions/checkout supports it), so a body edit does not pull every study artifact. `git show`
  fetches the few blobs needed lazily.

**m6. Invariants text to reconcile.** Plan 2E (architecture-invariants paragraph). Besides "no
dispatch" and "prose never gated", the paragraph must address `architecture-invariants.md:989`
("All other documentation checks are static and belong in the ordinary fast tier"). The checker
needs PR context, so it cannot be a fast-tier test, and the map's honesty test is the
fast-tier half. Also update the `tests/documents.py:25` docstring ("no change selector") to name
`tests/docs_map.py` as where the selector lives and why it is separate. Update the `ci.yml` comment
at the `pytest` step ("there is no documentation dispatch") to point to the new workflow.

**m7. A whitespace touch satisfies the check.** Plan 2C ("touching a page satisfies"), Q2. At
least ignore changes that are whitespace-only (`git diff -w --numstat`). That is one line and
removes the cheapest token edit.

**m8. Non-Python tracked files under `src/` and release files.** Plan 2A scope says "every tracked
file under `src/cleverly/`". That includes `py.typed`, `plotting/palette-validation.txt` and
`_version.py`. A version bump in every release PR would flag pages. Route these explicitly (for
example, `_version.py` to `INTERNAL`, with "release PRs follow releases.md"), and put `uv.lock` in
scope as `INTERNAL`.

**m9. `docs/api/` pages.** The hand-written API pages (`docs/api/methods.md` and others) list
objects as `cleverly.X` inside `autosummary`, not in backticks. Sphinx `-W` already catches a
removed object there, but the removed-name scan should match the `cleverly.X` form too, so the
report names the page. Route public-API areas to their `docs/api/*.md` page. Exclude
`docs/api/generated/` (already in `EXCLUDED_DIRECTORIES`).

## Nits

**n1.** `pull-requests.md:71` says `ci.yml` "has eight jobs". Add docs-impact as its own sentence
naming its workflow, not as a ninth row of the `ci.yml` table.

**n2.** The temp-repo fixture needs `GIT_AUTHOR_*`/`GIT_COMMITTER_*` env and
`-c init.defaultBranch=main` to run on clean CI runners and under xdist.

**n3.** In the local procedure, tell agents to write the draft PR body to a file and run
`--worktree --body-file <path>`. Without it, the local run cannot check waivers, only list pages.

## What is right and should stay

- The check reads paths and stated reasons, never prose. A waiver is a passing outcome, matching
  the `accepted: <reason>` ledger. This is consistent with "Prose is reported, never gated".
- A separate workflow keeps body edits cheap, and the CI critical path does not move. The 1.5 h
  rule is safe.
- A failed `git diff` fails the job rather than passing it, as in `property-differential`.
- The honesty test's forward and reverse coverage, dead-glob detection and mutation controls are
  right. With M3 and M8 fixed, `INTERNAL` is reviewable rather than a quiet escape.
- Homes: pull-requests.md "Before you open one" is the right home in cleverly-tmle, with
  CLAUDE.md, the template and contributing.md pointing to it. process.md is the right home in
  plans (moved per m4).
- `guards` makes the plan build on X108 and X109 and the `PRELUDES`/runtime gates rather than
  duplicating them. Code-side removed names are already caught by the runtime smoke gate and the
  static notebook binding (`test_documentation_runtime.py:602,613`), so prose backticks are the
  correct residual target.
