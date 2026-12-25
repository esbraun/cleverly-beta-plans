# X54 (l): register S-l3 (PR 5)

Task: register `few-cluster-longitudinal-msm` in cleverly-tmle, merge it, and delete X54 (l) from the
roadmap. Plan `rows/X54/plan.md`: 5.3, 5.4, 5.5, 5.7 to 5.9, 7, 8 step 9. It follows S-l2's registration
(`register-l2-brief.md`, cleverly-tmle `claude/x54-l2-register`): use its code, page and tests as the model,
and start from it if it has not merged.

- **Branch** `claude/x54-l3-register`. Never push to `claude/x54-l23-code`.
- **Record** on `claude/x54-l3-record`, written at `e5c227d3`. Never edit its files.
- **Bias test.** S-l2's independent review (B3, `independent-review-l2-check.md`) found that the bias bound
  ignores the error of the estimated spread. The page takes the same sentence, and links S-l2's table of exact pass
  probabilities. The bounds stay as they ran. `diag/l23-check/bias_replay.py` reads every look again
  with the correct variance; its result is in `diag/l23-check/s-l3/`. Unlike S-l2, some S-l3 verdicts do
  change, so the page gives the counts and says whether a floor moves.
- **Lost fits.** On the competing and survival designs most floors come from `msm=` fits the package refuses (lost
  share above 0.01), not from coverage. The page says which, per key.
- **S-l2's findings B1 and M5** (floors that differ between equal plans) concern regimens. Check that no `msm_*`
  key has the same gap.
- Reviews, checks and merge as in S-l2's brief, then update `progress.md` and `row.md`; the row keeps part (h).
