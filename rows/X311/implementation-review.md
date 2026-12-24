# X311 implementation review

Merge after routine checks. Independent review of 90c893ccf2d...6205f72bc7d against rev 2 at 736d803737a9. No blockers, majors, minors or nits.

- Four fields match band_columns. Role, pooled H configuration, grid, alpha, draw count and every member status enter classification. Withheld bands and nulls are score specific.
- Both summary modes report the primary band. Plot notes follow the selected score. Gain, difference and withheld views make no unsupported claim.
- No change to inference, endpoints, point statuses or paired arithmetic. Tests reconstruct both maxima and endpoints. After passing controls, in-memory mutations ignoring a 199-row member and accepting 2,001 draws each failed their intended test.
- H, the pointwise control, null rejection and power match the evidence. Both guides clarify learner responsibility. Adjacent singleton wording matches the observed tie flag.
- The shared fixture supports deterministic reporting checks. No changes to thresholds, exemptions, artifacts, learner gates or validation routes. Diff whitespace passed. Docs impact and broader checks remain separate gates.
