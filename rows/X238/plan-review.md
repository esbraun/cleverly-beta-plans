**Verdict: amend then implement.**

# X238 plan review 1 (rev 1)

Read at plans `063c2b1b1ef6ce16f445a4671af8431913c9a64f`, cleverly-tmle `4940e26b`, 2026-12-22.

| blocker | major | minor | nit |
| --- | --- | --- | --- |
| 2 | 9 | 5 | 0 |

The finding, the estimand and the choice of a stated condition hold up. The two blockers are the
number the note prints, which reassures about types that still break the interval, and the red-cell
reading, whose declared cause the pilot contradicts. No finding asks for a new plan.

## Verified claims

| plan claim | verdict |
| --- | --- |
| Every file:line in sections 2, 3 and 9 | the named code is there. `_support.py:3774-3800` is the right place: before the rate sentence, which `_without_rate_sentence` strips as a suffix |
| Pilot 1 and pilot 2 numbers in sections 0 and 5 | match `pilot/main-pilot.txt` and `pilot/sizing.txt`. Three of pilot 1's ten cells are left out (finding 14) |
| `p* = 1 - .05^(1/J)`: 25.9, 10.9, 7.2, 4.9, 3.0, 1.5% | correct (recomputed: .1088 at 26, .0560 at 52) |
| Estimand `E[effect(B)]` with type independent of size | correct, truths `.6p`, `.1 + .6p`, `.1` are exact |
| No statistic can signal the failure on a draw with no responsive cluster | correct for those draws only (findings 2 and 6) |
| A gate that reads the cluster totals lowers coverage among supported fits | true at 26 clusters and at unequal sizes, false at 52 to 104 equal clusters (finding 6) |
| 24 draw cells, 72 positives, 240,000 fits, 60,000 stacked | correct |
| Passes at 9,078 hits of 10,000 | correct (exact 99% lower end .90010) |
| Misses outside the rare cells sum to below 1e-10 | true at the plug-in readings of the piloted cells. The four stacked common and constant draw cells have no pilot (finding 8) |
| IID control shows its failure and is powered | correct: paired ratio .26 to .50 on the declared control cells against .80, SE ratio at most 1.08 against 1.20 |
| No IID control on the constant type and `ey0` | correct: ratio .94 to 1.00 |
| The label, row, evidence and limits do not change | false for combined estimates (finding 3) |
| Linear-remainder check not applicable | correct. No finding |
| Nuisance standard | no finding: correctly specified logistic nuisances, no key or label reads a learner |

## Findings

### Blockers

**1. blocker: the note's number says a 10% type is safe where the interval covers .89.** The note
prints `p*` and stops. At 52 unequal clusters `p*` is 5.6%, so a reader with a 10% type concludes that
it is not at risk. Pilot 2 covers .891 (`ate`) and .888 (`ey1`) there, and .920 to .924 at 104, where
`p*` is 2.8%. Section 2 says "the text says that this is a statement about absence, not a coverage
guarantee", but neither text in section 3 says it. "1 in 20" beside a 95% interval invites that
reading. The note also says "10.9% of the population", which reads as patients. `p` is a share of
clusters, and the two differ when type depends on size.
*Fix.* Write "10.9% of the clusters in the population". Add to the note itself: "This is not a safe
limit. A more common kind can be drawn too few times, and the interval can still miss too often: in
simulations a kind making up 10% of clusters gave coverage of about 89% with 52 unequal clusters."
Quote the committed study, not the pilot. If that is too long, drop the number from the note and keep
`p*` in the docs beside the coverage table. Pin the sentence in a test.

**2. blocker: the declared red reading names a cause that the pilot contradicts, and it excuses reds
nobody predicted.** Section 5 says the cause of every rare red is "section 2's absence argument".

- At 52 unequal clusters absence is .006 of draws and misses are .109, so absence explains at most
  5.5% of the misses. In the approximation of appendix A it explains 47% at 26 unequal, 62% at 26
  equal, 4% at 52 unequal and none at 104. The rest comes from draws with one to four responsive
  clusters (coverage .18, .49, .77, .94 at 52 unequal). Section 2 and the plan's own last sentence
  before "Budget" say this, so the declaration contradicts the text beside it.
- "The same reading covers any other red coverage clause on a rare `ate` or `ey1` cell" covers cells
  predicted green (52 equal, 104 equal, 104 unequal). A red there would be a surprise, and
  `guide/studies.md` "Red cells" makes it a defect suspect. The clause lets the study excuse it.
- The same section allows a finite-sample red only with the upper end of coverage at or above .95. No
  predicted red can meet that at R = 10,000 (it needs 9,443 hits). So the authority is the
  predicted-shortfall rule under "Sizing", which needs a named cell, a diagnosis and an owner.

*Fix.* Declare the cause as "few or no responsive clusters are drawn, so the cluster totals are a
skewed two-point mixture and the normal or t approximation fails". Make it testable: publish coverage
by responsive count, and require that the shortfall sits at low counts and that the bias clause
passes. Delete the blanket sentence. List the cells by name, and read any other red as a defect suspect.

### Majors

**3. major: the change turns supported combinations experimental.** `_combine`
(`src/cleverly/_support.py:409-440`) treats a point-only and an interval record of one row as the same
record when their reasons differ only by the rate sentence. The plan adds the cluster text for
`kind != "point"` only, so they no longer match and the result reads "combines estimates of two
support rows". A prototype of section 3 on a copy of `src`, combining the two records of each clustered
row: 27 of 31 rows have both supported, 0 turn experimental on main, **27 of 27** turn experimental
with the change. `test_outcome_tail_grid.py::test_registered_arm_keys_keep_their_rows_and_point_support`
fails on it. The reverse gap is at `_support.py:380-387`: `combine_support([point], kind="derived")` on
`T12` and `T-case-control.design-ii` returns a supported interval without the condition, because only
`UNDECLARED_BOUNDS` is restored there.
*Fix.* Strip the cluster text in the `_combine` comparison as the rate sentence is, and restore it at
line 380 when `kind != "point"` and the row's key is clustered. Test both on every clustered row, with a
mutation that removes each step. Section 4's label test compares registered keys only and misses this.

**4. major: `n_clusters` is not the J of section 2, and arms are ignored.** The note is "grouped by
`n_clusters`". That field is `np.unique(cluster).size` (`inference/influence.py:4119`).

| fit | `n_clusters` | clusters the estimate reads |
| --- | --- | --- |
| 26 clusters, 6 with zero weight | 26 | 20 |
| strata of 10 and 30 clusters, `ate[V=0]` and `ate[V=1]` | 40 | 10 and 30 |
| 26 clusters, treatment assigned by cluster | 26 | 13 treated, 13 control |

`effective_clusters` holds the Kish count K, not the raw J, so no stored field has the right number.
Section 4's stratified and zero-weight tests cannot pass as section 3 is written. "Smallest over
strata" is also wrong per estimate: `ate[V=1]` reads 30.
Under cluster assignment, a type that responds to treatment shows only in treated clusters. A 10.9% type
is missing from 13 treated clusters in 22% of samples, not 5%, and `p*` is 20.6%. The note would be
too optimistic for cluster-randomized designs, and for `LTMLE` regimens that few clusters follow.
*Fix.* Compute the positive-mass count on the rows each estimate reads and store it. When treatment does
not vary within clusters, use the smallest arm's count and say "in one treatment group". Where the
count per regimen is not available, print the condition without a number. Test all three rows above.

**5. major: the new mark removes the confidence interval from the repr.** `estimate_repr` drops the row
count and then the interval to stay within 100 characters. For the supported 26-cluster fit, main prints
`ParameterEstimate(ate=0.011, 95% CI [-0.053, 0.076], binary only, unseen costs possible, n=1092)` and
the prototype prints `ParameterEstimate(ate=0.011, binary only, unseen costs possible, cluster types may
be absent)`. Four cases of
`test_support_label.py::TestAGoldenCopy` fail for this reason.
*Fix.* Shorten the marks (for example "binary only", "clusters: see note"), or drop the outcome mark's
second half when both apply. Assert that the interval survives in a binary clustered repr.

**6. major: "why no gate" is overstated, and two stronger objections go unanswered.** The conclusion
to keep `"supported"` is defensible. The argument is not yet.

| design, rare type | all | gate: one cluster holds over 25% of the squared totals | coverage kept | coverage flagged |
| --- | --- | --- | --- | --- |
| 26 equal | .905 | fires .83 | .685 | .949 |
| 26 unequal | .883 | fires .86 | .686 | .914 |
| 52 equal | .924 | fires .42 | **.965** | .867 |
| 60 equal | .930 | fires .29 | **.968** | .839 |
| 104 equal | .938 | fires .02 | .945 | .503 |
| 52 unequal | .898 | fires .69 | .876 | .907 |

(Appendix A, 20,000 draws a row.) The gate raises supported coverage on equal `T12` designs, because
there the bad draws hold one or two responsive clusters and show them. It does harm at 26 and at unequal
sizes. So the claim is "no such gate works across the supported designs", not "a gate lowers coverage".

- *Closest precedent.* The plan compares the condition with `BINARY_ASSUMPTION`. Its content ("may be
  absent from this sample, the interval can miss the target") is that of `UNDECLARED_BOUNDS`, which
  makes the interval experimental. The plan must say why this one does not: no declaration by the user
  could lift it, so the label would fall on every clustered fit, common and constant types included.
- *A design-based gate on rows per cluster.* The licensing cells of `T11.in_sample` and `T12` drew at
  most 18 rows a cluster. The pilots use 42 and 30 to 140. The decision of 2026-12-15 makes cluster count
  and imbalance strict and leaves cluster size to a limit. At 26 equal clusters the rare type covers
  .944, .936, .928, .905 at 5, 10, 18 and 42 rows, and at 40 clusters .938, .935, .928, .917, since more
  rows shrink the within-cluster noise that hides the problem. Such a gate reads the design only, so it
  cannot select on the outcome. It narrows the failure and does not remove it.

*Fix.* Narrow the claim, add the table, and answer both points in sections 2 and 9. The size gate moves
labels of existing fits, so record it as a decision for Eric with the plan's recommendation.

**7. major: the study's reds would never reach the row decisions.** The plan gives the study an
`EXEMPT_STUDIES` entry. `positive_red_rows` (`tests/studies/evidence/support_dispositions.py:1691`) skips
an exempt study unless `ROW_STUDY` names it. The reds sit inside the configurations that
`T11.in_sample` and `T11.stacked` license, and `T12`'s own study declared that a red coverage clause
registers no row. Keeping these rows supported is then a decision that no ledger records.
*Fix.* Add the study to `ROW_STUDY`, give each red a `DISPOSITIONS` entry ("supported with a stated
limit") and the owner a place in `LIMIT_OWNERS` and `red_cells.OWNERS`. `ROW_STUDY` maps to one study, so
say how a study that bears on three rows is entered. Name these files in section 3.

**8. major: the predicted verdicts and the pass probability are incomplete.**

- Five of the six stacked draw cells have no pilot (only `cv_un26rare` ran). The rare one among them,
  26 equal stacked, is missing from the table, so its red would have no declared reading. The sum of
  misses cannot be computed "at the pilot 2 readings" for the other four.
- `26 equal, in-sample, ate` is called green at .913. The gate needs a true coverage near .908, and the
  pilot MCSE is .009. The plug-in pass probability is .968, but .69 once the pilot's error is counted.
  104 unequal `ey1` is .89 on the same reading and 26 equal `ey1` is .12.
- "Sizing" asks for the probability with the predicted shortfall and without it. Only the second is
  given. The first is about 0.

*Fix.* Pilot the five stacked cells, and extend the pilots of 26 equal and 104 unequal to at least 4,000
draws. Mark a cell "not predictable" when the reading does not settle it, with its reading declared
now. State both probabilities.

**9. major: the 104-cluster cells drop the calibration band that `T12` answers to.** `T12`'s study gates
the SE ratio inside .93 to 1.07 and coverage inside .92 to .98 at 100 clusters
(`tests/studies/clustered_in_sample_properties.py`, "Gated rule"). The plan applies only the few-cluster
rule, whose .90 floor is weaker, on the same row and count. The row asks for independent validation of
the interval, and green at .90 does not show it.
*Fix.* Gate the band on the 104 equal cells (pilot SE ratios .959 to 1.039, coverage .932 to .962), with
the pass probability computed. Publish it as reported at 26 and 52, where the pilots read up to 1.10
on the conservative side. Do not gate it there: the registered rule does not, and the t cells are
conservative by design.

**10. major: "every clustered interval" misses an engine.** The condition is built in `support_for`.
`score_assessment` builds its own record (`src/cleverly/effect_curves.py:1278-1292`), accepts clusters
(`_cluster_inference`, line 2008) and reads supported at 800 clusters. Its interval would carry nothing.
*Fix.* Add the condition there, and to any other record a clustered fit reaches without `support_for`.
`targeting_curves` accepts clusters too. `dose_response` refuses them and `atmle` has none. Add a
test that walks the public clustered entry points, since section 4's registered-key test cannot see these.

**11. major: two acceptance criteria have no test or reading.** The scope asks to preserve the 13-site
convergence holds and the distinct checks for cluster assignment, arm concentration and imbalance. The
holds are the audit's: its 13-site and constant cells stay inconclusive on bias, and neither clears the
interval (`E-stress-plus-main-results.md:18-30`). The plan reads "convergence hold" as code behaviour,
says it does not change, and has no 13-cluster cell, limit or test.
*Fix.* State in the row limits and the study page that 13 clusters are not cleared and that the audit's
holds stand. Add one test per check (treatment by cluster, one arm in few clusters, one dominant
cluster) that shows the label and reason it gives today, unchanged with the condition present.

### Minors

**12. minor: the callers file the text under the wrong name.** See the table below. `outcome_conditions`
is also deleted while `_warn_outcome_tail` must "read outcome conditions only".
*Fix.* Keep `outcome_conditions` for the outcome texts and add `support_conditions` for both. Give the
E-value, bootstrap and band summaries the `cluster_population` note.

**13. minor: the reason given for no Python warning contradicts the package.** `OutcomeTailWarning` fires
on every binary point ATE fit, whatever the data show, so "it would fire on each one" is no difference.
Omitting the warning is still defensible: `BOUNDS_ASSUMPTION` is a standing assumption that stays silent
(`estimators/tmle.py:852`), and no user action would clear this one.
*Fix.* Use that reason, and say in `docs/api/exceptions.md` that the cluster condition does not warn.

**14. minor: pilot 1 is quoted for seven of its ten cells without saying so.** Left out are `small26`
(10 rows a cluster, .947, all experimental), `commoneq26` (.952) and `rare60` (3% type, .931).
`small26` bears on the size question in finding 6. *Fix.* Add the three rows.

**15. minor: the condition text is wrong in two places.** "The data cannot show that" holds for an absent
type, not a rare one that was drawn. "Clustered interval support assumes" appears on experimental and
`below_floor` intervals, which have no support to qualify. *Fix.* "A clustered interval assumes that
the sampled clusters represent the population of clusters. A kind of cluster that responds differently
may be absent, which the data cannot show, or drawn too few times." This wording fits `LTMLE` and
cluster-randomized fits too.

**16. minor: the docs and test lists are short.** Add `docs/user-guide/longitudinal.md` ("Clustered units
and survey weights"), `docs/user-guide/data-design.md` (cluster bullets),
`docs/technical-reference/scope-and-refusals.md:440` (the outcome conditions on a matching row) and
`docs/api/exceptions.md` ("Outcome assumptions"). Tests that pin the old text, from a run of 98 support,
cluster, summary and contrast modules on the prototype: `test_outcome_tail_grid.py` (1),
`test_support_label.py` (5) and `test_support_surfaces.py::TestEValue` (1), all green on main. The fifth label
test and the E-value test fail because `additional_support_reason` strips the text from the settings lines.
Two `test_smoke_cells_run_and_checkpoints_load` failures came from the scratch copy or the prototype
and were not diagnosed. They pass on main, so run them on the branch.

## Callers of `outcome_conditions` and `_outcome_condition`

| caller | with the cluster condition added |
| --- | --- |
| `_support.py:313` `_joined_reasons` | right |
| `_support.py:384` `combine_support`, and `_combine` | wrong, finding 3 |
| `inference/influence.py:3003`, `sensitivity/positivity.py:1848`, `sensitivity/evalue.py:375` (exported rows) | right |
| `inference/results.py:1769`, `:2204`, `longitudinal/estimator.py:3320` (rebuilt reasons) | right: keeps the text |
| `assessment.py:5427`, `validation/simulation.py:1002`, `plotting/_core.py:1835`, `_zipper.py:275`, `_diagnostics.py:1372`, `_sensitivity.py:274` | right |
| `_summary/_estimates.py:133` | right only if the estimates note carries the text, since this strips it |
| `_summary/_estimates.py:412`, `sensitivity/_summaries.py:1012`, `inference/_summaries.py:555`, `:687` | text shown, filed as `outcome_assumption`, finding 12 |
| `inference/_summaries.py:249` | needs the new mark or raises `KeyError`, and see finding 5 |
| `estimators/tmle.py:851` | must exclude the text, finding 12 |

Plots, refutation, validation and sensitivity operations have an answer in section 6. No finding beyond
the rows above.

## Open questions

1. *Experimental below some count?* No, agreed, with the argument repaired as in finding 6. Put the
   rows-per-cluster option to Eric.
2. *Python warning?* No, agreed, for the reason in finding 13.
3. *Every clustered row?* Yes, `below_floor` and longitudinal fits included. The condition is right for
   all of them. The number is not (finding 4).

## Appendix A: gate simulation

Known propensity 1/2, no covariate, shipped cluster variance, t on K - 2 below 40 clusters. The shipped
reference also lowers its df under within-cluster correlation, so unequal cells read lower here than in
pilot 2 (`ate` at 26 unequal common: .927 against .975). Read the directions, not the levels. The size
readings of finding 6 call `sim((m,) * J, .1, .6)` for each `m`. Run with the repo venv.

```python
import numpy as np
from scipy.stats import t,norm
rng=np.random.default_rng(20261222)
B=(140,70)+(30,)*5+(31,)*6
def sim(sizes,p,eff,R=20000):
    m=np.array(sizes);J=len(m);n=m.sum()
    b=rng.random((R,J))<p
    n1=rng.binomial(m,.5,(R,J)); n0=m-n1
    y1=rng.binomial(n1,.1+eff*b); y0=rng.binomial(n0,.1)
    N1=n1.sum(1,keepdims=True);N0=n0.sum(1,keepdims=True)
    q1=y1.sum(1,keepdims=True)/N1;q0=y0.sum(1,keepdims=True)/N0
    psi=(q1-q0)[:,0]
    S=n*((y1-n1*q1)/N1-(y0-n0*q0)/N0)
    s=m/n
    L=(S-s*S.sum(1,keepdims=True))/(1-s)
    se=np.sqrt((J-1)/J*(L**2).sum(1))/n
    K=n**2/(m**2).sum()
    crit=t.ppf(.975,K-2) if K<39.5 else 1.96
    truth=p*eff
    cov=np.abs(psi-truth)<=crit*se
    z=S/np.sqrt((S**2).sum(1,keepdims=True)); g=(z**3).sum(1)*np.sqrt(J)      # skewness of totals
    # number of clusters whose within-cluster RD z-test differs from pooled is approximated by max share of sum S^2
    mx=(z**2).max(1)
    return cov,b.sum(1),g,mx,se,psi-truth
for name,sz in (("eq26",(42,)*26),("un26",B*2),("eq52",(42,)*52),("un52",B*4),("eq60",(42,)*60),("eq104",(42,)*104),("un104",B*8)):
  for ty,p,eff in (("rare",.1,.6),("common",.5,.6),("const",1.,.06)):
    cov,k,g,mx,se,e=sim(sz,p,eff)
    out=[f"{name}{ty}",f"cov {cov.mean():.3f}"]
    if ty=="rare":
        out.append("miss from none %.3f of all misses"%((~cov)&(k==0)).sum().__truediv__((~cov).sum()))
        out.append("cov|k "+" ".join(f"{j}:{cov[k==j].mean():.2f}({(k==j).mean():.2f})" for j in range(0,9) if (k==j).mean()>.004))
    for lab,flag in (("skew>1",np.abs(g)>1),("skew>1.5",np.abs(g)>1.5),("skew>2",np.abs(g)>2),("skew>3",np.abs(g)>3),("maxshare>.25",mx>.25),("maxshare>.4",mx>.4)):
        out.append(f"{lab}: fire {flag.mean():.2f} supp-cov {cov[~flag].mean() if (~flag).any() else float('nan'):.3f} fired-cov {cov[flag].mean() if flag.any() else float('nan'):.3f}")
    print(" | ".join(out),flush=True)
```

## Appendix B: sizing and prototype

```python
import numpy as np
from scipy.stats import beta,binom,norm
R=10000
lo=lambda h:beta.ppf(.005,h,R-h+1)
k=next(h for h in range(9000,9200) if lo(h)>=.90)
print("min hits",k, lo(k))
up=next(h for h in range(9000,9600) if beta.ppf(.995,h+1,R-h)>=.95); print("hits for upper>=.95",up)
for n,p in dict(eq26ate=.913,eq26ey1=.897,un26=.878,un26ey1=.858,st=.862,un52=.891,un52ey1=.888,un104=.924,un104ey1=.920,eq52=.938,eq52ey1=.931,eq104=.939,ey0min=.932,common_min=.942).items():
    # plug-in and beta-predictive given 1000 pilot draws
    h=round(p*1000); rng=np.random.default_rng(1); q=rng.beta(h+1,1000-h+1,200000)
    print(n,p,"plug-in pass",round(binom.sf(k-1,R,p),6),"predictive",round(binom.sf(k-1,R,q).mean(),4))
```

The prototype adds the plan's text to `outcome_conditions` and appends it in `support_for` after the outcome
condition for `kind != "point"` on the `clustered`, `t` and `below_floor` tiers, with the repr mark and
the warning filter. For finding 3, each clustered row's key goes through `classify_key`, `support_for` with
`kind="point"` and without, and `combine_support` of the two. Output: `clustered rows 31, both supported
27, combined experimental 27` (main: 0).

## Remediation (rev 2, 2026-12-22)

All 16 findings are adopted. None is rejected.

| finding | section changed | what changed |
| --- | --- | --- |
| 1 | 2, 3 | the note says "of the clusters", "This is not a safe limit", and quotes the lowest committed coverage. A test pins it |
| 2 | 2, 5 | the cause is few or no responsive clusters, tested by responsive count. The blanket sentence is gone, and each red or unpredictable cell is listed. The authority is the predicted-shortfall rule |
| 3 | 3, 4 | `_combine` ignores the text when it compares, and `combine_support` restores it, each with a mutation |
| 4 | 2, 3, 4 | a new `sampled_clusters`: positive-mass clusters with a row in the arm, smallest over the arms the estimate reads |
| 5 | 3, 4 | shorter marks, and a test that the interval stays |
| 6 | 2, 9 | the gate claim is narrowed with the table. The precedent and the rows-per-cluster gate are answered. The label choice is on a card to Eric, open, with the switch described in section 3 |
| 7 | 3 | `ROW_STUDY` takes several studies. Dispositions and owners are named |
| 8 | 5 | pilot 3 runs the five stacked cells and 4,000 more draws of five others. Both probabilities are stated |
| 9 | 5 | the band is gated on the nine cells at 104 equal clusters, at 20,000 draws |
| 10 | 3, 4 | `_score_support` carries the text, and a test walks the entry points |
| 11 | 3, 4, 5 | the 13-cluster holds are stated in the limits and the page. One test per distinct check |
| 12 | 3 | both functions are kept, and the text has its own note everywhere |
| 13 | 3, 7 | the reason is the `BOUNDS_ASSUMPTION` precedent |
| 14 | 0 | the three cells are added |
| 15 | 3 | the reviewer's wording |
| 16 | 4, 7 | the pages and tests are added, and the undiagnosed smoke failures are to be run on the branch |
