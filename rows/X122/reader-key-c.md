# X122 (c) reader-review answer key: sampling-weights.ipynb

Q1. Would offering navigation to every discharged patient raise the average day-30 interview
score, counting patients never interviewed (ATE over every discharge). Cells: title, plan.
Q2. About 1.0 point (0.997, 95% CI 0.906 to 1.086), from the weighted fit; the true value is
1.000. Cells: title, estimate, interpret.
Q3. The interviewed sample overrepresents high-risk patients (mean risk 0.410 vs 0.016 weighted),
who gain more; also riskier patients got the offer more often, so a raw difference (1.912) mixes
the offer's effect with who got it. The unweighted analysis answers the effect among patients like
those interviewed (1.489, true 1.487). Cells: association, failure-mode.
Q4. Interview chance known and depending only on recorded characteristics (here discharge risk);
no hidden confounding; consistency; no interference; overlap. The data cannot check the sampling
condition, no hidden confounding, consistency, no interference; overlap is partly probed. Cells:
identify-reading, interpret, plan.
Q5. The data-step load (frame = pd.read_csv), program_names, covariates, the weight column name in
PointTreatment, the learners in TMLEMethod; for missing records the indicator column. Cells: data,
identify, estimate, missing-offer comments.
Q6. Not the effect among the interviewed patients; the group intervals are experimental; one
simulated draw does not show method performance; the `strata=` groups are not survey design
strata; the bound's confidence-limit values are descriptive. Cells: interpret, strata-reading,
sensitivity-reading.
Q7. Why does the page not put `sampling_prob` or `sampling_weight` in `adjustment`, and what does
`weights=` do instead? Answer: they are not causes of the offer or the score; the weights set the
population the answer describes (every model, the correction step, the average and the SE are
weighted so the sample stands for every discharge). Cells: identify, identify-reading,
estimate-heading.

Claim ledger: new page, no prior claims to carry; every scientific claim is checked by the
accuracy review against code, stored outputs and the probe log.
