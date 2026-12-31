# X392 stopped at the ordinary interval check

2026-12-30. No plan. Base e49b9c952b3026de6be2016a69c40fd1f954fa05.
See [reproduction and severity](findings.md) and [feasibility](early.md).

## Decision

May the existing variance checks withhold experimental intervals on ordinary data
when the curve is corrected? Recommend yes, subject to completing the remaining
checks and independent challenge before implementation. The alternative is to leave
the calculation as shipped, with X381's narrower claim. Do not weaken the checks or
choose the matrix according to which one gives an interval.

Keep the TMLE points and Newton Hessians. In complete trials that divide by the declared
probabilities, replace the log calibration and projection inference matrix B by A using
the sum of targeted AIPW outcomes, with the positive blend in [early.md](early.md).
Use the same matrix for leverage and the variance checks, retaining the plug-in local
derivatives of the equations actually solved.

## Why this is an owner decision

- [events.py](probes/events.py), [output](probes/events.txt). Independent normal S,
  randomized A with probability .5, binary outcome with logit
  -2.5 + .5 S + A(.2 - .6 S), ordinary main-effects logistic fit, n=200.
  At seed [392,17,18], 10 and 8 events. Projection -2.050822 loses
  [-4.09452,-.00712]. Assessment -2.081461 loses [-3.56767,-.59525].
  Both still read experimental. The projection changes from sparse_arm_plugin,
  the assessment from influence_curve, both to few_deciding_units_plugin.
  Generalized minima 1.00848 and .92530, so no blending. Both also lose the
  interval at the true arm total ([verification](probes/verify.txt)).
- Across 150 draws, 150 projections lose three of 278 intervals and gain one.
  149 assessments lose two of 425 and gain none, one draw fails on both versions.
  In contrast, [paired.py](probes/paired.py) and [results](probes/paired.txt) find
  no losses on 178 successful normal-score fits at n=80,120,600 in the higher-event
  design. All 178 slope SEs move. [Skew check](probes/attack.py) with exponential
  scores, 150 draws each at 100 and 300 rows, loses none, gains one projection
  interval at 100. No frequency is a usage estimate.
- [verify.py](probes/verify.py) changes only the matrix total for the oracle.
  The inverse maps the loadings at inference/_projection_leverage.py:1736,1887-1892.
  The leading observations on each side are checked at inference/_silent_outcomes.py:452-469.
  For draw 17 the share attributed to constant outcomes goes from zero to .933 and
  .928 (.930 and .925 with truth), over the .10 limit. See
  inference/_projection_leverage.py:880-895,958-960. Keeping the old check would
  assess a different linear combination. Code paths relative to tmle/src/cleverly.
- At 40 rows, among 150 scope draws, 2/150 projection matrices and 0/67
  assessment matrices reached were indefinite. Both projections use half A,
  half B and retain their point alone (6.544 and 26.288), as today. The 83 other
  assessments already fail (70 DataError, 13 LinAlgError). At 120 and 600 no
  indefinite matrices reached. For 150 random laws at each size, none indefinite
  among 47/144/148 assessments and 51/150/150 projections. The 99 CapabilityError
  draws at 40 in each route are excluded from matrix denominators. At 120 three
  projection intervals disappear and one appears, at 600 none. No point moves.
- The assessment uses effect_curves.py:2526-2527,2585-2600,2878,2906-2915.
  Projection uses targets/base.py:682, inference/influence.py:7369-7419,7439-7481.
  Leave effect_modification.py:813-851 and X381's unit, pairing and page decisions alone.
  The trial supplies the known observed probability directly for two complete arms.
  It does not implement production routing. A future build needs divides_by_declaration
  (data/known_mechanism.py:383-404), the existing bound refusal (estimators/tmle.py:5355-5376)
  and correct slicing (estimators/tmle.py:12139-12163).

## Study inventory at stop

[screen.py](probes/screen.py) and [output](probes/screen.txt) screen direct names and
count committed rows without fitting. Of 250 registered studies, no exposure among
the three complete tables. score_assessment has 164,000 log property rows all
estimated, with known probabilities only on difference. score_assessment_compositions
uses difference (tests/studies/score_assessment_compositions.py:8-14).
ep_crr uses EP (tests/studies/ep_crr.py:4), outside these two solves.
The other twelve matching registered directories in the output lack large files.
In particular check projection_thin_cells packed_ratio and rows_ratio
(tests/studies/projection_thin_cells.py:279,312 and projection_thin_cells_law.py:309-315)
and few_cluster_point_estimands (tests/studies/few_cluster_point_estimands.py:268-300).
No complete claim about indirect calls or those absent draws. No reruns authorized
by a stopped change. The events comparison cost 34.86 CPU seconds (.0097 CPU-hours).
No declaration, sizing or shards. Remaining if authorized are the full route and unit
attacks, study decisions and the plan.

Run scripts from the parent of tmle and plans with tmle/src then tmle on PYTHONPATH,
bytecode off, one numerical thread. Run reproduce.py, ordinary.py, trial.py,
small.py raw, oracle.py, paired.py, attack.py, events.py, verify.py and screen.py in
probes. small.py and paired.py resume by completed group. events.py appends a run.
