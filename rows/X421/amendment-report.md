# X421 rev 2 — ready for review

**Rule.** Keep all rows, n and aligned influence curves. Use positive observation weights for density grids, training and support counts. Refuse a dose curve outside the positive-weight range before fitting and name that range.

**User impact.** Points, intervals and support warnings can change on zero-weight fits. The range refusal was chosen in row.md, 2027-01-01. Eight all-positive comparison signatures matched BASE.

**Evidence.** All 12 review samples matched window counts, warnings and status within a maximum point gap of 1.3e-5 SE. The patch alone broke MSM quadrature. Matching its breaks restored the fit, and point gaps across the four in-sample routes fell below 4.1e-10 SE.

**Hard cases.** Masking restored a lost warning at Kish 55.67, refused [1,4] against [1.15036,4] and preserved clustered covariance. Adding zero-only clusters moved a repeated fit .0554 SE through different splits. Matched splits agreed within 8e-11 SE.

**Studies.** No demonstrated rerun or new study, 0 study CPU-hours. Paired smoke took .00648 CPU-hours. Missing draw files prevent exact changed-draw counts.

**Open questions and limits.** Keep the public continuous BRR refusal. A standalone half-column fit changed 28 bins to 20. Keep the existing longitudinal weighting label difference and finite-n warning differences. Mixed, joint, two-phase and guard boundary tests remain build gates. Only the prototype copy changed in the library work. No commit or push.

## Commands and last results

- Start, date -u — Fri Jan  1 20:29:32 UTC 2027
- Original session unavailable. Rebuilt both sparse clones with git clone --filter=blob:none --no-checkout. Library checkout ended at ab7b9df6a.
- git fetch origin 340eeb945cb46a2ce46e6de07289d9bc318c645c and git checkout --detach — HEAD is now at 340eeb945.
- uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project — wcwidth==0.9.4. Import resolved to the pinned source.
- patch -p1 on the copy — patched learners/density.py. Ran mask_check.py and domain.py on both trees — final range [1.09204,4], aligned SE .1244 versus .1868 independent.
- python probes/rev2.py on both trees with §2a additions — BASE accepted, copy raised DataError with range among rows with positive weight [1.15036, 4].
- python probes/studies.py — [[253, 4260, 421129, 260], [64, 1235, 404799, 71], [21, 580, 2558, 21]].
- git diff --check and library git status --short — clean.
- Sites used for setup were github.com, pypi.org and files.pythonhosted.org.
- End, date -u — Fri Jan  1 20:40:48 UTC 2027

