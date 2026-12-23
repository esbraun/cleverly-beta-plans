**Verdict: amend then implement.**

# X238 plan review 2 (rev 2)

Read at plans `41351016e92a236b43cb84f77071818b74a6f438`, cleverly-tmle `4940e26b`, 2026-12-22.

| blocker | major | minor | nit |
| --- | --- | --- | --- |
| 0 | 4 | 5 | 0 |

Twelve of review 1's 16 findings are resolved and four partly. Both blockers are down to a repair of
one sentence (finding 4 below) and one added clause (finding 3). No finding asks for a new plan.

## Review 1's findings

| finding | state | reason |
| --- | --- | --- |
| 1 note reassures | partly | "of the clusters" and "not a safe limit" are in. The quoted coverage is not the lowest measured: finding 4 |
| 2 red reading | partly | cause, named cells and suspects are right. The three tests pass under a wrong standard error: finding 3 |
| 3 combinations | partly | the `_combine` change is right. The `combine_support` change as located makes the result experimental: finding 2 |
| 4 `J` | partly | the definition is right. The place it is computed and stored gives another number: finding 1 |
| 5 repr | resolved for the binary case | the supported binary repr is 85 characters. Other pairs lose the interval: finding 5 |
| 6 no gate | resolved | table matches appendix A. The precedent and the size gate are answered |
| 7 ledger | resolved | `ROW_STUDY`, `DISPOSITIONS` and the owner sets are named. One gap: finding 9 |
| 8 prediction | resolved | all stacked cells have pilots and both probabilities are given. One label is wrong: finding 6 |
| 9 band | resolved | gated on nine cells, miss at most .043 |
| 10 `score_assessment` | resolved | `_score_support` is at `effect_curves.py:1278-1292`. The other records built outside `support_for` (mediation, continuous-time survival, adaptive TMLE) take no clusters |
| 11 13 clusters, distinct checks | resolved | |
| 12 to 16 | resolved | `BOUNDS_ASSUMPTION` is silent at `estimators/tmle.py:852`, as stated |

## Findings

**1. major: `sampled_clusters` cannot be right where the plan computes and stores it.** Section 3 puts it
in `_effective_on` and stores it "where `effective_clusters` is". For point fits that value comes
from `fit_effective_clusters` (`estimators/base.py:2273`, called at `estimators/tmle.py:9534`). It reads every
treatment arm for every estimate, and takes the minimum over the whole fit and every stratum. The
value stored there on two fits (`effective_clusters`, same path):

| fit | estimate | stored | `J` of section 2 |
| --- | --- | --- | --- |
| strata of 10 and 30 clusters | `ate[V=1]`, `ey1[V=1]` | 10 | 30 |
| same | `ate`, `ey1`, `ey0` | 10 | 40 |
| 8 clusters treated, 32 control, whole | `ey0` | 8 | 32 |

So section 4's test "10 and 30, each on its own estimate" fails on this design, and `ey0` would print
"8 sampled clusters in the smaller treatment group" for an arm with 32. No listed test sees the
arm-mean error, because 26 clusters split 13 and 13 give both arms the same count.
The longitudinal path is right for static regimens: `_follow_arms` is per estimate
(`longitudinal/estimator.py:5445`). "Treatment group" is the wrong word there.
*Fix.* Count it separately from the Kish record: a helper on `(cluster, weights, rows, arms)`, called per
estimate with the stratum rows of `ClusterReference._rows(name)` and the arms that estimate reads
(one for `ey1` or `ey0`, two for a pairwise contrast, all for a natural-course or working-model
estimate, none for a continuous treatment). Test unequal arms (8 and 32), a three-arm pair, and the
pooled estimate of a stratified fit. For a longitudinal fit say "clusters that follow the regimen".

**2. major: restoring the text at `_support.py:380-387` makes supported derived intervals
experimental.** The plan restores the text there, where `UNDECLARED_BOUNDS` is restored by
`reasons.append`. Any entry in `reasons` returns `Support("experimental", ...)`. On main a derived interval of a
point-only parent is supported on `T12` and `T-case-control.design-ii`. With the cluster text added
the same way, `T12` reads `experimental | CLUSTER TEXT.` That is review 1's finding 3 in another
place, and it breaks "never a reason for the experimental label". Section 4 asserts only that such an interval
"carries" the text, and "No relabelling" compares registered keys, so both tests pass on the wrong label.
*Fix.* State that the text joins the returned record's reason, before the rate sentence, and never enters
`reasons`. Assert the label, row, evidence and limits of the derived record against main on every
clustered row with a derived kind.

**3. major: the declared red reading holds when the standard error is wrong.** Its three parts were
applied to the simulation of review 1's appendix A (10,000 draws a cell), with every standard error
multiplied by .9:

| design | rare `ate` | fewer / other draws | common, constant | SE ratio, rare | reading |
| --- | --- | --- | --- | --- | --- |
| 26 equal, correct SE | .907 | .831 / .989 | pass, pass | .990 | holds |
| 26 equal, SE x .9 | .884 | .800 / .975 | pass, pass | .891 | **holds** |
| 52 unequal, correct SE | .894 | .824 / .993 | pass, pass | 1.006 | holds |
| 52 unequal, SE x .9 | .863 | .780 / .979 | pass, pass | .905 | **holds** |

The split by responsive count appears in every rare design, so part one shows the declared cause is
present, not that it is the whole cause. The bias clause does not see the SE. The control clause caps
the SE ratio from above only. The .90 floor lets the common and constant cells absorb a 10% error. A defect
would then be registered as an owned limit. `guide/studies.md` "Red cells" calls an SE ratio wholly below 1 a
defect suspect.
*Fix.* Add a fourth part: the upper end of the cell's 99% SE-ratio interval is at least 1. The pilots
read 1.03 to 1.06 on the cells that can be red, with an SD of .0075 at 10,000 draws, so it costs
nothing when the method is right. It fails in both SE x .9 rows. Also require the coverage to lie in the
pilots' 99% predictive interval, so that a red far deeper than predicted is a suspect. Put
the SE x .9 case in the design test as the mutation.

**4. major: "covered as little as {X}%" is not the lowest coverage.** `{X}` is the lowest `ate` coverage of
a supported rare cell, but the study measures `ey1` in the same cells and it is lower in every rare
row of the plan's table: .866 against .886 at 26 unequal stacked, .880 against .901 in sample. The note
prints on `ey1` too. The sentence would be false when the study is committed, on the reassuring
side, which was the point of review 1's first blocker. It also gives no cluster count, so a fit with
2,000 clusters is told of a number measured at 26.
*Fix.* Take the lowest over `ate` and `ey1` and name its design: "with 26 clusters of unequal size".
The test reads value, estimate and design from the artifact.

**5. minor: the short marks save the interval only for binary fits.** With
`95% CI [-0.053, 0.076]` and "clusters: see note", `short_repr` gives:

| marks | name | length | interval |
| --- | --- | --- | --- |
| binary only | `ate` | 85 | kept |
| experimental, binary only | `ate` | 99 | kept |
| experimental, binary only | `ate[V=0]` | cut | lost |
| experimental, rare costs possible | `ate` | cut | lost |

The last is the default unbounded continuous fit, always experimental. Main keeps its interval
today. *Fix.* Shorten the cluster mark ("see notes") or merge the marks when two apply. Test the
continuous and experimental cases.

**6. minor: the `ate` cell at 26 unequal clusters is red, not "not predictable".** Its .901 averages .878
and .924, which differ by 3.4 SD (stacked `ate`: 3.3), so the beta predictive draw, which assumes
one coverage, is too confident on 2,000 draws. Pilot 1 ran the same law (.885) and is left out without a reason. A
fresh run of the pilot's own job (6,000 draws, seeds from 10,000,000) covers .892 (99% .881 to .902),
and `ey1` .868 (.857 to .879). The three pilots and the fresh run pool to .893, with a pass chance
below .001. Adding pilot 1 alone gives .03. This is EFA-055's own cell. The reading is the same either way, so only the
declared prediction is wrong. *Fix.* Pool every pilot of the same law, commit a run of at least 4,000 draws for
the 26-cluster unequal cells, and declare `ate` red.

**7. minor: the label switch is not local, and its limit does not match its definition.**

- `{X}` needs a supported rare cell. Every study cell has a mean of 42 rows, so under the gate all in-sample cells
  read experimental, and `{X}` comes from the stacked cells or from none. "The note stays as it is"
  is false, and so are the "supported with a stated limit" entries and the supported counts in
  `composition.csv`.
- 18 is the largest *cluster* the licensing cells drew. The option holds the *mean* rows per cluster, whose
  licensing value is about 10 (sizes 10, or uniform on 2 to 18; the largest mean in 4,000 simulated samples
  of 10 clusters is 15.3). The recomputing test would not give 18.
- "On the in-sample rows" leaves out `T11.stacked`, which has the same licensing sizes and the lowest coverage.

*Fix.* Define the limit on one quantity, include `T11.stacked`, and list what changes: note, ledger, limits,
and tests that pin labels above the limit. Take `{X}` over every issued interval, not the supported ones.

**8. minor: the pass-probability script does not cover what the text says it covers.** `predict.py` sums the
cells that are not rare (.0435). The text says "every gated positive and control". The green rare cells
add .010, so ".06" holds, but the script does not print it. It does not check the bias clause or the paired
IID ratio either. Both are far from their limits (largest bias .08 SD, largest ratio .51).
*Fix.* Make the design test sum every cell declared green and compute both clauses.

**9. minor: the 104 unequal cells have no row for the ledger.** They match no support row
(`supp 0.0`, row `None` in both pilots). `ey1` there is "not predictable", with an 8% chance of red. A
`Disposition` needs a row that lists the study (`tests/unit/test_support_dispositions.py:440`) and
prints the limit. "Supported with a stated limit" is false for an experimental cell. That test also reads
`ROW_STUDY` as one study, so it must change. *Fix.* Exclude the cells without a row from the disposition
rule by a named reason, keep them in the owner ledger, and add the test file to section 3.

## Checks that pass

- **`_combine`.** Stripping the text before the comparison restores one record, and the longer
  reason is the interval's. It cannot merge clustered with unclustered records: they come from
  different rows, and the comparison still needs the same row, evidence and limits. No finding.
- **`J` under row randomization.** For small clusters `J` counts those with a treated row, so `(1-p)^J` is
  close to the chance that no responsive cluster shows in that arm. No finding.
- **Section 2 against the evidence.** The gate table, 47%, 62%, 4%, the size readings and every `p*` match
  review 1 and the pilots. The split pilot's ranges (.77 to .86, .98 to 1.00) match its output. No finding.
- **`predict.py`.** It reproduces the plan's table and .043. The SE-ratio SD of .75/sqrt(R) holds on
  the skewed designs: .70 at 104 equal rare, .78 at 104 equal constant, .75 at 26 unequal rare.
- **Study size.** 24 draw cells, 72 positives, 270,000 fits, 9,078 and 18,110 hits: correct.
- **Tests.** Apart from findings 1 to 3, each new component has a witness or a mutation that can fail.

## Appendix: commands

- `.venv/bin/python rows/X238/pilot/predict.py`: `sum of misses over non-rare cells .0435`, largest
  `.043 eq104const ey0`, 26 unequal `ate` `.172`.
- Finding 1: in-sample binary `TMLE`, 40 clusters of 30 rows, `estimates[name].effective_clusters`, with
  `strata="V"` (10 and 30 clusters), and with the first 8 clusters treated.
- Finding 2: `combine_support` with `if kind != "point" and row.key.dependence in ("clustered", "t"): reasons.append(T)`
  placed after the `UNDECLARED_BOUNDS` block, on a point-only `T12` record with `kind="derived"`.
- Finding 3: appendix A of review 1 with seed 238 and 10,000 draws, `cov = |e| <= crit * .9 * se`. The floor is the
  exact 99% lower end at .90. Part one is disjoint exact 99% intervals split at `J * .1`, and .95 on the other
  draws. At .85 the common cells turn red at 26 and 52 clusters.
- Finding 6: `extend_pilot.job` on `un26rare` alone, replicates 10,000,000 to 10,005,999, 45 s.

## Remediation (rev 3, 2026-12-22)

All nine findings are adopted. None is rejected.

| finding | section changed | what changed |
| --- | --- | --- |
| 1 | 3, 4 | a separate helper, called per estimate with its own stratum rows and arms. Tests on 8 and 32 whole clusters, a three-arm pair and a pooled stratified estimate |
| 2 | 3, 4 | the text joins the record's `reason` and never the `reasons` list. The derived record is compared with main |
| 3 | 5 | an SE-ratio clause and the pilots' predictive interval join the reading, with the SE x .9 mutation in the design test |
| 4 | 3 | `{X}` is the lowest over `ate` and `ey1`, over issued intervals, with its design named |
| 5 | 3, 4 | shorter marks, dropped before the interval is, with the continuous, experimental and stratum cases tested |
| 6 | 0, 5 | every pilot of the law is pooled, a 6,000-draw run is committed, and `ate` at 26 unequal clusters is declared red |
| 7 | 3 | the switch reads the largest cluster, includes `T11.stacked`, and lists what else changes |
| 8 | 5 | the script sums every cell declared green (.055). The design test computes the bias and IID clauses |
| 9 | 3 | cells without a row are exempt from dispositions by name, and the test file is listed |
