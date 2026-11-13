# Design review: `hazard-mtp` (X70 part (c))

Reviewed 2026-11-13 against `/home/user/x70-c`, branch `x70-part-c`, commits 1b9305e..5c215aa on
f83d20c, plus the uncommitted allow-list edits. Checked against plan X70 rev 2.5 (section 5 and
revs 2.3 to 2.5), `design-review-d.md`, `guide/studies.md`, `method-benchmarking.md` and
`testing-strategy.md`. I assumed the owner replaces "fits differ" with a reported agreement
reading. No declared run and no full suite were run.

Checks run: the design test passes (35 passed, 14 skipped because the pilot is missing, 84 s on
4 workers). `test_method_evidence -k "DeclaredRules or PropertyDifferential or verdict_writer"`
passes (10), and so does `test_study_provenance` (139). I also ran scratch fits; the scripts are
in this session's scratchpad.

## Answers to the brief

**1. Truths and bounds.** They are independent of the estimator and correct. `Law.truth`
(`hazard_mtp_law.py:316-323`) and `efficiency_sd` (`:500-522`) never call `cleverly`. The design
test checks the levels truth against its own backward recursion (`test:197-210`). It checks the
Gauss–Hermite truths against adaptive quadrature over ±14 scales to 1e-10 (`test:212-219`). It
checks the iterated-mean form of the EIF against the hazard form at every support point within 8
scales (`test:287-313`), and the Gaussian contrast bound against adaptive quadrature to 1e-8
(`test:323-358`). By hand I checked the level ratio, including the top level (`law.py:260-269`),
and the closed-form shift ratio. I also checked that $S(t)/S(k)$ equals the hazard-form
coefficient (`test:187`). The 120 nodes reach about ±15 scales. The tail integrands $r^2\varphi$
shift the Gaussian by only 1.3 scales, so the quadrature converges. The exact-sample fit returns
every levels truth to 1e-7 (`test:221-224`).

**2. Positivity.** It is checked over all eight strata (`law.py:806-837`, `test:256-278`). The
ratio is never clipped. `hazard.py:1532-1537` divides the numerator by the bounded cumulative,
`ratio_trim` defaults to `None` (`estimator.py:4487`), and `g_bounds=(0.01, 1)` reads only the
denominator. On the continuous laws that denominator is the retention: at least 0.64 over the
central 99.9%, and about 0.37 even ten scales out. On `levels` the smallest $gG$ is 0.028
(`test:265-267`). So no weight is truncated on any law, tails included. The real tail problem is
binning (finding 1).

**3. Controls.** None is degenerate.
- Shrunken SE at 0.70 is checked (`test:630-643`), and the noise control at √2 against an upper
  edge of 1.10.
- Both-wrong: the exact gap is 3.44 SE, discriminated at spreads 1.0 and 1.5 (`test:394-403`).
- Untargeted arm: the gap is 3.47 SE (`test:645-652`). The Gaussian gap is 5.46, solved
  independently (`test:534-539`).
- Pointwise joint control: from the IC correlation of an n = 20,000 fit, joint pointwise coverage
  is 0.673 (levels) and 0.674 (`gaussian_density`), well below 0.95.
- Power is about 1, which is trivial but legitimate.
- Positive arms pass at bias 0 with probability at least 0.99, and at the pilot bias
  (`test:690-747`). This fixes design-review-d finding 5.

**4. Laws.** Replacing (i) is justified. `survival_point._dropout` is linear on the probability
scale (`src/cleverly/datasets/survival_point.py:98-106`), and the replacement keeps the dose on
0..5 and the policy. Running (iii) on the classifier route only is acceptable, but the stated
reason is wrong (finding 4). Running (iv) at T = 1 is forced by the container (rev 2.5), so the
mixed-node cell exercises only the splice and the mixed ratio. Plan rev 2.6 should record all
three deviations.

**5. Sizes, seeds and red cells.**
- R = 4,000 comes from the arm-pooled rule over 10 arms (`test:654-667`). It skips once the pilot
  lands, which fixes design-review-d finding 3. Primary = 1,600 is a placeholder that the rule
  replaces (`test:749-785`).
- Every seed stream is distinct within the study and against registered studies (`test:888-912`).
  `hazard-msm` is unregistered, so the test misses it. I checked it by hand: seeds
  20261117/2026111701 against 20261119/2026111901.
- The calibration reading is verbatim (`regenerate.py:25-29`).
- Code reads every gate (`properties.py:902-924`).

**6. Runner path and cost.** Timings on one core at n = 2,000:

| fit | seconds |
| --- | --- |
| `levels` | 1.7 to 2.3 |
| `gaussian_density` | 1.0 to 1.6 |
| classifier | 1.1 to 1.6 |
| cross-fit | 1.2 to 1.9 |
| `vector` | 0.55 to 0.8 |
| banded | +0.1 to 0.7 |
| iterated-mean | 0.2 to 0.3 |
| `levels` at n = 1,000 | 1.1 to 1.5 |
| `levels` at n = 8,000 | 7.4 to 9.1 |

| phase | core-hours |
| --- | --- |
| calibration pilot (5 × 8,000) | about 14 |
| other pilots | about 0.6 |
| properties | about 16.5 |
| primaries | about 2.2 |

The builder's 16 + 18 is sane and matches the plan's 35. On 4 cores that is about 4 h wall for
the pilot (5 labels of 0.5 to 1.1 h, each committed) and about 5 h for the declared run. The
declared run checkpoints per replicate through the shared harness. The pilot restarts per label
(`pilot.py:6-8`). The work order is stated in `regenerate.py:9-12`.

## Findings

### 1. Blocker: the binned density route mis-weights the Gaussian tail and does not shrink with n

The study's EIF can be evaluated per unit (`Law.unit_curve`), so I compared each fit's influence
curve with it on the same draw:

| route | n | SD(IC − EIF) / bound |
| --- | --- | --- |
| classifier | 2,000 | 0.04 to 0.12 |
| classifier | 20,000 | 0.02 |
| `gaussian_density` | 2,000 | 0.17 to 0.71 (median about 0.3) |
| `gaussian_density` | 20,000 | 0.11 and 0.29 |
| `vector` (density, mixed node) | 2,000 | 0.10 to 0.44 |

Halving δ does not help (0.23 to 0.58). The error comes from the top dose ranks, where the true
$r$ is 5 to 8. The quantile tail bins there are wider than δ, so $a$ and $a-\delta$ often share a
bin and read $r = 1$; the sample maximum reads 0.008 against an EIF of 5.15. Elsewhere the ratio
is off by a factor of about 3. The $K \propto n^{2/3}$ argument (`oracle_density_bins.py:1-15`)
assumes a bounded dose. Here $r$ grows exponentially in the tail.

On the same draws the density SE is 4 to 9% above the classifier SE. The targeted estimates of
the two routes differ by 0.3 to 0.7 SE, with correct and with wrong hazards. As a result, every
`gaussian_density` and `vector` cell partly measures binning: calibration with its two derived
controls, the band, the `mechanism_correct` robustness cell and the difference family. Such a
cell can turn red without any hazard defect. The positive arm reads its bias against 0.108 SD,
and `test:707-731` leaves only about 0.04 SD after its +1/√200 margin. This also explains why
`test_a_large_fit_reports_the_bound` covers only `levels` and `gaussian_classifier`
(`test:371-377`).

**Fix, before the pilot's `calibration_gaussian_density` and `calibration_vector` labels:**
- Add `gaussian_density` and `vector` to the large-fit test.
- Add a design test that SD(IC − EIF)/bound on each route falls with n, or stays within 0.05 of
  the classifier's at n = 2,000 over at least 20 draws.
- Gate the density route on a law inside its regime: a truncated Gaussian dose with
  `Shift(δ, cap=upper)`, so the ratio is bounded. Truths by quadrature over the truncated law
  and the capped map.
- Move `vector` to the classifier route at the mixed node.
- Keep one reported, ungated density-route row on the current Gaussian law that shows the error.
  Open a roadmap row against the shipped density route, so the change is disclosed rather than
  hidden. The levels, classifier and cross-fit pilots can run now.

### 2. Major: the fits-differ test will fail as soon as its pilot is committed

`test:824-831` asserts both floors. The builder's scratch reads paired ratios of 0.030 to 0.038
and 0 decreasing curves out of 200. The declaration commit must skip no test, so it cannot land
with this assertion.

**Fix (owner replaces the requirement):** turn the test into a reported reading. Assert that the
pilot is complete and finite, and record the ratios, the decreasing share with its interval, and
both fits' coverage and SE ratio. Reword `fits_differ_reading` (`properties.py:297-328`) and
`hazard-mtp.md:125-131` to cite the committed pilot, not "a scratch run".

**If the owner keeps the requirement, this becomes a redesign.** The fix from design-review-d
does not separate the fits here (0.017 to 0.019): the hazard and iterated-mean regressions that
omit W have nearly the same limit. A first-order difference needs regressions misspecified
differently, for example iterated-mean regressions on W without the dose against `NoWLogistic`.
The 0.10 decreasing-share floor is unreachable with parametric regressions (rev 2.3).

### 3. Major: the wrong-hazard configurations skip the mixed node and cross-fitting

The weighted loss enters the point estimate only with a wrong hazard. Those configurations run
on `levels` and the two one-fold Gaussian routes (`properties.py:339-361`). `gaussian_crossfit`
and `vector` appear only with a correct hazard, where a ratio error is second order.

**Fix:** add `gaussian_crossfit` and `vector` (on the classifier route, finding 1)
`mechanism_correct` robustness cells at 1,200 draws, about 0.8 core-hours together, with
positive-arm checks from their own wrong-learner pilots. The `vector` gap is already computed
(3.53 SE).

### 4. Minor: the cross-fit justification names the learner, not the code path

`hazard-mtp.md:77,140` says the density learner "reads the whole sample". The real argument is
that the shifted-dose cross-fitting (`cross_fit_predictions(..., predict_designs=)`) does not
depend on the ratio route. **Fix:** say so, and record it in plan rev 2.6.

### 5. Minor: randomizer and held cells are never exercised

All three policies are deterministic. No level cell is empty at n = 2,000, and continuous cells
are keyed (node, cause). **Fix:** add a two-branch randomizer regimen to the `levels`
exact-sample design test (`_exact_fit`, `mechanism_correct`, compared with an exact truth, about
2 s). State in Limitations that held cells rest on `tests/unit/test_hazard_mtp.py`.

### 6. Minor: every warning is suppressed and convergence is never read

`canonical_hazard_mtp.py:331-333` and `pilot.py:175-176` ignore all warnings. No row reads
`regimen_fit.hazard.converged`. **Fix:** filter only the uncapped-shift support warning, and
record `converged` per fit. Treat an unconverged fit as a recordable failure.

### 7. Minor: the general red-cell route is wider than the calibration bullet

`regenerate.py:14-19` sends any red that "the diagnosis finds is not a defect" to `reporting`.
For calibration that is looser than the verbatim three conditions at `:25-29`. **Fix:** add
"except as the calibration bullet narrows it".

### 8. Minor: the shared allow-list edits bundle part (d)'s rows

The uncommitted CSV, `SYNTHETIC_MODULES` and `UNCOMMITTED_MODULES` edits add both `hazard_msm`
and `hazard_mtp` rows. The `hazard_msm` reason still says "control rung", which design-review-d
finding 6 asked to change. **Fix:** after the owner's OK, land each part's rows with its own
branch, so the second merge does not duplicate them.

### 9. Nit: two small gaps in the design test

The seed test misses the unregistered `hazard-msm`; import its record explicitly. The risk-arm
bounds of the Gaussian laws have no adaptive-quadrature check; extend `test:323-358` to them.

## Verdict

**Fix then run.**
- Finding 1 blocks the `gaussian_density` and `vector` pilots. The `levels`, classifier and
  cross-fit calibration pilots can run now on their own seeds.
- Findings 2 and 3 must be fixed before the declaration commit; finding 2 depends on the owner's
  decision.
- Findings 4 to 9 must be fixed before the declared run.
- If the owner keeps the fits-differ requirement, the verdict becomes **redesign** for that part.

## Re-review (5c215aa..c53cf1e)

Reviewed 2026-11-13. The design test passes: 56 passed, 18 skipped because the
calibration, wrong-learner and fits-differ pilots are missing, 16.8 s on 4 workers.
`test_method_evidence -k "DeclaredRules or PropertyDifferential or verdict_writer"` passes (10),
and so does `test_study_provenance` (139). The builder's log claims hold up:

- The vectorized `efficiency_sd` and `truth` match the 5c215aa module to 3e-16 on every old law
  and target. That is tighter than the 1e-6 claimed.
- Three `ic_gap` rows recomputed from the committed code reproduce the committed `pilot.csv.gz`
  to 6 digits.
- Truncated-law fits on one core at n = 2,000 take 1.4 to 2.2 s, so the builder's total of about
  34 core-hours stands.

**1. The blocker is fixed, and honestly.**
- *The learner does not bypass the code under test.* The truncated-normal learner
  (`hazard_mtp_law.py`, `_truncated_fit`) only answers the binned-hazard queries, as the old
  Gaussian learner did. The shipped code still does all the rest: it chooses the quantile bins,
  turns them into a density (`density_at`), and computes the capped shift ratio (`_shift_ratio`,
  including its held-unit term, which no earlier cell reached). A correctly specified learner is
  the study's convention on every route, so this is fair.
- *The weakness is disclosed.* The untruncated route stays as a reported row, the design test
  asserts that it fails, and the evidence page states the limitation (`hazard-mtp.md:104,176`).
- *Truths and bounds on `truncated` are independent and correct.* The test writes its own pieces
  of the truncated density, the capped map and the ratio (`test:111-200`). It checks the truths by
  adaptive quadrature that splits at the kink points (1e-10), and both the risk and contrast bounds
  to 1e-8 (`test:368-411`). I checked the law's ratio $g(a-1)/g(a)\cdot 1\{a\ge 1\} + 1\{a>4.5\}$
  and the hold above the cap against the package's `Shift(cap=)` semantics. They agree.
- *Spot fits behave.* Two draws per configuration landed within 0.4 SE of the truth with a correct
  hazard or a correct mechanism. The plug-in with the wrong hazard missed by 4.8 to 5.2 SE, which
  matches the stated 4.79.

**2. The `ic_gap` bounds are meaningful and read by code**
(`TestTheInfluenceCurveGap`, `test:462-540`). The substantive rule is the fall:

| route | gap at n = 2,000 (median) | gap at n = 20,000 | ratio |
| --- | --- | --- | --- |
| gated fits | 0.08 to 0.21 | — | 0.25 to 0.41 |
| `untruncated_density` | 0.307 | 0.260 | 0.85 |

The gated ratios are close to the root-n value of 0.32, and the rule requires at most 0.5. The
untruncated witness fails it. The absolute bounds of 0.30 and 0.10 were evidently set after the
scratch pilot: `levels` reads a maximum of 0.290 against 0.30, and the untruncated median of 0.307
sits just above it. They are loose sanity bounds, so say so in the docstring. The n = 20,000
reading rests on one draw, but its margins are 2.5 to 7 times the bound. The n = 40,000 SD/bound
readings are 0.982 to 1.005.

**3. Still open from the first review**
- **Minor.** `regenerate.py` says the untruncated miss is "owned by its own row", but no roadmap
  row exists. Plan rev 2.6 is also not written; it should hold the law deviations, the truncated
  route and the fits-differ decision. Open the row and write the rev before the declaration
  commit.
- **Minor.** The allow-list edits still bundle part (d)'s rows in the working tree. Split
  patches exist in the builder's scratchpad. This waits on the owner.
- **New, minor.** `EXPECTED_WARNINGS` (`canonical_hazard_mtp.py`) drops `SparseInfluenceWarning`
  for every fit, but the reason it gives applies only to the untruncated row. Uncount it only for
  `untruncated_density`, so it shows up if a gated fit ever raises it.
- **New, nit.** The seed test asserts that `hazard-msm` is unregistered (`test:1125`), so it will
  fail on the day part (d) registers. Take the union of the slugs instead.

Everything else is closed: the fits-differ reading is reported only, the cross-fitted and vector
`mechanism_correct` cells exist, the randomizer has an exact witness, the held-cell limitation
is stated, the red-cell route is narrowed, the hazard-msm seeds and the risk bounds are checked,
and the cross-fit reason is reworded.

**Non-converged fits.** Counting them is right. Turning each one into a failure would charge the
known reporting floor near 1e-8 (plan rev 2.5) as a lost replicate. But the reading should
declare a threshold, and a 0/1 flag cannot tell a 1e-9 miss from a walk that stalled at 1e-3.

Fix:
- Record each fit's final relative score beside `converged`.
- Declare in `regenerate.py`: a fit that does not converge and has a final score above 1e-6 is a
  recordable failure under the 0.01 bound.
- Declare that a cell with more than 1% of its fits non-converged is a defect suspect, whatever
  their scores.
- Add `nonconverged_fits` to the evidence page's cell table.

**4. Which pilots may run now.** All `calibration_<fit>` labels and all `wrong_learner_<fit>`
labels; the laws, learners and seeds they read are final. The `fits_differ_*` labels are cheap
(under 0.5 core-hours) and can run too. Rerun them if the owner keeps the requirement and the
family is redesigned. The `ic_gap` label is committed.

**Verdict: run the pilots now.** Before the declaration commit, three things are left:
1. the non-converged threshold above;
2. the roadmap row and plan rev 2.6;
3. the owner's decisions on the fits-differ requirement and the allow-list split.

The two new minors (the warning filter and the seed-test assertion) can land with the
declaration.

## Re-review 2 (HEAD ac2032c): wrong-learner positive-arm sizing

**Verdict: sound, with four conditions.** Extending the pilot is legitimate sizing before the
declaration. It does not buy replications after a verdict, because no declared cell has run and
the margin stays at 0.25 SD. Moving `CALIBRATION_REPLICATES` to 4,400 and `PRIMARY_REPLICATES` to
2,400 from the pilot is what the design test asks for.

**What the committed rows say.**
- Bias/SD is read on the gated estimand, the contrast at t = 5. It is not read on the t = 1 risk,
  where the hazard fit and the iterated-mean fit are almost the same estimator.
- The two fits share the bias at t = 5 as well. On the `fits_differ_mechanism_correct` draws the
  hazard fit reads -0.027 and the iterated-mean fit -0.026 (correlation 0.9999, SD ratio 0.999).
  So the shared-bias argument holds on the gated cell and not only at t = 1.
- Those 200 draws use the same configuration as `wrong_learner_levels`: the `levels` hazard fit,
  `mechanism_correct`, n = 2,000. They read **-0.027**, against **+0.104** on the wrong-learner
  stream. Each reading has an SE of about 0.07, and the two lie 1.9 SE apart on opposite sides of
  zero.
- The pooled levels reading is about 0.04 ± 0.05. That fits a small finite-sample bias, and the
  exact sample already shows that the limit is the truth at 1e-7
  (`test_every_positive_limit_is_the_truth`). The failure is mostly Monte Carlo noise in a
  200-draw pilot that is read at bias + 1/√200.

**Conditions (record them in rev 2.7 before running the extension):**
1. **Pre-commit the rule.**
   - The 800-draw reading is final: no further extension and no change of reading after it is
     seen.
   - Each arm's replicate count is `max(1,200, smallest multiple of 400 that passes at
     |bias| + 1 SE)`, with no cap.
   - The 1,200 floor keeps the arms that read near zero (the classifier routes, `vector`) at
     their declared size.
   - If any arm needs more than 4,000, stop and diagnose that arm before declaring.
2. **Pool the levels reading with the `fits_differ_mechanism_correct` draws.** They are the same
   hazard fit on a recorded pilot stream. Declare the pooling before reading the extension, which
   gives 1,000 levels draws. Leave out the coordinator's fresh-seed scratch runs, including the
   oracle-mechanism run: they are diagnostics, not pilot streams.
3. **Add an n-scaling check for `gaussian_density`.** The truncated density route has no
   exact-sample witness and no iterated-mean comparison. Its 0.099 could be the binning term,
   whose bias/SD falls only like $n^{-1/6}$ under `oracle_bins`.
   - Before the declaration, run a pilot label `wrong_learner_gaussian_density_8000`: 200 draws
     at n = 8,000, about 0.5 core-hours.
   - Read bias/SD against the n = 2,000 value. If it does not fall, that is a defect suspect for
     the route cell, not a sizing question.
   - Write the result into the red-cell reading of the `gaussian_density` `mechanism_correct`
     cell.
4. **Fix the resume claim.** `run()` replaces a label's rows, so `--labels wrong_learner_*` at 800
   draws refits the first 200. The seeds depend only on (label, r), so those rows come out the
   same. State that, or check that the first 200 rows match the committed ones bit for bit. The
   cost is about 0.5 core-hours either way.

**Wording for (c).** Say the bias is "shared by the iterated-mean fit on the same draws at the
gated contrast (t = 5)", and cite the pooled reading with its SE. Do not cite the t = 1 figure.

Larger n for these arms is not needed. The bias is about 0.05 SD and well inside the 0.25
margin, and a bigger n changes the law the cells read. A one-sided reading at the 0.99 pass
probability without the +1 SE would be looser than the declared rule, so keep the +1 SE.
