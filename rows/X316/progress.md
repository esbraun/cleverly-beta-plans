# X316 progress

## Current state

- State: G14 paired census assigned after smoke acceptance and corrected transfer protocol. Rev 4 42aa01f199d2 under independent review. No adaptive work or registration. G17 excludes 3160503.
- Branches: library `codex/x316-risks` @ 4332c5dfc772. Plans review pins in row.md.
- Open PRs: none for the library.
- Running jobs: G14 census assigned subject to final preflight. Scratch: operator x316-width-census and VM ~/x316-width per width-census-draft.md.
- Scratch: smoke cleared, receipts private. Smoke checkpoint 6719a962452d read-only. Census checkpoints on codex/x316-width-census-ckpt.
- Open decisions: proposed G51 finite-size interpretation under review, no G51 runs. Historical G14 scope decision only on measured conflict.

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

## Next

- Next step: Use this handoff merge SHA and width-census-draft.md for one operator. Check fleet, both repos and USD 50 private cap. Reforecast after first receipt and preserve any adverse report.
