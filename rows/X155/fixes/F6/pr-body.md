<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_013CscbJrJhves7imeu355zq?thread=cmsg_013CscbJrJhves7imeu355zq5g2q1zXGXvQZfFNqYNaV9d)_

## Summary

Audit finding X155-F6 (minor, label). A direct `riesz_tmle` fit estimates no treatment probability, so the shipped propensity truncation never runs and never warns with `PositivityWarning`. The learned representer's `Tails.extreme` flag, which the `riesz-weak-overlap` study calibrated (it fires on more than 99% of severe-overlap draws and about 1% of moderate ones), reached only `diagnostics.nuisance_models().representer_frame()`. On a design with no overlap at all (`A = 1(W1 > 0)`, n = 600), the direct fit gave 0.445 with the interval withheld for an unsolved representer, read `supported`, and said nothing about overlap. The shipped TMLE warned on the same data.

- `riesz.diagnostics.warn_extreme_tails` warns once per fit with `PositivityWarning`. It names each flagged member and stage (and draw, when there are several) with its largest weight, Kish share and leverage, and points to `representer_frame()` and, on a binary treatment, to `method='tmle'` and `plotting.overlap`.
- The point engine calls it over every draw's records. The regimen engine calls it once in `_fit_preflighted` over every repeat and regimen. Analytic fits keep the shipped warning and add none. Retargeting, `planned_fits`, `from_fit`, load and the bootstrap or jackknife replicates do not warn; `refit()` warns again, as the shipped warning does.
- The `PositivityWarning` docstring, `docs/technical-reference/riesz-tmle.md` and `docs/user-guide/assessment.md` say so.

No label changes. The shipped TMLE also reads supported, with its warning, on such data.

## Tests

- `test_a_direct_fit_warns_when_its_weights_have_extreme_tails`: quiet at `k = 1.5` (smallest propensity 0.13); one warning at `k = 4` (smallest 0.013), where `representer_frame()` flags the tails; the analytic fit on the same data adds no tails warning.
- `test_a_direct_regimen_fit_warns_on_extreme_tails`: the panel is quiet; with the Kish threshold raised so that every node is flagged, the fit warns once, naming both regimens.
- Both fail with the calls removed. Targeted runs: `tests/unit/test_riesz_*.py`, the balance-band and plotting-matrix tests, ruff and mypy. The full suite runs in CI.

Docs-waiver: docs/technical-reference/scope-and-refusals.md: no refusal or its text changes.
Docs-waiver: docs/user-guide/capabilities.md: no capability or label changes; a warning only.

study moved: none (a warning only; no estimate, label or artifact changes)

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4Zr2xouBuqxgKzK2C7
