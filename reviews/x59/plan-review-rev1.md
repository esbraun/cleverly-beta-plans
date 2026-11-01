# X59 plan rev 1: Opus medium review (2026-11-01)

Verdict: needs another revision. Findings (full text kept in the thread session; summary here, each remediated in rev 2):

- B1 G1 listed `mixlast` and `taper`, which have label nodes, so exact parity cannot hold. G1 = `mix` (S2, S3) and `coin` (S3 binary) only.
- B2 S2 five-fold `mix` is pooled versus per-fold targeting; not exact. Removed from G1. S3 five-fold `mix` stays exact (fold-free supplied ratios; `canonical_longitudinal_sdr.py:30-36`).
- B3 S2 fits QuasiBinomialGLM at every node; lmtp SL.glm is gaussian before the horizon. Need an R-side quasibinomial learner (dispatch hook as `lmtp_sdr_adapter.R:142-166`), checked in G0.
- B4 Committed rows were written at 7c656fc; 7 of 15 hashed modules changed since. Smoke identity gate: refit smoke replicates Wald-only at HEAD, equal to committed rows within 1e-12; R fold column equals fitted folds. Manifest carries subject provenance forward unchanged.
- M1 Gate every S1 Wald estimand at numerical tau = max(1e-6, 10 x smoke max), declared before the run; move only as witness strength (move/tau >= 100 on one estimand per scenario); gcomp=TRUE versus untargeted_plugin as its own gate. No 400-replicate pilot needed.
- M2 Nonzero witnesses: declared R-side and cleverly-side mutations must fail each gate by >= 10 x tau.
- M3 ltmle Qform names by L/Y node (one index off); drop A terms, keep W numeric. Assert Q bounds never bind ([5e-4, 0.9995]) rather than map them.
- M4 Margins pass probability at the run's replicate count must be computed before declaration.
- M5 Commit parity.csv per study and a fast test recomputing it.
- M6 Interleaved chunks infeasible (study_stream reads one archive; leaf_key hashes it; checkpoints in the Docker volume) and unnecessary at R_ref <= 150 (archive 15-25 GB). Write the archive once.
- M7 Memory gate on the largest rows x copies x K scenario (categorical_k4, then sdr_policy_k5_mix); reuse driver calibration and CLEVERLY_R_WORKER_CAP; memory.peak needs cgroup v2 kernel >= 5.19, else poll memory.current.
- M8 extra_files must list ltmle_horizon_adapter.R and the learner file; S2/S3 point at the new image; G0 adds byte identity of lmtp_sdr_adapter.R across images; no shipped adapter bytes change.
- m1 reference_scenarios (registry.py:204) already declares unpaired cells.
- m2 Section 7 arithmetic confirmed (108.8 / 673.7 / 726.1 units). Smoke is 25-35 CPU-h, not 20.

24-hour cap: at R_ref = 100, G-P and G1 per-replicate parity hold fully; similarity holds; RMSE marginal; coverage leg fails (needs R about 8,700 x discordance, 260-520); calibration leg unresolved. So margins rows become paired_role="descriptive". Drop S2 crossfit; keep S3 crossfit `mix` only. Priority tiers, a timing-only sizing rule fixed in the declaration, and small-n fresh parity scenarios (ltmle K=5 n=4,000; lmtp mix K=5 m=3 n=8,000, one and five folds; 500 replicates each, about 17 CPU-h).
