# X400 · Keep each stored parameter under its own name

## 1. Scope and order

Start at 3896fb6bde954ce310d27d2f19f3e1921c830274. Reproduce and write failing tests.
First prevent silent loss in incremental mediation, structural and projection blips and
AdaptiveIPTW strata. Then move exact-time and point errors before fitting, then repair reads.
Stop the point late-error work if it needs large edits to estimators/tmle.py.
Grid survival and longitudinal reads already belong to X394, including its refusal of
RegimeContrast with hidden duplicate restricted rows. No study, new support claim or gate change.

## 2. Rule

Use targets/base.py _check_parameter_names unchanged on ordered (full key, owner) pairs
in each independently keyed collection, linear in emitted names. Raise DataError,
INVALID_DECLARATION at the first duplicate in preview and fit before any learner,
including equal assignments and raw rows hidden later. Give the key, both roles in
generation order with repr labels and cause, stratum, fold or position as relevant,
and a rename suggestion. Begin exact-time errors with “Duplicate survival parameter”.
Keep earlier declaration errors and late backstops. Compose forward with writer formatters.
Never split, trim, normalize, reserve words, silently rename or discard an owner.
Preserve identification, fitting, inference, records, labels and every distinct-name fit.
Stop on a missed duplicate, a new refusal of a unique report or a changed correct number.

## 3. Places under src/cleverly

- estimators/mediation.py before allocation use incremental_block_names for natural,
  then each shifted and natural-mediator block. Reject natural and simultaneous L and
  L|natural mediator. The suffix alone is legal. After static code checks use block_name
  on AA, AC and CC. Effect heads are independent.
- longitudinal/structural.py just after parsing check blip_name globally over nodes,
  levels and features in all three paths. In longitudinal/blip.py at both validations
  use nodes × _blocks(node) × features and also check intermediate MSM term names per
  node including literal reference versus a level. Horizon integers keep rows distinct.
- For TMLE and AdaptiveIPTW share the filtered built-in target check in estimators/tmle.py
  and repeat on retargets there and in estimators/iptw.py with retained axes.
  Extract pure alias and coordinate generation from study.py. Match actual requested
  names, learned orientation, terms and targets/base.py binary collapse. Check marginal
  aliases then stratum_alias for each actual stratum (data/causal_data.py), including
  conditional against conditional. Preserve custom targets. No hypothetical rows.
- survival/result.py share generation with survival/engine.py and survival/longitudinal.py
  after reference resolution. For each time check reference-first arm × cause levels and
  nonreference × cause differences and potential ratios (ate_regimen, rr_regimen).
  One event uses None. A zero risk can omit a ratio only with the same name pattern as
  its difference. Baseline only, per requested cutoff check both arms then ordered pair
  for RMTL by cause and RMST without cause. Panel has no restricted rows.
- estimators/_tuned_policies.py share final labels, appending ", stratum caps" only for
  stratified tuned maps then ", fold average" for fold targets including fitted policies
  (no caps for fitted). Check even without strata. Separately in check_point_tunings
  expand each fold target to name [fold k] for actual k from 1, others raw.
- estimators/_arm_leverage.py key counts by declared pair. In _estimand_kinds.py
  pass _codes_read the resolved reference from both estimators at fit and retarget.
  Compose only comparisons to that reference using intervention positions or arm codes,
  preserving unknown fallbacks. Use alias coordinates for ambiguous kinds, reading
  whole levels and contrasts in reported order. In sensitivity/omitted_variable.py
  known comes first iff the learned rule is reference and natural first iff
  _natural_course_flip(). Leave fixed-reference support and missingness maps alone.
- Leave standalone algebra, exact reverse derived fallback, ratio masking refusal,
  bands, serialization, diagnostics, plots and presentation-only joins alone.

## 4. T3

Pair each probe with clean renames. Assert early declaration errors and zero learner calls,
compare estimates, influence arrays, SEs, intervals (absolute tolerance 1e-10), labels and
owner codes. Remove each guard or restore the faulty read to see the test fail, then undo.
Keep existing late mutation tests in test_continuous_survival_functionals and
test_continuous_longitudinal. Exercise supported weights, clusters, strata, missing outcomes,
bootstrap, saved results and replay. Check safe numbers bit for bit against BASE.

- attack.py both mediation orders (0.4899902 replaced by 0.4836403, direct 0.0011556
  by 0.0082334), exact arms a and a, b with causes c and b, c or b vs a, c
  (17/18 including lost time, safe 25). Include panel contrasts, reverse ratios and zero risk.
- blip.py A at b:c beside A:b at c loses 1.098714 or 1.069618.
- strata.py AdaptiveIPTW a and a][S=1 loses 0.4153 to 0.7779. routes.py TMLE
  fails late, a][S=9 keeps six rows. Include conditional aliases and retargets.
- policies.py three folds reject fold 1 and average, allow fold 4. Cover caps and fitted.
- reads.py four labels including a vs b vs c. Assert actual clustered arm codes directly.
  No interval correction in 18 comparisons over three references and two seeds.

## 5. Documentation and checks

Update exact-time and point pages and affected API docstrings with working renames.
Grid documentation stays with X394. Run the six probes on both trees, scoped tests by
symbol and route including memory and review lists, static tier, Ruff and mypy. Record
limitations separately. No roadmap entry, study rerun or compatibility work.
