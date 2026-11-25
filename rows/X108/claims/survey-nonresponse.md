# Claim ledger: survey-nonresponse

Main-path words: 2,078 before, 1,970 after (after the interpret addition, rebalanced) (budget 2,000). No cell moved.

| cell | claim (short) | fate |
| --- | --- | --- |
| plan | question: change in the average score if every eligible patient got the offer; ATE over all, answering or not | reworded (dropped "so the question is") |
| identify-reading | survey adds missing at random and a real chance of a recorded score | kept |
| identify-reading | definition of missing at random (whether recorded is unrelated to value given offer and characteristics) | dropped (repeats `plan`, which defines "missing at random" in plain words) |
| identify-reading | the two chance conditions, of each option and of a recorded score, are partly checked under "Check the fit" | reworded |
| failure-heading | the shortcut answers a different question, whose truth the simulation gives | reworded |
| failure-reading | respondents-like patients are lower-risk and gain more | dropped (repeats `association-reading` and the At a glance) |
| failure-reading | targets agree only when answering predictors do not modify the effect; discharge risk does both; shortcut still needs MAR | kept |
| assessment-reading | calibration slopes near 1 | kept |
| assessment-reading | model line: checks found no problem they can detect | dropped (repeats the cell's opening "Nothing needs attention") |
| assessment-reading | last line: correction step solved its equations; does not show models right | kept |
| assessment-reading | "None of these checks shows that the models or the estimate are right" | dropped (repeats the cell's earlier "it does not show that the models are right") |
| sensitivity-reading | each point has its own interval, from a new correction step for the moved assumption | reworded |
| sensitivity-reading | so its interval measures the moved estimate's sampling error rather than reusing the main one | dropped (repeats the same cell's Details: the new correction step "is what gives the row its own interval") |
| bound-heading | an unrecorded cause of offer and score has two strengths, each a share 0 to 1 | reworded (opening question dropped; the heading asks it) |
| interpret | refutation checks under "Go deeper" behave as expected: shuffled offer about zero, noise barely moves the estimate, 70% refits spread as the SE predicts | new (from the stored `refutation` output: placebo mean 0.0009, noise shift 0.0453 SE, scatter ratio 0.9994) |
| interpret | hidden factor weaker than discharge risk could overturn it | reworded (joined to the previous sentence to keep the paragraph at six sentences) |
| protocol-reading | each result stores the description's ID (fingerprint) | dropped (not a claim the reader needs; library vocabulary) |
| data-heading | generator returns the true effect | reworded |
| association-heading | "compare the patients who answered with those who did not" | dropped (narration; the heading and code say it) |
| data-reading | about a quarter of scores missing, shown as NaN | reworded (the quarter is stated in the At a glance; the reading keeps the NaN marker) |
| protocol-heading | describe the study | reworded ("First," dropped) |
