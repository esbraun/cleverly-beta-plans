# X59 implementation review 1 (Opus medium, 2026-11-01), branch @ 8fa27f7e

Verdict: not ready for the laptop queue. Blocking:
1. study_stream chunks hold one whole replicate (all scenarios), so R fits serially; chunk_lines must cover (w+1) replicates or split per scenario; fast test.
2. Mutation smoke reuses the unmutated archive and R leaf (run_key ignores the mutation); put mutation and learner in the key or a per-step cache; unit test.
3. ltmle-parity at n = 4,000 leaves the Q bound in 50/500 replicates (first r36); raise n to >= 8,000 and verify all declared replicates in the cloud.
4. Smoke-declared tau has no ceiling; FAIL above a declared ceiling (e.g. 1e-5); G1 fixed at 1e-6, not in declared tolerances.
Major: 5 no gate exercises the follower mapping of the stratified lmtp learner end to end; add G0 end-to-end check and smoke maxima for every paired cell (rev 2.1 G1 candidates); id as integer; row-count assert. 6 CLEVERLY_X59_LEARNER not forwarded nor keyed. 7 G0 cross-image byte identity fragile (collapse version drift): pin common packages or 1e-12 relative. 8 Q-bound / warning stops fatal outside study_stage; R checks non-followers; restrict to followers; pre-verify in Python. 9 missing prefix silently pairs all replicates; refuse. 10 undeclared tau fails only at the end; check at start-up. 11 reference-input builder bytes unrecorded; add a hash block to generated_with.reference.
Minor: 12 policy zero-pattern screen blind (compares ratios with themselves). 13 timing includes the calibration fork (~1.5x). 14 memory step crash / no --memory. 15 tier cost includes descriptive plans (~2x). 16 filling Dockerfile hashes must refresh declared digests in the same commit. 17 docs wrong on --reference-jobs.
Unverified R internals to check first in smoke: id mapping in run_ensemble; 9996b04 predict/summary; SDR gaussian bounding; ltmle gcomp fit$fit$Q and estimates; ltmle warnings.
Fine: S1 ltmle call, IRLS equivalence, mutation witnesses nonzero, reuse and carry-forward, LF, numpydoc. test_method_evidence -k long not completed (>25 min).
