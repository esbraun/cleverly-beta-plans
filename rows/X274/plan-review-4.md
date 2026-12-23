# X274 plan review 4

**Verdict: implement.** Plan rev 4 at plans commit `8fb324d1`. Code read at `e47f8b36dd80` with the uncommitted prototype in
`/home/user/x274-proto`.

Counts: 0 blockers, 0 majors, 0 minors, 0 nits.

This review covers only the change from rev 3 to rev 4, by reading the plan and the code. Nothing was run, and the note, the `headline`
field and their tests are not in the prototype. Review 3's finding is resolved.

## Checks

**The note is true (3.4).**

- The names match the summary's columns: `fold_evaluated` is `FOLD_AVERAGED` and `pooled` is `WHOLE_SAMPLE` (`cv_summary`).
- `TMLE._retarget_detailed` picks the result's estimates by `cv_evaluation`, which also sets `headline`. So the first sentence holds for both values.
- `SupportLabel` has two values, and the helper of 3.2 turns a `supported` record of the other report into `experimental`. So
  "experimental in this report" holds for every estimate, in both directions.
- No row: the other report is already experimental and keeps its reason. With no classification it keeps `UNCLASSIFIED`, which is
  experimental. "Does not cover" stays true when the result's own label is experimental.
- Failed score check: `score_verdict_support` stamps the reports again, both read experimental, and `headline` does not change.
- Fold targeting with a pooled result: the note does not deny the T04 evidence, because it speaks of the label in this report only.

**The tests pin it (4).** The "printed" row pins both texts on the two `repeats=3` fits, which have no row, and excludes "no study". The
"restamp" row pins the name after a failed score check. The "reports" and "mirror" rows pin the experimental label of the other report
where the result is supported.

**No contradiction.** B1's reason, B3, 3.2, 3.3 and section 7 agree with the note.
