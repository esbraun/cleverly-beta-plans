# Claim ledger: collaborative-tmle

Main-path words: 2,088 before, 1,975 after (after the accuracy-review fixes) (budget 2,000). No cell moved; no code cell changed.

| cell | claim (short) | fate |
| --- | --- | --- |
| plan | the key assumption is what the graph leaves out: no unrecorded factor drove both offer and success | dropped (repeats `title` "causal only if the recorded characteristics capture everything...", `identify-reading` "no hidden confounding", and `interpret`) |
| plan | adjusting for staffing is valid either way | kept |
| protocol-heading | the description is optional and does not change the estimate; every result stores its ID (`protocol_fingerprint`) | reworded (dropped "records what the estimate means", which the next clause carries) |
| identify-heading | both methods use this one setup | dropped (not a claim the reader needs; the two fit sections show it) |
| identify-reading | well-defined treatment means an offer means the same for everyone | reworded (dropped the alias "consistency", which the output does not print) |
| tmle-heading | TMLE fits an outcome model and a treatment model, then a weighting correction | reworded (TMLE is spelled out in `title`; abbreviation reused) |
| tmle-reading | the bottom table gives the estimate and its 95% interval | reworded (numbers 0.163, 0.094 to 0.230 dropped: they repeat `title`, and the output prints them) |
| tmle-reading | `Probability limits` caps predicted offer probabilities so no weight grows without limit | reworded (dropped the alias "propensities") |
| tmle-reading | ATT and ATC are effects among offered and non-offered patients, unused here | dropped (false: the summary prints only an `ate` row; accuracy review) |
| tmle-reading | note [1]: interval built from each group's log-odds interval, can sit off-centre | reworded (dropped "(the scale of a logistic regression)" and "under the summary") |
| failure-reading | the treatment model sees only recorded characteristics, so it cannot show a missing confounder | dropped (repeats `refutation-heading` "None can detect a missing confounder" and `assessment-reading` limits) |
| failure-reading | all other claims (14%, 29.8, 0.45, 0.815, cap share 0.0100) | kept |
| identify-reading | "the summary lists four conditions" | dropped (narration of the output; the four conditions follow) |
| association-reading | need is about the same in both groups | dropped (a reading of the printed table no later claim uses) |
| refutation-reading | both methods behave as expected (placebo, noise, subset) | reworded ("For both methods, ...") |
| assessment-reading | "the weights table above says more" | dropped (a pointer to the preceding table, not a claim) |
| assessment-reading | collaborative treatment models separate poorly (AUC 0.52, 0.58) as intended; standard TMLE's, which sees staffing, reaches 0.81 | reworded |
| sensitivity-heading | the bound is computed for standard TMLE because `cleverly` refuses it for this collaborative fit | kept ("The code bounds" -> "It bounds") |
| sensitivity-reading | a confounder as strong as staffing, at its actual weight-side share 0.48, leaves the lower limit at 0.027; one that tied to the offer needs only 0.0073 on the success side to reach zero; staffing's benchmark row gives a lower limit of -0.204 by overstating that strength | kept on the main path, reworded (accuracy review: these back `interpret`'s "thin margin") |
| sensitivity-reading | why the -0.204 row overstates staffing: the 0.9338 gain is a relative rise in nu^2, so reading it as a share is pessimistic; at the actual share 0.48 the limit is 0.027 | moved to Details (same cell's dropdown) |
| sensitivity-reading | robustness value 0.122 (0.079), readiness benchmark 0.092 / 0.012, tipping 0.057 = 1.3 x 0.045 | kept |
| sensitivity-reading | only program staff can judge whether so strong a hidden factor is plausible | reworded |
| sensitivity-reading | the fit slightly underestimates `nu^2`, so the bound is a little narrow; margin covers only the standard estimate | kept |
| interpret | the interval assumes, unconfirmable from the data, a right outcome model, no hidden common cause, consistent offer, no interference | reworded ("without the data being able to confirm it" -> "though the data cannot confirm it"); every condition kept |
