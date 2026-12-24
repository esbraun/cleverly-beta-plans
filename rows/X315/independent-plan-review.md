# X315 independent review of plan rev 3

**Verdict: replan §3 and the changed-fit safety gate of §5. The registered runs may not start.**
Hold the four registered reruns, the acceptance draws (phase 4) and the precision extension
(phases 5 and 6). The archived qualification draws nothing, but it certifies against the
alternative that finding 2 rejects, so it is not worth a VM slot before the plan is revised.

Counts: 2 blockers, 2 majors, 2 minors.

Read at plans `246c0e64`: [plan](plan.md) rev 3, [diagnostic design](diagnostic-design.md),
[pilot](safety-pilot.md), [extension](precision-extension.md),
[sensitivity amendment](sensitivity-resolution.md) and the three rerun designs. Code at
cleverly-tmle `codex/x315-variance` @ `19982e5de59`. The findings were formed before the row's
earlier reviews were opened. Those reviews do not raise findings 1 to 3.

Numbers marked *probe* come from [probes/independent_plan_review.py](probes/independent_plan_review.py),
run on that commit with its own seeds. It uses no registered or reserved stream. "Smoothed" cover
averages, over the draws, the normal probability that an interval of that draw's half-widths covers,
with the centre at the truth and the empirical SD. It is far less noisy than counting misses.

## Findings

### 1. Blocker. The guard accepts fits where 160 rows undo the F18 repair

Plan §3 step 2 lets a fit pool to 160 when every level of the 20 partition has at least one eighth of
the arm's average frequency. That screen looks at how rare a level is. It does not look at whether the
raw fit has the wrong *level* there, which is the error F18 corrects
(`src/cleverly/estimators/_propensity_calibration.py:1-9`, `_can_pool` at 450-459). A region with 20
to 159 carriers, a frequency above one eighth of the average and a biased raw fit is merged with
its neighbours. Inside the merged level the raw shape is kept, so the bias returns. The support veto
(steps 3 and 4) does not help, because the count is above 160 on both sides.

*Probe*, law `gap`: n = 9,600, in sample, two binary covariates. P(A=1) is .07 where both are 1 (18% of
rows, about 118 treated) and .5 elsewhere. The treatment model is a main-effects logistic regression,
so it misses the interaction. The outcome model is correct, so the estimate is consistent. The low
region has about .165 of the average frequency and passes the one-eighth screen.

| target, 1,095 supported of 1,100 draws | SE/SD at 20 | SE/SD guarded | cover at 20 | cover guarded | smoothed cover |
| --- | ---: | ---: | ---: | ---: | --- |
| EY1 | .980 | .879 | .934 | .906 | .946 to .913 |
| ATE | .986 | .912 | .953 | .928 | .948 to .925 |

- The rule pools 941 of the 1,095 supported fits. Of the paired covers, 31 are lost and none gained
  for EY1 (28 and none for ATE).
- The exact 99% interval for guarded EY1 cover is below .928. At 20 the smoothed cover is .946 and SE/SD .98.
- One draw shows the mechanism. The raw fit averages .225 in the low region and the observed rate is
  .075. The 20 partition rescales its two low levels by .32 and .38. The 160 partition merges them
  with a level that needs 1.26 and rescales all three by .77, so the variance reads .17 there.
- Control: with the interaction given to the treatment model, the mean log SE move is .003 and no
  cover is lost in 250 draws. The harm comes from the raw fit's level error, not from the law's sparsity.
- With .10 in place of .07 the low region holds about 169 treated rows, stays its own level, and nothing goes
  wrong (300 draws). The exposed fits are those with 20 to 159 carriers in the region.

This is the result the scope forbids: "Narrowing here must not reopen the shortfall that F18 closed."

**Remediation.** Make the decision depend on the quantity calibration corrects. For a level, that is
T = (sum of w I / s) / (sum of w), the factor that rescales the shape. Pool 20-row levels only when
their T values agree within their own binomial noise, or correct the reciprocal noise of T without
merging (the scope's first option). Both read treatment and weights only. Fix the rule from an
argument, not by a search over these draws. Then repeat the implementation review and the relevance
screen, because the present diagnostic and pilot describe a different rule.

### 2. Blocker. The paired-loss gate rejects the change for working, and its design alternative cannot occur

Plan §5 requires net loss (L − G)/m of at most .005 on changed fits, and sizes it at L = G = .002.
Both versions share one centre. A narrower interval lies inside the wider one, up to the asymmetry of
the limits. A narrowing can then lose a cover but not gain one. G is positive only on the draws that
widen. Equal rates describe a rule that does not narrow on average.

To first order, a relative narrowing r at nominal cover costs 2 × 1.96 × φ(1.96) × r ≈ .23r. The bar
of .005 is therefore reached at a narrowing of about 2.2%. The row's largest owner narrows by 4.6%
([diagnostic reading](diagnostic-reading-review.md), J=1 EY0), so it would fail this bar if it were tested.

*Probe*, law 22 at the plan's own n, on supported changed fits with a baseline count in [160, 320), 1,200 draws:

| target | m | smoothed L | smoothed G | net loss (MCSE) | smoothed cover |
| --- | ---: | ---: | ---: | ---: | --- |
| ATT | 774 | .0044 | .0002 | .0042 (.0001) | .962 to .957 |
| ATC | 797 | .0048 | .0001 | .0047 (.0001) | .962 to .957 |

The pilot agrees: 3 losses and no gain on law 22 (2 of 266 and 1 of 261). At these rates:

- The gate passes with probability about .79 (ATT) and .59 (ATC) at the 4,256 and 4,176 changed fits
  that V0's 6,400 draws give at the pilot's shares. Even at 16,000 draws the figures are .89 and .70.
- The extension stops the row when the 99% upper limit for the loss reaches .005 (its step 5). It
  clears .005 with probability about .33 (ATT) and .02 (ATC). It would spend 156,000 draws to reach a
  hold that can be calculated now.
- The certificate computes its .90 clearance at .002 and .002
  (`tests/diagnostics/x315_precision/certify_math.py:59-60,104`), so a pass there says nothing about
  the real chance.

On this law the lost cover is excess: both versions stay above .95. The gate cannot tell that from
finding 1, where cover falls to .91.

**Remediation.** Gate the guarded version's own calibration, not its distance from the wider
interval. For example, require the exact 99% lower limit of guarded cover and of SE/SD at the .92 bars
already in use, on each changed subset. Keep the paired table as a report. If a paired bar stays,
derive it from the narrowing the row intends and size it at the one-directional alternative. This
change must be declared before new draws, with this reason. It must not be presented as a response
to the pilot's counts, and it must come with the law of finding 3, so that it is not a weaker check.

### 3. Major. No safety law can show the failure that F18 repaired

Every law on which the guard can act has a well-fitted treatment model or a mild contrast:

- Law 22 fits the true logistic model without a penalty.
- Law 21 has arm-2 rates of .20 and .12, so its lowest level sits at .83 of the average.
- Law 16 has a true ratio of .024 and vetoes every draw (400 of 400 in the pilot).
- Laws 11 to 15 are cross-fitted and never pool. They pass by construction.
- Law 17 is reported only.

The ratios between one eighth and about .8, where the guard decides, are never tested with a biased
raw fit. The planned run could be fully green with finding 1 present.

**Remediation.** Add a gated in-sample law with a level-biased treatment model, a low region of 40 to
150 expected carriers, and a frequency ratio between .15 and .3. The law `gap` is one. Require the
unrestricted-160 version to fail on it, as the control that shows the law has power. Give it its own cover and
SE/SD gates and size it from a pilot.

### 4. Major. One owned cell is a coin flip, and the plan has no reading for that miss

The reruns replay registered seeds, so their result is fixed, and the row's own figures nearly
predict it. [The case-control design](rerun-multi-case.md) puts the J=3 EY0 upper endpoint at 1.06980
against 1.07. The Monte Carlo error of the projected shift is .0016 on the log scale, so the chance is
about one half (its table says .512). The plan's rule is "A red stops release". After the whole
safety programme the row could stop on a few ten-thousandths in one cell, and the other eleven owners would
keep intervals that are known to be too wide.

**Remediation.** Declare the reading before the run. State what a J=3 EY0 miss means when its centre has
moved as projected, which evidence shows that the cell cannot do better, and that the question then goes to
Eric under scope criterion 1. Run case-control first (3 core-hours), before the 30 and 50 core-hour studies.
Do not change the gate or the seeds. Redo the projection for the revised rule.

### 5. Minor. The execution-risk rate is assumed, and the design sits on its edge

Any single numerical stop in 38,900 exposures blocks acceptance. The design assumes a rate of 5 × 10⁻⁷
and tolerates 5.9 × 10⁻⁷. The pilot can only bound the rate below .0115 per law. The plan says this
openly, so no claim is wrong, but the stated .90 power is conditional on an untestable number. Use
the registered studies' failure accounting (a small allowed share, worst-case reading) for
numerical failures. Keep the zero-tolerance rule for changed support, changed centres and parity.

### 6. Minor. The plan is too spread out to run from

The rule for one acceptance decision is split over the plan, the pilot, the extension, the amendment and the
certificate brief, and later files amend earlier ones. Put the revised gates, laws and sizes in one table in
plan §5, and mark the superseded files.

## Checked claims

| claim | verdict |
| --- | --- |
| §2 curves for the means, ATE, log RR and OR, ATT and ATC, and the signed bound derivative | correct |
| §2 no new linear-remainder case: only the variance changes, targeting keeps the raw bounded fit | correct (`tmle.py`, `_variance_mechanism`) |
| §2 noise excess (1 − p)/(mp) for a fixed homogeneous block | correct. The plan rightly limits it to that case |
| §2 consistency survives switching between two consistent variance curves | correct, given that both converge |
| §3 step 1 eligibility (no folds, repeats, clusters, strata, replicates or missingness indicators) | matches `_guard_calibration` |
| §3 steps 3 to 5 support veto over all arms, pairs and references, and the 0/0 pair rank | matches `_guarded_mechanism`, `_same_support` and `_pair_inputs` |
| §4 witness counts 24.6575 and 180 | correct by hand |
| Mechanism diagnostic: noisy block rates widen J=1 EY0 | supported. The assignment part is .042 of the .046 log shift |
| Laws 11 to 15 unchanged by the rule | correct by construction, so they are no evidence for the new rule |
| Nuisance standard | no finding. No learner code, and no label or gate reads a learner |
| Plots, assessment and public API | no finding. No new kind, option or status |

The diagnosis stands: block noise explains most of the widening. What fails is the chosen cure, and
the evidence planned for it.

## Limits of this review

The probes are development evidence from one law each. They show that the failure exists, not how
common it is. The gate probabilities in finding 2 treat the smoothed rates as known and the draws as
independent. The implementation gets its own review; the code was read here only to check the plan.

## Owner response in plan rev 4

The hold remains for independent review. All prior reviews and evidence
apply only to the versions they read.

| Finding | Disposition | Change and reason |
|---|---|---|
| 1 blocker | Adopted | §§2–4 replace the unconditional jump with local pooling on the original fine partition. Estimate the error of sharing T, protect every subrun, preserve balance and all support vetoes. Require fresh implementation review and owner relevance. |
| 2 blocker | Adopted | §5 retires the .005 loss rule and symmetric alternative because shared-center nesting confounds correction with damage. Gate actual coverage and scale on changed pairs, keep discordances and add a direct misspecification challenge. No registered bar changes. |
| 3 major | Adopted | §5 laws 23 and 24 contrast omitted and included interaction at about 119 expected low carriers. Require protection, a demonstrably damaging unrestricted control and independent sizing. |
| 4 major | Adopted | §5 precommits case-control first after safety and fresh projections. Quantify any residual J=3 EY0 miss and rule out defensible correction before asking Eric. Keep fixed seeds and the original red policy. |
| 5 minor | Adopted | §5 permits a bounded share of classified common numerical failures under both complete and adverse readings. Zero tolerance for guard, parity, center and support violations. No reliance on the previous assumed residual rate. |
| 6 minor | Adopted | §5 consolidates laws, sizes, gates and the sizing decision. Old launch documents are marked historical. The previous certificate, qualification and extension have no further authority. |

No new measurements, qualification, extension or registration. The
revised method is a proposal. Independent review and fresh evidence are
required.
