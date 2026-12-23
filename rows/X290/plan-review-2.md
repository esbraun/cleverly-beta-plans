**Verdict: amend then implement.** The amendments are text and one line of design. No new pilot and no replan are needed.

# X290 plan review 2

- Plan read: `rows/X290/plan.md` rev 2, plans commit `3facf001b`. Code: cleverly-tmle `ba22c730a`.
- Counts: 0 blocker, 3 major, 4 minor, 1 nit.
- `dose` and `infl` are the plan's short names. Checks ran from scratch scripts, since deleted. Each number names its method.

## Fixes of review 1

| # | finding | resolved in the plan text |
| --- | --- | --- |
| 1 | near-floor text false for supported fits | partly. No side and no number is named, each configuration has its own learners (§5.3), and the reflection test is in §6. The new sentence is still untrue for some pairs (finding 2) |
| 2 | the range misses the worst supported pair | yes. The cut reaches strata V=1, dose 0.25, and every boundary pair of the registered grid (table below) |
| 3 | pointwise interval past the band | mostly. Field, column, notes, test and roadmap item are there. The sentence is wrong (finding 3) |
| 4 | pass probability ignores pilot noise | yes. `size.py` reproduces `size.txt` exactly |
| 5 | gate and alarm can disagree | yes. The reading and its probability are declared |
| 6 | rerun reason | yes. All three studies are classified in §7 |
| 7 | strip site and structural test | yes. My own syntax-tree scan of `src/` found no copy of another estimate's `outcome_family` outside the plan's sites |
| 8 | unused df | yes in intent; as worded it recurses (finding 4) |
| 9 | docs pages | yes |
| 10 | archived values copied | yes. Seeds 60000, 62000 and 63999 are in `witness.jsonl` |
| 11 | time estimate | yes |
| 12 | Gaussian near the floor | yes, by an arm. See finding 6 for what it can show |
| 13 | populations of descriptive arms | yes |
| 14 | anchors | yes |

## New findings

### 1. Major: a per-pair limit turns the band experimental, with a false reason

`_fit_prepared` in `dose` labels the band from `combine_support` over the pairs, and keeps the band's own label only when that
combination is `supported`. `_combine` (`src/cleverly/_support.py:432`) keeps `supported` only when the records are equal, limits
included. §5.4 adds a limit with the pair's own df, so two pairs no longer have equal records.

Command: `combine_support` on the shipped binary pair record, with and without the new limit.

```text
same                 -> supported
one few-rows pair    -> experimental | This estimate combines estimates of two support rows.
two few-rows pairs   -> experimental | This estimate combines estimates of two support rows.
```

The registered 15-pair declaration has six few-rows pairs, so its own measured band would read `experimental`. This contradicts §2
("the band's ... label rule" is unchanged) and the reason is false. Two shipped tests fit data with dfs below 250 and assert a
supported band (`test_a_curve_whose_pairs_clear_the_floor_reads_a_supported_band`: dfs 113 to 1,028; the n = 600 interior fit in
the band-limits test: dfs 112 to 218). They would fail, but the plan does not say what to do then.

Remediation: say in §5.4 that the band combines the pairs' records **before** the few-rows limit is added. Equivalently, the limit
is attached after the band is labelled. Add to §6: a fit with few-rows pairs, all above the floor, keeps the band's label,
reason and evidence, and a below-floor pair still makes it experimental.

### 2. Major: the few-rows text is untrue for pairs far from the floor

`effective_df` measures how few rows carry the curve's variance. That depends on the outcome as well as on the dose weight. I
computed the shipped curve through `target_pair` with the true regression and density, 60 seeds from 5,550,000 a cell.

| law, n, pair (h, dose) | median df | share below 250 | sample Kish |
| --- | ---: | ---: | ---: |
| binary, 4,000, doses 0.25 and 4.75, h 0.5 to 1.5 (6 pairs) | 49 to 79 | 1.00 | 144 to 182 |
| binary, 4,000, doses 1.5 to 3.5 (9 pairs) | 603 to 5,898 | 0.00 | 638 to 2,300 |
| Gaussian, 4,000, (1, 0.25) and (1, 4.75) | 49, 51 | 1.00 | 152, 156 |
| strata, 8,000, the four boundary pairs | 32 to 196 | 0.93 to 1.00 | 108 to 257 |
| binary, 2,000, (1, 1.0) | 275 | 0.42 | 437 |
| rare binary (index shifted by -3.5), 4,000, (1, 2.5) | 204 | 0.98 | 1,610 |
| t(3) noise, 4,000, (0.5, 2.5) | 123 | 0.98 | 824 |
| log-normal noise, 4,000, (1, 2.5) | 88 | 0.97 | 1,610 |

On the registered laws the cut is honest and reaches the right pairs: every boundary pair and no interior one. On a rare
or heavy-tailed outcome it also fires in the centre of the dose range. Firing there is useful, because the interval really does rest on
few rows. The text is then wrong in three ways:

- "few effective rows" and "Near the support floor" describe a pair with a Kish size of 1,610. The library already uses
  "effective" for the Kish size.
- For Gaussian pairs near the floor the pilot reads 0.957 to 0.958 with even misses, so a warning tied to the floor is not
  supported by the evidence for that configuration.
- "A wider bandwidth ... helps" omits that another bandwidth is another estimand, $\theta_h(a_0)$.

Remediation: use a text that is true of the quantity it reads, for example: "A few rows carry most of this interval's uncertainty
(df {df}), because of a large dose weight or an uncommon or extreme outcome. Coverage can then stay below the nominal level, and when
the curve is skewed the misses fall mostly on one side. More rows near this dose help. A wider bandwidth can also help, but it
estimates a more smoothed mean." The skew note in §5.6 ("a few heavily weighted rows skew the estimate") needs the same change. Add a
rare-outcome interior fit to the few-rows test.

### 3. Major: the band sentence is false for most listed pairs, and its advice is ambiguous

§5.5 defines a shortfall as passing the slice on **either** side, then prints "It is narrower than the pair's own interval". The
pair's interval is asymmetric, so it can pass on one side while the slice is wider overall. On the contrast law at n = 2,000
(60 seeds from 7,770,000, true nuisances, 4,000 band draws, no floor filter):

| declaration | pairs past the slice | slice not narrower overall |
| --- | ---: | ---: |
| 18 pairs: doses 0.1, 0.25, 1, 2.5, 4.75, 4.9 by h 0.5, 1, 1.5 | 39 of 1,080 | 29 |
| six doses, h = 1 | 10 of 360 | 7 |
| one interior pair (1, 2.5) | 60 of 60, by 0.016 to 0.023 SE | 0 |

"Read the wider limits there" can be read as "use the pair's interval instead". That drops the band's further limit on the other side and
loses the joint statement. Taken side by side, the advice is sound for a joint reading: the envelope contains the band, so joint
coverage cannot fall below the band's. It does not make that coverage nominal. For one pair chosen before the data, the pair's own
interval is the answer and the band is not needed.

Remediation:

- Text: "At {names} the pair's own interval reaches past this band on at least one side. For a statement about all pairs, take the
  further limit on each side there. For one pair chosen before the fit, read its own interval."
- Define the field: a pair is listed when `ci[0] < band_lower` or `ci[1] > band_upper`, below-floor pairs included, in report
  order. Test one pair that passes on one side only, with a slice that is wider overall.
- A one-pair declaration always lists its pair, even by 0.02 SE. The summary already prints no band note for one pair
  (`dose_response_summary` in `_dose_response_summary.py`). Say that the shortfall note follows that rule. The field and the
  column stay exact.

### 4. Minor: `effective_df` as worded calls itself

`_skew_reference` reads `self.effective_df` (`infl:2284-2309`). §5.1 makes `effective_df` ask `_skew_reference()` for a flagged
estimate, which recurses without end. Remediation: put the exclusions in one predicate with no df, and let both read it.

### 5. Minor: the record's shape is not declared, and the registry constrains it

A separate record can carry the label's evidence. The dose label reads no support row, `Support.evidence` takes several slugs, and
`dose-response-npcausal` is a precedent for a second dose record. Three constraints are missing from §7:

- `StudyRecord.replicates` is one number for every primary scenario, and `tests/studies/evidence/schema.py` refuses another
  count. Arms of 32,000, 8,000 and 4,000 draws cannot all be primary scenarios. They must be property cells.
- A gated record needs property cells and a verdict rule for the family, and `scenarios` must hold at least one primary. A
  primary also gates bias and the SE ratio, which the 0.98 does not count.
- `test_support_rows.py:258` needs an `EXEMPT_STUDIES` entry for the slug, and `test_dose_response.py:373, 388` assert
  evidence of `dose-response` alone.

Remediation: declare a family `near_floor_coverage` with its own rule at 0.940, reported cells for the descriptive arms, and one
small primary with its own seeds. Include that primary's three legs in the joint probability. Cite the new slug on the unstratified
binary and Gaussian pair labels only, not on strata or the band.

### 6. Minor: the Gaussian gate shows no repair, and the plan should say so

At 8,000 draws a pair needs 7,575 hits (0.9469). The Wald interval at its pilot coverages passes that gate with probability 0.05, 0.16, 0.15
and 0.38 (exact binomial), and the planned Wald control covers the binary arm only. So a Gaussian pass shows adequate coverage
near the floor, not the repair of a defect. The reading "repaired at that pair" does not fit it. Remediation: declare for Gaussian
pairs "pass: measured near the floor at nominal level or above".

### 7. Minor: the band's limits become fit-specific, and one more test asserts that they are not

`test_dose_response.py` checks `result.band.support.limits == band.limits` for three fits, one with few-rows pairs. The shortfall
sentence in the band's `limits` breaks that equality. §6 names lines 475 and 498 only. Remediation: compare the fixed limits, and test
the shortfall sentence on its own.

### 8. Nit

§5.4 gives a median df of 63 for the strata pair; `strataV1.txt` says 64.

## Checks

| check | result |
| --- | --- |
| New code claims | `dose:1290-1294`, `dose:2059`, `_estimates.py:252`, `_limits.py:34-41`, `test_dose_response.py:338, 475, 498` and all eight added copy sites hold. Findings 1, 4 and 7 are what the plan did not see there |
| Oracle pilot, script | no finding. It takes the truths and sample from the study law, the shipped `target_pair` and `make_estimate`, and the interval the flag will give. Block seeds from 10,000,000 and 11,000,000 do not overlap |
| Oracle pilot, real fits | no finding. `OMP_NUM_THREADS=1 .venv/bin/python rows/X290/pilot/sim_oracle.py check`, 5 s: largest estimate gap 2.1e-4, largest SE gap 6.8e-4 |
| Density claim | no finding. `density_check.py` with its path changed: library over true density on [0, 5] from 0.9989 to 1.0025 |
| Sizing | no finding. `size.py` on the committed blocks matches `size.txt` line for line. Gated misses sum to 0.0153, plus 0.0001 for the two Wald controls, so "at least 0.98" holds before finding 5's primary legs |
| Controls and readings | the binary arm is sound: every binary Wald reading is far below the 0.9434 pass line. Gaussian: finding 6. "Passes and alarms" is reachable only at 32,000 draws (gate from 30,190, alarm up to 30,232; at 8,000 the gate starts at 7,575 and the alarm ends at 7,531) |
| Clustered pairs | no finding. Clusters and replicate designs are refused, so a cluster df never triggers the few-rows limit |

## Acceptance criteria in `scope.md`

| criterion | met by the plan |
| --- | --- |
| 1. Reproduce the two pairs and four siblings; separate the smoothed mean; keep the checks with and without other points | yes: §6 (audited pairs, other points) and §9 |
| 2. Tail risk visible at the point of use; support matches the measured scenario; surfaces agree; caution kept for other pairs and the band | after findings 1 to 3. As written, the band's label changes for a false reason and two sentences mislead |
| 3. Prospective, powered pointwise check with fresh seeds, miss directions, exact limits, controls and scope; original criteria kept; gap reported; no new floor | yes: §7. Findings 5 and 6 make the declaration exact |

## Remediation at rev 3

All 8 findings adopted, none rejected.

| Finding | Change |
| --- | --- |
| 1 | §5.4 "Order" and §6 "the band's label". |
| 2 | §5.4 text and §5.6 skew note; §6 rare-outcome case. |
| 3 | §5.5 text and field definition, §5.6 one-pair rule, §6 one-sided case. |
| 4 | §5.1: one predicate without a df. |
| 5 | §7 "Shape": property family, primary, exemption, citation scope. |
| 6 | §7 readings. |
| 7 | §6, last paragraph. |
| 8 | §5.4: 64. |
