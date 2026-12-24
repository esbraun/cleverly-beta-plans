# X316 independent review of plan rev 2

**Verdict: amend, then implement. The plan may proceed, with no replan.** The estimands, truths,
influence curves and choice of fresh companion studies are right. Finish the implementation, the
width recount and its smoke, and Wave A pilots under their own design reviews. Before the joint
sizing or any certification, fix findings 1, 3 and 4. Before any G51 run, fix finding 2.

Counts: 0 blockers, 4 majors, 2 minors.

Read at plans `c8db7ccc308`: [plan](plan.md) rev 2, [inventory](inventory.md), [scope](scope.md),
the [Wave A addendum](wave-a-nuisances.md) and the scope of the [width plan](width-plan.md). Code at
cleverly-tmle `b8da26d12e79`, the plan's pin, and main `2239d9229ed`. The findings were formed
before the row's earlier reviews were opened. Those reviews raise none of the four majors; where one
touches the same text, the finding says what is new. This is not a review of the implementation
or a design review of any run.

Every number marked *probe* comes from
[probes/independent_plan_review.py](probes/independent_plan_review.py). It is deterministic, draws no
sample and fits nothing.

## Findings

### 1. Major. The joint sizing step would probably reject its own planned R, and it ties Wave A to Wave D

§5.3 budgets R = 4,800, which is also the largest of its 12 candidates (400 to 4,800). It then
validates on 256 program trials and allows at most 3 calibration-family misses. The plan projects a
joint pass of at least .9773 for 800 interval cells at that R. That is 5.8 expected misses in 256.

| cells | R | joint pass, plan's approximation | chance of at most 3 misses in 256 (*probe*) | misses summed over cells |
| ---: | ---: | ---: | ---: | ---: |
| 400 | 4,800 | .989 | .68 | .011 |
| 800 | 4,800 | .978 | **.18** | .023 |
| 800 | 5,200 | .993 | .91 | .007 |
| 800 | 5,600 | .998 | 1.00 | .002 |

- The table treats cells as independent. Outputs of one fit are dependent, which should help somewhat,
  but no margin is shown. About 400 interval cells (one nuisance arm, all rungs) or 800 (with the
  adaptive arms) is the reviewer's count from the inventory.
- A design that meets the project's .95 target is therefore likely to fail validation. Each attempt costs
  about 1,365 core-hours (USD 30, §5.4), and a retry faces a stricter tail. At j = 2 only 2 misses are allowed.
- The rule does not ask for this. `guide/studies.md`, "Sizing", accepts "the bound that the misses sum
  to at most 0.10" for cells that share draws. The plan's own per-cell calculation already gives .023.
- §8 lets Wave A certify only after the pilots and sizing of every wave, including G51 and G68. The
  first 51 levels then wait on the two most expensive waves.

The earlier review asked for a feasible staged method and checked the binomial cut-offs. New here is
the chance that a good design clears them.

**Remediation.** Give each wave a fixed share of the .10 total before any certification, and within it
at most .05 for the calibration family. Bound each wave by its summed cell misses, computed from its
pilots (at target and predictive) with exact gates. Replay the real bootstrap only for cells near a
boundary, and add the Monte Carlo error of that replay to the bound. This keeps the program-wide
guarantee under any dependence, and Wave A no longer waits for Wave D. If the joint simulation stays,
extend the candidates to at least 6,000 and choose the trial count so that a design at the intended
joint pass clears validation with probability at least .9.

### 2. Major. The G51 theory hold cannot be cleared as written, and the plan never says so before spending

The §2 identity is correct. The reviewer rederived it, and p_4 at W = (4,4) is .0030355. But §2 requires
"negligible bounding remainder at root-n scale" and rejects a small numerical value.

- With the wrong hazard and known mechanisms, the term tends to a fixed number that is generally not
  zero once the floor binds with positive probability. Multiplied by √n it grows. So the condition is
  generally false there, not merely unproved.
- With both nuisances consistent, the term is the hazard error (order n^(-1/2)) times a fixed weight on
  the binding region. It is first order as well.
- On L-S both covariates are unbounded. The floor can bind at every visit except visit 1 with a
  known .5 assignment. Read literally, 14 of the 16 new levels are held whatever the runs show.
- `G51` visit 5 stays declared (`_support_rows.py:9391,9479-9480`), though the floor binds more there
  than at any earlier visit. The new rule would hold the milder cases and keep the worst.

The size of the term is known. For any hazard model with values in [0,1], its absolute value is at most
Σ_{t≤k} E[S0(t−1)(1 − p_t/b_t)], because S*(k)/S*(t) and |h*−h0| are at most 1. That is a bound over all
fits, not a simulation (*probe*, mechanisms at their true values):

| law | arm | visit | P(floor binds) | uniform bound | bound / SE at n = 16,000 |
| --- | --- | --- | ---: | ---: | ---: |
| randomized | worse of two | 2 | 4e-19 | 5e-23 | 1e-20 |
| randomized | worse of two | 4 | 7e-7 | 1.6e-9 | 3e-7 |
| randomized | worse of two | 5 (declared now) | 1.5e-5 | 6.2e-8 | 1.2e-5 |
| observational | a0 | 3 | 1.6e-5 | 7.9e-7 | 1.5e-4 |
| observational | a0 | 4 | 1.4e-4 | 6.7e-6 | 1.2e-3 |
| observational | a0 | 5 (declared now) | 5.6e-4 | 2.9e-5 | 5.2e-3 |

The SE uses the bounded weights and the true hazard, so it is an approximation. The bound does not use it.

**Remediation.** Replace the root-n wording by a finite-n criterion fixed before the run: the uniform
bound over the SE is at most a stated value at every studied n, and the row's `limits` says that the
claim is for those n and that the term does not vanish as n grows. The known-mechanism rows meet any
sensible value. The estimated row also needs the bound over fitted mechanisms (a neighbourhood of the
truth whose probability is stated) and the changes to the auxiliary scores. Apply the same criterion to
visit 5. If the strict wording is kept instead, do not run G51 levels that it holds, and take the
visit 5 label to the owner of G51 as a possible defect. The G51 configurations are budgeted at 1,350
core-hours, so the decision comes first.

### 3. Major. A green cell does not earn a label in Waves B to D until the width check is planned

The plan predates the design-width rule now on main and never mentions it. An in-sample interval now
reads `supported` only when each regression it reads stays within one column per 50 units, or a studied
design answers it (`src/cleverly/_design_width.py:359-388,863-866`). The Wave A addendum adds this for
Wave A. Nothing does for the later waves.

- Example: the saturated outcome regression on the eight W cells has 7 columns, so it needs 350 event
  units. On the same baseline law `G14.survival` recorded minima of 264, 224, 200, 164 and 132 at visits
  1 to 5 (main, `src/cleverly/_studied_widths.py`). `G14.continuous_time` has one answering design, at
  visit 4 and horizon 4. A design answers only its own or later visits and horizons, so the new levels at
  visits 1 to 3 can pass every gate and still read experimental.
- `G31.competing` and `G30.competing` have designs at horizon 4 only, while the plan adds
  earlier horizons. `G16` and `G31.clustered*` have them at horizon 5 only.
- §5.5 says that a group with all verdicts passing "earns its level". On these rows that is false today.

**Remediation.** In a rev 3, make the addendum's rules general: exact target joins, the 99.5% answered
share, the floor of one event per column, and no spread to old targets. List every in-sample row of
Waves B to D with its role, columns, units and existing designs. Add the answered share to the pilot
readout and to the pass probability, since a cell can fail on it. Add width as a hold reason in §5.5,
and pin the current main.

### 4. Major. A learner's miss can withhold a level, and no reading separates it from an estimator defect

§5.1 adds an adaptive fit beside the correct one. §3 puts nuisance arms in the same disposition group,
§5.5 requires every positive green, and the addendum gives each adaptive arm full gates and holds the
level across arms. §5.1 also says "No learner gate or certification". Both cannot hold. If the adaptive
arm goes red because its learner missed the rate, a learner's behavior withholds the label of a row whose
correctly specified arm passed.

`guide/studies.md`, "Nuisances in estimator studies", gates the correctly specified arm. It asks the
adaptive arm to report its nuisance error "so a learner miss can be told apart from an estimator defect".
The nuisance standard, point 3 (`guide/science.md`), keeps a learner's behavior out of every gate. The
earlier nuisance review checked the learners and the rate argument, not this reading.

**Remediation.** Declare the reading of a red adaptive cell before any certification:

| nuisance error of the adaptive arm | correct arm | disposition |
| --- | --- | --- |
| in the declared rate regime | green | estimator suspect: diagnose, hold the level |
| outside it, by a numeric rule fixed from the pilot design | green | publish the red cell, license on the correct arm, name the learner and the miss in `limits` |
| either | red | §5.5 as written |

Fix the numeric rule from theory (the scaled product of errors), never from the coverage result, so the
second line cannot excuse a real defect. Never drop or recolor the adaptive cell.

### 5. Minor. The controls sit far from the gates they test

§5.3 moves estimates by 1 SD against a bias gate of .25 SD, and endpoints by 2 SD against a coverage floor
of .92. These controls show that a gross failure is caught, not one near the margin. Tighter ones cost no
fit. A .5 SD shift clears the bias control by more than 7 Monte Carlo SDs at R = 1,600. Endpoints moved
1 SD have coverage .830, with a 99% upper end of .844 at R = 4,800 (*probe*).

**Remediation.** Use .5 SD and 1 SD.

### 6. Minor. The non-H1 stress has no declared reading

§5.1 budgets 900 core-hours for two arms at three sizes, with "no coverage claim or required rejection".
The construction is sound: the shift W1 − 2 W2 runs along the level sets of .6 W1 + .3 W2, and the hazard
residual varies in that direction. But the study could finish without anyone being able to say whether it
saw the term. `guide/science.md` asks for one such cell "so the evidence can see the term".

**Remediation.** Keep the role diagnostic. Compute the first-order term by quadrature, and declare the
paired displacement against the known-factor arm that counts as seen, with its power. One size with power
at least .9 answers the question. State what the other two sizes add, or drop them.

## Checked, no finding

| claim | verdict |
| --- | --- |
| §1 scope against `_measured_targets` (`_support_rows.py:9368-9510`) | The missing levels match the declarations for the rows compared by hand, including the G29 cause asymmetry, the shared first-visit prefix of rule and always, and the point-only G50 and G65. The target changes on main since the pin are in G42 only |
| §1 companion studies, not new cells in old ones | Right. Old records did not store these levels, and past verdicts stay as they are |
| §2 estimands, weights, competing risks, held plans | Right. A level's error cannot be read from a difference |
| §2 clipping identity, sign and witness box | Right. The box binds in full at visit 4, and the inactive box does not |
| §5.3 table | The four rows reproduce: accepted counts, both miss columns and the joint column to .0002 |
| §5.3 local displaced-interval family | Needed. The shared dispatch is a closed list (`property_verdicts.py:1256-1268,1547-1560`) |
| §5.5 finite-sample reading | Matches `guide/studies.md`, "Red cells" |
| §6 plots and assessment | Right. No new method, key or operation |
| §9 open decisions | Agree with all three |

Not rechecked: each law and line anchor of Waves C and D in §5.1, and the sparse-history expectations in
§5.2. Their design reviews must cover them.

## Cost, for planning

The §5.1 allowances for one nuisance arm add up to about 5,425 core-hours, or USD 118 at the plan's own
rate (*probe*). Of this, G51 is 2,250 and G68 is 1,600. Pilots beyond the allowance, adaptive arms and
sizing come on top. That is more than two months of the shared cap, so these runs cannot fit in
December. Findings 1, 2 and 6 decide much of the total. Settle them before booking, and never save by lowering R.

## Next steps

1. Write rev 3 with findings 1 to 4, and get a repeat review of the changed sections.
2. Continue the width recount, its smoke and the implementation meanwhile. None depends on these findings.
3. Certify Wave A first under its own share of the miss budget.
4. The library change still needs its own independent review before its PR merges.
