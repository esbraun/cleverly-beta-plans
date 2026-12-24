# X311 verification results

The runner used one GCP Spot worker for [the declared checks](verification.md). No study ran. The branch advanced during clone. The checkout guard stopped before installation, then the runner fetched the parent and verified the pinned commit and LF inputs.

| Library pin | Gate | Result |
| --- | --- | --- |
| 6205f72bc7d | Python 3.13 locked dev and docs | Clean checkout, install passed |
| 6205f72bc7d | Targeting, memory, design, serialization, sweep and plot inventory | 408 passed, 123 warnings in 94.13 s |
| 6205f72bc7d | Summary contract vocabulary and note codes | 636 passed, 3,208 deselected in 48.10 s |
| 6205f72bc7d | Locked Python 3.12 mypy | No issues in 372 source files |

The runner took the type check before the docs build. Only the docs and an alpha docstring changed in 908d5a3d8a06. The runner verified the revised checkout before starting the strict build.

At 908d5a3d8a06 the strict nox docs build passed. All ten expected fragments were present on the two conditional-effects pages and the two plotting pages. The runner verified zero assigned instances and boot disks after deletion. Sixteen minutes at the launcher rate cost an estimated $0.035 against a $0.26 reservation. No evidence regeneration.
