# X315 certificate implementation repeat and operator review

Independent §5 repeat after [the major](archive-review.md) and fix
632d92bc145b. Clean. Zero blockers, majors or minors. Reviewed just the
certificate change on 19c1d9c304f..19982e5de59. The new tests at
test_x315_certify_math.py:64–183 check the chosen endpoint, signed
terms, clipping, suffix minima and the nonsaturated sum including
both coverage margins and each discordance direction. Joint cases
show clearance and isolate failure only at predictive intersection.
No threshold changes.

Independent operator review on 569954ef18a8 verified the CLI,
selectors, 3,623 files, pinned sources and layout. Operator fixes at
42712781d9f6 apply to [qualification](qualification-brief.md)
and the separate [certificate](certificate-brief.md).

| Finding | Resolution |
|---|---|
| One lean clone per repository on a worker | Fetch the lock branch into the plans checkout and use a linked worktree. |
| Exact Python patch equality in provenance | Use 3.13.18 in both syncs, matching the archived pilot manifest. |
| File hash and payload digest differ | Save sha256sum of the published file for transfer and lock. Check payload.qualification.status. Report launch and stop separately. |

Qualification may proceed when a slot is available, after fresh
coordination checks and launcher preview. Both the pilot and the
replay use the original pre-X313 definitions. A *different* integrated
source cannot replay this pilot. Track intervening changes separately
for the next design. No extension or acceptance release.
