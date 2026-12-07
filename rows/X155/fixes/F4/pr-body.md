<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_013CscbJrJhves7imeu355zq?thread=cmsg_013CscbJrJhves7imeu355zq5g2q1zXGXvQZfFNqYNaV9d)_

## Summary

Audit finding X155-F4 (blocker, label). A direct `riesz_tmle` fit read `supported` under rows RZ01 to RZ03 and RZ05 when it ran settings no registered study ran:

- `DirectRiesz(penalty=<number>)`, `c2` or `inner_folds` off the defaults. At `penalty=5` the audit probe's SE was two thirds of the cross-validated one, with no coverage evidence.
- a user `Sieve` that `dictionary_kind` reads as `sieve` (a full cosine tensor with a growing schedule).

The support key carried only the dictionary kind and the tuning name, so these fits keyed like `DirectRiesz()`. Now:

- `DirectRiesz.support_tuning` returns `"user"` for a theorem tuning with `penalty`, `c2` or `inner_folds` away from `"cv"`, `0.1` and `5`, the settings every registered direct arm ran (`tests/studies/riesz_study_tools.py`).
- `DirectRiesz.support_dictionary(kind)` returns `"declared_sieve"` for a user dictionary of kind `sieve`.
- Point (`RieszTMLE.support_options`) and regimen (`RieszLTMLE.support_options`) keys use both. `RIESZ_OPTION_VALUES` gains the two values. No row names them, so such a fit reads experimental, and the reason names the differing option (for example `differing on options (tuning='user')`).
- On a regimen fit a declared sieve is usually of kind `sieve` at the first node and `fixed` at later ones, and the key took the first kind in option order, `sieve`, so it matched RZ05. Each node's kind now goes through `support_dictionary`, so the key reads `declared_sieve`; only the default dictionary reads `sieve`, and it does so at every node.

`dictionary_kind` (the Assumption 1 classification) and the direct conditions are unchanged. The analytic route, `appendix` tuning and the other kinds key as before.

## Tests

- `test_a_direct_key_sets_settings_off_the_studied_defaults_apart` (5 cases): the key's dictionary and tuning, and that only the studied defaults match RZ01. 4 of 5 fail without the source change (the default case is the control).
- `test_a_fixed_penalty_fit_reads_experimental`: the same law reads RZ01 at the defaults and experimental at `penalty=0.5`. Fails without the change.
- `test_a_declared_regimen_sieve_keys_apart_from_the_default`: a cosine-tensor `Sieve` over the baseline keys `declared_sieve` on the regimen panel; the default keys `sieve`. Fails with the regimen call reverted.
- `test_the_direct_regimen_row_covers_only_its_configuration` gains `declared_sieve` and `user`.
- `test_a_changed_regimen_tuning_reads_experimental`: the censored two-node panel at `penalty=0.5` reads experimental; the existing test shows the defaults read RZ05. Fails without the change.
- Targeted runs: `tests/unit/test_riesz_*.py`, ruff, mypy. The full suite runs in CI.

## Docs

`docs/technical-reference/riesz-tmle.md`'s dictionary-kind table marks a user `Sieve` experimental, and the page states what the default tuning and dictionary mean on a key and how changed ones key. `docs/user-guide/capabilities.md` says that learned-weight settings changed from their defaults or your own `Sieve` read experimental. `tests.prose` has no finding on either page.

Docs-waiver: docs/technical-reference/index.md: the catalog row names the method, its sources and its studies; the key's option values are on the Riesz page.
Docs-waiver: docs/technical-reference/scope-and-refusals.md: nothing new refuses; the changed fits run and read experimental.
Docs-waiver: support_dictionary: a support-key helper on DirectRiesz; the Riesz page states the key values it produces.
Docs-waiver: support_tuning: a support-key helper on DirectRiesz; the Riesz page states the key values it produces.

study moved: none (label only; no estimate or study artifact changes)

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4Zr2xouBuqxgKzK2C7
