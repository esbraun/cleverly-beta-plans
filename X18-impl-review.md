# X18 implementation review (adversarial, one pass)

Reviewed: branch `agent/beta-x18` at `01be530a` (commits `459962eb` part (j) code + tests,
`01be530a` docs) against `origin/main` `6a55f038`, plus `_x18_final_step.patch` applied in a
temporary detached worktree (removed afterwards; the review worktree was not edited).

Checks I ran:

| check | tree | result |
| --- | --- | --- |
| `pytest -n 4` on `test_ctmle.py`, `test_documentation_links.py`, `test_inference_status_registry.py`, `test_omitted_variable_refusals.py`, `test_serialization.py` | branch HEAD | 1842 passed |
| `pytest -n 4` on link, status-registry, cluster-status, longitudinal-cluster-status, refusals-before-fit, capability-row, omitted-variable, study-provenance tests | HEAD + patch | 2150 passed |
| `tests/unit/test_documentation_prose.py` | both | 16 passed (ledger clean) |
| `python -m tests.prose` | HEAD + patch | no gated finding |
| `ruff format --check`, `ruff check` | HEAD + patch | clean |
| `sphinx -W -b html` | HEAD + patch | exit 0 |
| `git apply --check _x18_final_step.patch` on HEAD | | applies cleanly |
| `grep -rn "X18\|x18-natural" docs src tests` after the patch | | only the two `6a55f038` historical pointers |

Source locators verified against the local copies: Díaz et al. (2023) p. 849 randomizer quote and
p. 850 "not generally possible" (`_x18_diaz.txt` 610, 885); Wang et al. (2024) Assumption 1(b)
"finite support", the $\mu_I$ definition, Section 4.2 Equation (2), Section 5 $m/(m-5)$ and
$t_{m-5}$, Remark 3 "m = 100", Assumption 3 (`_x18_wang.txt` 96, 127, 245-250, 317, 282, 126);
`drtmle` `R/fluctuate.R` 28, 98, 169-171, `R/drtmle.R` 207, `R/estimate.R` 1177-1178. The
BCvdL preprint Appendix D page number ("printed page 26") could not be re-rendered here (no PDF
tooling in the venv); it rests on the plan reviewer's first-hand read.

Overall: part (j) is correct and safe. The key reads declared inputs only, every non-full or
multi-candidate fit keeps `working_mechanism_plugin`, the identity tests are real witnesses, and
the mutation controls fail the right way. The roadmap patch is numbered correctly, every new row
carries a contract, and cross-references resolve. Findings are mostly documentation consistency.
One is major: the F22 section is not narrowed, so it contradicts its own closing paragraph.

## Part (j): code

### 1. The key and the status are sound. No fix. (informational)

`declares_full_adjustment_only` (`src/cleverly/estimators/ctmle.py:348-378`) reads
`(strategy, candidates, data.covariate_names)` and nothing fitted. `CTMLE._inference_status`
(`ctmle.py:722`) delegates to `TMLE._inference_status` only on that key. Verified that
`candidates=None` is rejected for `"discrete"` at construction (`ctmle.py:778`), that
`ordering=`/`preorder=` are rejected for `"discrete"` (`ctmle.py:784-786`), so the new early
return in `_configured_for_refit` cannot skip an ordering extension. `_discrete_path`
(`ctmle.py:1648-1654`) records every declared candidate, so `selection.path` on a discrete fit is
the declared list and `selection.covariates` is `data.covariate_names` (`ctmle.py:914`); the
omitted-variable reader at `omitted_variable.py:333-338` therefore keys on the same facts as the
status, not on the stopping index.

### 2. `_configured_for_refit` appends an added covariate only to candidates that none names. (minor)

`ctmle.py:1236-1244`: `named` is the union over all candidates, so a covariate that one candidate
already names and another does not is appended to neither. This cannot reach an admitted fit (one
candidate), and no multi-candidate discrete study runs `random_common_cause`, so nothing moves.
Required fix: either compute `named` per candidate, or add one docstring sentence stating the
union rule. Low priority.

### 3. The mutation control is a positive demonstration, not a failing run. (informational)

`test_a_key_on_the_fitted_path_would_admit_the_stopping_control` shows the path-keyed mutant stamps
`influence_curve` on the two-candidate fit. The real control
(`test_a_path_that_stops_at_the_full_set_refuses`) asserts `working_mechanism_plugin` on the same
fit, so the pair is a valid witness. No fix.

### 4. `CausalData.added_covariates` and serialization. No fix. (informational)

`CausalData` documents fields with `#:` comments and has no `Parameters` section, so the new
field follows the file's convention. `subset` and `with_treatment` go through
`dataclasses.replace`, so the record survives the placebo and subset replicates;
`without_covariates` does not prune it, which is harmless because the refit rule filters by
`data.covariate_names`. Results are joblib pickles of the dataclass, so the field round-trips
(`test_serialization.py` passes). No compatibility code was added, per `CLAUDE.md`.

### 5. The refit test is bit-identity against the `TMLE` refit, as required. No fix.

`TestTheFullCandidateRefit` pins path `((*W4, "_noise_0"),)`, `influence_curve`, psi and
`std_error` to `1e-12`, and `random_common_cause` values to `1e-12`. The selector-study grep
(`random_common_cause|refute` over the four C-TMLE study modules) was re-run on HEAD: no hit, so
no registered study moves.

## Part (j): docs and messages

### 6. `methods.py` and `ctmle.py` docstrings. No fix.

numpydoc form is correct (`name : type`), and the new function has `Parameters` and `Returns`.

### 7. `tests/unit/test_cluster_status.py:4` and `test_longitudinal_cluster_status.py:6` still say "F22 holds the route". (minor)

After `_x18_dependent_apply.py`, `reopened_by` is `"X24"` and the longitudinal refusal names X25.
The plan checklist names both files. Required fix: update the two module docstrings (X24 for the
point-treatment statuses, X25 for the longitudinal refusal).

## The verdict page and the branch docs

### 8. Owner column mixes links and plain IDs. (minor)

`docs/technical-reference/natural-extension-verdicts.md` rows (c), (d), (e) name `F1`, `F4`, `F20`
as plain text after the dependent apply links X23-X26, X8 and X17. Required fix: link the three
F rows (`../roadmap.md#f1-...`, `#f4-...`, `#f20-...`) so the link test covers them and the
column reads one way.

### 9. `docs/references.md:498` says F20 "holds the missing published result". (minor)

After the patch F20 is a main-grid natural extension with a contract, not a missing published
result. The dependent script does not touch this line. Required fix: reword to "holds the work"
or point at the verdict page part (e).

### 10. Verdict page accuracy. No fix. (informational)

Each row's locator matches the plan and the sources I could re-check (see the table above). Part
(j) reads "shipped" and links `collaborative-tmle.md`; the other parts read "qualifies for
implementation". The intro states that a verdict is not a capability. STE: sentences are short,
one idea each; the table is the primary device.

### 11. `collaborative-tmle.md` evidence row says "ten configurations". No fix.

`FULL_CANDIDATE_CASES` has ten entries. The "admitted configurations" cell claims "every
configuration that `CTMLE` accepts"; the probe covered `screen_treatment` and `target_weights`
too, which the test does not pin. Acceptable, because the status key does not depend on them.

## The roadmap patch (`_x18_final_step.patch`, `_x18_roadmap_apply.py`)

### 12. F22 section not narrowed; it contradicts its closing paragraph. (major)

The patch appends "The review ... moved the longitudinal row to X25, and both point-treatment
boundaries to X24. This item keeps the C-TMLE row", but leaves in place:

- "Two compositions need their own result before that refusal can be lifted" and the table row
  "cross-fitted longitudinal TMLE with `id=` ... No read source gives it";
- "Two boundaries of the shipped grouped split stay open" and its two-row table;
- "None supplies this estimator's grouped longitudinal variance."

The plan (Section 2, item 2) says "F22 (keep the C-TMLE row only ...)". The future-grid F22 row's
"what it needs" column likewise still lists the longitudinal variance and the point-treatment
unequal-size and $t$-reference items. Required fix: in `_x18_roadmap_apply.py`, cut the
longitudinal table row, the boundaries paragraph and table, and the "None supplies" sentence
(replace each with one sentence that points to X24 or X25), and narrow the grid row's needs column
to the C-TMLE selection-fold item. Keep the source table; it still documents the audit.

### 13. "Future investigations" intro contradicts the Eligibility exception. (minor)

`docs/roadmap.md:95-99`: "Move one into the main roadmap only after a published paper supplies the
missing result." F1, F4 and F20 move under the Eligibility rule with no new paper. Required fix:
add "or after the Eligibility rule qualifies it as a natural extension" (or equivalent).

### 14. X8 dependency cell carries the placeholder link. (informational)

The patch shows `[the strata study](technical-reference/method-evidence/validation-grid.md)`.
`_x18_roadmap_apply.py` requires the real RM36 link as its argument, and the progress file says
so. Confirm after the RM36 merge that the page name matches, and that the acceptance bullet in X8
(same `STRATA_LINK` substitution) renders.

### 15. Numbering, IDs, contracts, ordering. No fix. (verified)

- Priority 1: 1.2 F4, 1.3 X23, 1.4 F20, 1.5 X8, 1.6 X24, 1.7 X25, 1.8 F1, 1.9-1.18 the old
  1.3-1.12 in order, 1.19 X26 last. 3.4 removed; 3.5-3.7 shifted to 3.4-3.6. (The plan's table
  wrote "1.10-1.18" for the carried rows; the patch's 1.9-1.18 is the correct count.)
- X23-X26 are unused in history; F1, F4, F20 keep IDs and anchors (decision 1).
- Each new or moved section has: base result with locator, steps, objection search, inherited
  conditions, acceptance with nonzero witnesses and a registered study. X23 states the binary
  composite per arm, no renormalization, the routing table, the three MAR conditions and
  composite positivity. F4 states K = 2 keeps the binary estimator. X24 fixes df, minimum $J$,
  band and `plugin_interval`. X25 says it cannot ship before X24. X26 states the own-learner rule.
  F1 states conditions (i)-(iii) and the known-weight row.
- X17 (d) carries the (k) verdict with the Appendix D locator and the pooled-coefficient match.
- F5 and F26 narrowed with the moved part and its ID; F18 row notes the exception. The intro record
  sentence names `6a55f038`.
- `test_documentation_links` and the sphinx `-W` build pass with the patch applied, so every new
  anchor resolves.

### 16. Readiness labels. No fix. (informational)

The labels "published support; <step> extension" are a new composite form linked to the verdict
page. X17 already uses a composite label, so there is precedent; no test pins the vocabulary.

## Dependent message and test changes (`_x18_dependent_apply.py`)

### 17. Accurate; one wording note. (minor)

- `drtmle.py` messages now cite F4 and X23 by name and no longer claim "unsupported by the
  published theorem". `test_refusals_before_the_nuisance_fit.py` MOVED entry updated to match.
- `_inference_status.py` `reopened_by="X24"` on both cluster statuses; `inference.md` rows agree.
  `test_inference_status_registry.py` passes with the patch.
- `longitudinal/estimator.py` names X25. `omitted_variable.py` `_PLUGIN_LIMITS_REFUSAL` names F26
  and X26; `test_documentation_links.py` expects `["F26", "X26"]` and passes.
- Wording: the unequal-cluster reason now says X24 "reopens this with the ratio-of-cluster-sums
  curve", which is a forward promise about an unwritten row. Acceptable as it names the contract,
  but consider "holds the work" to match the other messages.

## Summary of required fixes

| # | severity | fix |
| --- | --- | --- |
| 12 | major | narrow the F22 section and grid row to the C-TMLE item; remove the contradicting table rows and sentences |
| 7 | minor | update the two cluster-status test module docstrings to X24/X25 |
| 8 | minor | link F1, F4, F20 in the verdict page owner column |
| 9 | minor | reword `docs/references.md:498` about F20 |
| 13 | minor | amend the future-investigations intro for the Eligibility route |
| 2 | minor | per-candidate `named` rule or a docstring sentence in `_configured_for_refit` |
| 17 | minor | optional wording of the unequal-cluster reopen sentence |

No blocker. Part (j) ships as implemented.
