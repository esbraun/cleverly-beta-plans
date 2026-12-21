# X184 Preserve distinct survival horizons

## Current state

- State: Both CI failures were fixed and independently reviewed. GitHub is testing the combined commit.
- Branches: cleverly-tmle `audit/x184` @ cfb7262ebf3e.
- Open PRs: cleverly-tmle #1231 in CI.
- Running jobs: Actions 50719289979, 50719290052 and 50719289988. No studies.
- Open decisions: None.
- Next step: Verify #1231, then merge.

## Evidence

- 2026-12-20, e42b72ba6b, locked Python 3.13.18. Ran the B5 journey.py 1000,
  adjacent_status.py and reviews/B5-adjacent/observe.py probes with Python -B.
  Extended the make_estimate capture to all objects for patients(2000), seed 51219,
  cross_fit=False, switched and influence_curve. With times 1209600 and 1209601,
  six of twelve rows retained their own estimate and interval, including when filtered
  alone. The treated relapse risk changed from 0.080032048 to 0.119964236 and the
  relapse difference from -0.079952750 to -0.120045435. Storage, export and reload
  kept eight of sixteen objects including ratios. A ten-second gap kept all sixteen
  and all twelve curve rows matched. See survival/result.py:856-857 and 1091-1120.
- Scratch: %TEMP%/X184-repro (cleanup denied by command policy).

## Implementation checks

- The four B5 association cases failed on e42b72ba6b and pass after the fix. See implementation-review.md for the independent mutation, control and shared-test audit.
- Ran targeted pytest with --tb=short -rfE on test_continuous_survival and test_continuous_survival_bootstrap (113 passed), plotting_x100_curve, plotting_x100_continuous, survival_calibration_continuous_design and datasets_exact_times (120 passed), and the documentation checks (7697 passed).
- Assessment, refute, E-value, plotting E-value, sweep coverage, plotting result matrix and refuter calibration design and registry passed 1940 with one skip. No exemptions were added.
- Ruff check and format check over the tree, mypy, prose, docs impact, nox docs with warnings as errors, build, strict Twine checks, distribution checks and clean pandas wheel and Polars source installs passed. The truth docstring follow-up also passed nox docs and 21 dataset tests.
- No study runs. Both independent reviews checked the exact law C column and stable record ID. No numerical study input changed.
- Scratch: %TEMP%/X184-consumers (mypy cache, cleanup denied).
- Scratch: %TEMP%/X184-witness (baseline check, cleanup denied).
- Final head 24f98342bdf passed the full continuous longitudinal and survival functional modules (132), tree Ruff lint and format, mypy on 367 source files and docs impact.
- CI run 50709912878 had two failing shards. The runtime fix at 01411db47ea passed the full test_documentation_runtime module with MPLBACKEND=Agg (323 passed, after the Windows Tk backend failed to start in three plotting examples). The independent review is recorded in implementation-review.md.
- The shared fixture memory fix at cfb7262ebf3 removed a heavy-test exemption, preserving every draw and statistical check. See memory-review.md. Both commits came from `audit/x184-runtime` @ cfb7262ebf3. Tree Ruff and post-push docs impact passed with the updated PR body.
