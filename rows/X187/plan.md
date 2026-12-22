# X187 plan: read the reference arm by its label

Rev 3, 2026-12-22

Code is cited at cleverly-tmle main `bd9cb302` (0.2.12). The finding is EFA-003 ([scope](scope.md)).

## 0. Evidence

Replayed at `bd9cb302` with [replay.py](probes/replay.py), [named_references.py](probes/named_references.py)
and [wrong_arm.py](probes/wrong_arm.py). No paper is needed: nothing in the theory changes.

There are four defects with one cause: a label and an arm code are taken for each other. Parts A and B
are two pull requests of this row. Part A is this plan.

**F1, clustered fits only (EFA-003).** `_conditional_centring` (`estimators/tmle.py:11408-11432`)
takes `float(estimator.reference)`, the user's label, and compares it with `data.treatment`, which
holds arm codes 0 to K-1. It does so on every clustered fit, before it knows whether any estimate
needs the mass.

| clustered fit | result at `bd9cb302` |
| --- | --- |
| text labels, any explicit reference, ATE, ATT or ATC | `ValueError: could not convert string to float: 'no'` |
| `interventions=` with a named `reference=`, any labels | the same crash, on the regime's name |
| labels 0/1 or "0"/"1" | right |
| labels 10/20, ATT or ATC | the ATT mask is every row and the ATC mask is empty (equal shares). The estimate holds, the interval moves: ATT SE .015293 against .015344, ATC .015244 against .015225 |
| labels -1/0 or 1/2 | the wrong mask, or the other arm's mask |
| three arms, 10/20/30 or -1/0/1 or 0/.5/1 | as above, for each `att[...]` and `atc[...]` |

**F2, every point fit, clustered or not (new, found by the replay).** `TMLE._reference_arm`
(`estimators/tmle.py:7852-7857`) walks the arms once and returns the first whose label **or code**
equals `reference`. When a numeric label sorts below its own position, an earlier arm's code matches
first and the wrong arm is the reference, with no message:

| labels | `reference=` | arm used |
| --- | --- | --- |
| -1, 0 | 0 | -1, so ATE, ATT, RR and PAR come out for the other contrast. ATE is +.1034 where -.1034 was asked |
| -1, 0, 1 | 0 | -1 |
| -1, 0, 1 | 1 | 0 |
| 0, .5, 1 | 1 | .5 |

The estimate carries the name of the contrast it computed, so the label on the output is true but
is not the question asked. `_resolve_arm_code` (`validation/refute.py:2535-2566`) copies the same rule
and maps both labels of a -1/0 fit to arm 0. This is a wrong result, so the row now ranks S1.

**F3, the printed question (plan review 1, finding 1).** `_fill` (`estimators/_point_summary.py:217-230`)
hands `key.value` and `key.reference`, which are labels, to `_arm_text`, which reads them as codes. A
right fit then prints the wrong contrast: "2.0 compared with 2.0" for labels 1/2, "-1.0 compared with
-1.0" for -1/0. It affects the ATE, ATT, ATC, RR, OR and arm-mean rows.

**F4, categorical vector treatments (finding 4).** An all-categorical vector is arm-coded, with tuple
labels. `_conditional_centring` (`tmle.py:11418`) and `treatment_arms` (`estimators/base.py:2267`) test
`is_vector_treatment` and skip it, where the condition they mean is `not data.has_arms`. Its clustered
fits get the row mass for the ATT and ATC, and an effective count that ignores the arms: 80.0 against
47.08 for the same rows coded 0 to 3. The count feeds the df, the status and the label of every
estimate of such a fit, the ATE included, so it can show too much support.

## 1. Scope

**Ships**

1. One label-to-code lookup, by label only, used by the readers that took a label or a code.
2. `_conditional_centring` takes the code the fit already resolved, and does nothing unless the
   report holds an ATT or ATC.
3. The summary prints the key's labels as they are.
4. A clustered categorical vector treatment reads its arms, as its scalar coding does.

**Refused.** `reference=` that is an arm code and not a label, such as `TMLE(reference=1)` on
"no"/"yes" or 10/20, now raises the existing `DataError` ("reference=1 is not a level of A; its
levels are [...]"). The docstring already says to pass the label, `CausalStudy` already refuses it
(`study.py:6911-6922`), and a value that is a label of one arm and a code of another has no safe
reading. No alias or deprecation, by the compatibility rule.

**Does not change:** the variance formula, the t reference, effective cluster counts, floors,
support rules and all longitudinal code. F1 does not reach IPTW, which passes no centring mass
(`estimators/iptw.py:1820-1826`). F2 does.

**Part B, the row's second pull request, with its own plan.** The ATT and ATC masses of stratum
estimates and of fits with more than two arms are the whole fit's: `att[s=1]` reads the treated rows of
every stratum, and `att[b vs a]` every non-reference arm, where the curve is centred on that stratum or
on arm b alone. This is not label dependence. It changes a declared statistical convention and may move
measured few-cluster cells, so it does not hold up the wrong-arm fix. It stays in this row
([defects found along the way](../../guide/science.md#defects-found-along-the-way)). It touches no
longitudinal code.

## 2. Theory

None changes. For a marginal two-arm estimate, the delete-one-cluster variance divides each cluster total by one minus its share of
the mass that centres the curve. For an ATT that is the weight of rows outside the reference arm, for
an ATC the weight inside it. Those are sets of rows, so they cannot depend on spelling. The
linear-remainder check does not apply.

## 3. Which numbers move

**Clustered point fits.**

- `att` and `atc` with an explicit `reference=` whose number differs from its arm code (F1): the
  standard error, interval, p-value, df, dominance check, status and label can move, to what the 0/1
  spelling gives. Bands and derived contrasts that read them follow.
- Every estimate of a categorical vector treatment (F4), with any `reference=`: the effective count, and
  through it the df, interval, p-value, status and label. The ATT and ATC standard errors too.
  `AdaptiveIPTW` and `rank_exposures` read the same count.
- Newly available: text or date labels with an explicit reference, and named regime references, which
  raise today.

**Any point fit, clustered or not.** A reference in the F2 table changes contrast, in `TMLE`, `CTMLE`,
`DRTMLE`, `AdaptiveIPTW` and the Riesz engine (`riesz/engine.py:747`, `riesz/persistence.py:313`), which
all call `_reference_arm`. An arm code passed as `reference=` raises.

**Unchanged to the last bit.**

- Every other clustered estimate, and every scalar-treatment fit with labels 0 to K-1 or with
  `reference=None`.
- **Every longitudinal number.** `centring_of` is filled in one place, `estimators/tmle.py:9500`. The
  longitudinal builder (`longitudinal/estimator.py:5617-5635`) passes only `arms_of`, and calls neither
  `treatment_arms` nor `_reference_arm`. X187 edits no line of `inference/cluster.py`,
  `inference/influence.py` or `longitudinal/`. X54 S-l2 and S-l3 read the same numbers before and
  after, and need this row only for their base commit.
- Every registered study. Evidence: the scan of every `reference=` in `tests/studies` in
  [plan review 1](plan-review.md) ("Studies"). Each is a label equal to its code, or text on an
  unclustered fit, and the studies that report a clustered ATT or ATC pass none. The implementer
  extends the scan to clustered categorical vector fits (F4). No study reruns.

## 4. Code

| file | change |
| --- | --- |
| `src/cleverly/data/causal_data.py:1548` | add `CausalData.arm_code(label) -> float`, the inverse of `arm_label`: the position of the level equal to `label`, with the numeric equality of `_code_for`. Raises `DataError` naming the levels. Tuple labels of a categorical vector resolve; a vector with a dose is refused through `_refuse_vector`, and a continuous treatment as `arm_label` refuses it |
| `src/cleverly/interventions/base.py:160-179` | `_code_for` delegates to it, so the two cannot diverge. Same message |
| `src/cleverly/estimators/tmle.py:7852-7862` | `_reference_arm` returns `data.arm_code(self.reference)`, keeping its own message ("reference=... is not a level of ...") |
| `src/cleverly/estimators/tmle.py:9500`, `:11408-11432` | `_conditional_centring(data, estimates, reference)` takes the code resolved at `:9059`. It returns `{}` before reading anything when no name has stem `att` or `atc`, or when `not data.has_arms` |
| `src/cleverly/estimators/base.py:2267` | `treatment_arms` tests `not data.has_arms`. Its docstring and the stand-ins of `test_effective_clusters.py:700-714` follow |
| `src/cleverly/estimators/_point_summary.py:203-230` | `_fill` prints `key.value` and `key.reference` with `str`, and calls `arm_label` only for the two code sources, `_UNKEYED_ARM` and `config.reference_arm` |
| `src/cleverly/validation/refute.py:2535-2566` | `_resolve_arm_code` calls `data.arm_code` and keeps its `CapabilityError`. Parameter keys hold labels (`study.py:9400-9425`). Three branches pass a code when `key.value` is `None`: `refute.py:3418`, `:3473` and `_reassignment.py:1202`. The two arm means use their code directly. PAR and PAF use `config.reference_arm` |

X238 (`claude/project-thread-kjbr9u`) adds a `reads=` argument on the line after `:9500`. The two
edits are adjacent, not in conflict in meaning. Whoever merges second keeps both.

## 5. Tests

New module `tests/unit/test_arm_label_invariance.py`, small in-sample fits with logistic learners.
Clusters are unequal in size and in their treated share, so the ATT, ATC and row masses give different
standard errors.

1. **Invariance.** Encodings 0/1, 10/20, 1/2, -1/0, "0"/"1", "no"/"yes" and tuples with the same rows, folds, weights
   and reference meaning. ATE, ATT and ATC. Estimate, standard error, interval, df, status, support
   label and effective clusters equal the 0/1 fit's. Crossed with clustered, clustered and
   weighted, balanced clusters, and no cluster. Both arms serve as reference.
2. **Three arms**, -1/0/1, 0/.5/1, 10/20/30 and text, each arm as reference, clustered.
3. **The mask itself.** The `centring` stored on the ATT and ATC estimates equals
   `weights * (label != reference)` and `weights * (label == reference)` built from the user's
   column. Both are non-empty and differ. This catches equal results from a shared empty mask.
4. **Witness that the mask matters.** On the unbalanced design, the variance under the right mask,
   the all-rows mask and the empty mask differ by more than 1e-6 relative.
5. **Mutation controls.** Restoring `float(label)` as the code, and swapping the ATT and ATC masks, each
   fail test 1 or 3. Restoring `or code == reference` fails tests 1 and 6.
   Restoring `is_vector_treatment` in either F4 function fails the tuple case of test 1, for which one arm
   is concentrated in few clusters.
6. **Direction.** On -1/0 with reference 0 the ATE is minus the ATE with reference -1, and its key reads
   `value=-1, reference=0`. Also ATT, RR and PAR, without clusters, and `_reference_arm`
   on `CTMLE`, `DRTMLE` and `AdaptiveIPTW`.
7. **Named regime reference** on a clustered fit equals the default-reference fit when it names the
   first regime, and its negative for the second.
8. **Refusals.** `TMLE(reference=1)` on 10/20 and on "no"/"yes" raises `DataError`.
9. **`arm_code`**: round trip with `arm_label` over every encoding. `_resolve_arm_code` maps -1/0 to 0 and 1.
10. **Summary text.** On 1/2, -1/0 and -1/0/1 the question and row meanings name `key.value` and
    `key.reference`. Today's `_arm_text` on labels is the mutation control.
11. **Unkeyed branches.** On labels 1/2 with `key.value=None`, the three branches give the right arm.
12. **Cross-fitted**: stacked and fold-evaluated reports on 10/20 equal 0/1 for the ATT and ATC, with fixed folds.
    The fold-evaluated half uses balanced clusters, -1/0 and text, because it refuses unequal ones.

Existing modules to run: those that name `reference=`, `test_multi_arm`, `test_few_cluster_*`, `test_cluster_status`,
`test_generated_outcome_refutation`, `test_support_key`, the simulated-confounding modules and the
study-builder tests. A test that passes a code on other labels is changed to pass the label.

## 6. Studies

None. The defect is deterministic, and the invariance test is exact. The supported law of every
row is the 0/1 one that its study already measured.

## 7. Plots and assessment

No new estimator, engine, target or option, so no kind joins the sweep. Each operation reads
`config.reference_arm`, a code (`estimators/tmle.py:8663`), which F2 corrects at its source. The
refutations read `_resolve_arm_code`, tested in 9.

## 8. Docs

The `_reference_arm` and `reference=` docstrings state that only a label is read. The release
notes of the next version (0.2.12 is tagged) get entries for the wrong arm (F2, naming the five engines
and which fits to rerun), the clustered intervals (F1, F4), the printed contrast (F3), and the refusal of
an arm code. Check `docs/technical-reference/scope-and-refusals.md` and `inference.md:1081`, then what
`python -m tests.docs_impact` lists.

## 9. Order

F2 and `arm_code`, then F1 and F4, F3, tests, one PR. Then part B. It depends on no row. After the merge, tell X54 part (l).

## 10. Open questions

None.
