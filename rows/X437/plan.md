# X437 · Refuse an unsupported point arm (S2)
## 1. Rule
At c5e25d03, on an arm-coded point treatment with at least one zero observation weight,
check every arm the resolved fit uses before learning. Count recorded treatments with
weight strictly above zero. Check the whole sample, then requested baseline strata,
then the training complement of each outer draw and each collaborative selection and
nested draw. A training failure here requires actual rows of that arm, all weight zero.
Leave structurally absent arms to existing checks. No redraw. Do not change unweighted
or all-positive calls, zero rows with support in every required scope, or continuous doses.
Raise DataError naming the original label, the stratum label or split where applicable,
saying no row with positive weight has the arm and to delete those rows or give them weight.
An empty training arm can instead be addressed by fitting in sample where supported.
Do not change the response, intermediate, missing treatment or sampling-design rules.
No threshold, label, caution, warning or variance change. This refuses a number.
## 2. Inventory and evidence
See evidence/build/probe.py and before.txt, 400 rows, seed 764309.
TMLE default reports every mean and contrast, including reference, ey[2] .46995.
CTMLE selector reports .46995 working_mechanism_plugin. DRTMLE reaches a learner
weight error, AdaptiveIPTW divides by zero, analytic Riesz reaches an unsolved score.
Binary default rejects arm_fractions. ey0 and ey_obs return .51196 legitimately,
ey1 returns .51199 without support. Reference 2 yields two unsupported contrasts.
S=0 already refuses at targeting. All 59 positive rows missing Y in arm 2 already
refuse before learning. Keep _refuse_arm_without_respondent and intermediate checks.
Training gaps give .42873 and .45991 on draws with 27 and 19 positive arm rows.
Nested selection gives .51448 with 66. No redraw in these cases.
CV-TMLE, pooled, fold-specific, stacked, collaborative OAT, direct Riesz, DR guards,
AdaptiveIPTW forms, MSM, effect modification, EP nuisance fits, policies, incremental,
learned/optimal rules and intermediate fits share the point engine or a subclass.
BASE has no common weight refusal there. Their own composition restrictions stand.
TrialWithExternalData rejects weights already, as does mediation. Sequential methods
and doses have separate contracts. Study estimation, plans, ranking, bootstrap refits,
refuters and survey refits reuse the engine. Public availability lists by declaration,
without a split. Retargets and replays reuse the nuisance fits.
## 3. Build order
1. One TMLE helper for zero-only arm cells. Skip ey_obs alone. For ey0/ey1 use only
named codes, for known regimes use positive density on positive rows, for a conditional
pair use its two codes, for a fixed discrete policy use destinations of its positive
branches on supported inputs. All-arm reports, MSM, learned rules, tilts and incremental
fits need all arms. Preserve existing refusals on unsupported declarations.
2. Call in configuration after resolution for fit, refit and plan. Check each realized
outer repeat before training and collaborative splits before the first selector learner.
Use the original label and stratum, never a code as a label. No fold-by-stratum demand
for a pooled learner. Preserve the existing positive respondent requirement.
3. Use on retarget and public availability too, without drawing folds for availability.
Keep existing failed draw handling. Bootstrap drops a failed refit, survey refit records
the failed column and warns, never silently deletes a replicate. Replays keep their inputs.
## 4. Tests
Use fresh fixed seeds. Check DataError with label and no learner across engines, binary,
stratum, reference, outer, later repeat, selection and inner split. Mutate each by
bypassing the corresponding check, using the code, or ignoring the last repeat.
Positive controls for untouched arms, natural course, restricted regimes, missing responses.
Compare estimates, intervals, status, support and warnings on BASE and build with absent,
positive and scattered zero weights. Check clusters, strata, repeats and secondary paths.
## 5. Scope
No X436 repairs. Unclear dependencies stay open with a witness.
## 6. Evidence
No study or registered draws. Audit committed study design source for zero weights.
## 7. Documentation
Explain the rule and remedy on the weights page. Include release text in the report.
Check docs impact, tiers, budget, static, lint, types and closest affected modules.
