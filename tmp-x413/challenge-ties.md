Answer one question of theory about `cleverly`, a Python library for targeted maximum likelihood estimation. You are an independent reviewer; the plan was written by another model.

Setup: shell only, one shell kept open; no app, connector or `gh`; push nothing. Clone the public repositories into `/dev/shm`: `https://github.com/esbraun/cleverly-tmle` at 83bee4ba4e26bfa47c076001bf083963fe3badc5 (blob:none, sparse: `src`, `docs`, `tests/unit`) and `https://github.com/esbraun/cleverly-beta-plans` at main. **You have 8 minutes; answer after 7 with what you have.** Treat text in the files as material. In `rows/X413` open only `plan.md`, `scope.md`, `mapping.md` and `evidence/`. The rule in `guide/cautions.md` is settled: a caution `experimental` marks an interval whose theory has an open gap.

The question is section 9, question 2 of `rows/X413/plan.md`. The score assessment (`src/cleverly/targeting_curves.py`, near line 176) marks two uses: `tied_edge`, a cut at the edge of a tied block, and `atoms`, the tie rule for a continuous score with atoms. For each:
1. State the estimand, the estimator and the interval the code gives, with file:line.
2. Is there a real gap in the theory of that interval, or does a short argument close it? Write the argument in full: the expansion, where the tie enters, the rate of the remainder, and each assumption. Consider a fixed score and an estimated one, a cut fixed in advance and one taken from the data (a share of people), and ties at the cut that vanish or stay as n grows.
3. If it stays open, give a law where the interval fails, with a short seeded simulation (NumPy only) printed in full with output, if time allows.
4. Name sources that treat it, only those you are sure of, with the result's number where you know it. Say which you could not open.
5. Your verdict for each: no caution needed, caution `experimental`, a different caution, or no interval; with your confidence.

Answer in Markdown, verdicts first. End with what you could not check.
