**Verdict: amend then implement.**

Plan rev 1 read at plans commit `9b390681`; code at cleverly-tmle `bd9cb302`.
Counts: 2 blockers, 4 majors, 4 minors, 0 nits.

Both defects are real and both fixes are right in design. The amendments add one missed reader of
labels, replace a check that cannot fail, and correct four statements. No study reruns.

## Verified claims

| plan claim | result |
| --- | --- |
| F1: `_conditional_centring` compares `float(label)` with arm codes (`tmle.py:11420-11424`) | confirmed. `replay.py`: ATT SE .015344 on 0/1, .015293 on 10/20; ATC .015225 against .015244; `ValueError ... 'no'` on text, ATE included |
| F2: `label == reference or code == reference` in one walk (`tmle.py:7855-7857`) | confirmed. `replay.py`, upper arm as reference: ATE -.099622 on 0/1, +.099622 on -1/0. Three arms -1/0/1 and 0/.5/1 as tabled |
| `_resolve_arm_code` has the same rule (`refute.py:2559-2562`) | confirmed by reading |
| the resolved code is in scope at `:9500` | confirmed. Assigned once, at `:9059`, and not reassigned before `:9500` |
| `CausalStudy` already refuses a code (`study.py:6911-6922`) | confirmed |
| parameter keys hold labels (`study.py:9400-9427`) | confirmed; also `sensitivity/_parameters.py:303-320` and `atmle_result.py:1200` |
| `centring_of` is filled in one place | confirmed. `ClusterReference(` is built at `tmle.py:9494`, `iptw.py:1820`, `effect_curves.py:2220`, `longitudinal/estimator.py:5626`; only the first passes it |
| no longitudinal number can move | confirmed. The builder at `longitudinal/estimator.py:5617-5630` passes only `arms_of`, no longitudinal module calls `_reference_arm`, `_resolve_arm_code` or `_conditional_centring`, and the plan edits no file there. If `_code_for` keeps its behaviour, its delegation moves nothing |
| no registered study moves or is newly refused | conclusion confirmed by static scan, not by the plan's check (finding 2). See below |
| label types | `_code_for` resolves bool, int, float, numpy scalar, datetime, `datetime64`, `Timestamp`, categorical and tuple labels as today; it differs from `_reference_arm` only where a code was given for a text or date label, which is the intended refusal |

**Studies.** An AST scan of every `reference=` keyword in `tests/studies` that reaches a point
estimator or estimand gives these labels: `"high"` (multi-arm and MAR laws), `"0"` (per-arm OAT laws,
text labels "0", "1", "2"), `0.0` on arms 0/1/2 (`canonical_ctmle_derivative.py:278`), `0.0` on 0/1
(`targeting_curves.py:953`), `0` on 0/1 (`_atmle_laws.py:951`). Each is a label whose number is its
code or is text. None is on a clustered ATT or ATC. The modules that report a clustered ATT or ATC
(`few_cluster_*`, `clustered_unequal_*`, `cluster_mass_concentration`, `band_t_reference`,
`default_bands`) pass no estimator `reference=`.

**Callers.** Notebooks and docs pass `0`, `1` or a text label, on matching columns. I recorded every
resolution in six test modules, comparing the old rule with the label-only rule: 981 passed, 519
resolutions, 0 differences (`test_influence_gateaux_multi_collaborative`, `test_support_rows`,
`test_sensitivity_multi_arm`, `test_multi_arm`, `test_plotting_targeting`,
`test_generated_outcome_refutation`). The rest of the suite was not run.

**Other readers: no finding.** Effect modification (`effect_modification.py:841-846`), mediation
(`mediation.py:1076-1087`), A-TMLE (`atmle_result.py:1183`), MNAR tilt (`missingness.py:938-945`),
simulated confounding (`_simulated_confounding_request.py:1903`), `_level_code`
(`_parameters.py:225-234`) and survival (`survival/engine.py:984`) match on labels only. Longitudinal
regimens use their own names. One reader is wrong: finding 1.

## Findings

### 1. Blocker: the result summary reads a label as an arm code, and the plan misses it

`_fill` (`estimators/_point_summary.py:217-230`) passes `key.value` and `key.reference`, which are
labels, to `_arm_text` (`:203-209`), which calls `data.arm_label(float(code))`. When a label is also a
code, the summary names the wrong arm. Unclustered `ATE(reference=<lower label>)` fits, with
`_fill("{v} vs {r}", result, key)`:

| labels | key | summary text |
| --- | --- | --- |
| 0, 1 | 1 vs 0 | 1 vs 0 |
| 1, 2 | 2.0 vs 1.0 | **2.0 vs 2.0** |
| -1, 0 | 0.0 vs -1.0 | **-1.0 vs -1.0** |
| 10, 20 | 20.0 vs 10.0 | 20.0 vs 10.0 (only through the exception fallback) |
| no, yes | yes vs no | yes vs no |

`result.summary()` prints this in its Question line: on -1/0 it opens "average effect of a on y (-1.0
compared with", for a fit whose key is 0.0 vs -1.0. The same templates serve the ATT, ATC, RR, OR and
arm means (`_summary/vocabulary.py:314-363`). So scope item 1, "used by every reader of an arm label in
the point engine", is false, and after the fix a -1/0 user still reads the wrong contrast.

**Fix.** Add `_point_summary.py` to section 4. Print a key's `value` and `reference` as they are, and
call `arm_label` only for the two code sources (`_UNKEYED_ARM`, `config.reference_arm`). Add a
test over 1/2, -1/0 and -1/0/1 that the Question and row meanings name `key.value` and `key.reference`,
with today's `_arm_text` as its mutation control. Add it to the release note.

### 2. Blocker: the check that no study moves cannot detect a moved study

Section 3 says the implementation runs the studies' tests "with the code fallback gone, which raises
instead of drifting". It raises only when a caller passes a code that is no label. Neither defect does
that. A clustered ATT on 10/20 with `reference=10` changes its standard error silently, and a -1/0 fit
with `reference=0` changes contrast silently. The check passes in both cases, so it is no evidence for
"every registered study is unchanged". That statement is true today by the scan above.

**Fix.** Replace it with a comparison: record, for each study fit builder, (`reference`,
`treatment_levels`, old code, new code, clustered, reports ATT or ATC), and require old code = new code
and, for a clustered ATT or ATC, `float(reference)` = code. Include one planted 10/20 and one -1/0 case
that must be flagged. Or cite the static scan as the evidence and drop the run.

### 3. Major: "does not change: IPTW" is false for F2

`AdaptiveIPTW` subclasses `TMLE` and calls `_reference_arm` (`iptw.py:1726`, `:1885`). On labels -1/0
with `reference=0`, `_reference_arm` gives label -1.0 for `AdaptiveIPTW`, `DRTMLE` and `CTMLE`. The Riesz
engine calls it too (`riesz/engine.py:747`, `riesz/persistence.py:313`). The statement holds only for F1.

**Fix.** Scope the sentence to F1. Name all five engines under F2, in section 3 and in the release
note, because that note tells users which fits to rerun. Extend test 6 to `AdaptiveIPTW`, `DRTMLE` and
`CTMLE`.

### 4. Major: a categorical vector treatment is still not invariant, and the plan is silent

An all-categorical vector is arm-coded: its levels are tuples and `arm_label` accepts it.
`_conditional_centring` returns `{}` for it (`tmle.py:11418`), and `treatment_arms` returns no arms
(`estimators/base.py:2267`). The same rows, clusters and reference, spelled as codes 0-3 or as pairs:

| estimate | scalar SE (K) | tuple SE (K) |
| --- | --- | --- |
| ATT, second arm against first | .023371 (47.08) | .023392 (80.0) |
| ATC, second arm against first | .023486 (47.08) | .023447 (80.0) |

Point estimates agree. This is label dependence in the function the plan rewrites, against the row
title and section 2 ("cannot depend on spelling"). Separately, "refuses vector ... treatments as
`arm_label` does" is ambiguous: `arm_label` refuses only a vector with a dose. Read literally,
`arm_code` would break `ATT(reference=(0, 0))`, which works today.

**Fix.** Say that `arm_code` uses `_refuse_vector` and accepts tuple levels, and add a tuple encoding to
test 9. Then either test on `data.has_arms` in both functions and add tuples to test 1, or state the
exclusion in section 1 and open a row for it. The first moves clustered vector numbers, so section 3
must then say so.

### 5. Major: section 2 claims more than holds for strata and for more than two arms

The two-arm masses are right, also with weights and missing outcomes: on a clustered fit with 20% of
outcomes missing the ATT mask held all 714 treated rows and the ATC mask all 1,686 controls, which is the
share those curves divide by. A missing treatment is refused for both estimands. Two cases are not right:

- **Strata.** `parameter_stem("att[s=1]")` is `att`, so each stratum estimate gets the whole-fit mask.
  In a test fit, 429 of the 796 rows in the `att[s=1]` mask lie outside that stratum. SE with the
  whole-fit mask against the stratum's own: .027143 and .027322 (s = 0), .026103 and .026108 (s = 1).
- **More than two arms.** `_att` is $E[Y^a - Y^r \mid A = a]$ (`targets/builtin.py:1067`), so its curve is
  centred on arm $a$ alone, not on every non-reference arm. SE .027723 against .027568 for one contrast
  and .022254 against .022570 for the other.

Neither is label dependence, and the second is a declared convention. But section 2 presents the mass
as derived, and never mentions strata.

**Fix.** Limit section 2 to marginal two-arm estimates, call the other two existing conventions that X187
keeps, and open a follow-up row for them. Do not change them here.

### 6. Major: the new refusal has no release note, and its callers are left open

Section 8 plans two entries, F1 and F2. `reference=<arm code>` on text or 10/20 labels works today and
will raise, so users need a third entry.

Section 4 leaves the `_resolve_arm_code` callers to the implementer. They are known: `refute.py:3418`
(`1 if ey1 else 0`), `refute.py:3473` (`data.arm_codes[0]`) and `_reassignment.py:1202` pass codes when
`key.value` is `None`. Under the label-only rule these raise on 10/20 and pick the wrong arm on 1/2. Keys
from `CausalStudy` always carry a value, so the branches are not reached there.

**Fix.** Add the third entry. In those three places use the code directly, without the lookup, or
delete the branch, and add a test on labels 1/2 with `key.value=None` if a branch stays.

### 7. Minor: test 4 cannot separate two of its three masks on equal cluster sizes

With equal sizes the all-rows and empty masks give the same variance: SE .01903498 for both, .01916846
for the treated mask. With unequal sizes the three differ: .019243, .018924, .018808. The plan asks only
for an unequal treated share. **Fix:** require unequal cluster sizes as well.

### 8. Minor: no mutation control for F2

Test 5 restores `float(label)` and swaps the masks. **Fix:** add a third mutant that restores
`or code == reference`, and require tests 1 and 6 to fail on it.

### 9. Minor: section 3 omits fits that go from an error to a number

Clustered fits with text or date labels, or a named regime reference, raise today and will report.
**Fix:** add them to section 3 as newly available, so a dependent row does not read "unchanged" as covering
them.

### 10. Minor: the release-note file is already decided

`git ls-remote --tags origin` lists `v0.2.12`. **Fix:** put the entries in the next version's notes and
remove the condition. Name `docs/technical-reference/scope-and-refusals.md` (the new refusal) and
`inference.md:1081` (the centring mass) as pages to check, beside the `docs_impact` output.

## Checks run

The named-regime crash of F1 is confirmed by reading only (`float("never")` at `tmle.py:11423`): the
output of the other two probes was cut off and not read.

`probes/replay.py`, whose output I read in full, plus one-off scripts for findings 1, 3, 4, 5 and 7
(logistic learners, `cross_fit=False`, n = 2,400, seed 5). The scripts were deleted; each table gives the
labels and design needed to repeat it. An attempt to fit `AdaptiveIPTW` end to end was stopped after
about 3 minutes, so finding 3 rests on `_reference_arm` called on each estimator and on the call sites,
not on a completed IPTW fit. That run took the total check time over the 5-minute limit.

## Remediation (plan rev 2)

| finding | answer | section changed |
| --- | --- | --- |
| 1 | adopted, as F3 | 0, 1, 4, test 10 |
| 2 | adopted: the static scan is the evidence, the run is dropped | 3 |
| 3 | adopted | 1, 3, 8, test 6 |
| 4 | adopted: fixed here, as F4, in both functions | 0, 1, 3, 4, tests 1 and 9 |
| 5 | adopted. The follow-up is part B of this row, not a new row, because a defect stays in the row that finds it | 1, 2, 9 |
| 6 | adopted: release note entry, and the three branches use the code directly | 4, 8, test 11 |
| 7, 8, 9 | adopted | 5, 3 |
| 10 | adopted | 8 |
