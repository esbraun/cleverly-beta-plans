# Round 3: persona (fresh reviewer) and accuracy review of round 2

Persona: three blocking flags; quiz Q1-Q7 correct; At a glance gave the answer first; structure
matched the headings apart from the four noted below. Accuracy review: pass with three low findings
and one optional one. After three rounds without a full persona pass, a card went to Eric with the
recommendation to fix the three and open the PR.

Fixes (cleverly-tmle, commit after 7220ea20):

| source | cell | flag | fix |
| --- | --- | --- | --- |
| persona | identify-reading | why these two methods over TMLE | they show how each offer works at the price of more models; TMLE needs its offer or its score models right (also accuracy's optional finding) |
| persona | protocol | field values for own study | comment: each field is plain text; the printed lines are a model |
| persona | compare-reading | agreement cannot catch a shared hidden cause | said in one sentence |
| accuracy | compare Details | 1.155 is the page's interval | said |
| accuracy | compare-reading | why q_bounds | fitted in folds, it rescales the score to 0 to 1 |
| accuracy | sensitivity | hard-coded blip_features | uses FEATURES |
| persona | tells | restated outputs (Monte Carlo shares, refute, sensitivity), narration (compare-heading, note [2]), one-sentence paragraph | trimmed or joined |
| persona | gformula-plans-reading | "Both rows" for three | "All three" |
| persona | snmm Details | six vs five | count dropped |
| persona | sensitivity-reading | reasoning for "much weaker" | the interval spans about 2 SE each side, so a cause a third as strong could move it outside |

Retained: four "over 400 draws" Details blocks (each holds the evidence for its own section); the
"symptom models" / `covariate_learner` naming (the gformula code comment maps them); headings "Try
to break the result" (the reading says why it refits the blip model) and "Compare the two methods"
(the heading cell names the third method).

## Final accuracy check (after Eric chose "fix the three, then PR")

One medium and two low findings, applied: the sensitivity sentence now measures "strength" by the
size of the move; the q_bounds reason is corrected (LTMLE always works on 0 to 1; in folds it cannot
take the range from the observed scores); TMLE needs all its offer models or all its score models
right, not a mix across decisions. Optional: "the means and their difference read `supported`".
Code PR: esbraun/cleverly-tmle#512.
