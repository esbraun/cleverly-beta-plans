# Fix-21 implementation review 2: the shared-test edits

Reviewed 2026-12-07: `git diff bec76ed1 4ab17caf -- tests/` (commits `0fff8aef` and `4ab17caf`).
Each edit was checked against main `b6eec15a` (worktree, `PYTHONPATH=src:.`) and against the
branch. Scratch scripts and logs are in
`/tmp/claude-0/-home-user/1737229f-7d5f-5e10-99be-c4999ac72ccc/scratchpad/impl-review-2/`:
`test_mem_instr.py`, `mem_window.py`, `floor.py`, `steps.py`, `wide.py`, and `*.log`.

## Verdict: ready

Every edit is needed, and none games its test. No threshold, floor or tolerance of a validation
check was lowered. The one removed check (the narrow-design vectors control) fails on the branch
and holds on main, on the same fixtures, only by margins of 1% and 3.5%. Two minors and four nits
follow. The minors are wording and margin issues, not a reason to block. The two study-refit
failures are outside this review; they stay with the study reruns.

## Findings

| # | severity | finding |
| --- | --- | --- |
| 1 | minor | **Wide-Cox horizons (1, 4).** This edit is needed, and the bound it checks stays sound, but it hides a real loosening. On the window the Cox fit grows less, while the term does not depend on the window. At horizons (1, 2) on the branch, term/grown is 1.291 (60 covariates) and 1.260 (20 covariates, cross-fitted), so `term <= 1.25 * grown` fails. On main both are 1.209 and 1.178, whatever the horizon. With (1, 4) the branch gives 1.241 and 1.211, so the 60-covariate case passes with only 0.7% to spare. Upper bounds hold in every case (`grown <= budget`, and the design-array control holds). The test now pins tightness only when the window covers most of follow-up. Suggested fix: state that in the test docstring ("within a quarter of it once the Cox design dominates" is now true only on a long window) and note the 0.7% margin, or loosen nothing and accept it. Do not raise the 1.25 to cover (1, 2) without saying why. |
| 2 | minor | **The narrow-design vectors control was removed.** This removal is justified. The same fixtures run with `budget - vectors < grown`: on main 306,880 < 317,999 (treatment terms) and 370,880 < 374,879 (main terms); on the branch 306,880 vs 305,051 and 370,880 vs 332,369, so it fails. Growth falls by 13-42 kB once the fits stop at τ=2 (41% of follow-up and 536 events lie past τ in this law). The comment's mechanism is less certain than it says. `fitted_hazards_bytes` already allows `2 * train_size` floats for baseline event times on every window, so the claim that baselines past τ were "never counted" and the allowance is "exact" on the window is overstated. What is measured is that main's control held by a 1-3.5% margin that the window removes. The per-row-vectors term is now witnessed by no control on a narrow design. Suggested fix: reword the comment to the measured fact (main held by 4-11 kB; the window lowers growth by 13-42 kB). The 8,000-unit figure (1.24 vs 1.49 MB) was not re-measured. |
| 3 | nit | **Floor-test seeds [0, 1] → [1, 2]** are acceptable, and seed 0 does not signal a regression. Under the raised test floor (`WALK_SURVIVAL_FLOOR = 1.0`), seeds 0-5 converge on main at {0, 1, 2, 5} and fail at 3 and 4 (177 and 288 steps). On the branch they converge at {1, 2, 5}, and seed 0 runs to the 500-step cap. The author's claim holds exactly. Convergence under the forced floor already depended on the draw on main, so the test is a stress test of holding, not a convergence guarantee. At the shipped floor, seeds 0-5 converge on both main and the branch in 2-6 steps, with frozen share 0. The comment pins the exemption. |
| 4 | nit | **variance_design `rel=1e-12`.** This edit is needed but has nothing to do with Fix-21. The test fails on main too (`0.2458289467526636 == 0.24582894675266365`, a last-digit difference between the committed floors CSV reading and the constant). That makes it a pre-existing library-rounding failure, which is allowed under the CLAUDE.md policy that tests tolerate rounding. Say so in the PR body. Also, `ruff format --check` fails on line 173 (101 characters), so run `ruff format`. |
| 5 | nit | **Block goldens.** The regeneration is needed, and the tolerances are unchanged (`rtol=1e-10`, exact steps/halvings/shares). The golden now pins the block engine at `0fff8aef`, not the pre-block dense engine. The independent dense check survives through `_continuous_dense_reference.py` (bitwise). The header says this, but its first line ("from the dense engine (before blocks)") and the comment at `test_continuous_survival_blocks.py:315` ("The dense engine's own numbers, anchored to what it printed before blocks") are now stale. Header line 7 is 148 characters (not reflowed). `golden_records()` does not emit the header, so this hand edit will survive regeneration. |
| 6 | nit | **Functionals RECORDED.** The re-recording is needed (the treated relapse CIF at 0.5 moves 3%, well past `rel=1e-4`), and the tolerances are unchanged. This loses the anchor to the pre-stable-quotient parent. It is now a regression pin of the stable form, which the new comment states honestly. |

## Edits with no finding

- **jump_bound `Spiked` counts.** This edit is needed. `Spiked` identifies a cause by the event count of the fit it receives. The cause fits now count events with `T <= last` (`beyond = T > last`), so counts over all follow-up would match no fit, and the spike would never apply. The window `time <= TARGET` matches the engine's rule. This is test plumbing, not an assertion.
- **"small, two causes" `step_size` 0.5.** This edit is needed. On the branch, step 0.3 gives 1 step and 4 halvings, which fails `steps >= 2`. Step 0.5 gives 3 steps. On main, 0.3 gave 4 steps. The checks (bitwise equality across block sizes 1/3/7) are unchanged.
- **Memory fixture "two causes, two restricted means, factual" `tol=3e-4`.** This edit is needed. On the branch, tol 1e-3 gives 1 step and fails `steps >= 2`; 3e-4 gives 3 steps. On main, both give 3. The tightness (10%) and the mutation controls are unchanged.

## Test run

On the branch:
`pytest -n 2` over `test_continuous_survival_{jump_bound,functionals,blocks,variance_design,memory}.py`
plus the floor test: 207 passed in 559 s (`touched.log`). `ruff check` is clean on the changed files. `ruff format --check` flags one file (finding 4).
