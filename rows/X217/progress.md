# X217

## Current state

- State. The user requested that we hold all merges until cleverly 0.2.12 publishes to PyPI. The full cloud run passed. Auto-merge is off.
- Branches. Library `audit/x217` @ 7c274e0354b, merged main 4940e26bc9f. Plans audit/x217.
- Open library PRs. [#1259](https://github.com/esbraun/cleverly-tmle/pull/1259), held for PyPI 0.2.12.
- Running jobs. Monitor PR CI 51112255512 and release #1260 through production publish. No local jobs.
- Scratch: Local worktrees cleverly-beta-plans-x217 and cleverly-tmle-x217.
- Open decisions. None pending.
- Next step. Verify production publication before merging.

## Verification

Full run 51098234903 passed with 47 successful jobs, including the property differential, and a main-only reporting skip. Release PR #1260 was open and the production JSON endpoint returned 404 at 17:22 UTC.
CI full 51098234903 on 7c274e0354b passed the fast test verdict. Inspected timings-tests-3.13-once shard artifacts and job conclusions. Shard 1 ran early-interval gap refusal and longitudinal byte identity, 2 longitudinal smoke refusal, 5 longitudinal gap refusal and concrete carry, 6 longitudinal machine warning, 7 early-interval byte identity. All were green with external runner scratch. Final docs impact passed against pr-body.md. Clean temporary sync worktree removed after verifying the pushed head.
Stopped local session 97058 at 44% by request. Seven failure markers matched seven timestamped test directories. Reproduced all seven in 8.61 s with --basetemp .venv/x217-repro-inrepo. The guards at tests/canonical/declared_run.py:81 and continuous_survival_concrete/run_phase.py:371 require external scratch. Four longitudinal shard checks passed with the same base length outside the checkout. Both shard modules exercise byte-identical merge and gap/overlap/incomplete refusal. The longitudinal module also checks smoke refusal and machine warnings. The carry against another manifest and all 53 witnesses passed with an external base on 7c274e0354b in 4.49 s. Use full CI for the remaining two early-interval shard checks. No guard or test changed.

The merge preserved the X151 recorded-before notice and the corrected scope. Repeat implementation and claim review clear in sync-review.md. Docs impact passed again with the draft body.
pytest -q -n 0 on test_method_evidence, test_documentation_links, test_documentation_prose, test_option_outcome_by_arm_design and test_option_outcome_by_arm_witness exited 0. 21462 passed, 2751 skipped and 15 warnings. Final grid wording also passed its separate checks.
Verified session 97058 started the scoped Windows fast gate on a clean, pushed d0b4feaac9c after X218 released its slot.
A read-only merge simulation with 88b48c4a05f found no conflict. Main touched bootstrap reporting and separate guidance in two shared pages. Recheck after sync.
X219 reported a missing count in validation-grid.md. Reproduced on d13835f3229. Commit d0b4feaac9c names five declared limits, with no code or test changes. Focused grid checks passed 10 tests and grid, prose and links passed 9823. See grid-review.md. Strict Sphinx, prose and docs impact passed again. The original waiter never started a test and was retired because its commit pin was obsolete.
Verified live queue at 06:06 UTC on 2026-12-22. X207 released its slot and X216 started.
At d13835f3229 mypy --cache-dir=nul passed on 367 files, Ruff format covered 3640 files, and pytest -q -n 0 on test_sweep_coverage.py and test_plotting_result_matrix.py passed 1653 tests with 76 warnings. Library worktree clean.
No findings in impl-review.md or claims-review.md. Ruff check and format passed across the tree. Prose passed with zero undecided and no change to the ledger. Strict sphinx-build -W --keep-going -b html docs docs/_build/html passed on d13835f3229, 814 sources, no warnings. The first attempt during edits stopped in numpydoc. See handoffs/X217.md.
Targeted pytest -q -n 0 --tb=short on test_{option_outcome_by_arm_witness,outcome_by_arm,option_outcome_by_arm_design,option_support,support_rows,support_key,support_label,outcome_tail_grid,support_row_citations}.py passed 1081 tests, including all 53 witnesses. Restoring P2, derived or unrestricted stacked Wald alone each broke the corresponding assertion. No exemptions. At dd7d38dca41 the documentation links, settings and roadmap tests passed 7721 checks. Generated tables unchanged. Docs impact passed with the two waivers in pr-body.md. Prose has no undecided finding or ledger diff.
At f3482101950 the witness module ran with pytest -q -n 0 --tb=line. 22 expected failures and 31 passes. Rev 2 approved in plans #1940.
Plan #1939 reviewed with one minor and no major or blocker. Rev 2 d9ba1e276dfb adds ey1 and ey0 truth references and a test pin. No scope, theory, study or claim change. No study rerun under the recorded evidence rule.
Baseline e88577adc2a, binary law n=2000 seed 712. Direct and joint RR and OR, ratio and contrast all reported T53 support in sample and stacked. RR was 1.182598 and 1.179776 respectively. ATE supported and ATT experimental. The primary summary measured ATE and both arm means in sample. The calibration properties measured ATE only. All 18 tests in test_option_outcome_by_arm_witness.py passed before edits, including mutation and training checks. Claim PR #1937 merged.
