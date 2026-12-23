amend then implement

# X296 plan review, revision 1

Plans main `7a50a963939c3dafc70e126c73c021abef550caa` and cleverly-tmle `6a08da3dad963ac066f1ece5abcb7a0e8b53be9c`.

0 blockers, 1 major, 1 minor, 0 nits. Static review only. No studies or tests run.

| Claim checked | Verdict |
| --- | --- |
| Scope and audit attribution | Verified against EFA-113, R-res-early-light lines 147–207, R-riesz-result lines 9–21, the probe lines 131–187 and replay summaries. The first record reports 7,200,000 distinct bytes, 6,840,000 outside the basis, 808,000 per outcome design and unchanged declared replay on removing knots. The second concerns search counts. No RSS conclusion. |
| Statistical identity and sources | No finding. Checked all cited library ranges and the architecture and technical reference locators. Right-sided search on the same sorted multiset preserves ties. Raw bases bypass the transform. No estimator, learner, identification, remainder, uncertainty or support change. DirectRiesz and existing outcome learners keep the same training roles. No new theorem required. |
| Planning, binding and replay | Findings 1 and 2. The point history and at-risk node binding sites otherwise match. Include longitudinal.py lines 453–463 in the metadata path for fitting. A frozen module-level dataclass in cleverly.riesz can pass persistence.py lines 152–172 without widening validation. |
| Working lifetime and phase | No finding. The appendix start reads the constant first and truncates at low_size including the cell in p. Reuse one working tuple across the solve, one for each prediction traversal and one spanning both diagnostic passes in diagnostics.py lines 332–350. Fold-local scope and weak references address overlapping lifetimes. Actual paired cache candidates plus the synthetic maximum and a single support allowance before margin cover the proposed arrays. Historical calls keep zero additional allowance. |
| Regression strength | The independent eager reference, retained-copy control, shifted support, wrong-mask witnesses, budget boundaries and replay checks distinguish the principal failures. Keep the full-helper oracle independent of the prefix implementation. Add the controls below. |
| Studies | No finding. The cited rerun rules support unaffected for the four named studies conditional on numerical identity. The changed phase affects admission at a binding budget. No such study gate identified. No simulation, power analysis or comparator warranted. |
| Plots, assessment, docs and questions | No finding. No public option or result class added. Existing consumers continue to read the same stage values. A search of docs and tests found no X296 entry. Update the named memory section and docstrings including the sequence contract. No open questions listed. |

## Findings

1. **Major. Protect the inputs of the lazy sequence.** Section 3 step 3 freezes the sequence but leaves its backing arrays unspecified. In direct.py lines 121–165 an arm can share observed data with the covariates and states. Lines 574–579 and 633–641 expose train indices. A write through train_rows that substitutes a held-out row can now silently change default predictions and declared low_columns on fixed evaluation rows. Previously dictionary.py lines 440–463 saved independent sorted arrays. The persistence invariants check stored scores and products without proving fresh dictionary replay. Specify who owns these arrays, rule out external writable aliases or detect changed inputs before reconstruction, and preserve the protection through both round trips. A read-only view alone leaves a writable base. Avoid freezing caller inputs. If an owned snapshot is necessary, share it and count its actual concurrent cost. Test changes through history, arm states, caller data where shared and training indices with nonconstant witnesses before and after load. Require rejected writes, unchanged support or explicit detection. Check that mutating a returned temporary knot cannot corrupt later reads.
2. **Minor. Include classification in the metadata allocation change.** Section 3 step 1 requires avoiding the full masked float matrix. dictionary.py lines 168–172 already build one in history_kinds, even when all flags are declared. Removing only the later train gather leaves this allocation on planning and fitting paths. Move masking inside the per-column classification after the declared short circuit, retaining whole-sample and at-risk classification. Add a narrow allocation check that catches a full masked history and distinguish classification by unique values from construction of sorted support in the zero-sort spy.

## Remediation

| Finding | Decision | Sections | Resolution |
| --- | --- | --- | --- |
| 1 | Adopted | 1, 3, 4, 7 | Verify shared history one requested column at a time and guard private train indices. Preserve checks across serialization, price digests and bounded scratch, and test mutation and alias behavior. |
| 2 | Adopted | 3, 4 | Short-circuit declared classification before masking, gather individual vectors and test allocations separately from support sorting. Include the actual regimen preparation path. |
