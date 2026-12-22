# X187 plan: read the reference arm by its label

Rev 1, 2026-12-22

Code is cited at cleverly-tmle main `bd9cb302` (0.2.12). The finding is EFA-003 ([scope](scope.md)).

## 0. Evidence

Replayed at `bd9cb302` with [replay.py](probes/replay.py), [named_references.py](probes/named_references.py)
and [wrong_arm.py](probes/wrong_arm.py). No paper is needed: nothing in the theory changes.

There are two defects, with one cause each. Both read `reference=` without going through its label.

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

## 1. Scope

**Ships**

1. One label-to-code lookup, by label only, used by every reader of an arm label in the point engine.
2. `_conditional_centring` takes the code the fit already resolved, and does nothing unless the
   report holds an ATT or ATC.

**Refused.** `reference=` that is an arm code and not a label, such as `TMLE(reference=1)` on
"no"/"yes" or 10/20, now raises the existing `DataError` ("reference=1 is not a level of A; its
levels are [...]"). The docstring already says to pass the label, `CausalStudy` already refuses it
(`study.py:6911-6922`), and a value that is a label of one arm and a code of another has no safe
reading. No alias or deprecation, by the compatibility rule.

**Does not change:** the variance formula, the t reference, effective cluster counts, floors,
support rules, IPTW (it passes no centring mass, `estimators/iptw.py:1820-1826`), and all longitudinal code.
The more-than-two-arm convention (the treated mass is every non-reference arm's) stays.

## 2. Theory

None changes. The delete-one-cluster variance divides each cluster total by one minus its share of
the mass that centres the curve. For an ATT that is the weight of rows outside the reference arm, for
an ATC the weight inside it. Those are sets of rows, so they cannot depend on spelling. The
linear-remainder check does not apply.

## 3. Which clustered numbers move

Only an `att` or `atc` of a **clustered point TMLE fit with an explicit `reference=` whose number
differs from its arm code**. Its standard error, interval, p-value, df, dominance check and the
status and label they feed can move, to what the 0/1 spelling gives. Bands and derived contrasts that
read those estimates follow. No point estimate moves through F1. Through F2 a fit with a reference
from the second table changes contrast, clustered or not.

Unchanged to the last bit:

- every clustered ATE, arm mean, ratio, stratum ATE, regime, shift, tilt and MSM estimate that ran;
- every fit with labels 0 to K-1, or with `reference=None`;
- **every longitudinal number.** `ClusterReference.centring_of` is filled in one place,
  `estimators/tmle.py:9500`. The longitudinal builders (`longitudinal/estimator.py:5617-5635`) pass
  `arms_of` and never `centring_of`. X187 edits no line of `inference/cluster.py`,
  `inference/influence.py` or `longitudinal/`. So X54 S-l2 and S-l3 read the same numbers before
  and after it, and need this row only for the declared base commit;
- every registered study. No clustered study declares an ATT or ATC with labels other than 0 to K-1,
  and none that names a regime reference on a clustered point fit could have run. The
  implementation checks this by running each study's fit builders' tests with the code fallback gone,
  which raises instead of drifting. No study reruns, and `recorded-before.md` gets no row.

## 4. Code

| file | change |
| --- | --- |
| `src/cleverly/data/causal_data.py:1548` | add `CausalData.arm_code(label) -> float`, the inverse of `arm_label`: the position of the level equal to `label`, with the numeric equality of `_code_for`. Raises `DataError` naming the levels. Refuses vector and continuous treatments as `arm_label` does |
| `src/cleverly/interventions/base.py:160-179` | `_code_for` delegates to it, so the two cannot diverge. Same message |
| `src/cleverly/estimators/tmle.py:7852-7862` | `_reference_arm` returns `data.arm_code(self.reference)`, keeping its own message ("reference=... is not a level of ...") |
| `src/cleverly/estimators/tmle.py:9500`, `:11408-11432` | `_conditional_centring(data, estimates, reference)` takes the code resolved at `:9059`. It returns `{}` before reading anything when no name has stem `att` or `atc` |
| `src/cleverly/validation/refute.py:2535-2566` | `_resolve_arm_code` calls `data.arm_code` and keeps its `CapabilityError`. Parameter keys always hold labels (`study.py:9400-9425`). The implementer checks the callers at `:3419`, `:3474`, `:3747`, `:3760` and `_reassignment.py:1203` for one that passes a code, and fixes the caller |

X238 (`claude/project-thread-kjbr9u`) adds a `reads=` argument on the line after `:9500`. The two
edits are adjacent, not in conflict in meaning. Whoever merges second keeps both.

## 5. Tests

New module `tests/unit/test_arm_label_invariance.py`, small in-sample fits with logistic learners.
Clusters are unequal in their treated share, so the ATT, ATC and row masses give different
standard errors.

1. **Invariance.** Encodings 0/1, 10/20, 1/2, -1/0, "0"/"1", "no"/"yes" with the same rows, folds, weights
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
   fail test 1 or 3.
6. **Direction.** On -1/0 with reference 0 the ATE is minus the ATE with reference -1, and its key reads
   `value=-1, reference=0`. Also ATT, RR and PAR, without clusters.
7. **Named regime reference** on a clustered fit equals the default-reference fit when it names the
   first regime, and its negative for the second.
8. **Refusals.** `TMLE(reference=1)` on 10/20 and on "no"/"yes" raises `DataError`.
9. **`arm_code`**: round trip with `arm_label` over every encoding. `_resolve_arm_code` maps -1/0 to 0 and 1.
10. **Cross-fitted**: stacked and fold-evaluated reports on 10/20 equal 0/1 for the ATT and ATC, with fixed folds.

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
notes of the next version get two entries, F2 first, saying which fits to rerun. If 0.2.12 is not
tagged when the PR opens, the entries go in its notes. `python -m tests.docs_impact` lists the rest.

## 9. Order

F2 and `arm_code`, then F1, then tests, one PR. It depends on no row. After the merge, tell X54 part (l).

## 10. Open questions

None.
