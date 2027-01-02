# X413 · Technical and development documentation

## Open dependencies

- Run B owns `docs/user-guide/reading-output.md:259`. Replace “Read the support label” with `## Cautions` and the single explanation. The 40 new links require that heading. No other heading or guide change was simulated.
- Outside D, `docs/README.md:60` should say “which estimators accept a multi-valued treatment” and line 76 “the estimands it accepts and the requests it refuses”.
- If A renames `tests/unit/test_dose_response_study.py:317` or `test_group_a_experimental_fits.py`, match those identifiers in `docs/technical-reference/dose-response.md:520` and `scope-and-refusals.md:443`. They currently point to real tests.
- The Google overlap study still decides whether the planned wording needs the fallback in plan 2a. No D study, registered draw or change to a registered cell.

## Scope and departures

The plan starts at 83bee4ba. At c3d7e472 the overlapping changes include X352, X384, X385, X392, X395, X396, X412, X427 and the joined X413 counts and repairs. I used the reviewed counts, including the score's own scale and the binary dose exception. The plans checkout was 0bd720ef. The last switch text read was revision 2 at 814cc635.

Only D's 43 Markdown files changed. No code, shared test, CI membership, test budget, frozen evidence, old release or notebook changed. Runtime mutations, option combinations, replays and comparison of actual outputs belong to A. I did not run them or a study. No D page contains generated switch output to replace. The executable example in `dose-response.md:48` prints the frame directly so it no longer requests the retired band column. It has no stored output.

## Changes

Paths below are under `docs/` except the rule. See `evidence/switch-d/files.txt` for every edited range.

- `technical-reference/evidence.md:32` separates measured coverage from claims about a new fit.
- `technical-reference/dr-tmle/index.md:3` and `theorem.md:762` state the two-model condition and proved exceptions.
- `technical-reference/validation-methods.md:20–142` derives the counts, bias comparisons and fold checks, including settings where they miss.
- `technical-reference/inference.md:2224–2259,2361,2386,3599` distinguishes displayed status, internal status, withheld results and separate report columns.
- `architecture-invariants.md:53` keeps learner choice out of the caution decision. `development/method-benchmarking.md:680,705,844` and `testing-strategy.md:45` explain which changes require evidence.
- `development/releases.md:9` lists the removed keys, new fields, prefixed forms and removed warning. `.claude/rules/documentation.md:40` and `development/writing-for-readers.md:77,88` update writing guidance.
- The remaining pages distinguish gaps in theory from thin samples and describe the studies' actual scope. Historical heading targets remain for inbound links. `evidence/switch-d/hits.txt` gives a reason per remaining search hit.

## Checks

Scripts and compact output are under `evidence/switch-d/`. Commands below use the locked environment. Each checkout used its own source and tests.

- `python check.py` from each checkout with the script path adjusted gave “10 missing references” on BASE and “0 missing references” here. The check covers release keys, warning, counts, links and evidence gates.
- `python compare.py` gave “417 source files byte-identical”. The patch cannot change runtime numbers, labels, statuses or warnings in isolation. This is a source comparison, not an executed replay of A.
- `python preserve.py` checked 60 fences across 43 files. Only the dose print statement changed. The other flagged block is a toctree filename. No display-math difference or missing numeric token was found. Four link destinations moved with two headings.
- `CLEVERLY_TEST_TIER=static pytest -q -n 2 --dist loadgroup tests/unit --tb=short` gave 42 failed, 12,412 passed, 1 skipped. The rerun of those 42 on BASE gave 2 failed, 40 passed. Both ledger tests lack the continuous-time longitudinal CSV. The 40 new failures are all the guide dependency above.
- `python links.py` found 40 unresolved links. Supplying just the heading in the link checker's in-memory index gave zero. Removing it detected all 40. The fixture was restored. The unmodified link tests still require B.
- `bash readers.sh` ran memory guards, registries, document tables, evidence and selected runtime examples. The first selection gave 527 passed, 1 skipped for missing torch and 5 failed. All five failed on BASE too. Three require deep longitudinal pilot or confirmation data. Two require local survival or longitudinal calibration parquet files. The second selection gave 15 passed, 332 deselected, 4 warnings. The dose and continuous-outcome examples still emit BASE warnings pending A. Two longitudinal examples warn of sparse influence.
- `sphinx-build -W --keep-going -b html` on a copy with remote inventories disabled stopped at “No module named 'myst_nb'”. No rendered-page check was possible.
- `ruff format --check` gave “43 files already formatted”. `ruff check src scripts tests/unit` gave “All checks passed!” and `git diff --check` was silent.
- `mypy` gave “Success: no issues found in 421 source files”. `python -m tests.prose --path` ran for all changed files. The advisory report prompted shorter paragraphs on the counts, EP designs, learner checks, optimal values and inference. I reran prose on those pages, the preservation and term audits, link fixture, Ruff format and whitespace checks after editing. The full static selection ran before the final prose edits.
- `python audit.py` recorded 172 lines. `python inventory.py` identified 43 files. `python outcomes.py` collected test names and terminal summaries in `checks.txt`. No static result here supersedes the full-checkout run in `runner-brief-remaining.md`.

## Revision 2 recheck

At Sat Jan 2 02:38:02 UTC 2027 I fetched the switch text again. It matched 814cc63517c8be4e660f3e944680db408e4e9262 byte for byte. The previous patch already used the three export keys. This pass revised 16 pages, listed in `evidence/switch-d/revised.txt`.

- `technical-reference/inference.md:2229–2255` and `development/writing-for-readers.md:127` explain one line per estimate and caution, the colon after the estimate, combined locations, units, rounded counts, missing checks and codes confined to exports.
- The field table distinguishes estimate tuples, dictionary lists, the frame's joined codes and its two JSON arrays. It lists all six prefixes, standalone bands and nonmembers. See also `development/releases.md:9–17`, `technical-reference/structural-dynamic-effects.md:652` and `technical-reference/validation-methods.md:6584`.
- The other edits describe which intervals or adjusted p-values have a gap in theory without implying a printed label. No example output was added or regenerated.
- `python revision.py` went from 25 findings to zero across 46 pages and rules. `python audit.py` still records 172 lines with reasons. `ruff format --check` reported 43 files already formatted. I reran the advisory prose check for all 16 revised pages. `git diff --check` was silent.
- `python links.py` again found 40 unresolved links, zero with the B heading and 40 when removed. `sphinx-build -W` again stopped on missing `myst_nb`. The unchanged Python implementation and static tier were not rerun in full.
- `bash recheck.sh` gave 244 passed for page and registry checks and 15 passed, 332 deselected, 4 warnings for runtime examples. No new failures. The previous seven missing-data failures remain outside this selection.
