merge after fixes

Counts by severity — blocker 0, major 0, minor 0, nit 0. No further fixes required.

X325 rev 2, plans `f44286153dc7`. Repeat limited to the implementation follow-up
and dispositions 1 and D1–D3 in the claim and docs reviews. Reviewed library
`18f8199e37ca..29f6e4301360` on `codex/x325-folds`.

## Verified, no finding

- Claim 1. In `estimators/tmle.py:1203–1252,1309–1358,1566–1574` the
  explanation now describes possible amplification. With U proportional to M
  the leading term cancels and the guard still refuses unequal masses.
  The CV and inference references condition the approximate fold multiplier
  on a nonzero leading term and similarly sized random folds of iid clusters.
  They allow residual pooled bias. The 0.13 and 0.02 empirical SDs match
  `method-evidence/clustered-unequal-cv-tmle.md:109`.
- D1. Size 10–20 and total weight 10–30 select their respective quantities.
  With equal totals, observed treated counts 3–7 permit the leave-out hint.
  Control counts 5–9 with unequal totals get only the stacked alternative.
  Arm c uses its own count and multi-arm hint. Eight rows at declared
  probabilities 0.25 and 0.75 give sums 2 and 6 for ATT, reversed for ATC.
  Both declared refusals omit the hint. Weighting selects the weighted sum
  or observed arm weight. Every branch assigns its quantity. The message
  changes leave eligibility, order, scale and calculations intact.
- D2 and D3. The three learner passages assign validation to the user and
  link to existing checks. The scope table preserves other inference checks
  for default limits and matches the widened fold median exclusion in
  `sensitivity/omitted_variable.py:1597–1659`, including zero strength and
  retained point outputs.
- Shared-test verdict — necessary and non-gaming. The old expected strings
  asserted a maximum and implied bias elimination. The independent literals
  and declared-message equality in `test_fold_evaluated_cluster_refusal.py:43–80,315–320`
  still pin the full messages, ranges, counts, targets and alternatives.
  No assertion, fixture, threshold, floor, exemption or allow-list weakened.
  No new learner reads or support changes. The row reports 37 passing refusal
  tests. This repeat used static traces and a clean `git diff --check`.

## Findings

None.

## Fresh review of the CI repair at 42b3a311659c

The clean docs build passed on b7dcaa485e48, but job 159451234978 failed because
the old margin expression was absent. The focused check also exposed the
four-argument draw wrapper. The independent reviewer found both shared-test
changes necessary, with no loss of coverage and no new findings. The new
control constructs the seven-field draw and disables only widening. It still
zeros the one applied margin outside the expected-failure block. The nonzero
score witness, point equality, two endpoint assertions and tolerances are
unchanged. No exemptions or other stale uses. Both focused cases passed locally,
as did Ruff, diff checks and docs impact. The PR body records the shared edits.
## Fresh review of the partition arithmetic

Job 159469810314 on 42b3a311659c found one floating-point step between
a learned limit and the corresponding endpoint. The ordinary row sum and
the sum by validation fold agree algebraically. In 1e95d2483a0b each actual
partition again uses cross_validated_variance, retaining the sequence in
_learned_rule_ovb_limits_law.py:936–955. The unpartitioned learned mean
still reads direct squares. The reviewer traced affected paths, including
strata, weights, repeat partitions, roots and clamping. No blocker, major
or minor. The one nit about describing arithmetic on marginal strata was
adopted in b972dc914678. The exact assertion and all studies stay unchanged.

Seven focused signed-curve, learned split and stratum cases passed, plus a
13-row deterministic control discriminating the two last-bit results.
Ruff lint, format, docs impact and diff checks passed. The CI pilot fixture
runs only on the remote shard.