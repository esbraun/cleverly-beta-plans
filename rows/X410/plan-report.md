# X410 — Stopped at step 3

Two rules failed the required checks. I wrote no plan and changed no library code. Users still get the same risk with materially different intervals.

**Rule in three sentences.** The gap rule cuts only at relative drops above 1e-12, which can erase a cut main used. The scope rule takes the larger reach with nearby orders joined and apart, but every joined prefix is already available with distinct computed orders apart. Once arithmetic makes those orders equal, neither version can recover the lost prefix.

**Evidence.** At 384 rows, shuffle 4 keeps risk 0.166666667. Iterated mean goes from SE 0.172190 [0.0173, 0.6943] to 0.031427 [0.1138, 0.2376]. Hazard goes from 0.144262 [0.0255, 0.6050] to the same narrow result. Both show influence_curve, experimental, DataWarning for the constant node and SparseInfluenceWarning for concentrated influence. Neither warns about permutation sensitivity.

**Frequency and severity.** In 77 seconds I found 0/80 paired fits changing SE by more than 1e-6 with randomized baseline, equal or two-way decimal weights and cell means or logistic treatment fits. These are 40 variants of one boundary design under two models, so population frequency remains unknown. A separate panel selected for rounding edges gave 12/80 across four orders. Keep S3.

**Hardest inputs.** In 496 rows with weights 0.1 and 0.4 − 0.3, the nominal inverse chance is (62/32)(49/32) = 2.966796875. Risk stays 0.234375, influence_curve, experimental, DataWarning. Shuffle 1041002 moves iterated mean from [0.06344, 0.58043] to [0.18269, 0.29539] and hazard from [0.03667, 0.71114] to that same narrow interval.

- Original units, iterated mean. Gap joining gives variance 0.000829 against main's 0.019070 in the original order.
- Three times the weights. Even taking all distinct computed orders gives SE 0.13809241 before shuffle 1041003 and 0.02878831 after. Main gives 0.02878831 throughout these three orders at that scale.
- Seven times the weights. All distinct cuts now give hazard SE 0.02878831 against 0.19086449 at scale one, even without shuffling.

**Owner decision.** I recommend retaining the variance floor and investigating cuts defined by cell membership before weight arithmetic. For example, isolating at-risk nonfollowers gives iterated reach 68/256 = 0.265625 here. Pooling gives (196/256)(1 − 0.025^(1/128)) = 0.021750. The first choice can widen genuine ties even with exactly equal weights. The second needs permission to relax the floor. Neither has a general guarantee from this check.

**Where the work meets other rows.** At BASE see src/cleverly/inference/node_variance.py:146-158,209-228 and src/cleverly/longitudinal/sequential.py:5395-5425,5508-5547. X382's multiplier meets both row and cluster cuts at 5532-5539, and the decision loading stays separate at 5522-5523. X334's consumption of reach is from the brief only. Neither PR nor the X334/X382 row files were available in the prescribed checkout. X385 plan.md:178,190,220 preserves the whole-node supplement and leaves boundary_loadings untouched. I could not verify its implementation.

**Studies and limits.** The already launched thin-node-supplement smoke used three fresh draws per law, 36 fits, 98 reach calls, zero differences above 1e-12 for either variant and 31.563 CPU seconds (0.00877 CPU-hours). Primary made zero calls. See tests/studies/thin_node_supplement.py:127-206,218-235,295-320. This gives no registered verdict. The stop precedes the oracle, route audit, registered screen, rerun decisions and sizing. Lean exclusions including canonical parquet and compressed replicate files prevent a complete historical count. No zero-weight or cluster guarantee was established.

## Shell record

Start date -u was Fri Jan  1 18:23:57 UTC 2027. Network use was GitHub for both repositories and the Python package index and its package downloads. A plans status check also lazily fetched one Git object. No push or commit.

- git clone --filter=blob:none --no-checkout https://github.com/esbraun/cleverly-tmle tmle → Cloning into 'tmle'...
- git clone --filter=blob:none --no-checkout https://github.com/esbraun/cleverly-beta-plans plans → Cloning into 'plans'...
- git -C tmle show "$BASE":.lean-checkout | git -C tmle sparse-checkout set --no-cone --stdin followed by checkout --detach and rev-parse HEAD → ab7b9df6ae9d323ca24831803b1a2ad1e06a211b
- git -C plans sparse-checkout set --no-cone --stdin with the requested patterns followed by checkout --detach and rev-parse HEAD → c0033762af8be4a051284bddd2967cfa9b2ed17f
- uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project → + wcwidth==0.9.4
- With PYTHONPATH=tmle/src:tmle, tmle/.venv/bin/python -c 'import cleverly; print(cleverly.__file__)' → verified suffix tmle/src/cleverly/__init__.py
- Same interpreter on plans/rows/X410/probes/ files, one numerical thread. The ordinary panel and its appended detail block ran separately. Last lines follow.

    repro.py hazard 4 0.166666667 0.031427 [0.1138 0.2376] influence_curve experimental ['DataWarning', 'SparseInfluenceWarning']
    sample.py 39 hazard 0 0.03148147 0.03148147
    ordinary.py hazard 66 53 4 0 0.0265504 0.0265504 0.0265504 0.0265504
    ordinary.py hazard 1041003 0.23437499999999997 0.09815339071119807 (0.0948462923554456, 0.47210573613283585) influence_curve experimental ['DataWarning']
    cuts.py hazard 66 53 0.1 100 apart 0.21893796 0.21893796 0.21893796
    thin.py wrong_treatment_model 4 0 0 2.221

End date -u was Fri Jan  1 18:28:57 UTC 2027.

