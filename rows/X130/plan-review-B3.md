# X130 Part B plan review B3 (rev B3, focused check)

**Verdict: implement.** This is a focused check, not a full review. Rev B3 fixes review B2's M1
and M2 in substance, and m1 to m3 as well. I found two new minor items and fixed both directly in
`plan-B.md`. I also widened Q-ins-C as asked, which lifts G6's pessimistic corner from 0.864 to
**0.995**. No blocking or major findings remain, and implementation can start (`plan-B.md`
section 8, step 2).

Reviewer: Opus plan review, 2026-12-02.

Counts: **0 blocking, 0 major, 2 minor (both fixed here), 1 nit.**

## What I checked and ran

- `plan-B.md` rev B3 (`facafdd`): sections 2.1 (F1 and the padding rule), 2.3 (the default
  functions, right-side components, the moment condition), the T4, T7 and T8 changes, section 5.3
  ("Ladder rules after the pilot", the family table) and section 5.5. Also the remediation table
  in `plan-review-B2.md`.
- `b-pilot/tail/`: `hill.py`, `hill2.py`, `results.txt`.
- `b-pilot/prestudy/`: `prestudy.py`, `passprob.py`, `summary.py`, `summary.txt`, the `.jsonl`
  files and their timestamps.
- Ran 40 more Q-ins-C data sets with `prestudy.py`:
  - seeds 500 to 539, which collide with no earlier run (the pilot used 100 to 119, the extra
    Q-ins-C seeds 140 to 159, review B2's Q-ins 200 to 239 and its Q-ok 300 to 310, the
    pre-study 400 to 439);
  - `OMP_NUM_THREADS=1`, 4 jobs, 29.7 CPU-minutes;
  - outputs `b-pilot/prestudy/ins-C_r500.jsonl` to `ins-C_r530.jsonl` (with `.log` files), and
    `started-review-B3.txt`.

## 1. The Hill reading and T7(h)

**The reading and the test are sound.** The tail index of `Scale(s)` on `N(0.5 W1, 1)`,
`s^2 / (s^2 - 1)`, checks out: `r` is of order `exp(a^2 (1 - 1/s^2) / 2)`, which gives 1.80 at
`s = 1.5` and 2.45 at `s = 1.3`. The measured rates are reproducible from fixed seeds. T7(h)'s
bounds are far from its measured rates: at least 150 of 200 against 0.88, and at most 2 of 200
against 0 of 4,000. Its top-row-share mutation fails as required (0.069).

**Is 2.5 the right threshold? Yes.** The warning's job is not to locate `E[r^2] = infinity`
exactly. It marks fits where the balance test's normal reference cannot be trusted, and that
happens before the second moment diverges:

- At `Scale(1.3)` (index 2.45, finite second moment) the true ratio's level is already 0.067 to
  0.071, so firing on a third of those fits is warranted.
- At `Scale(1.2)` (index 3.27) the level is 0.051 at `n = 1000` and the warning fires on 0.017.
- On D1's lognormal ratio it essentially never fires (0.0003 at `n = 250`, 0 at `n = 1000`).
- A threshold of 3.0 would fire on 0.02 of D1 fits at `n = 250`. A threshold of 2.0 would miss
  half of the `Scale(1.5)` fits.

So 2.5 sits where the test's level starts to break. The warning text says "near or below 2", and
the constant is declared.

**m1 (minor, fixed here). The warning does not explain a given flag, and the warning text
implied that it did.**

- Rev B3's text said "A flag here may come from the ratio's tail". In `hill2.py`'s own counts, the
  warning is present on false flags *less* often than it fires overall:

  | setting | warned, among flagged fits | warned, overall |
  | --- | --- | --- |
  | `Scale(1.5)`, `n = 1000` | 0.057 / 0.094 = 0.61 | 0.90 |
  | `Scale(1.5)`, `n = 250` | 0.038 / 0.130 = 0.29 | 0.75 |
  | `Scale(1.3)`, `n = 1000` | 0.0095 / 0.067 = 0.05 | 0.34 |

- The mechanism is direct. A sample that holds the extreme ratios lowers the Hill estimate and
  widens the sandwich, so it rarely flags. A sample that misses them understates the SE and flags
  with no warning.
- Fix applied: the warning now describes the ratio ("its flags and its passes both carry less
  weight here") and does not attribute a flag to the tail. A new sub-bullet in 2.3 records these
  conditional rates. `validation-methods.md` will say that a flag without the warning is no
  evidence that the tail is harmless, and the design test recomputes the conditional rates.
- Also added to 2.3: the reading is not computed (and does not warn) with fewer than `q + 1`
  positive `r_hat`, or when a tie at `r_(q+1)` leaves the estimate undefined. Fold-average and
  zero-ratio rows otherwise make it undefined.

**m2 (minor, fixed here). The warning was measured on true ratios only.**

- A binned density's ratio near its edges can be heavier-tailed than the truth.
- Fix applied: cell B2 now also prints the warning rate on every fitted ratio it already has (Q-ok,
  Q-drop, Q-ratio-ok, Q-ratio-mis, Q-ratio-int). That gives its false-warning rate on learned
  ratios whose truth has every moment, at no new fits.

## 2. The pre-study's pooling and the high-Q-ok rule

**Declared before any result was read: plausible, but attested rather than verifiable.**

- The rule text says it was declared at 02:52 UTC, four minutes after launch. The file times
  agree: the runs were launched at 02:47:59, `passprob.py` was written at 02:50:57, and the extra
  Q-ins-C job was launched at 02:51:28. Only the end of the run (about 03:34) is recorded.
- The rule was not committed until after the results (`facafdd`), so nothing outside the thread
  proves the order.
- **This does not matter for validity here.** Q-ok read 2 of 50, against a decision boundary
  near 14 of 50, and Q-ok-C read 1 of 40. Any reasonable threshold from 0.5 to 0.99 gives the same
  decision, so the outcome cannot have been steered by when the rule was written.
- Rev B3 also commits to not changing Q-ok's learner and not tuning Q-ins toward a larger gap.
  That closes the forking path that mattered.

**The rule is valid.**

- It is a predictive (Jeffreys) pass probability of at least 0.90 per rule, at the declared 200
  data sets. Falling short leaves the rule printed, not dropped.
- I re-ran `passprob.py` and got its numbers.

**The pooling is valid.**

- Review B2's `lp.py` and `prestudy.py` define the Super Learner Q-ok identically. I compared the
  `SuperLearner(...)` lines: degree-2 GLM, ExtraTrees with 40 trees, leaf 10, `random_state=0`,
  3 inner folds, 5 outer folds.
- They use the same law code and seed mapping (`default_rng(50000 + s)`) and distinct seeds.
- The two batches differ (2/10 against 0/40, Fisher exact p about 0.04). That is at the edge of
  chance for counts this small, and the decision does not depend on it: the 0/40 batch alone
  gives a stronger G5.

**N1 (nit, not edited).** `summary.py` reads every `*.jsonl` in `prestudy/`. With my new files
present, its row labelled "Q-ins-C, extra (140-159)" now counts 60 data sets: the 20 extra seeds
plus my 40. Restrict that row's glob to `ins-C_a.jsonl` and add a row for `ins-C_r5*.jsonl`
before the summary is regenerated. The pooled row is correct as it stands.

## 3. The m1 to m3 fixes

- **m1 (declared dose mechanism).** Removed throughout. The only remaining mentions are the
  line in 1.2 that cites `known_mechanism.py:129-135` and assigns the case to X63, and the change
  summary. **Fixed.**
- **m2 (right-side components).** 2.3 now states that treatment-component columns are evaluated
  at `d_c`'s values with the observed standardization constants. T7(i) is a good witness: a policy
  setting a binary `F = 1` has true ratio `1{F = 1} / P(F = 1 | ...)`, so reading the observed `F`
  on the right side gives `E[h(F)]` against `h(1)`, a nonzero gap. **Fixed.**
- **m3 (empty or one-class kept set).** The padding rule is deterministic in `(seed, u)`,
  recorded in `padded_units` and reported in drift's reading. The cost (a padded fit can keep a
  unit its sibling drops) is stated. T4's 3-of-200 atom case has a mutation that raises.
  **Fixed.**

## 4. G6's pessimistic corner after 40 more Q-ins-C data sets

| Q-ins-C data sets | `rho > 1` rejections | CP 95% interval | median `rho` | mean `log rho` (SD) | s per data set |
| --- | --- | --- | --- | --- | --- |
| review B3, seeds 500 to 539 | 20 of 40 | 0.34 to 0.66 | 1.128 | +0.124 (0.058) | 45 |
| pooled (pilot 100 to 119, extra 140 to 159, review B3) | **38 of 80** | **0.362 to 0.590** | 1.124 | +0.119 (0.056) | 41 |

Using `passprob.py`'s conventions (Clopper-Pearson-disjoint at 200 data sets each, 40,000 draws),
against Q-ok-C at 1 of 40 (CP upper 0.132):

- predictive pass probability **1.000** (was 0.999);
- pessimistic corner **0.995** (was 0.864, which I reproduced as 0.865).

The new seeds read in line with the earlier ones (0.50 against 0.45), so the gain comes from the
narrower interval, not from a luckier draw. G6 was already gated under the declared rule before
these seeds ran, so adding them changes no decision; it only tightens the stated probability. The
family product at all conservative corners rises from about 0.81 to about 0.94. The product at
the point values is unchanged (about 0.979).

## Edits made to `plan-B.md` (not committed)

1. **Rev B3 change summary** (top of file): Q-ins-C is 38 of 80, G6 is 1.000 predictive, and its
   corner is 0.995.
2. **2.3 "Moment condition":**
   - the warning text no longer attributes a flag to the tail (m1);
   - a new sub-bullet gives the conditional rates and their mechanism (m1);
   - a new edge-cases sub-bullet covers too few positive values and ties.
3. **5.3 cell B2:** a new "Printed" bullet gives the warning's rate on the fitted ratios of B1 and
   B2 (m2).
4. **5.3 "Pre-study result":** the review B3 seeds, 38 of 80, G6 0.995 at the corner, and the
   note that the gate decision did not depend on these seeds.
5. **5.3 family table:** the G6 row reads 1.000 (0.995), and the all-corner product reads about
   0.94 (0.81 before).
6. **5.5 pre-study table:** a review B3 row and the pooled row at 80 data sets.

## Implementation

Implementation can start. Follow section 8's order: F1, F2 and T2 to T5 first, then the density
module, then the observation-process and cluster fixes, then the refusals and the docs. Before
the declaration, the design test must reproduce:

- the Hill warning rates and their conditional rates;
- the balance levels;
- the pre-study pass probabilities, including the 80 Q-ins-C data sets.

The study design review (`guide/studies.md`, step 2) still runs on the study code once it is
written.
