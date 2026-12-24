# X326 plan review 3, rev 3

**Verdict: amend then implement.** Read at plans `fd637fce`, code at cleverly-tmle `856bc1a3`, 2026-12-24.

Counts: 0 blockers, 1 major, 2 minors, 3 nits.

The theory, the inner side and the interface are right. The one major is the new rule for an adaptive cell with a predicted shortfall: it
drops a gate that the guide says must stay. All fixes are changes of text.

## Findings 16 to 25

| finding | does the fix hold? |
| --- | --- |
| 16, two harnesses | yes. The inner formula is right, and both harnesses can build both sides from the new function. One word on the margin: finding 30 |
| 17, red adaptive cell | yes for the comparison with the pilot, which is gone. The diagnosis is well defined, because the three columns specify both nuisances of the adaptive law correctly. A red that stays has no owner: finding 26 |
| 18, who may cut a claim | yes for the parametric cells. The new text for the adaptive cells breaks a sizing rule: findings 26 and 27. The remedy for a "large" fit cannot be built as written: finding 28 |
| 19, losses to the shipped rule | yes. The sentence on the carried multiples is right too: .855 is the lowest of the five on the rarest law |
| 20, cap on p/n | yes. No section still uses it as an axis |
| 21, several splits | yes. The half-width is added to the median end, in sections 2, 3 and 4 |
| 22, zero strength | yes. q = 0 removes the cross term as well, so the value of r does not matter there |
| 23, red "large" cell | yes |
| 24, interval of the probe | yes, up to two nits: findings 29 and 31 |
| 25, nuisance figures | yes. Every figure in the paragraph matches `pilot.csv`, and the 1,700 old rows are unchanged |

## Verified claims

| claim | verdict |
| --- | --- |
| inner side: the other distance of each part, with the same c and r | right. A larger bias moves the lower end down, so its upper limit needs the lower distance of the bias term. With d = z se(phi_psi) and q = z S se(phi_b) the half-width equals z se(phi_s) at both ends |
| two-sided interval from the outer and inner sides | behaves as expected in a simulation of `ey1` (40,000 draws a row, no covariates, nominal .95): .948 to .951 at a mean of .6, n = 2,000, multipliers .274 and .707; .942 to .950 at a mean of .9 and .707; .947 and .953 at a mean of .05 and .274. With about 12 events in the arm it falls to .908 at the lower end at .707. No row and no harness cell is there |
| `_clamped_limit` has what the function needs | yes: the median end, the scale of the bias on each split, the one variance operator, the leverage factor and the margin. The clamp stays after it |
| the harnesses have what it needs | yes: `end_variance` (learned rule) and `influence_variance` times the leverage factor (study D) each apply to the estimate's curve, the bias curve and their sum. The study's clamp acts on the outer side only, before and after |
| .67 and 90.7 of 391; .22 and 1.05 of 520; 1.05 to .64; .42 to .28; .76, .36, .70, .32 | match `pilot.csv` |
| the size table and .987 | reproduced. `size.py` does not read the new `glm, errors stored` rows |

## New findings

### Major

**26. An adaptive cell with a predicted shortfall loses its gate.** Section 5 now says that such a fit "is declared as published diagnostics with
no gate". `guide/studies.md`, "Sizing", says the opposite: "A cell whose pilot predicts a real finite-sample shortfall stays gated: the design
review must approve its diagnosis and owner, and the declaration gives the probability with it and without it; the one without must
reach 0.90." As written, the plan removes a gate because the pilot says that it will fail. It also leaves the cross-fitted rows with no gated evidence
in the rate regime. Section 5's "red cells" has a related gap: a red adaptive cell with a green diagnosis stays red and the row stays,
but no owner is named. `guide/rules.md` accepts a red cell only with a named owner.
*Fix.* Write: "Otherwise the fit stays gated. The design review approves its diagnosis and its owner, and the declaration gives the joint
probability with and without these cells. The one without must be at least .90." In "red cells", add that a red adaptive cell whose
diagnosis is green gets a row in the roadmap's Red-cell owners table.

### Minor

**27. The adaptive shortfall has no threshold, and the diagnosis is too small on the pilot's draws.** "If the pilot predicts a shortfall there" gives no number, while the
parametric cut does. The diagnosis then "runs on the pilot's draws" and asks whether the cell is "red". The pilot has 4,000 draws. At that size a cell
with a true coverage of .965 at .975, which is what section 5 predicts, misses the .955 bound with probability .28, and one at .964 with .41 (`p.py`). So a sound estimator
would often read red on some of the 20 cells, and that "stops the study".
*Fix.* Use the rule of the parametric cut in both places: a shortfall is a 99% interval of the predicted coverage that lies wholly below
.925 at .95 or .958 at .975. On the pilot's draws the diagnosis reads the same interval. The study's band is read only at the study's size.

**28. Halving the cap on p^2/n gives a cap that no cell reaches.** Half of .05 is .025, which is p = 7.07 at n = 2,000 and 14.1 at 8,000. The cells
can have 7 and 14 covariates, and both give .0245. A cap of .025 is above its cells' largest value, so the containment test of section 4 refuses the row.
*Fix.* Write: "a 'large' fit: 14 covariates at 8,000 and 7 at 2,000, and the cap of its row is .0245, the value of its cells." Say
for the first two remedies that the cap follows the cells too: 5 covariates at 2,000 and 10 at 8,000 give .0125.

### Nits

**29. The reason for the probe names a strength that is not gated.** "By up to .10 at .707, which the learned-rule study also runs" reads as if that study gated a coverage
at .707. It does not: `NECESSITY_STRENGTH` serves `rule_bound_necessity`, which compares centers. Its gated coverage, and study D's, are read at .274 or below. The figures .015 and .10 are also those of
the parametric fits only. Over all fits the largest differences are .018 and .136, both with the first adaptive learner.
*Fix.* "In the parametric fits of the pilot they differ by at most .015 at .274, the largest strength at which either study gates a coverage." Drop the clause on .707.

**30. The inner formula has no margin, but the function takes one for every side.** Section 2 adds m to the outer limits only. Section 3 item 1 passes `margin` for either
side. Both harnesses use a margin of 0, so no number depends on it, but the implementer must guess.
*Fix.* Add "+ m" to both inner half-widths. The margin is an allowance for bias of either sign.

**31. The probe's interval at its largest size is not the one it should be.** The probe's draws are a subset of the committed ones. When it takes all of them, the sum is the
coverage of the repaired limit on those draws, and the sum of the two variances overstates its error. That can call a rerun that the study's own gate would not.
*Fix.* Add: "When the probe has taken every committed draw, the repaired coverage is read by the study's own gate."

## Runs

Scratch scripts are in `/tmp/x326rev3` on the review machine: `inner.py` (inner side), `num.py` (`pilot.csv`) and `p.py` (miss probabilities at 4,000 draws). `size.py` ran as committed.
I fitted no estimator draws and ran no test suite.

## Remediation (rev 4, 2026-12-24)

Every finding is adopted.

| finding | what changed | where |
| --- | --- | --- |
| 26 | the adaptive cell stays gated, with an approved diagnosis and owner and both joint probabilities; a red one whose diagnosis is green gets a Red-cell owners row | section 5, size and red cells |
| 27 | the shortfall and the pilot's diagnosis read the interval of the parametric cut rule | section 5, size |
| 28 | each remedy states its covariates and the cap of its cells | section 5, size |
| 29 | the sentence is limited to the parametric fits at .274 | section 5, moved studies |
| 30 | the margin is in both inner half-widths | section 2 |
| 31 | with every committed draw, the study's own gate reads the coverage | section 5, moved studies |
