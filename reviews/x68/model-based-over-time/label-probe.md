# N6 model-based-over-time: label probe

Law: `cleverly.datasets.make_recovery_score` (new module `src/cleverly/datasets/recovery.py`),
4,000 patients, seed 3100. Three binary offers (discharge, day 10, day 20), a binary symptom
flag before each later offer, a continuous day-30 score bounded in [0, 100] by construction, no
dropout. Probed on cleverly-tmle main 5c283aca plus the branch `claude/project-thread-8gm0cn`.

| part | configuration | label | row |
| --- | --- | --- | --- |
| forward simulation of each plan | `ParametricGFormulaMethod`, in sample, `GLM(family="gaussian")` outcome, `GLM()` treatment, `covariate_learner=GLM(interactions=2)`, `n_draws=10`, `RegimeMean({never, always})` | supported (both plan means) | G29.g2_g5 |
| the wrong process model | the same with `covariate_learner=None` (main terms) | supported (both plan means) | G29.g2_g5 |
| the effect of each offer | `snmm()`, cross-fitted, `n_folds=5`, `GLM` gaussian outcome and binomial treatment, `blip_features={1: ["lives_alone"], 2: ["lives_alone"]}` (baseline only), regimens `never` and `always` | supported (every blip, level and contrast) | G42.three_nodes |
| the model check | `check_model(q_bounds=(0, 100))` | experimental (stated on the page) | none |

No longitudinal MSM and no `IPWMethod` (plan rev 2.1, R1).

## Why this law (design notes)

- Both methods are correctly specified on one law. Each symptom flag has two binary parents
  (`lives_alone` and the preceding offer), with a linear-probability law, so a logistic `GLM` with
  pairwise products is saturated in them; the score is linear in the history. The linear
  probability laws make every blip linear in `lives_alone` (truths: 2 + 12.1 alone, 2 + 2.8 alone,
  2). The treatment logits are main terms.
- The wrong model (main-terms symptom models) misses the offer-by-living-alone product. The
  discharge offer goes to 0.62 of patients who live alone and 0.13 of the others, so the main-terms
  model learns the effect from patients living alone and carries it across: on 400 draws the
  `always` level interval misses on all 400 and the contrast interval holds on 71.
- The score's support [0, 100] is known by construction (every value lies in 10 to 84), which
  `check_model()` needs for LTMLE on a cross-fitted continuous outcome.
- Sizes: n = 4,000, above the smallest rung of both studies (2,000).
- Page simulation: `reviews/notebook-review/probes/model-based-over-time/sweep.py 3100 400 4` in
  cleverly-tmle (138 s on 4 cores). The g-formula intervals cover 373 to 381 of 400; the blip-model
  effects 373 to 384; the model check rejects at 5% on 23 of 400.
- Runtime: every non-refit cell under 2 s; the one refit cell (refute, 20 replicates each) 4.4 s.
- Word budget: 2,600 (`--budget 2600`): the page carries two analyses, the forward simulation of
  the plans and the effect of each offer (plan section 2, the two-analysis allowance).
