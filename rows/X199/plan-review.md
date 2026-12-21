amend then implement

X199 rev 1 · plans main 0b96425aaccd · library fbfcb13694e
Blocker 0 · major 1 · minor 1 · nit 0. No accepted exceptions.

| Claim checked | Verdict |
| --- | --- |
| EFA-016 replay and scope | Confirmed against recoding.py and recoding.txt. The replay summary is in the earlier progress file (finding 2). The alternative response vanishes exactly on the supported rows at zero minority observations. Sparse observations break that equality without establishing a coverage result. |
| Score, identification, inference | No finding. structural.py 676–749 uses the negative derivative and solves for the stacked curve. Under the target weighted law the two cross terms vanish by conditioning on history, leaving the stated product. No regression on an estimated index, no linear swap term, no new interval. Preserve the conditions in structural-dynamic-effects.md 214–230. |
| Span, products and fit | No finding. _blip_features.py 263–278 and 353–379 include the intercept and multiply raw atoms. Both product counterexamples distinguish multiplying rebased factors from transforming completed columns. In the converse include a determined pattern with C nonzero and B nonzero so the wrong product is a distinct column on the full sample. Use represented products before centering for exact elimination. Solve on an independent basis. The support check need not stabilize the subsequent raw fit. |
| Rank and floor | No finding on the algebra. A zero contrast stack makes the perturbation constant across taken levels in each pattern. On its range the quadratic equals v' x for any solution of J x = v, invariant under a basis change even with dependent columns. Check the rank of the stacked contrasts too, since a well-conditioned full design can have an ill-conditioned varying subset. The Kish matrix is an effective-count proxy. Unequal weights need not give the fitted Jacobian (structural.py 197–205, 3036–3044). Clarify this when updating the floor explanation. See finding 1 for computation. |
| Training, refits and placebo | No finding. structural.py 1658–1659, 2030–2140, 2183–2228 and 3363–3392 support the proposed routing. Holding out the zero-coded subgroup isolates rank loss even with every nonzero count passing. Retain full rank as target and use training takes only, with no training floor. Local-only factors still need the local check. |
| Witnesses and unchanged coordinates | No finding beyond finding 1. The missing and determined additive patterns exercise different predictions. At the determined corner the inverse information is the sum of the other three inverse informations by the signed additive identity. A saturated interaction removes that borrowing. The mapped curve and covariance checks require matched nuisance predictions, a single split and no coordinatewise median. The audit boosters and a linear fit serve separate tests. Existing structural unit ranges cover raw checks, joint rank, floor, weights and folds. |
| Studies and process | No finding. Verified cited law, fit and helper ranges in structural_nested_mean_laws, canonical_structural_nested_mean, refuter_calibration_longitudinal, blip_projection, blip_projection_laws (also 123), discrete_law_blip, snmm_cell_floor and snmm_few_folds. Include structural_nested_mean_properties.py 275–278. No new sampling claim, so power, ladder, red cells and comparator changes do not apply now. Neutrality remains unproved. Band.contains uses exact half-open comparisons (snmm_cell_floor.py 389–417). Audit tie corrections on tuning, rejected and kept draws as well as changed split decisions. Preserve ordinary helper arithmetic where possible. Follow testing-strategy 235–271 and the plan's amendment and runner gate if any path can move. No studies run. |
| Plots, assessment, docs and G42 | No finding. No new public surface or support dimension. Existing results have the same consumers, with preflight and refits tested separately. Searched docs and tests for X199, G42, identification ratio and floor references. The proposed pages cover the claims. structural.py 3444–3485 tests individual residual ratios only. _support_rows.py 6812–6859 has a stale pending line. The method evidence at 10–27 distinguishes the paired subset from the descriptive Markov variant. Avoid implying that absence of a pattern in training necessarily causes GLM separation (technical reference 500). |
| Nuisances and open decisions | No finding. HistGradientBoostingRegressor and HistGradientBoostingClassifier reproduce the witness. The equivariant linear regression checks the map. Existing Gaussian and treatment GLMs, early-stopped booster and spline learner remain study or control choices. No learner added, no learner-sensitive support key, no certification, and users choose and validate their fits through the linked tools. Keep original coordinates and distinguish later numerical failures. No user decision. |

## Findings

1. **Major — positive support can disappear in Kish accumulation.** Plan §§3–4 retain the count path without guarding against within-cell underflow. structural.py 2915–2923 squares globally normalized weights. At 2957 a zero count becomes an absent level. At 3057 a vanished cell also divides by zero in the study helper. The following small check from the library root reproduces this before any nuisance fit.

   ~~~powershell
   $env:OPENBLAS_NUM_THREADS='1'
   $env:OMP_NUM_THREADS='1'
   @"
   import numpy as np,pandas as pd
   from cleverly.longitudinal.structural import _node_cell_information as info
   for n,m,w in [(40,40,1.),(40,40,1e-200)]:
       d=pd.DataFrame(dict(Z=np.repeat([0.,1.],[n,m]),A=np.tile([0,1],(n+m)//2),Y=np.arange(n+m,dtype=float)))
       d["w"]=np.where(d.Z==0,1.,w)
       print(n,m,w,info(d,{1:["Z"]},baseline=["Z"],outcome="Y",treatment=["A"],weights="w",family="gaussian"))
   "@ | .venv/Scripts/python.exe -B -
   ~~~

   Output summary — equal weights gave 40 40 1.0 {1: 10.000000000000002}. The tiny-weight case gave RuntimeWarning at 3057 then LinAlgError “SVD did not converge” at 3059. Each cell-level group has equal positive weights internally, so its Kish count must equal its row count in either case. Determine takes from positive membership. Rescale by each affected cell-level maximum before accumulating squares when underflow threatens. Test the helper and prefit rank under both codings, including a single tiny arm. Use original group weights for ambiguous floor comparisons. No promise about later weighted fitting is needed.

2. **Minor — replay locator is stale.** Plan §0 points to rows/X199/progress.md, which now records state alone. Cite the historical summary via git show fce5132025f3:rows/X199/progress.md (reports original refusals and shifted supported fits at zero and three, agreement at 200), and recoding.txt for the external run. Round local results to the precision recorded or retain the local command and output.

## Remediation for rev 2

| Finding | Decision | Plan sections | Resolution |
| --- | --- | --- | --- |
| 1 | Adopted | §§2–5 | Separate takes from arithmetic. Scale only endangered pattern-level groups. Check tiny single arms, whole patterns, ordinary arithmetic and floor decisions independently. |
| 2 | Adopted | §§0–1 | Pin the historical local replay, retain recorded precision and attribute external diagnostics separately. |
