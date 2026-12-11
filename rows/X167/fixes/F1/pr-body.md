<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_01SGEzGjUnRawkmyRzYxJfL9?thread=cmsg_01SGEzGjUnRawkmyRzYxJfL942XV9u2gAWaYe866EoizkY)_

## What this changes

Closes audit finding X167-F1 (release blocker): the joint (Deep LTMLE) learner built its padded token panel in float64 and held it whole, about 39 GB at the audit's R0 cell, and the memory guard could not see it.

- The panel is now stored as compact tokens (`PanelTokens`), built in chunks with the sequential carry, and cached for training in float32, gathered per batch. Forward passes run in power-of-two row chunks. Read `src/cleverly/longitudinal/joint.py` first.
- The memory guard gains a joint-learner family (`_joint_parts`, `joint_bytes` in `src/cleverly/longitudinal/_memory_guard.py`), fit by a two-stage linear program on measured cells (`tests/diagnostics/x106_j2d_memory/joint/`). The joint-path line, per Eric's 12-10 decision, is 8 designs / 3 GB above the data, with the per-worker torch intercept (about 354 MiB PSS) stated separately and no worker cap.
- A stacked initial fit reads as outside the joint calibration, so the guard refuses to vouch for it rather than guessing.
- Results are bit-identical to main.

Plan: cleverly-beta-plans `rows/X167/fixes/F1/plan.md` (rev 3.6, amendments A1-A8).

## Evidence

- **Bit identity (runner A):** 12/12 runs bit-exact against the pinned main build (plans #1571). No validation study moves, so none is regenerated.
- **Pin vs branch (runner D, n 10,000, warm):** main about 675 s and 4.66 GB peak; this branch about 552 s and 0.91 GB (plans #1565).
- **R1 time (runner C):** cold wall 84.3 min on 4 cores, under the 4 h bar, so there is no time finding (no F3) (plans #1561).
- **Guard calibration (runner B):** 41 cells (plans #1559).
- **Held-out cells (job H, plan A6-A8):** H1-H4 ran 32/32 to completion (plans #1566, #1567, #1569, #1572). Four cells missed a floor (100k p300, 300k p100, R2 default, tiny 10k with 4 workers), and under the pre-registered rule they joined the fit in one refit round (torch 294,949,719 B, torch_worker 15,281,033 B, activation 1.6906, residual 8.2833). Seven replacement cells, written before the refit, then checked it (plans #1573, #1575). Four passed, but all three readings of the two 100k p400 cells missed the joint-phase floor (1.05x resident with either network, 1.29x the small network's traced reading). That is the second miss, so per A7 the joint range stays at the calibration box (2,000 to 30,000 units, ten folds), the constants are not refit again, and a fit outside the box is named as an extrapolation when refused.
- **Why it still ships (Opus review after the miss, plan A8):** the guard refuses on the whole-call prediction, not the joint phase. On the missed cells that prediction read 2.45x resident and 3.01x traced, inside every floor and the factor; the R0 cell reads 2.65x. The shortfall is in the residual term's form (it grows with width x rows), which one wide series at large n cannot identify. A follow-up after 0.2.11 adds that term with a new calibration and fresh held-out cells.
- **Unit witness:** `tests/unit/test_joint_panel_chunks.py` checks chunked against unchunked builds and forward passes, with deliberate-mutation controls. `tests/unit/test_longitudinal_memory_guard_joint.py` pins every calibration and non-missed held-out cell between floor and factor, pins each missed cell as failing its floor and reading outside the range, and pins the range to the calibration box. Its traced floor was 1.0, laxer than the plan's rule; it is now MARGIN (1.35), and every non-missed cell still passes.
- Targeted tests (joint guard, joint panel chunks, memory guard, torch learner): 324 passed. The full suite runs in CI.

**Shared-test edit (pre-approved):** the `_DISPATCHING` allow-list adds `TDTransformer._fit_batches` and drops the stale `predict_panel` entry. The implementation review confirmed it is needed and does not weaken a check.

**X163 invariants:** X163 has no live owner. The Opus medium implementation review covered the X163 guard invariants in place of an owner sign-off; its findings were remediated (0c4171f6).

## Docs

Docs: docs/technical-reference/longitudinal-tmle.md ("The joint learner in the guard", with the refit, the replacement cells, the two misses and the calibration-box range, and the joint panel build paragraph) updated.

Docs-waiver: docs/technical-reference/nuisance-learners.md: the joint learner's roles, witnesses and evidence are unchanged; the memory fix changes how the panel is stored and chunked, which the longitudinal reference states.
Docs-waiver: docs/user-guide/longitudinal-estimators.md: one pointer to the joint learner, still accurate.
Docs-waiver: docs/user-guide/longitudinal-plans.md: says nothing about the joint learner or its memory.
Docs-waiver: docs/user-guide/longitudinal.md: says nothing about the joint learner or its memory.
Docs-waiver: docs/user-guide/methods-learners.md: the joint learner's usage, keywords and defaults are unchanged; results are bit-identical.

## Checks

- [x] `ruff check .` and `ruff format --check .` pass
- [x] `mypy` passes
- [ ] `pytest -q -n auto --dist loadgroup` passes (CI; targeted tests pass locally)
- [x] `python -m tests.docs_impact` passes
- [ ] `python -m tests.prose` findings are fixed
- [x] `nox -s docs` passes
- [ ] `python -m build`, strict Twine validation, archive checks, and clean install checks pass (CI)
- [x] regenerated artifacts carry matching manifest hashes and line-feed endings (no study regenerated)
- [x] `docs/roadmap.md` needs no change (audit fix)

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_015s36Cn6oXC59tnt3Av1YQ8
