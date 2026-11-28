# X54 (j) and (k) plan review, rev 2

**Verdict: amend then implement.** The F1 fix holds where it matters most. The arm-mean laws power
clause 1 for both arms at every count probed, and the law change is legitimate design. Two gaps
remain in 5.2. Gating "controls" on the arm-mean laws only also drops clause 2 on the ATE laws. A
1,000-draw probe also shows that the arm-mean positives sit at or below G1's threshold at the
default, so the anchor-red route and the primary's sizing will decide S-k. The plan does not yet
size either.

Counts: 0 blocker, 2 major, 4 minor, 2 nit.

Reviewer: plan-review subagent, 2026-11-28, code at `415fca9` plus the uncommitted working tree
(N2). Narrow repeat review of rev 2 section 10 and the sections it touched. Scratch kept for
findings 1 and 2: `/tmp/claude-0/x54-review2/armprobe.py`, `armprobe` outputs
`/tmp/claude-0/x54-review2/equal10_arms.txt`, `unequal_arms.txt`, `big-equal.txt`,
`big-unequal.txt`.

## Rev-1 findings

| rev-1 finding | fix holds? | note |
| --- | --- | --- |
| F1 (blocker) `ey0` control unpowered | yes for clause 1; see finding 1 for clause 2 | probe below: each arm's paired ratio 0.51 to 0.58 on both arm-mean laws, J4 to J30 |
| F2 (major) no anchor counterpart | yes | minor m1 on the one LTMLE counterpart that does exist |
| F3 (major) hard cell, primary/property disagreement | partly | pass probabilities and the S-a primary reading are declared. The new primary is not expected to pass (finding 2) |
| F4 (major) fixed-bounds arm ungated | yes | minor m3 on "every bound" and the 5.4 transfer consequence |
| F5 (major) package sites | yes | nit N2 on naming against the working tree |
| m1 binding shares, bias resolution | yes | |
| m2 `declared_route` variant | yes | the per-law verdict composition is also needed (m2 below) |
| m3 rule 2 | yes | |
| m4 re-resolved bounds | yes | |
| m5 sites | yes | |
| m6 guard test | yes | |
| m7 sweep kind | yes | |
| m8 transfer check | yes | m3 below on its consequence |
| N1 | **no** | 1.1 (line 46-47) still reads "472, 104, 11,393". Committed values are 131.4 and 11,377 (N1 below) |
| N2 | yes | 318-350 at line 97 |

## The arm-mean laws (5.2): checks with no finding

- **Legitimate design, not gaming.** The probe rule is declared before the pilot. It reads only the
  control's paired IID-to-cluster ratio and never the positive's coverage. It moves $|c|$ in one
  direction only, toward stronger cluster dependence, and that makes the positive harder. Neither
  law is more extreme than a registered one: `equal10_arms` gives the arms coefficients -4 and +4,
  while registered `equal10` gives arm 1 a coefficient of 8.6
  (`clustered_few_cluster_properties.py:129-130`). Propensity and identification are unchanged
  (`informative_propensity` does not read `w3`). The truth integral already takes the coefficient
  (`size_means` scale $\sqrt{0.34 + (c + k a)^2}$, working tree `clustered_unequal_laws.py`).
- **Positives on all four laws.** Sound. A floor must hold where an arm's dependence is weak too.
- **Starting points.** Both are plausible, and no probe iteration is needed. In-sample known TMLE,
  150 draws at J4 to J20 and 1,000 at J10 to J30 (fresh streams, the study's
  `plugin_std_error`, `reference_df` and `influence_variance`):

```
$ PYTHONPATH=. .venv/bin/python /tmp/claude-0/x54-review2/armprobe.py <law> 1000 10,20,30
law            J   ey0 ratio / t-cov   ey1 ratio / t-cov   ate ratio / t-cov
equal10_arms   10  0.534 / 0.930       0.534 / 0.925       0.402 / 0.946
equal10_arms   20  0.536 / 0.948       0.535 / 0.938       0.406 / 0.948
equal10_arms   30  0.534 / 0.935       0.533 / 0.933       0.406 / 0.936
unequal_arms   10  0.534 / 0.919       0.525 / 0.903       0.730 / 0.928
unequal_arms   20  0.523 / 0.925       0.521 / 0.919       0.724 / 0.930
unequal_arms   30  0.522 / 0.926       0.512 / 0.927       0.713 / 0.938
equal10        10  0.910 / 0.921       0.476 / 0.925       0.726 / 0.926
unequal_inf.   10  0.767 / 0.936       0.630 / 0.910       0.595 / 0.942
unequal_inf.   20  0.754 / 0.929       0.622 / 0.942       0.590 / 0.946
(150 draws, J4/J6: arm ratios 0.52-0.58 on both arm-mean laws)
```

  Calibration: the probe reads the ATE of in-sample known `equal10` J10 at 0.926 (1,000 draws, se
  0.008). S-a's committed cell reads 0.934 at 6,000 (`properties.csv`). The ratio is flat in J,
  so the J6/J10 probe of 5.2 stands for the whole ladder. On `equal10` the `ey0` ratio stays at
  0.89 to 0.91 to J30, which confirms rev-1 F1 at larger J.

## New findings

### 1 (major): "controls gated on the arm-mean laws only" drops clause 2 on the ATE laws

Evidence. Clause 2 (the positive's shown-only SE-ratio upper end at most 1.20) lives in the
control row. `CONTROL_READING`'s comment says the control "turns red jointly with its positive
because the positive's shown-only SE-ratio upper end exceeds 1.20 (clause 2)"
(`tests/studies/few_cluster_floor.py:1200-1204`), and `control_pass_probability` covers "both
control clauses" (1961-1982). `declared_route` takes the cell verdict as
`positive["passed"] and control["passed"]` (1807-1810). 5.2 reports the control rows on the two ATE
laws as `control unpowered by law`, so both clauses go ungated there, not just clause 1. Clause 2
does not need cluster dependence, so it is powered on every law. It is the clause that keeps an
over-wide interval from passing G1 for the wrong reason, and it caught the d5 tail on
`unequal_informative` that started part (j). The common section says "No threshold, margin or
rule moves". As written, 5.2 moves the rule on half the laws.

Remediation. In 5.2 and 5.5, gate clause 2 on every law and clause 1 on the arm-mean laws only.
`control unpowered by law` reads a clause-1-only failure on an ATE law, with its computed clause-1
power. Do one of two things: split the control row into its two clauses, or compute the ATE-law
verdict as positive and clause 2. Then test it with a constructed summary and two mutations. One
mutation gates clause 1 on an ATE law and must turn a count red. The other drops clause 2 there
and must let an SE-ratio-1.3 cell pass. Fold this into m2's code change.

### 2 (major): on the declared laws the arm-mean positives sit at G1's threshold at the default, so the anchor-red route, the ladder top and the primary decide S-k, and none is sized

Evidence. The 1,000-draw probe above runs on the *easiest* configuration (in-sample, known
mechanism). It reads t-coverage of 0.903 (`unequal_arms` `ey1`), 0.910 (`unequal_informative`
`ey1`), 0.919 and 0.921 at J10. `unequal_arms` reads 0.919 to 0.927 at J20 and J30. S-a's in-sample
`LTMLE` `ey_regimen[never]` read 0.914 at J10 (`summary.csv`). The SE/SD ratio is 0.89 to 0.95 at
J10, so the cluster SE runs small for an arm mean. G1's plug-in pass probability
(`few_cluster_floor.g1_pass_probability`) is 0.80 at 0.913 and 0.998 at 0.92 for R = 6,000. It is
0.30 at 0.92 and 0.63 at 0.927 for R = 1,000. Three consequences follow:

- An arm-mean red at the anchor 10 is likely for in-sample TMLE, and more likely for the estimated,
  stacked and d5 configurations. 5.2 then sets $F_m$ above the default from the counts 15 and 20
  alone. If 20 is also red (for example `unequal_arms` `ey1` at 0.919, or an estimated
  configuration below it), the arm mean is "labelled below 40". Nothing measures 21 to 39, and an
  arm mean at 40 or more is shown unlabelled. The 40 is `FEW_CLUSTER_THRESHOLD`
  (`_inference_status.py:113`), which the plan does not say.
- The primary "expected to pass" (in-sample known `ey1`, J10, `equal10_arms`) reads 0.925 here.
  Its G1 pass probability at 1,000 draws is about 0.4 to 0.6, against the required 0.90. 5.2 gives
  no rule for the case where no J10 cell reaches 0.90.
- 9.3's "one floor no longer locks a family at the default" and 5.2's last floor sentence predict
  the opposite of what the probe reads. The likelier outcome is an arm-mean floor above the
  default. That is a legitimate result and ships through 5.4's row, but the plan should expect it
  and size for it.

Remediation. (a) Add 30 and 39 to the point ladders, as S-j has. At least do so for the in-sample,
stacked and fold-evaluated families, which are cheap. If DR-TMLE is left at 20 for budget, say so.
Then an above-default $F_m$ is a measured count, and "labelled below 40" happens only after a red
at 39. Name `FEW_CLUSTER_THRESHOLD` as the reason for 40. (b) Declare the primary's fallback before
the pilot. The primary is the smallest count, from J10 upward on the same cell, at which the
pilot's predictive G1 pass probability at 1,000 draws reaches 0.90. Alternatively, declare it at
J20. (c) In the design test, compute and record the predicted $F_m$ per family and the probability
of an anchor red per family from the pilot. In 9.3 and 5.2, state that an above-default arm-mean
floor is the expected outcome on these laws. Re-project the budget for (a).

### m1 (minor): the one committed arm-mean counterpart has two readings under `redeclaration=False`

5.2 says an arm-mean red at or above the default "is never read as chance". `declared_route` still
holds a red as `finite-sample (plug-in sizing)` when it has a no-defect diagnosis and agrees with
its committed counterpart (`few_cluster_floor.py:1795-1800, 1836-1840`). The in-sample `LTMLE`
`unequal_informative` J20 arm-mean cell has such a counterpart (`clustered-few-cluster-tmle`'s
primary, as 5.2 notes). Say which reading wins for that cell. The consistent answer with 5.2 is
"never chance" (pass `counterparts={}` for S-k), and the constructed-summary test should cover it.

### m2 (minor): the per-law verdict composition is a code change 3.2 does not name

`declared_route` and `count_passes` (`few_cluster_floor.py:620-641`) need every configuration on
every law with positive *and* control. S-k needs positives on four laws and clause 1 on two
(finding 1). 3.2 names only the `redeclaration=False` mode. Name the second keyword, or the
per-law verdict function, and test it as in finding 1.

### m3 (minor): F4's "holds for every bound" extrapolates from one bound, and 5.4's transfer consequence needs an unlisted package change

1.2 item 4 lets the lowered stacked floor "hold for every bound" when the arm at `(0.01, 0.99)`
passes. Only `(0.01, 0.99)` is measured. A narrower user bound adds truncation bias that the arm
does not see, and the `1e-9` behaviour below 10 is known only from the pilot. Scope the claim to
the measured bound, plus wider ones on the pilot's `1e-9` coverage. Narrower bounds keep 10, or
the docs say the claim is unmeasured there.

Separately, the 5.4 transfer-check row ("`CLUSTER_INTERVAL_FLOORS` entry returns to the default for
estimated mechanisms") needs a family floor keyed by mechanism for the in-sample and
fold-evaluated families. 3.1 lists that only for stacked (`point_floor_family` and the bound
specification). Add it to 3.1 as conditional work, or make the consequence "the family's entry
returns to the default".

### m4 (minor): N1 is not corrected

`plan.md:46-47` still reads "472, 104, 11,393, 1.31, 1.22, 5.42, 1.16". The committed values are
472.6, 131.4, 11,377, 1.31, 1.22, 5.42, 1.16 (rev-1 review, "Commands behind the numbers").

### N1 (nit): 5.5's S-a primary reading names 20

`red_cells.py:632-636` holds the row as "below the arm-mean floor of 20". If in-sample `LTMLE`'s
$F_m$ lands between 11 and 19, the reading still stands but its text must name $F_m$. Say "the
reading stands, with the floor's value updated".

### N2 (nit): the plan's map shape differs from the code being written

The checkout holds uncommitted package edits (`git diff --stat`: `_inference_status.py`,
`_support.py`, `tmle.py`, `cluster.py`, `longitudinal/estimator.py`, `clustered_unequal_laws.py`).
They define `ARM_MEAN_INTERVAL_FLOORS: Mapping[str, int]` and
`estimand_interval_floor(family, *, arm_mean, longitudinal)`. Plan 1.2 item 3 and 3.1 name
`ESTIMAND_INTERVAL_FLOORS: Mapping[str, Mapping[str, int]]` and
`estimand_interval_floor(family, estimand, *, longitudinal)`. Given one floor per family, the flat
map is right. Align the plan text, including 5.4 and 4. Step 8.2 places this work after the
review, so record that it began early.
