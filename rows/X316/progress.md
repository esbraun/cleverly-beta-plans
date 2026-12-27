# X316 progress

## Current state

- State: G14 conflict measured and held, Eric answered both scope questions on 2026-12-27. No library PR, registration, adaptive work or closure. G17 excludes 3160503 per early-fit.md.
- Branches: library `codex/x316-risks` @ 42b6aabcc3b. Plans review pins in row.md.
- Open PRs: none for the library.
- Running jobs: none. All X316 VMs and disks verified absent.
- Scratch: temporary operators and downloaded archives cleared. Retain private receipts and codex/x316-width-census-ckpt @ dd68127d496a plus smoke @ 6719a962452d.
- Open decisions: none for Eric. [Both answers](g14-decision.md#erics-answers-2026-12-27) are recorded. Require the written scope amendment, an independent review to clear hold and outside-row change review before library merge.

## Earlier handoffs

- 2026-12-24: Planning baseline #2374 merged. Plan rev 1 and inventory on `codex/x316-plan` @ f9d1672db3c9 cover 41 rows. Only level labels can move. Study sizes await design checks.
- 2026-12-24: Rev 1 #2385 at 4fe0516ed684 reviewed at ebe457eb14d9. Adopted all five findings including G51 clipping and mixed verdicts. Rev 2 on `codex/x316-review` @ a7f6cec07975.
- 2026-12-24: Rev 2 #2393 at 2d3e1d1bfac1 cleared all five findings on `codex/x316-repeat2` @ 9f8bb6af99ef. Library main b8da26d12e79 unchanged. X237 #1303 overlap order stands.
- 2026-12-24: #2395 handed off implementation. G51 at fb69bdf6f524 and notebook fix 9c5b9cd11804 cleared repeat review at 0083a7b3e1ce. Wave A adapters, truth and support through 5680410cf9d under review.
- 2026-12-24: X316 (`codex/x316-risks` @ 3ad68fdb34a), X237 #1303, X313 @ d8cb83cba73 and X319 @ 7afc3a49d78 share tests/tiers.py. X316 and X237 also touch tests/docs_map.py. First ready lands first within existing dependencies. X316 takes earlier merges and preserves the other entries before PR. No hold requested.
- 2026-12-23: X315 (`codex/x315-variance` @ 0250ac1bfed) and X316 (`codex/x316-risks` @ 3ad68fdb34a) also share tests/tiers.py. First ready lands first, preserving both sets of entries and existing dependencies.
- 2026-12-24: G51 record #2405 merged. Two base review findings fixed at 09422328d69 and cleared on repeat at 6653c49f4acd. Three shared VMs occupied. No launch or reservation. Library `codex/x316-risks` @ 890f30741f4.
- 2026-12-24: Base checks #2410 merged. Primary review a427ff835094 found a numerical loss issue. A local checkpoint test unintentionally ran six G17 fits before review. Workers exited and temporary files were removed without use. Exclude root 3160503. No study approval or reservation.
- 2026-12-24: X314 (`codex/x314-sparse` @ db64d09b1447) and X316 (`codex/x316-risks` @ d895409fdc6) also share tests/tiers.py. First ready lands first within existing dependencies. X314 takes prior merges and preserves each study entry.
- 2026-12-24: Incident #2414 resolved by b7272489b63 and fixture isolation. Repeat reviews 490787eaeb59 and 65bae875dd58 clean. 102 guarded fixture tests passed on 9f69648c777. Integrated X237 #1303 at 92073d3da04. Library `codex/x316-risks` @ fe4325f3f1d.
- 2026-12-24: G51 follow-up reviewed clean at 5ef30f5ac976. X237 exposed a G14 width count of 23 instead of 31. Width plan f5711e2ec90c and revised nuisance addendum b4c409803c60 await review. Library `codex/x316-risks` @ db5a9683934.
- 2026-12-24: Width review d2971489cccb found one minor test gap, fixed in 06e161832918. Nuisance repeat 09c4006a5fc1 clean subject to historical correction. No live count yet. Library `codex/x316-risks` @ db5a9683934.
- 2026-12-24: Mask and reduction repeats 5666426b39dd and 5109a8e72947 clean. Replay warning fix reviewed at e4143fa892eb. Design 33ea354437cd and operator fixes 14040e1f975d reviewed for operations at 82486f32b3f3. No fits or launch in this phase. Library `codex/x316-risks` @ 4332c5dfc772.
- 2026-12-24: Design review 7596e4835a45 cleared the two-ID smoke at plans d088daa93bf8. All three slots occupied. Preview USD 0.26 with USD 23.05 estimated remaining afterward. Census mechanics draft 4f11e1dab517 still needs measurements and review. Library `codex/x316-risks` @ 4332c5dfc772.
- 2026-12-24: Recovery review 600dc47a34ef led to durable receipt checks in 8936746e114b. Repeat 892607dc2e84 cleared smoke, 8f135f56c7d3 closed the remaining census helper issue. All three slots occupied. No reservation. Library `codex/x316-risks` @ 4332c5dfc772.
- 2026-12-24: Assign one Sol runner with operator duties under width-smoke.md at e3fa34862541. Two VMs occupied and USD 20.49 left after preview. X317 #1309 ready first under existing shared order. Incorporate after it lands before further shared edits. Library `codex/x316-risks` @ 4332c5dfc772.
- 2026-12-24: All three slots occupied again at final check after #2479. No launch, reservation or checkpoint. Existing assignment remains conditional on clean preflight. Library `codex/x316-risks` @ 4332c5dfc772.
- 2026-12-24: Quota rejected attempt a after reservation. Failed insert confirmed, no instance or disk, no tests or fits. Three VMs occupied by others. Keep the same reviewed design and use fresh label b only on new clearance. Library `codex/x316-risks` @ 4332c5dfc772.
- 2026-12-24: Failed creation a settled to zero. Attempt b stopped before reservation, with no insert, VM or disk. All three slots in use. No smoke fits or tests. X316 is waiting to use one slot for a two-hour maximum. Library `codex/x316-risks` @ 4332c5dfc772.

## Census handoffs

- 2026-12-24: X326 #1310 (claude/project-thread-r5yci1 @ cc6681e850d2) lands before X316 (codex/x316-risks @ 4332c5dfc772) on tests/tiers.py. X316 preserves both sets of tests after merge. No action for X326.
- 2026-12-24: Independent plan review permits G14. Resolve all findings before their gates and request independent review before library merge. Brief 0ba4d7535a59 and repeat dda4699ebe21 replace the earlier operator pin with this handoff merge to use the current launcher. Use only a private settings copy limiting spend to USD 50. No G51 run. Library `codex/x316-risks` @ 4332c5dfc772.
- 2026-12-24: Smoke c launched from f8ac60a9fa6d after a fresh USD 50 preview with USD 20.11 left afterward. One Spot worker, two hours maximum. Infrastructure #1312 goes first on tests/docs_map.py. Plan revision work on codex/x316-revision from f8ac60a9fa6d. Library `codex/x316-risks` @ 4332c5dfc772.
- 2026-12-24: Plan rev 3 on codex/x316-revision @ 08a5a8c4146f addresses the six independent findings. Repeat review pending. G51 remains held. The already assigned G14 audit on codex/x316-risks @ 4332c5dfc772 retains its design and decision boundary.
- 2026-12-24: Smoke evidence 6719a962452d independently checked at 1681582cf73a. Both IDs lost support at visit 3, no other label changes. VM removed after 0.21 hours. Readout 0e6d36660963 and census brief 1586ad9674a0 await full run clearance. Library `codex/x316-risks` @ 4332c5dfc772.
- 2026-12-24: Plan rev 4 on codex/x316-revreview @ 3e6a9e5f4f6c adds required Wave A hazard evidence after rev 3 reviews. No change to the pending G14 census on codex/x316-risks @ 4332c5dfc772. Repeat review next.
- 2026-12-24: Census remediation 2a67144d4d2e passed repeat review bb4c65f60e69. Assign one Sol runner for 1600 fixed draws per side. Three hours maximum, USD 0.39 plus extras. No G51 or registration. Library `codex/x316-risks` @ 4332c5dfc772.
- 2026-12-24: Rev 4 repeat 8b0bd6a636de cleared all three findings. Census operator preparing at 2d8aef39508e. Waiting for main 78735a9e3f8 after X317 #1311. No launch yet. Library `codex/x316-risks` @ 4332c5dfc772.
- 2026-12-24: Main 78735a9e3f8 passed. Infrastructure #1312 landed, X326 #1310 remains first on tiers. Preflight passed, USD 19.96 left after preview, no reservation. Three slots occupied. Library `codex/x316-risks` @ 4332c5dfc772.
- 2026-12-24: X329 #1315 (claude/project-thread-eez8b3 @ 8edc2e2b2456) goes first on _support_rows.py. Take that merge before touching shared support again. Main eccc61e254d passed. Two slots occupied at last check. Library `codex/x316-risks` @ 4332c5dfc772.
- 2026-12-24: Launched census a via the reviewed launcher from 2d8aef39508e. USD 18.40 left in the capped preview. Main eccc61e254d green. X329 order merged #2648. No new study or label permission. Library `codex/x316-risks` @ 4332c5dfc772.
- 2026-12-24: Preserved 79 base captures and six headers at ffb443b058e9. ID 44 historical rejection differs from current with identical estimate and SE. Diagnosis c3c5414b0938 and response 106f421c35c6. Worker and disk removed, no head or reduction. Library `codex/x316-risks` @ 4332c5dfc772.
- 2026-12-24: Confidence plan repeat ac358c5f1489 passed at 99e32db353da. Retain ffb443b058e9 and 6719a962452d, no repeat of captured IDs. Both repos checked, #2648 order holds. Library `codex/x316-risks` @ 4332c5dfc772.
- 2026-12-24: Verifier repeat aad5a48bf6ca and operations repeat b1be5da50af3 clean after corrections to canonical bytes, worker admission and receipt handling. Brief 3c06584cf897 requires 45 fixture checks before continuing. Pinned owners unchanged. Library `codex/x316-risks` @ 8f693ae556ce.

## Next

- Next step: Write the G14 scope amendment from the [answers](g14-decision.md#erics-answers-2026-12-27), then a fresh independent review. Preserve the hold until it clears.
