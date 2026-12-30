# X338: independent reading of the repaired study

Scripts and outputs: [study-reading](study-reading/). The report calls that folder `scratch`.

**No. Do not start the pilot at e7f08e4c.**

**2 blockers, 4 majors, 4 minors.** A full synthetic pilot declared with missing coverage. The writer also discards evidence that cannot be recovered from the saved rows. Fix both before spending the 118 CPU-hours.

## 1. Design review closure

| Finding | Result at HEAD |
|---|---|
| B1 | Closed for sizing. All revised counts match. The prospective test passes at the assumed rates. It does not establish a .93 chance of clearing every stop. `msm_cumulative_bound.py:51–76,127–160`, `test_msm_cumulative_bound_design.py:238–272` |
| B2 | Partial. Driver, gated record, failure rules, red reading and verdict exist. Completeness, resource limits and evidence retention remain open. `regenerate.py:11–47`, `canonical_msm_cumulative_bound.py:52–102`, `msm_cumulative_bound_properties.py:187–211,273–290` |
| S1 | Partial. Pilot checks phase and count. Declared verdict accepts smoke and checks present cells only. `msm_cumulative_bound_pilot.py:166–173`, `msm_cumulative_bound_properties.py:170–200` |
| S2 | Closed. All three Mix dependencies are included. `canonical_msm_cumulative_bound.py:68–95`, `msm_cumulative_bound_pilot.py:62–79` |
| S3 | Closed. Only O gates retained hits. `msm_cumulative_bound.py:152–160` |
| S4 | Closed in code. Claim is at least .90. Same-draw net loss is reported for additions. `msm_cumulative_bound.py:15–16,272–293` |
| S5 | Closed. Empty denominators read unassessed. `msm_cumulative_bound.py:353–369` |
| S6 | Partial. Reach groups and neighbour counts exist. I8’s empirical centre is derivable but absent from the table. Some neighbours have no truth. `msm_cumulative_bound.py:246–293,311–350,681–691` |
| N1 | Partial. Smaller blocks address E2 duration. Limits are unenforced. `msm_cumulative_bound_pilot.py:82–131` |
| N2 | Closed. Both E streams require 12,000 shown. `msm_cumulative_bound.py:139–145` |
| N3 | **Minor 1.** No pinned-base citation in the reviewed changes. Page publication remains unverified. `design-review.md:151`, `canonical_msm_cumulative_bound.py:56` |
| N4 | Closed. The constant scenario check is gone. `msm_cumulative_bound_pilot.py:146–151,175–211` |

## 2. Can a wrong rule pass?

**Blocker 1 — Invalid observations can pass.** `msm_cumulative_bound.py:186–227,725–760` casts NaN coverage to true, treats a missing ratio as outside the low group and trusts the summary without matching the target, terms, truth or limits. S1 at 70% failed, then passed with missing hits and ratio. Across all 340,000 synthetic pairs, missing S1 coverage gave `declare` with predictive .99783547. Zeros gave `stop`. C4 passed with only `first` withheld while `never` was shown. C4 relabelled C5 also passed. Empty O terms bypassed declared ordinary review at `msm_cumulative_bound_properties.py:197–199`. Validate required values, target identity, both arms and interval arithmetic before counting. See `check.out`, `full.out` and `seeds.out`.

**Blocker 2 — Saved evidence is incomplete.** `msm_cumulative_bound.py:522–542,620–627,635–663,720–764` computes then drops signed omission means, detailed labels, histories and matched plan results. Each arm keeps one limit pair. Public reference coverage cannot be distinguished from plug-in coverage in general. Rare’s separate contrast disappears. The tables omit RMS SE divided by spread and I8’s own centre. A fresh C4 pair confirmed the loss. Preserve both readings, term identities and comparison records before fitting. `plan.md:222–224,232,250,254–257,265–267`, `seeds.out`, `control.out`.

**No finding** for rule off, always on or all intervals withheld with intact rows. Inconsistent status raises. Coherent extremes fail C availability or S and Mix shown gates. A late contradiction turns the gate red. `msm_cumulative_bound.py:96–123,201–206`.

The exact one-sided lower limit is the .005 quantile of Beta(k, n−k+1). I counted the first 15,000 qualifying IDs directly. `check.out` agrees with the judge in all four cases.

| Event | Hits / misses | Lower limit on event | Null upper tail | Verdict |
|---|---:|---:|---:|---|
| S1 coverage | 13,958 / 1,042 | .92501484 | .00490222 | pass |
| S1 coverage | 13,957 / 1,043 | .92494582 | .00537185 | red |
| C4 miss | 13,327 / 1,673 | .10500368 | .00497860 | pass |
| C4 miss | 13,328 / 1,672 | .10493876 | .00536852 | red |

**No finding** for a recorded failed fit through shared property accounting. One lost draw turned both gated cells red even though `gates.csv` passed. The standalone summary alone accepted failure metadata. Use the accounted verdict. `test_msm_cumulative_bound_design.py:575–608`, `full.out`.

## 3. What can be read?

**Major 1 — Run identity and completeness.** `msm_cumulative_bound_pilot.py:62–79,134–143,162–173,245–247` trusts filenames, counts failures by stream and stamps the current digest after reading. Shifting every ID by 50 still declared. An unknown failure was ignored. A repeated block doubled the raw rows, and a foreign block under the expected filename loaded. Changed source normally changes the path. The digest is not a commit check. It is identical for the two reviewed commits because only `test_silent_outcome_routes.py:242–252` changed in the second.

`msm_cumulative_bound_properties.py:51–60,162–200` accepts phase 4 alone or beside phase 2 in different streams. C4 alone passed, shifted IDs passed, and 15,999 pairs left its open cell green. `payloads(0)` produces all 416,000 declared keys. Checkpoint tuples omit phase. Require a phase-specific manifest, exact ID and failure sets, source and block identity, and positive smoke budgets. `check.out`, `control.out`, `full.out`.

**No finding** for ordinary pilot missing-stream, short-count or wrong-phase checks, duplicate paired IDs, mixed phases within a stream, or direct phase 0, 1 or 3 input to the declared reader. All 340,000 pilot data states were unique and none matched any of 416,000 declared data states. `_msm_cumulative_bound_law.py:104–111`, `more.out`.

**Major 2 — Prior E2 exposure.** `design-review.md:186` explicitly calls IDs 2000–5999 pilot-phase draws. All 4,000 are scheduled again under root 338903, phase 1, cell 19. `plan.md:277–282` requires disjoint probes. Reconcile the original seed records before launch. I could verify the scheduled overlap with the description, not the historical files. `check.out`, `msm_cumulative_bound_pilot.py:82–90`.

**Minor 2 — Seed reduction.** `msm_cumulative_bound.py:630–632,666–671` reduces split and learner seeds to 32 bits. Each has 29 cross-phase matches, two between multifold streams. E2 pilot 2361 and C3 declared 3101 share 3913875501 and 3227859022. Their data states differ. Distinct entropy tuples alone do not test this. `test_msm_cumulative_bound_design.py:40–49`, `seeds.out`, `state.out`.

## 4. Pilot stops and recovery

**No finding** in the prescribed count forecast. `msm_cumulative_bound_pilot.py:146–213` requires both plug-in and posterior union bounds of at least .90 per stream and overall, plus all stream decisions. The clean synthetic whole gave .99998087 and .99783546. C4 reference .935 gave predictive .87898499 and stopped. A single recorded failure stopped. One miss in one shown control also reopened the plan despite predictive .999967. That follows `plan.md:280–281`. The forecast excludes these additional stops and full-group conflicts.

For Mix additions with 47,800 hits in 52,560, I summed C(27000,j) B(47800.5+j,4760.5+27000−j) / B(47800.5,4760.5) from j=24,427 to 27,000. Result .985723486911, code .985723486895. `msm_cumulative_bound.py:118–123`, `check.out`.

**Major 3 — Recovery and collection.** `msm_cumulative_bound_pilot.py:93–143,236–249` skips existing parquet even without its failure file. An interruption replayed IDs 0 and 1. Completed blocks retained failures without retry. Collection schedules missing work before validating, writes rows before decisions and returns zero even on a stop. A shard writes blocks only. A failed collection can leave rows without current tables. Checkpoint each ID with its outcome, validate before publishing and make collection read-only. `control.out`, `more.out`.

**Minor 3.** An entirely failed C4 stopped but got probability 1 from an empty gate set. An all-failed block alone had no `seconds` column and the shard summary raised. `msm_cumulative_bound_pilot.py:115,146–151,175–180,239–242`, `control.out`, `more.out`.

**Minor 4.** At 5,600 versus 5,420 hits in 6,000, subtraction gives .030000000000000027 and misses the required reopening at exactly .03. Risk still stops. Compare integer counts. `msm_cumulative_bound_pilot.py:181–184`, `control.out`.

## 5. Quotas, nulls and changes

**No finding** in the 58 gates, target cells, laws, seed formula or pair counts against rev 11. All non-null minima are the first counts with upper tail ≤.005. The six identity gates were removed as documented. E shown and both coverage denominators are 12,000 with minima 10,885 and 11,175. Mix shown and added use 29,000 and 27,000 with minima 26,232 and 24,427. The largest adverse pass probability is the direct binomial sum from 24,427 through 27,000 at .89, **1.78334374123 × 10⁻¹⁵**. `plan.md:238–263`, `msm_cumulative_bound.py:51–76,127–160`, `check.out`, `more.out`.

The declaration separately adds 400 ungated C4 open sanity fits with separate seeds outside the section 5 table. These add work beyond the 416,000 pairs. `canonical_msm_cumulative_bound.py:26–40,145–198`. The other test edit removed a ratio-uniqueness assertion at `test_coefficient_bound.py:1048–1115`.

## 6. Truths

**No finding** for the 21 target truths. I independently summed binary histories and integrated normals on a .025 grid over [−9,9). Maximum absolute difference 1.12 × 10⁻¹⁶ or less. The study’s 80 versus 160 node maximum was 4.29 × 10⁻¹³ or less. `_msm_cumulative_bound_law.py:155–164,204–265`, `msm_cumulative_bound.py:681–691`, `control.out`.

| Streams | Population calculation | Value |
|---|---|---:|
| C1–C3 | F never mean in S1 | .51578954 |
| S1–S3, N1 | F always minus never in S0, S1 respectively | .22014012, .21073568 |
| C4, S4 | F never, second means | .46241509, .57309068 |
| C5, E1 | Half the F always minus never difference | .10912962 |
| C6, C7, N2, E2 | H visit-two treatment difference projected on 1,W under prevention, slope then intercept | .10949559, .09747172 |
| C8, I8 | Same slope for Q, including the inner target | .08953206 |
| C9 | G interaction from the V moment of always minus never | −.00643596 |
| O, Rare | Marginal always minus never with common centred W slope | .21385219 |
| Mix | .012 × 2 | .024 |

## 7. Brief and budget

**Major 4 — Dispatch and budget.** The module and flags match. Eight shards cover 850 distinct 50-pair blocks each, 6,800 total. The brief relies on a separately supplied commit. `pilot-brief.md:5–11,20–37` specifies eight interleaved shards and a 170 CPU-hour ceiling. `plan.md:288–290` specifies 20 contiguous pilot shards, 28 declared, first-20 measurements, seven-hour dispatch and eight-hour wall limits, and 14 GB total. Declared remainders are distributed through the shards instead of earliest first. `msm_cumulative_bound_properties.py:63–74`.

At 118 CPU-hours, eight shards average 14.75 each, 19.175 reserved, or 4.79 hours on four workers and 6.39 on three. Reducing workers alone breaks the five-hour target. The plan’s 20 give 7.67 reserved CPU-hours each. No fixed machine count follows. `msm_cumulative_bound_pilot.py:105–131,231–249` queues all work, continues past six failures and reports only successful fit CPU. It enforces none of the time, memory or failure caps. Use a metered launcher and reconcile the brief before dispatch. `more.out`, `control.out`, `full.out`.

## Scope and commands

I did not run the pilot or study. I used synthetic rows, mocked workers and one private-seed C4 pair. I did not verify historical probe files, registry-wide seed isolation, shared merge protections outside the specified files, absent large artifacts, the evidence page, machine RSS or the underlying 118-hour timing estimate. The worktree remained clean.

I used `git rev-parse HEAD`, `git log -2`, `git diff d897047f HEAD` on the named files, `git diff --check d897047f HEAD`, `Get-Content`, `Select-String` and `git status --short`. `replay.ps1` reproduces the Python checks with the specified interpreter, import assertion and thread limits. I ran `check.py`, `seeds.py` and `state.py` individually, then `run.py control full` and `run.py more`. Each script has a matching `.out` file under `scratch/`.
