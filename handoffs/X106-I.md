# Handoff: X106-I (planned-fit preview, X106 part I)

- Written: 2026-11-15 00:55 UTC by session session_015s36CmRA4D9Mh41nFg78px
- Thread: Preview fit budget before running (cmsg_01SGEzGjUnRawkmyRzYxJfL95oQANXsiLMzaVNveVsKrM5)
- Reason for the restart: other (Eric's usage nearly out, 2026-11-15 00:47Z: stop and record state)

## State

Implementation is complete and reviewed: `IdentifiedEffect.planned_fits` / `CausalStudy.planned_fits`
returning `cleverly.PlannedFits`, every `estimate` route priced, private `refit_plan`, the bitwise
shared preflight, the parity replay, coverage pins and the user-guide section. The implementation
review (`rows/X106/I/implementation-review.md`) ended "merge" after remediation. After that review
this thread made one more commit (e75413af): the trial fit's `check_adaptive_inputs` now runs once
(private `_fit_checked`), and the summary was reshaped to fit the 78-column print width (it failed
`test_summary_contract` at d33d6565). Targeted tests, ruff, mypy, `nox -s docs` and the prose ledger
were clean at e75413af. What is left: the plan section 7 measurements, the acceptance packet, and
the cleverly-tmle PR.

## Branches and commits

| repo | branch | head commit | pushed | notes |
| --- | --- | --- | --- | --- |
| cleverly-tmle | claude/project-thread-ld3koj | e75413af | yes | merged with main at b2cc2573; main may have moved since |
| cleverly-beta-plans | claude/project-thread-ld3koj | this handoff | yes | plans PR with this file |

## Pull requests

| repo | PR | state | CI on head | open review threads | mergeable |
| --- | --- | --- | --- | --- | --- |
| cleverly-tmle | none yet | | | | |

## Runs in progress or pending

| where | what | command or queue row | branch@commit | output goes to | who relays the result |
| --- | --- | --- | --- | --- | --- |
| cloud (this thread, or a Sonnet runner) | plan section 7.1 preview cost vs estimate-until-first-fit, and 7.2 small-data nonregression (baseline b2cc2573 vs candidate e75413af, isolation rule of plan 2.2) | not started; a first runner attempt was stopped at the usage halt and its partial files were discarded (its child script read a wrong SE attribute) | claude/project-thread-ld3koj@e75413af | `rows/X106/I/evidence/<date>/` | this thread |

## Waiting on the user

none

## Expected relays

none. P1 (EP compositions, branch claude/project-thread-p7j75p) agreed that whichever PR merges
second updates the EP and projection formulas and witness fixtures.

## Timers and subscriptions to restore

none

## Next steps

1. Merge origin/main into the cleverly-tmle branch (merge commit); rerun the targeted tests
   (`tests/unit/test_planned_fits*.py`, `test_summary_contract.py`, `test_documentation_api.py`,
   the modules using `assert_refused_before_any_call`, `test_atmle*`), ruff, mypy, `nox -s docs`,
   `python -m tests.prose`.
2. Run the section 7 measurements (fresh subprocesses, thread variables 1, one at a time); write
   the evidence README with every cell.
3. Write `rows/X106/I/acceptance.md` (procedure packet) from the design reviews, the implementation
   review, the remediation check and the measurements; fix plan text nit n1 of the implementation
   review (learned-rule classifier row is upper with min 0) in comparison-plan.md section 3.2/4.
4. Open the cleverly-tmle PR (template in docs/development/pull-requests.md; note the shared-test
   edits: the parity replay in `_declaration_support.py`, `test_atmle_refusals.py` spy target,
   mixed-node allow-list entries), assign esbraun, subscribe, admin-merge on green, tell the
   coordinator, check main CI, close part I in `rows/X106/progress.md`, and tell G2's owner that
   `refit_plan` is on main.
