# X433 join to X428

Reconstructed from the surviving delivery message and patch. The original report and evidence files were lost when the container was cleared. Exact details that cannot be recovered are identified below.

## Open points

- The evidence page still described X433 as pending.
- Five test failures required omitted study data.
- The pinned plans lacked X385's mutation material. Two replacement checks were used.

## Join

- First parent `b75ad25c90876f9ece1dedef63fcbb40d9b567f0`.
- Second parent `ffdee596be112b867062b7c415ff273ece65b514`.
- Local merge commit `aedea51af2aabde265a75592df0d4976e637f224`.
- Automatic merge tree `aefb0e7a5cc132eb6c1822b037823b5846d60373`.
- Resolved tree `42b19a7ec8145dd08719cb231ce1a2cf945c3bc9`.
- Resolution patch 16,509 bytes, SHA-256 `a12f1c26da5c35473de1b01f418358e91975dc7e558c7b16e405b065530e9252`.
- No push. The delivered patch subsequently reproduced the resolved tree exactly.

## Resolution

Only `tests/canonical/recorded-before.md` conflicted. All source and test code merged automatically.

- Lines 60–82 of the resolved ledger preserve X385's explanation of constant treatment levels, the sample counts and the treatment of withheld intervals in historical studies.
- Lines 84–89 preserve X433's declaration that the policy ratio readings predate its change and the separate X424 manifest declaration. The historical claims stand.
- Line 178 retains X433's additional declaration for `ctmle_oat_per_arm_parametric_extensions`. Independent empty groups can widen binary attributable limits with paired solves. Points and curves stay fixed.
- Line 179 retains BASE's `default_bands` declaration, including X385's withheld survival and competing-risk intervals, X424's PAF variance and X426's missing binary outcomes.
- The resolution changes no implementation, study module, recorded run commit, manifest hash, seed, gate, cell or sample size.

## Smoke and committed readings

The comparisons covered X433 against its incoming branch and X428 and `mar_hidden` against BASE.

| Comparison | Result |
| --- | --- |
| Smoke interval endpoints across the three modules | 19,200 equal exactly |
| Moved endpoints | 0 |
| Committed X433 readings | 67,200 |
| Reproduced gates | 18 of 18 |
| Additional fit matrix | 644 readings matched the incoming branch |

No registered draws and no study runs. The individual cell counts and output-by-output tables are no longer available.

## Interaction of the rules

X385 withholds intervals for constant treatment levels without changing the estimate. X433 addresses independent empty groups and can widen binary attributable limits with paired solves while preserving points and curves.

The surviving ledger also identifies X424's effect on binary PAF variance and X426's effect on limits with missing binary outcomes.

The original fit matrix's aggregate result survives. Its individual readings and the recorded order of X385, X399, X426, X428 and X433 do not. I cannot recover which checks acted first, which allowances could widen the same interval, or which withholding decisions superseded a repair. The detailed save/load, retarget and bootstrap findings are likewise unavailable.

## Mutations

All 63 mutation checks were caught. This includes two replacement checks because the pinned plans lacked X385's material.

The individual mutation names, failing assertions and allocation between rows are no longer available.

## Later main and repeats

Eight added lines were identified in the original review.

- `tests/unit/test_policy_ratio_interval.py:2290` needs `_repeats` on later main.
- The other seven file and line references are no longer available.

Later main exposes points and spreads through `result.repeats`. Access to a split's interval, curve or recipe requires `result._repeats`. No compatibility edit was made in this join.

## Commands and results

The following merge and delivery commands survive in the conversation.

- `git -C tmle fetch origin codex/x428-join codex/x433-results` — exact terminal output unavailable.
- `git -C tmle merge-tree --write-tree b75ad25c90876f9ece1dedef63fcbb40d9b567f0 ffdee596be112b867062b7c415ff273ece65b514 | head -1` — `aefb0e7a5cc132eb6c1822b037823b5846d60373`.
- `git -C tmle diff --binary $T HEAD` — 16,509 bytes, digest above.

The surviving validation totals are as follows. Exact command arguments and terminal last lines are unavailable.

| Check | Recorded result |
| --- | --- |
| Targeted tests | 2,351 passed |
| Static tier | 12,497 passed |
| Failures requiring omitted study data | 5 |
| Ruff over the tree | Passed |
| Mypy over `src` | Passed |

## Limits of this reconstruction

The five failing test names, precise test selection, mutation transcripts, cell tables, fit traces, seven remaining repeats references and original command logs cannot be recovered from the surviving conversation.

No code was written or rerun to reconstruct this report.

## After the join

- Landed as `codex/x433-join`, and joined with X428's join `d820b84b` (main with X399 and X403, X426's pull request head) without a conflict: `28ede9295a`.
- There 753 tests of the three studies' designs, the policy ratio interval, the attributable effects, constant levels, provenance and the lean checkout passed, one was skipped. Ruff and mypy passed.
- `test_policy_ratio_interval.py` reads `_repeats` there already. `test_independent_attributable.py` hands `f.repeats[0]` to the tilt solver and passes.
