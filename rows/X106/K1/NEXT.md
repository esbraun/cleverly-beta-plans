# K1 state and next steps (2026-11-15 00:50Z, paused for usage)

State:
- Plan rev 3 READY (design reviews 1-2). Plans PR #668 open (plan, reviews, stage 0, harness).
- K1a (per-fold counterfactual designs): cleverly-tmle branch `claude/project-thread-bhbvsj`
  (head 10b4e9e0), K1a only. Witnesses `tests/unit/test_counterfactual_row_designs.py` pass.
  Memory cells M1-M4 PASS, bitwise (`evidence/2026-11-15/results.jsonl`, labels M1-M4):
  M1 899.1 -> 670.2 MiB; M2 418.2 -> 357.2; M3 180.6 -> 119.5 (limit 48.8 MiB cut, got 61.0);
  M4 191.4 -> 127.3 (limit 51.3, got 64.1). Pilots T1/S/T2/T3 done (all bitwise, ratios ~1.00;
  pairs needed T1 11, S 7, T2 17). Acceptance `run_accept_k1a.sh` was started 00:46Z; its
  pairs land in `results.jsonl` (labels T1, S, T2) and `accept_k1a.log`. If incomplete, rerun
  the script (fresh seeds are fixed in it; keep partial pairs as recorded attempts).
- K1c (raw-word Mammen draws `_uint32_words`): branch `claude/x106-k1c` (c210fd27) still holds
  the old multiply-add too; #692 (K6) owns that half. After #692 merges: rebase K1c onto main,
  drop the fill lines #692 changed, keep `_uint32_words` and `tests/unit/test_multiplier_words.py`
  (frozen fill = post-#692 fill), baseline arm = that main commit; limits K1c-A >= 1.15, K1c-F >= 1.08.

Next steps:
1. Judge K1a acceptance: `stats.py <case> <n> <label> fit 1.10 nonreg` for T1 (bin:4:ate:0
   100000), T2 (bin:50:ate:0 300000), S (bin:4:ate:0 10000; also incremental RSS <= 1.05, 20 MiB floor).
2. Write `acceptance.md` (procedure template), Opus-medium implementation review of the K1a diff
   (`implementation-review.md`), fix findings.
3. Open the K1a cleverly-tmle PR from `claude/project-thread-bhbvsj` (update docs/roadmap.md X106
   row (k) for K1a; run `python -m tests.prose` if docs change); merge on green; post-merge 100k check.
4. K1c as above, then its own PR. Merge plans PR #668 when plans-check is green.

## K1a timing acceptance (completed 2026-11-15 ~01:00Z, all bitwise, isolation checked)

- T1 100k p=4: 11 pairs, cand/base geomean 0.944, upper 95% 1.008 (limit 1.10): PASS.
- T2 300k p=50: 17 pairs, geomean 0.975, upper 95% 1.017: PASS.
- S 10k p=4: 7 pairs, geomean 1.019, upper 95% 1.149, mean difference below the 0.05 s floor:
  PASS on the floor. Still to read: S incremental RSS (limit 1.05, 20 MiB floor) from results.jsonl.
So step 1 above is done except the S RSS read; next is step 2 (acceptance.md, implementation review).

## 2026-11-18 resume

- K1a: implementation review READY, minors fixed (cleverly-tmle `114a818a`); S incremental RSS
  passes; acceptance packet `acceptance.md`. Next: PR from `claude/project-thread-bhbvsj`, merge on
  green, post-merge 100k check.
- K1c: rebased as `claude/x106-k1c-main` (7148fc44 on main 5d34744c). Pilots and acceptance done,
  all pass (`acceptance.md`). Next: implementation review (`implementation-review-k1c.md`), PR, merge.

## 2026-11-18 done

K1a merged (#698), K1c merged (#711), post-merge check recorded in `acceptance.md`. Nothing left.
