**Verdict: implement.** Fix the three minors in the first implementation commit. None needs another review.

# X238 plan review 3 (rev 3, last round of fixes only)

Read at plans `05cfd9a7fd3bf78b68b7b204981489a60cec8eca`, cleverly-tmle `4940e26b`, 2026-12-22.

| blocker | major | minor | nit |
| --- | --- | --- | --- |
| 0 | 0 | 3 | 1 |

## Review 2's findings

| finding | state | reason |
| --- | --- | --- |
| 1 `sampled_clusters` | resolved, two gaps | the helper is separate from the Kish record and per estimate. How the arms reach it is open: new findings 1 and 2 |
| 2 `combine_support` | resolved | the text joins `reason` and stays out of `reasons`, the only list that makes the record experimental (`_support.py:374-404`). Section 4 compares label, row, evidence and limits |
| 3 red reading | resolved | it fails at SE x .9 and holds when the SE is right (simulation below). The sentence about its design test is wrong: new finding 3 |
| 4 `{X}` | resolved | lowest over `ate` and `ey1`, every issued interval, design named, read from the artifact |
| 5 repr | resolved | with the marks dropped first, the interval stays in every case tried, `ate[medium vs low]` with `experimental` included |
| 6 26 unequal `ate` | resolved | `un26_pilot.py` rerun: `.898` and `.879`, the committed lines. Pooled `.8972` on 9,000 draws, pass chance `.007` |
| 7 label switch | resolved | one quantity, the largest cluster. The licensing cells of all three rows drew sizes of 10 or uniform on 2 to 18 (`tests/studies/evidence/cluster_limits.py:108-109, 245-293`). The changes are listed. One omission: nit 4 |
| 8 pass probability | resolved | the script prints `.0547` over the green cells. The bias and IID clauses go to the design test |
| 9 cells without a row | resolved | named exemption, owner ledger kept, `test_support_dispositions.py:380,440` listed |

## New findings

**1. minor: the plan does not say that the arms for the count must stay out of `arms_of`.**
`ClusterReference` already has a per-estimate arm field, `arms_of`, and it is the obvious place for "the
arms it reads". But `effective()` reads it (`inference/influence.py:798`), and `reference_df` reads
that. Filling it would change intervals, which section 1 rules out. With 8 clusters treated whole and
32 control, section 4's own example:

| estimate | df now | df with its own arm in `arms_of` |
| --- | --- | --- |
| `ey1`, `ate` | 6 | 6 |
| `ey0` | 6 | 30 |

None of the tests in section 4 compares df: they pin label, reason, row, evidence and limits. A shipped test does
catch it. With this mutation, 57 modules give 7,697 passed and 2 failed, both in
`test_clustered_in_sample_design.py` ("ey1 at J = 40 reports reference_df 17.16, expected 11.64"), and
both pass on main. So the error cannot reach a merge unseen, which is why this is minor.
*Fix.* Say that the count gets its own mapping, which `effective`, `variance` and `reference_df` never
read. Add to "The count" that `reference_df`, `inference` and `ci` equal those of `4940e26b` on
the 8 and 32 fit.

**2. minor: some callers cannot supply the arms, and "no arms" means two things.** The two point callers
(`estimators/tmle.py:9494`, `estimators/iptw.py:1820`) can: they hold the arms, the strata and the names
(`ate[2.0 vs 0.0][V=1]`, `ey[1.0]`), and `estimators/_estimand_kinds.py` already splits these names. Of the
five longitudinal callers only `longitudinal/estimator.py:5896` passes follow indicators. Four pass
none:

| caller | estimates |
| --- | --- |
| `longitudinal/estimator.py:6097` | regimens under `variance="policy_weighted"` |
| `longitudinal/estimator.py:6625` | `msm_regimen[...]` |
| `longitudinal/structural.py:2686` | blips and the regimen means of the structural model |
| `longitudinal/blip.py:1604` | blip coefficients |
| `effect_curves.py:2220` (not longitudinal) | `score_assessment` estimates |

There the helper would see no arms, as for a continuous treatment, and count every cluster. With
treatment assigned to 26 whole clusters the note would say 26, not 13, which errs on the reassuring side.
`_follow_arms` also returns an empty tuple for a stochastic or modified policy. Point regimes
(`ey_regime[...]`, tilts, learned rules) are not in the plan's list of arms.
*Fix.* Keep "no arms by design" (continuous treatment, stochastic or modified policy) apart from
"arms not known". The second gives `None`, so the condition prints without a number. Line 6097 can call
`_follow_arms(data, (fit,))` as 5784 does. Give the others, and point regimes other than static ones,
`None` unless their arms are passed. Test the policy-weighted fit and one `None` case.

**3. minor: the design test is described with a statement that is false in rev 3.** Section 5 says of the SE x .9
case: "Without the SE clause the reading holds there." That was true of rev 2's three parts. Rev 3 also
added the predictive-interval clause, and that clause alone already fails the case:

| design, SE x .9 | coverage | lower end in the plan | share of 20 runs inside |
| --- | --- | --- | --- |
| 26 equal `ate`, `ey1` | .886, .877 | .902, .886 | 0, 0 |
| 52 unequal `ate`, `ey1` | .871, .853 | .877, .869 | .05, 0 |

So a test written as stated fails, or it passes and does not show that the SE clause is needed.
*Fix.* Assert the SE clause on its own, and use a case that only it catches: 52 unequal `ate` at SE x
.95 (coverage .885, inside the predictive interval in 20 of 20 runs, SE clause fails in 20 of 20).
Keep the SE x .9 case for the whole reading.

**4. nit.** ".05 over the red cells" is .04 for the eight cells declared red (8 x .005) and .055 with the three
"not predictable" ones. If the label switch is used, a disposition of "experimental" also needs a
`NO_SHORTFALL` entry or a row shortfall, because `test_support_dispositions.py` asks for one.

## Checks that pass

- **The red reading.** 20 runs of 10,000 draws a cell, the simulator of review 1's appendix A with `ey1`
  added. "Rev 2" is the reading without the two new clauses.

  | design | SE | SE ratio | rev 2 reading holds | with the SE clause | whole rev 3 reading |
  | --- | --- | --- | --- | --- | --- |
  | 26 equal | right | 1.00 | 1.00 | 1.00 | 1.00 |
  | 26 equal | x .95 | .95 | 1.00 | 0 | 0 |
  | 26 equal | x .9 | .90 | 1.00 | 0 | 0 |
  | 52 unequal | right | 1.00 | 1.00 | 1.00 | 1.00 |
  | 52 unequal | x .95 | .96 | 1.00 | 0 | 0 |
  | 52 unequal | x .9 | .91 | .95 | 0 | 0 |

  `ate` and `ey1` give the same shares. The SE-ratio SD is .006 to .007, so the clause has no material false
  alarm at the pilots' ratios of 1.03 to 1.08. At 26 unequal clusters the simulator itself reads low (.883 and .857
  with the right SE, against .897 and .879 in the pilots), a limit that review 1 states, so its
  predictive clause cannot be judged there. The plan does not put the design test on that design. No finding.
- **Predictions.** `predict.py` reproduces every coverage, chance and interval in the table, `.0435`, `.0547`,
  `.043` for the largest term, and 9,078 and 18,110 hits. The new run uses replicate numbers that no
  earlier pilot of the law used, so no draw is counted twice. No finding.
- **Stratum rows.** `stratum_of` holds only stratum estimates, so a pooled estimate reads every row, as the
  40 in section 4 needs. No finding.
- **Note text.** 10.9% at 26 clusters, and the wording for one arm, the smaller arm and a regimen fit the
  definition in section 2. No finding.

## Appendix: commands

- `.venv/bin/python rows/X238/pilot/predict.py`, 25 s, and `un26_pilot.py`, 45 s.
- Red reading: seeds `default_rng([238, s, int(100 f)])`, `s` 0 to 19, `cov = |e| <= crit * f * se`. Floor: exact
  99% lower end at .90. Split at `J * .1` with disjoint exact 99% intervals and .95 on the other draws. SE clause:
  ratio + 2.576 bootstrap SD (400 resamples) at least 1. Controls: `ate` and `ey1` of the common and constant types clear the floor.
- Finding 1: in-sample binary `TMLE`, 40 clusters of 30 rows, first 8 treated. `reference_df(name, curve)` on the
  `ClusterReference` that `stamp_inference` receives, and on a copy with `arms_of={name: own arm}`. Suite: a
  pytest plugin that patches `ClusterReference.effective` in the same way for `ey1` and `ey0` of two-arm
  fits, over every non-study, non-provenance module in `tests/unit` that names `effective_clusters`, `reference_df` or `ClusterReference`.
- Finding 2: `grep -n "_cluster_reference(data"` over `src/cleverly/longitudinal`.
- Finding 5 of review 2: `short_repr` with `95% CI [-0.053, 0.076]`, three names, three outcome marks, with and
  without `experimental`.

## Remediation (rev 4, 2026-12-22)

All adopted. No further review is needed: the verdict is implement and no theory, scope or study law changed.

| finding | section changed | what changed |
| --- | --- | --- |
| 1 | 3, 4 | the count's arms have their own mapping. A test pins df, status and interval, with the mutation |
| 2 | 3, 4 | the callers without arms are listed, and "arms not known" gives no number |
| 3 | 5 | the design test asserts the SE clause alone at SE x .95 |
| nit | 3, 5 | .04 over the eight declared red, and the switch names the shortfall entries |
