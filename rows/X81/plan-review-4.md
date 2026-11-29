# X81 plan review 4

**Verdict: amend then implement.**

Read: `rows/X81/plan.md` rev 4 at plans `e76daf5d` (rev 4 commit `3f7cbe78`), with
`git diff d0be2089 3f7cbe78 -- rows/X81/plan.md`, review 3 (`rows/X81/plan-review-3.md`) and its
remediation table, `guide/studies.md` "Sizing", and `tests/studies/mtp_study_tools.py` at
cleverly-tmle `197a7f5c`. Only the sections the remediation touched were re-reviewed (2.4, 3.4,
5 intro, 5.1, 5.3, 7, 8 item 3). Section 9 did not change. Eric's Q1 decision, the guide's
red-row reading, and the findings of reviews 1 to 3 judged fixed are not re-raised.

Counts: blocker 0, major 1, minor 2, nit 0.

Each command below was run from `/home/user/cleverly-tmle` with `.venv/bin/python`. This review
adds one script, `rows/X81/proto/review4_checks.py`.

## Review 3 findings

| finding | fix verdict | note |
| --- | --- | --- |
| 1 (major) sizing stops one time in four; R rests on duplicate dilution | right in its main parts; one part departs from the guide | The fresh-frame extension, `per_arm_replicates` over the 7 distinct cells, the larger-R rule, the shift only where resolved, the ±0.01 trigger, "no R: back to review" and the simulated P(no R) criterion are all adopted, and every figure reproduces (Checks). The two-stage design is sound: the sizing frames are on their own stream and publish no row, so stopping on the sizing data cannot bias a study verdict. But the remediation also turned the per-arm screen and `OFF_MEAN` into recorded diagnostics with no consequence. That drops the guide's "diagnose a confirmed departure before the declaration", and the stated reason is wrong for the screen (new finding 1) |
| 2 (minor) the rerun does not rerun the duplicate check | right and complete | Step 4 runs the check at the declared R on $z_j$ and $P$, and step 5 stops below 0.95 at any stage. In the script, `procedure` calls `dup_check(z, pilot, R)` at the R it declares. No simulated run stopped on it (Checks) |
| 3 (minor) 2.4 step 2 bounds the target; $R_{3,n}$ is not a norm product | right; one step still claims a little too much | The split of step 2 into the target's distance (nesting, tower property, $L_2$ contraction) and the learner's error on the clipped index (an assumption at that bound) is correct. The identity of step 3, $H^r_n - H^r_0 = (\bar Q^r_n - \bar Q^r_0)/g^*_n + \bar Q^r_0 (g_0 - g^*_n)/(g^*_n g_0)$, is correct, and so is the bounded-$Y$ constant. Treating $R_{3,n}$ apart as an empirical-process term is correct. The Donsker clause covers only $g_n$, though, and $D_{H^r_n}$ also holds the reduced learner on the clipped index (new finding 3). 3.4, 5.3 and the section 7 PR 4 row carry the new wording consistently |
| nit 1 docstring anchor | fixed | `fluctuation/mechanism.py:730-737` is the branch `if not np.any((raw < lower) \| (raw > upper)): … return plain` |

## Checks

**5.1: the declared procedure at today's readings and its operating characteristics.** All
reproduce exactly.

```
$ SIMS=0 .venv/bin/python /home/user/cleverly-beta-plans/rows/X81/proto/rem3_sizing_design.py
gate readings: min 0.9695 max 1.0246; groups 7; sims 0; tau moment estimate 0.0160
per_arm_replicates at the 2,000-draw input alone: R None, family at R_MAX 0.8978
the procedure at today's readings and a pilot of 6000: R 13200 (ok); pooled 20-row rule R None; duplicate check at R 0.9874
the procedure at today's readings and a pilot of 14000: R 9200 (ok (screen recorded)); pooled 20-row rule R None; duplicate check at R 0.9854
(4.7 s)

$ SIMS=500 SCEN=taumom .venv/bin/python …/rem3_sizing_design.py   (abridged)
P(no R) 0.018; P(no R | every true ratio in [0.95, 1.05]) 0.010 (P(sizeable) 0.984); P(second stage) 0.082; {'ok': 345, 'ok (OFF_MEAN recorded)': 12, 'ok (screen recorded)': 106, 'ok (screen+OFF_MEAN recorded)': 28, 'per_arm no R': 9}; R mean 16165 sd 7616 q05/50/95 [7200, 14400, 31600]; expected sizing 11.1 CPU-h (stage 1 9.6); expected sizing + pd_repeats 43.7 CPU-h; realised family pass mean 0.991

$ SIMS=500 SCEN=tau80 …
P(no R) 0.078; P(no R | every true ratio in [0.95, 1.05]) 0.029 (P(sizeable) 0.912); P(second stage) 0.190; {'ok': 274, 'ok (OFF_MEAN recorded)': 1, 'ok (screen recorded)': 168, 'ok (screen+OFF_MEAN recorded)': 18, 'per_arm no R': 39}; R mean 19837 sd 8716 q05/50/95 [8800, 17600, 36400]; …; realised family pass mean 0.983

$ SIMS=500 SCEN=flat …
P(no R) 0.196; P(no R | every true ratio in [0.95, 1.05]) 0.039 (P(sizeable) 0.772); P(second stage) 0.340; {'ok': 187, 'ok (OFF_MEAN recorded)': 1, 'ok (screen recorded)': 204, 'ok (screen+OFF_MEAN recorded)': 10, 'per_arm no R': 98}; R mean 21510 sd 8413 q05/50/95 [10400, 20400, 37600]; …; realised family pass mean 0.971
```

The two-stage input is as declared: 4,000 fresh paired frames, and 8,000 more only when
`per_arm_replicates` finds no R (`procedure` returns `"per_arm no R"` and the stage loop goes
on). The P(no R) figures, the stage-2 rate (8.2%), and the expected R (16,165, SD 7,616, 5th,
50th and 95th percentiles 7,200, 14,400 and 31,600) match 5.1. The P(no R) criterion holds for
4,000 then 8,000: 0.018 under the moment truth, and 0.010 / 0.029 / 0.039 conditional on every
true ratio inside [0.95, 1.05]. The unconditional no-R under τ80 and flat comes from truths that
the band cannot certify, as the plan says. No finding on these numbers.

The dictionaries also show what the plan's abridged output leaves out. Among the runs that end
with an R, the screen fires in 134 of 491 (27%) under the moment truth, 186 of 461 (40%) under
τ80 and 214 of 402 (53%) under flat, and at today's readings it fires at the stage-2 input. This
bears on finding 1.

**The red-row reading rests on R ≥ 3,600.** It holds.

```
$ .venv/bin/python /home/user/cleverly-beta-plans/rows/X81/proto/review4_checks.py
per_arm_replicates, 7 readings at 1, pilot 6000: R 4400, family 0.9536
per_arm_replicates, 7 readings at 1, pilot 14000: R 4000, family 0.9736
per_arm_replicates, 7 readings at 1, pilot 10000000: R 3600, family 0.9799
SE-ratio 99% half-width at R=3600 (bootstrap SD 0.0174 at 2,000): 0.0334
pilot 6000: sigma_P 0.00976; screen half-width 0.0351; 99% interval of a reading 0.9695 [0.9444, 0.9946]; screen passes True; interval excludes 1 True
pilot 14000: sigma_P 0.00639; screen half-width 0.0265; 99% interval of a reading 0.9695 [0.9530, 0.9860]; screen passes False; interval excludes 1 True
```

Even with readings exactly at 1 and an unlimited pilot, the rule returns no R below 3,600, so the
half-width is at most 0.0334, below 0.035. A red row then reads outside [0.965, 1.035], and its
99% interval cannot contain 1. The design test asserts this at the declared R. No finding.

**Shift rule.** It is declared before the run (5.1 step 2) and is sound. At $F = 4{,}000$ the
paired SD is $0.0015\sqrt{400/4000} = 0.00047$, so an unresolved shift is at most about 0.0012.
That is a tenth of $\sigma_P$ at $P = 6{,}000$ (0.0098), and the pretest's error cannot move R
materially. No finding.

**Duplicate check.** Declared and run at the declared R of the stage that ends the procedure. It
never stopped a simulated run (no `"duplicate check"` key in the three dictionaries above). It is
a near-inert guard, since by Šidák's inequality the 7-cell product is conservative for centred
cells, but it costs nothing. No finding.

**"No R: back to review".** Declared (5.1 step 5, 8 item 3). No finding.

**Budget.** The formula is $1.5 \times (\text{sizing CPU that ran} + 7.26\,\text{s} \times R +
2.6)$. The 2.6 is 0.8 + 1.3 + 0.5 (the three small scenes). The planning total is
$1.5 \times (9.6 + 16{,}400 \times 7.26/3600 + 2.6) = 1.5 \times 45.3 = 68$. At $R = 31{,}600$ it
is $1.5 \times 75.9 = 114$. The ceiling is $1.5 \times (28.7 + 80.7 + 2.6) = 168$. R comes only from
the rule, and the formula is fixed at the declaration, so nobody can change R after seeing results.
Re-timed with one thread:

```
$ OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 .venv/bin/python /home/user/cleverly-beta-plans/rows/X81/proto/rem3_timing.py
pd_arms              wall 0.38s cpu 0.38s threads=1
pd_arms_one_step     wall 0.31s cpu 0.31s threads=1
pd_regimes           wall 0.43s cpu 0.43s threads=1
pd_regimes_one_step  wall 0.36s cpu 0.36s threads=1
gate single-draw frame (four fits): cpu 1.48s
```

Against the declared 1.36 s, a sizing frame costs 8.74 s, not 8.62 s (1.4% more). That is well
inside the 1.5 factor. No finding.

**2.4.** The step 2 split, the step 3 identity and constant, and the separate treatment of
$R_{3,n}$ are correct (table above). One residual gap is new finding 3.

## New findings

### 1. major: the per-arm screen and `OFF_MEAN` were dropped to records with no consequence; the guide requires a confirmed departure to be diagnosed before the declaration

Evidence. 5.1 says the screen and `OFF_MEAN` "are recorded beside R, and neither is a stop",
because "both test whether exchangeable arms agree on one ratio". For the screen that is not what
it tests. It is $\lvert z_j - 1 \rvert \le 2.576\,\sigma_P + 0.01$ (`screen_half_width`), a test of
each cell against 1, not against the pool. `OFF_MEAN` tests the pooled mean against 1. Neither
statistic is an exchangeability test. The exchangeability assumption sits in `tau_from_pilot`
and the pooled predictive, which the plan rightly no longer uses to size R.

The two checks protect against two things:

- *A mis-sized family.* An outlying arm drags the pooled predictive. That protection is moot
  under `per_arm_replicates`, which predicts each cell from its own reading. Here the
  remediation is right: neither check needs to be a stop that withholds an R.
- *A departure that nobody looks at.* `guide/studies.md` "Sizing" says, for exactly the
  fallback the plan now uses (size each arm, extend the pilot of a weak arm): "diagnose a
  confirmed departure before the declaration". The module states the screen's consequence the
  same way: "An arm outside the band is diagnosed alone" (`mtp_study_tools.py`, module
  docstring). Rev 4 gives a failed screen no consequence at all. The plan's justification, "the
  single-draw readings are the gate study's registered cells, which passed their own gate", does
  not cover it. The gate passed them at a 99% half-width of about 0.044, and the sizing stage
  measures them 1.7 to 2.6 times more precisely (σ_P 0.0098 at P = 6,000 and 0.0064 at 14,000, against 0.0169).

The departure is not hypothetical. At today's readings `ey_s` (0.9695) is a confirmed departure
already at stage 1. Its 99% interval at $P = 6{,}000$ is [0.9444, 0.9946], which excludes 1,
and it fails the screen at $P = 14{,}000$ (`review4_checks.py`). The screen fires in 27% to 53%
of the simulated runs that end with an R. Under the rev 4 text, the study is then sized
specifically so that a cell confirmed off 1 passes the band, and no diagnosis is required.
The band verdict itself is unchanged and stays valid, which is why this is a major and not a
blocker. But it is the guide's diagnosis step that is missing, not a threshold.

Remediation. Change no threshold and add no stop. Make the screen a **diagnosis trigger**
declared before the run, parallel to the ±0.01 defect trigger:

1. At the end of the stage that ends the procedure, each distinct cell whose $z_j$ fails the
   module's screen at $P$ is diagnosed before the declaration commit. So is the family, if
   `OFF_MEAN` fails. The plan can instead declare the guide's "confirmed departure" as a 99%
   interval about $z_j$ that excludes 1, which is stricter and fires on `ey_s` already at
   stage 1. Either choice is acceptable, but the plan must name one.
2. Declare what the diagnosis is. It reports the cell's single-draw interval on the $P$
   frames, its paired $d_j$, and so whether the departure is inherited from the gate's
   single-draw cell or comes from the repeat rule (the latter beyond ±0.01 is already the
   defect trigger). It names a cause or states that none was found, and it records the result
   in the declaration. An inherited departure is a reading about the `adaptive-iptw` gate's
   cell, and the declaration says so for that gate's owner. It does not re-gate the cell or
   change its verdict.
3. The cell stays in the family and in `per_arm_replicates`. It is not dropped
   (`guide/studies.md` "Red cells"). R and the P(no R) figures are unchanged, because the
   trigger does not stop the procedure.
4. Replace the sentence "both test whether exchangeable arms agree on one ratio" with the
   correct statement. Neither check is needed to size under the per-arm rule, and both are
   kept as the guide's departure diagnosis.

### 2. minor: the defect trigger's consequence differs between the plan and the script, and its effect on stage 2 is not declared

Evidence. 5.1 step 1 says a row whose paired interval lies wholly outside [−0.01, 0.01] "is
diagnosed before the declaration commit", and step 5 ("Stops") does not list it. In
`rem3_sizing_design.py`, `procedure` returns `None, "defect trigger"` first, so the simulation
counts it as a no-R stop, and the stage loop then ends (`if why != "per_arm no R": break`).
Under H2 it never fired, so no figure moves. But the design test reproduces the procedure from
one of the two texts, and the plan does not say what happens if the trigger fires at stage 1:
does stage 2 still run, and does the procedure declare an R?

Remediation. Declare one consequence in 5.1 and make the script match it. Either the trigger
stops the procedure and returns the plan to review (the script's behaviour, which is the
conservative choice for a suspected defect of the rule under test), or the procedure diagnoses
the row and continues. If it continues, state that stage 2 is not run on account of the trigger.

### 3. minor: the Donsker clause for $R_{3,n}$ covers only $g_n$, not the reduced learner on the clipped index

Evidence. 2.4 step 4 says $R_{3,n}$ "needs $L_2$ consistency of $D_{H^r_n}(\bar g^*_n)$, which
steps 1-3 give, together with cross-fitting or a Donsker class. Clipping is 1-Lipschitz, so a
Donsker class of $g_n$ stays Donsker after the clip." Two things are missing:

- $D_{H^r_n}(\bar g^*_n)$ is built from $H^r_n = \bar Q^r_n/g^*_n$, and $\bar Q^r_n$ is the
  reduced learner fitted on the clipped index. The Donsker (or cross-fitting) condition has to
  hold for that learner's class too. The clip's Lipschitz property says nothing about it. What
  carries the class through is that $1/x$ is Lipschitz on $[\delta, 1]$ and that products of
  uniformly bounded Donsker classes are Donsker. The reduced learner's own class is an
  assumption at that bound, as in step 2.
- "Which steps 1-3 give": steps 1 to 3 give $L_2$ consistency only under step 2's assumed rate
  of the learner on the clipped index.

The docs text of the section 7 PR 4 row inherits the same wording.

Remediation. In step 4, say that the Donsker class or the cross-fitting covers both $g_n$ and the
reduced learner on the clipped index (the latter an assumption at that bound, like step 2's
rate), and that consistency follows from steps 1 to 3 under that assumption. Carry the same
phrase into the section 7 row and the `truncation_curve` docstring paragraph of 3.4.

## Remediation (rev 5)

| finding | adopted or rejected | section | reason for a rejection |
| --- | --- | --- | --- |
| 1 (major) per-arm screen and `OFF_MEAN` recorded with no consequence | adopted. A cell whose 99% interval $z_j \pm 2.576\,\sigma_P$ excludes 1 (the stricter of the two choices) and the family under `OFF_MEAN` are declared diagnosis triggers at the stage that ends the procedure: what is read, what is a defect (and its consequence), what is an inherited finite-sample departure (recorded for the gate's owner; cell kept; R unchanged). The wrong reason is replaced; neither check is an exchangeability test. `ey_s` triggers at stage 1 at today's readings, and 5.1 says what its diagnosis reads and records. No threshold, R rule or P(no R) changes. `rem3_sizing_design.py` now reports the triggered rows (labels only; every figure reproduces) | 5.1 (sizing rule step 6, "Diagnosis of a confirmed departure", today's readings, output), 8 item 3 | |
| 2 (minor) the defect trigger's consequence | adopted. It stops the procedure at the stage where it fires and returns the plan to review; at stage 1 stage 2 does not run on its account; at stage 2 it reads all 12,000 frames with the same consequence. This is the script's behaviour (docstring updated). The red-row reading's clause about such a row is replaced by the statement that no declared row can carry one | 5.1 steps 1 and 5, red-row reading, 8 item 3 | |
| 3 (minor) Donsker clause for $R_{3,n}$ | adopted. The class or cross-fitting covers $g_n$ and the reduced learner on the clipped index, the latter an assumption at that bound; consistency follows from steps 1-3 under step 2's assumed rate; $1/x$ Lipschitz on $[\delta, 1]$ and products of bounded Donsker classes carry the class to $D_{H^r_n}$ | 2.4 step 4 and the Lemma 2 summary, 3.4 docstring paragraph, 7 PR 4 row | |
