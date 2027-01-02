# X426: reading of the results pages

2027-01-02. Independent reading of cleverly-tmle 63b95aca (results pages, release note and scoring test, on 26331aca) and of the two drafts at c949bb39. Every number was recomputed from the committed rows.

**HEAD1 — not clear. X428 draft — not clear. X433 draft — numerically clear, pending integration and reporting fixes.**

(a) Recomputed 1,536,000 / 152,000 / 67,200 rows. All 44 / 31 / 18 gates clear. One rounding error below.  
(b) The 89.6% is prominent in the technical pages, but the release note omits it and all three omit the follow-up.  
(c) Changed rows, counts and rejecting verdicts fail. Changed manifest gates and a verdict returning `False` pass. Lean checkout fails.  
(d) Several claims extend beyond the measured outputs or subsets. No additional learner or sample-size validation is established.  
(e) Both release anchors occur once on HEAD1, neither on either results branch. Evidence anchors occur zero times on HEAD1, once on their respective branches. Neither draft applies intact to any inspected tree.

**Blocker**
- `test_mar_hidden_design.py:42–46,73` — 14,886 changed to 14,887 passes. Add `assert tuple(record["gate"]) == study.design()` and `assert study.verdict(hits, missing) is None`. The separate cutoff test catches changed executable thresholds.
- `test_mar_hidden_design.py:41–44` — lean checkout raises `FileNotFoundError`. Add `if omitted(folder): pytest.skip("Committed study rows omitted by sparse checkout")` using the repository helper.
- `docs428.py:6,38; docs433.py:4,23` — 0 matches where 1 is required. Apply after combining the evidence sections with HEAD1’s release text and assert each anchor occurs once before writing.

**Major**
- `releases.md:39–43; evidence.md:86–89; policy-ratio-interval.md:48–51` — “can still be too narrow” versus 14,336/16,000, MCSE 0.24 percentage points. Add “The 95% interval for treated risk covered only 89.6%, falling to 88.4% when nobody in the small high-risk group responded. Most misses were below the truth. A separate study is investigating this shortfall.” Track X441 outside reader prose.
- `evidence.md:87–89; policy-ratio-interval.md:53` — 77–83% versus 76.6–95.8% across six outputs. Use “With the response interaction omitted, coverage was 76.6% to 83.3% except for untreated risk, which covered 95.8%.” Delete “Nothing in the fit shows it.” All 16,000 fits recorded a warning.
- `docs428.py:22–31` — add the required control and mixed-subset exact intervals. “With both outcomes, PAR and PAF covered 67.7% (99% interval 63.9–71.3%) and 68.0% (64.2–71.7%). Without the allowance, coverage was 21.5% (19.8–23.2%) and 28.4% (26.6–30.2%) overall, and 71.0% (67.3–74.4%) and 70.2% (66.6–73.7%) with both outcomes.”
- `docs428.py:30,40–41` — “no extra width” versus 1/24 mixed extrapolation PAF intervals widened. Use “In the shared-response setting, neither interval widened when both outcomes appeared. In the extrapolation setting, PAF covered only 4 of 24 such samples.”
- `docs433.py:19–20; policy-ratio-interval.md:97` — distinguish the earlier 93.0%/90.1% from current 100%/100%. Add “With both outcomes, PAF covered 10 of 29 samples with five folds and 5 of 28 in sample. The earlier counts predate this allowance.”

**Minor**
- `docs428.py:28; rows/X428/study-reading.md:25` — 68.1% versus 722/1,061 = 68.049%. Replace with **“68.0%”**.
- `docs428.py:9,15` — four versus 50 rows per jackknife group. Use “Setting, groups of four unless specified” and “Jackknife over 40 groups of 50.”
- `policy-ratio-interval.md:31; docs428.py:7; docs433.py:9` — add “In the copied-row setting, 24 samples lacked intervals for four outputs.” For each draft add “No intervals were missing. Caution information was unavailable.”
