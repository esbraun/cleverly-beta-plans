# X138 cost build

## Open checks

- Google whole-fit witnesses await a reviewed commit. Use `runner-brief-costs.md` with that pin. X163-F10 remains open. No study or registered draw ran.
- The four-thread ATE point (26 core-minutes) exceeds the one-thread high (25). The existing calculation uses different thread counts. The text now labels them. No arithmetic, threshold or gate changed.
- Static, targeted and mypy runs are incomplete. The CPU budget also cut short full notebook execution during refutation. The affected cells ran through the preview and the later stored outputs remain from BASE. Sphinx lacked `myst_nb` in the authorized dev environment.

## Review and scope

The reviewer's no-op learner with `follow_threads` took 0.005 to 0.007 ms of CPU at both commits. Whole-call overhead was at most 0.01 ms against about 30 ms for the shortest calibration fit. X373 changed the timed nested limit from two reads per pool to one. The frozen prices still apply.

From 45645f68 to BASE, the default library and cost functions did not change. The fitting edit was documentation. Cross-fitting sits outside the timer. X310 and X403 touched split and replay handling, and b88bf478b added learned-rule pair counts. None changed the pricing formulas.

## Changes

- `src/cleverly/learners/_cost.py:17,619,679` documents one machine and one session, supplies three prices and explains three misses. Only boosting retains two-thread deltas.
- `src/cleverly/learners/_cost.py:777,866,902,1032` and `src/cleverly/validation/_learner_cost.py:384` identify omitted work in plans, warnings and learner checks. `src/cleverly/_planned_fits.py:468` clarifies scope. `src/cleverly/_summary/_setup.py:1439` explains plans without prices.
- `docs/examples/learner-choice.ipynb:398,473`, `docs/user-guide/longitudinal-estimators.md:37`, `docs/user-guide/run-time-and-memory.md:92`, `docs/user-guide/methods-learners.md:745` and `docs/technical-reference/nuisance-learners.md:232` describe the partial figure. Release bullet in `pr-costs.md` because 0.2.12 is tagged. Existing test modules keep their tiers and budget.

## Evidence

All scripts and outputs are under `evidence/costs/`. Both imports resolved to their own checkout. The original session was gone, so the clones were restored and the earlier thread evidence recovered.

`python prices.py` verified the canonical body SHA-256 13eb712f8ca084bdb047545756a0bacb88c537aa9e439090cce6c463ac754a81. The raw file includes that digest and formatting. Output from `prices.txt` follows, with one-thread seconds then two-thread CPU and wall seconds where priced.

~~~
All six emitted literals match frozen text.
Shipped literals match after exclusions.
('hist_gradient_boosting', 'classification') 1000 0.380603763 0.69240436472 0.41678726000009353
('hist_gradient_boosting', 'classification') 20000 2.5896608325 3.3465783164999996 2.713718536502549
('lasso', 'classification') 1000 0.130442574
('lasso', 'classification') 20000 1.93368385
('hist_gradient_boosting', 'regression') 1000 0.3781556111 0.69323803923 0.41643475410009356
('hist_gradient_boosting', 'regression') 20000 2.628275933 3.3958578500499996 2.759518709002549
~~~

- `tests/unit/test_cost_forms.py:278` added six red cases on BASE. Boosting classification and regression each caught reversed class costs, zero CPU delta and an added four-thread price. Lasso classification caught a missing width term, bypassed range and added threaded factor. Each excluded pair caught an injected price. `python mutations.py` recorded 12 failures and 12 restored passes.
- `tests/unit/test_cost_warning.py:769` retains the empty-table assertions with an explicit empty table and adds real four-thread coverage, forest omission and fit accounting. The shared test previously assumed no shipped prices. A serial-only message regression was repaired. Both failing tests passed BASE, then the repaired run with cost forms passed 28 tests.
- `python parity.py` compared custom, mixed and default point fits, saved results, retargets, influence-curve bytes, exports, labels, statuses and warnings. `python parity.py options` added weights, strata, clusters, missing outcomes, repeats, bootstrap and replay with a fast substitute default candidate. Both output pairs matched byte for byte by `cmp`. See `parity-hashes.txt`. This does not establish parity for every estimator. No registered statistical cell changes are expected.
- `python statements.py` used synthetic dimensions because the external audit harness is outside the checkout. Five visits at 100,000 by 100 gave 5.5 core-hours for 1,080 priced fits, omitting 1,260. Binary ATE at 20,000 by 30 gave 8.1 core-minutes for 240, omitting 120 forest fits. Both name the missing forest, its potential to dominate and a cheaper library without it. The high figure cannot cap total time.
- `statements.txt` also covers two, one and zero priced classification pairs, custom and mixed learners, weighted strata, repeated splits and four threads. No price yields no time figure. User learners need separate timing.

## Commands and limits

- Locked sync succeeded. `python -m tests.docs_impact --worktree --body-file …` ended PASS. Refutation waiver covers unchanged refit behavior. Prose reviewed. The notebook exceeded 2,000 words, passed on BASE and passed after trimming. The stamp and two narration checks passed.
- `ruff check --exclude tests/canonical .` ended All checks passed! Format check found 3491 files already formatted. `git diff --check` was clean. `mypy` ended Interrupted.
- `CLEVERLY_TEST_TIER=static python -m pytest -q --tb=short tests/unit` reached 2969 passed. The first four cost modules gave 91 passes and the two repaired failures. The later selection reached 92 passes, one reader failure since repaired, one torch skip and one deselection. No full-suite claim.
- `checks.sh` records commands. Of 637 route candidates, 617 outside the selection are named in `outside-selection.txt`. The remaining memory tests, full notebook and slow tier need CI. The worker bootstrap used two workers plus the parent. Joblib also started two tracking processes, exceeding three processes including helpers. The later selection excluded the real executor check.
