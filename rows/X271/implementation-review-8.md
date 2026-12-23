merge after fixes

Blockers 0, majors 0, minors 0, nits 0.

Static repeat review of X271 revision 3, limited to 7a60c84368b..862775a3951 and the major from review 7. The parent thread reports nine fixed-record cases and the direct mutation check passed. I did not rerun tests, studies or docs impact.

## Verified, no finding

- Review 7 major resolved. For two T12 point parents, neither reason contains the cluster sentence. combine_support restores it for derived intervals at src/cleverly/_support.py:491. Lines 522-532 now pass the combined record and parents to _joined_reasons. It extracts the standing conditions once without copying the supported claim. The custom, unverified ratio and bootstrap paths return experimental with no row or evidence and retain parent limits.
- The mixed T12 point and Wald inputs supply the cluster condition more than once across records. The join deduplicates it and the binary assumption. The separate rate check preserves one rate sentence for the mixed pair and adds none for the point pair.
- The shared test extension at tests/unit/test_cluster_population.py:141-158 is necessary. The old test stopped at combination. Reverting the join to parents alone would give zero cluster sentences for the point pair, failing the new exact count. The existing identity mutation still removes the restored condition and the negative assertion remains. No test weakened, threshold lowered, exemption added or evidence rule relaxed.
- No changes to arithmetic, nuisance selection, plotting, public documentation or waivers.

## Findings

None.
