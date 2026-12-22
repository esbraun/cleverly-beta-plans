<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_013CscbJrJhves7imeu355zq?thread=cmsg_013CscbJrJhves7imeu355zqYG5irw2o4PAdJqtm76VFXk)_

## What this changes

A direct call to `median_bands` no longer reads `supported`. It combined the support of its estimates, which speaks for each pointwise interval, and so claimed a joint band that no study measured (X229, EFA-046). The function does not know which support row the fit matched. It now returns unclassified support, as `simultaneous_bands` does. Fits still set the label of their own band. A direct band on a repeated point fit also no longer prints the outcome-assumption note that came with the combined support; each estimate keeps it. Read `src/cleverly/inference/multiplier.py` first.

## Evidence

- No critical value, endpoint, scale or degree of freedom moves. The new test rebuilds the repeated band of a fit whose five estimates are all supported on `G44.law_d.tmle`, under the normal and the t reference, and requires every field except the label to equal the fit's.
- The test fails on the old code for both references. The fit's default band stays `supported` and its t band stays `experimental`.
- The six band test modules pass: 536 tests.
- No study reruns. Every registered repeated-band study is unaffected (`longitudinal_repeated_crossfit`, `structural_nested_mean_repeated`, `projection_evidence`, `projection_compositions`), as are `band_t_reference`, `band_t_reference_held_out` and `default_simultaneous_bands`: no number changes, and no study reads the label of a direct call.

## Docs

Updated `docs/technical-reference/inference.md` and the docstrings of `SimultaneousBands` and `median_bands`.

## Checks

- [x] `ruff check .` and `ruff format --check .` pass
- [x] `mypy` passes
- [ ] `pytest -q -n auto --dist loadgroup` passes (left to CI; the band modules pass locally)
- [x] `python -m tests.docs_impact` passes
- [x] `python -m tests.prose` findings are fixed or accepted
- [ ] `nox -s docs` passes

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4bgwpijJ3FabbkTNxM
