# X426 — ready for review

**Pending Google study — mar_hidden, 2.85 CPU-hours.** The screen passed. No library change or registered run. X424 rev 3 and X428 still need contract checks.

**Rule in three sentences.** Remove the targeted contribution on each qualifying cut, using received-arm rows for the natural course. Substitute the opposite risk bound, try both endpoints on empty cuts and recompute the reported function. Keep the larger of exact and slope movement, credit joint residuals once and preserve existing safeguards.

**User impact.** Same estimates, potentially wider intervals and revised tests. BASE few draw 0 RR 1.113734 [0.501996, 2.470946], truth 1.85, experimental with OutcomeTailWarning and PositivityWarning. Unpaid slope detected on 26/150 ordinary fits at n=400 with a 5% subgroup and 0/150 at n=2000 with 25%.

**Hits** in order BASE / corrected / true replacement / corrected with floor / true with floor. The oracle replaces risk only on selected cuts. It can move less than an endpoint.

| Design | RR | OR | ey0 over ey_obs |
|---|---|---|---|
| ordinary 150 | 142 throughout | 141 throughout | 143 throughout |
| few 150 | 74/150/144/150/150 | 71/150/144/150/150 | 142/150/110/150/150 |
| extrap 150 | 99/140/122/140/122 | 99/141/122/141/123 | 117/146/137/146/144 |
| extrap 500 | 305/457/401/457/401 | 306/459/404/459/406 | 377/489/458/489/481 |
| ref_p2 150 | 55/150/142/150/150 | 55/150/142/150/150 | 142/150/143/150/150 |
| grouped ordinary 150 | 140 throughout | 140 throughout | 142 throughout |
| grouped few 150 | 124/150/144/150/150 | 123/150/144/150/150 | 45/147/92/147/141 |
| grouped extrap 150 | 102/143/125/143/125 | 102/144/125/144/126 | 91/139/124/139/133 |
| grouped extrap 500 | 311/463/407/463/407 | 311/464/409/464/411 | 284/455/385/460/422 |
| grouped ref_p2 150 | 114/150/142/150/150 | 111/150/142/150/150 | 126/150/143/150/150 |

**Limits.** Extrap RR cleared the chosen 450/500 screen by seven hits. Of 43 misses, 37 had empty focal groups and six mixed responses. Draw 4 still misses RR at .210610 vs .193548 because even zero replacement leaves excess fitted risk elsewhere. Natural upper 1.709577 covers 1.675676. Draw 54 had one success and one failure, as did four others. All five missed both independent ratios, all cautioned. Groups of four test plumbing only, with no simulated dependence.

**Decisions.** Keep the slope floor for clustered natural ratios. Include means and differences. On the 300 review draws ATE and ey1 improved from 108 and 120 hits to 299 each, including 1→45 of 45 supported for both. X413 poor_overlap fired on all 45 and all 255 experimental. For each thin law every affected mean, ATE and ratio was cautioned, leaving no silent coverage denominator. Keep S2 pending final X413 integration. The conditional second stop does not apply.

**Evidence limits.** No established reruns among 253 registrations. Fourteen candidate families with 2,211,000 replicate reads include controls and duplicates. Missing lean replicate files and cut inputs prevent exact movement counts. No test of integrated helpers, final clustered caution replay or registered coverage. The Google result decides the stress claim.

## Commands and last results

Start `date -u` Fri Jan  1 21:02:03 UTC 2027. Resumed Fri Jan  1 21:30:05 UTC 2027. First shell closed during initial retrieval. Continued in the surviving replacement shell. Sites reached were GitHub for the two repositories and PyPI and its package files for locked dependencies.

- `git clone --filter=blob:none --no-checkout` twice, sparse checkouts and `git rev-parse HEAD` ended at f53face3e and ceab2c3a2. `git fetch origin codex/x424-amend` gave 46c263f84. Read clustered.py at cd868fe14.
- `uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project` ended wcwidth 0.9.4. Import verified from src/cleverly/__init__.py.
- `python repro.py 100` ended ordinary [94 95 93 93]. `python ordinary.py` ended 400 26.
- `python oracle.py 150` ended grouped ordinary 140,142,140 in 99.21 CPU seconds. `python oracle.py 500 150 extrap` added grouped 320,321,320 with floor. Rechecked independent natural without inherited slope with `150 0 natural` and `500 150 natural extrap`, ending 343/350 corrected.
- `python frequency.py 150 branch few ref_p2 extrap`, `500 branch_extra extrap` and branch_cluster runs on X413 gave 4000/4000 affected readings marked per layout. `python means.py 300 few` on BASE and X413 ended ey1 supported subtotal 1/45, 45 cautioned on X413.
- `python levels.py 300 few extrap ref_p2 review` gave the mean results above. `python levels.py 150` ended 0 0.0 0.0. `python attack.py` ended alone (2.0218114930628777, 2.6792275825423206).
- `python count.py` ended 253 2211000. `python study.py smoke` ended 3.8407747270000003 2.8450183162962968. `git status --short -uall` showed only the files below and a clean library. No commit or push.

End `date -u` Fri Jan  1 21:42:56 UTC 2027

