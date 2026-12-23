**Verdict: amend then implement.** Implementation can start. The five amendments are local and need no third review.

Plan rev 2 read at plans commit `8ca4c078`; code at cleverly-tmle `bd9cb302`.
Counts: 0 blockers, 0 majors, 5 minors, 0 nits.

I applied part A's F1, F2 and F4 as a monkeypatch and fitted 0/1, 10/20, 1/2, -1/0, "no"/"yes" and the
tuples (0,0)/(1,1), clustered and not, with each arm as reference (n = 2,400, 60 unequal clusters).
Estimate, standard error, effective count, label and centring sum equal the 0/1 fit's in every case.
The same script on unmodified code reproduces F1, F2 and F4.

## Questions asked

| question | result |
| --- | --- |
| F3: is `str(key.value)` right for every key `_fill` receives? | **No finding.** `_fill` is reached only for `axis == "arm"` (`_point_summary.py:264`, `:297`), so regime, policy, MSM and learned-rule keys never reach it. Every arm key is built from a label: `study.py:9400-9427`, `sensitivity/_parameters.py:92` and `:318`, `atmle_result.py:1200`. No caller puts a code in a key. PAR and PAF hold the reference in `value` and have no `reference`; their templates print only `{r}`, from `config.reference_arm`, which is a code. A stratum key holds the level tuple, not a code, and falls to the existing text branch. A direct fit has `parameter_keys == {}` and takes the code path |
| F4: is `data.treatment` a one-column code array for a categorical vector? | **No finding.** Confirmed by the fits above: the masks sum to the treated and control row counts (942 and 1,458) |
| Who else calls `treatment_arms`? | `tmle.py:9499`, `iptw.py:1825`, `base.py:2304` (`fit_effective_clusters`: `tmle.py:1885`, `:9534`, `exposure_ranking.py:1396`, `_point_summary.py:1394`), `_support.py:919` (the support key) and `_point_summary.py:1404` (the t-reference note). All want the arms. See findings 1 and 3 |
| Do registered studies or snapshots have a clustered categorical vector fit? | **None found.** The only registered categorical vector point fit is `point_vector_categorical` of `vector-mtp`. Neither `canonical_vector_mtp.py`, `vector_mtp_common.py` nor `vector_mtp_properties.py` declares a cluster. An AST scan of `tests/studies` for a point design with a non-constant `treatment=` and a cluster keyword returned nothing. The two clustered vector unit tests (`test_vector_simulated_confounding.py:333`, `test_point_vector_treatment.py:1093`) use a vector with a dose, which has no arms. This completes the scan section 3 leaves to the implementer, for literal declarations |
| Does any longitudinal number move? | **No finding.** No longitudinal module calls `treatment_arms`, `_reference_arm`, `_conditional_centring`, `_code_for` or `_resolve_arm_code`. `_support.py:916` calls `treatment_arms` only for a `CausalData`. The longitudinal builder passes `arms_of` alone |
| Is part B a sound split? | **No finding.** Part A claims equality between spellings, and both spellings use the same mass convention, so nothing in B is needed for it. The row stays open until B merges, as `row.md` says |

## Findings

### 1. Minor: section 3 says two things about a clustered vector fit with `reference=None`

"Unchanged to the last bit" lists "every fit ... with `reference=None`". F4 moves such a fit. On
unmodified code with `reference=None`, the same rows give the ATE K = 33.66 and df 31.66 coded 0/1, and
K = 53.33 with the normal reference as tuples. The F4 bullet above it is right, but it names only the
df, status and label, and the ATE's interval and p-value follow the df. Section 1 names F1 and F2 for
IPTW and omits F4, which can reach it through `iptw.py:1825`.

**Fix.** Write "every scalar-treatment fit with labels 0 to K-1 or `reference=None`". Add the interval and
p-value to the F4 bullet. Name `AdaptiveIPTW` and `rank_exposures` as other readers of the F4 count. Use the
same wording in the release note.

### 2. Minor: the fold-evaluated half of test 12 cannot fail on 10/20

A fold-evaluated ATT or ATC refuses clusters whose arm mass differs (`fold_evaluated_cluster_refusal`,
`tmle.py:1209`), so the module's unequal design raises `CapabilityError`. On a design it accepts (60
clusters of 40 with 14 treated each), **unmodified** code gives 10/20 and 0/1 the same standard error and
interval to the last digit (ATT .020852328567705188), and the stored `centring` is `None`. That report
does not show the defect.

**Fix.** Keep the stacked half, which does move (ATT .020207 against .020329). For the fold-evaluated half
use its own balanced design with -1/0 and "no"/"yes", where today's code gives the wrong contrast and a
crash.

### 3. Minor: F4 breaks an existing test that the plan does not name

`test_effective_clusters.py:700-714` passes `treatment_arms` a stand-in with no `has_arms`, and asserts
`treatment_arms(vector) == ()`. Under the F4 change it fails with `AttributeError`. It is the only failure
among 217 tests in that module, `test_multi_arm`, `test_point_vector_treatment` and
`test_vector_simulated_confounding`. The `treatment_arms` docstring (`base.py:2250-2257`) also says "none
for a continuous or vector treatment".

**Fix.** Name both in sections 4 and 5. Give the stand-in `has_arms`, and assert that a categorical vector
returns its arms and a vector with a dose returns none.

### 4. Minor: F4 has no mutation control, and its two edits fail separately

F4 changes `treatment_arms` and `_conditional_centring` independently. Test 5 mutates neither. Test 1
sees a missed `treatment_arms` edit only when some arm sits in fewer effective clusters than the weights
do. "Unequal treated share" does not guarantee a visible gap: K is 33.66 against 53.33 with one arm
concentrated, but only 49.10 against 53.33 at shares .35 and .45, where both use the normal reference.

**Fix.** Concentrate one arm in a few clusters, so that K and df differ. Add two mutants, each restoring
`is_vector_treatment` in one function, and require test 1's tuple encoding to fail on each.

### 5. Minor: "use that code directly" gives PAR the wrong arm when the reference is not the first

`refute.py:3473` falls back to `data.arm_codes[0]` for a PAR or PAF with `key.value=None`. That is arm 0
even when the fit's reference is another arm, so section 4's instruction keeps a wrong arm there.
Test 11 passes if it uses the default reference. `CausalStudy` keys always carry a value, so no such fit is
reached today.

**Fix.** Use `result.config.reference_arm` in that branch, and run test 11 with the upper arm as reference.

## Tests: can each fail for its defect?

| test | result |
| --- | --- |
| 1, 2, 3, 4, 7, 8, 9 | yes. For 1, see finding 4. A vector must vary in every component, so (0,0)/(0,1) is refused and (0,0)/(1,1) works |
| 5 | yes: the swapped masks fail test 3 only, which the wording allows |
| 6, 10 | yes, if they fit through `CausalStudy`. A direct `TMLE` fit has no keys, so its summary is already right and test 10 would pass on today's code |
| 11 | finding 5 |
| 12 | finding 2 |

## Checks run

Three one-off scripts and the four test modules above under the monkeypatch (216 passed, 1 failed), about
1 minute in total. Scripts deleted. F3 and the `_resolve_arm_code` change were checked by reading, not
patched. The rest of the suite was not run. No repository file was edited except this review.

## Remediation (plan rev 3)

All five minors adopted, in sections 3, 4 and 5.
