Needs another review. 1 blocker, 0 major, 0 minor, 0 nit.

# X316 G51 implementation and statistical claims review

Reviewed `b8da26d12e79..fb69bdf6f524` against plan revision 2 at `2d3e1d1bfac1`, sections 2, 4, 7 and 8. This covers the G51 correction only.

## Verified, no finding

- The theorem's risk sign follows from negating the survival curve in `drift.py:877–895`. At event check four the risk set contributes three retentions and survival through three. The residual cancels the fraction p/b of the plug-in error. Holding both mechanisms zeros all three auxiliary scores. The bounded fluctuation and curve remain active. The estimated-law split and the discussion of clipped indices, residuals, q and product floors agree with the implementation. The H1/H2 restrictions concern the relevant residual or consistent index. Neither the finite example nor observed coverage establishes a negligible remainder.
- The new test in `tests/unit/test_survival_guard_support.py:573–655` compares an analytic last-visit error with a sum over separately expanded event and dropout histories for both arms. Randomization makes 0.5 correct for either arm. Monotone corner checks separate binding and inactive boxes. Gaussian mass is computed separately from conditional quadrature. Relative tolerance with zero absolute slack protects the tiny positive contribution. Replacing the denominator by its raw value erases that signal. Both versions check the held scores and the fluctuation weight. The four cases passed as reported by the implementer. No study or repeat run.
- This is a library behavior check in an existing every-interpreter module under `EVERY_WITH_STUDY_IMPORTS`. The shared edit adds the missing active witness and controls without changing a gate, tier, exemption, label, status, estimator or study. List it in the eventual PR.
- The six edited pages narrow the claim and their new links agree. The measured visit-five arms and difference remain distinct from a general guarantee. The generated correct-model coverage range is 0.9415–0.9525. The largest absolute paired difference across nine known-mechanism rows is about 1.565e-6 pooled SD. No new G51 interval is cleared. The final docs-impact and warnings-fatal build belong to the final sync. There is no stage PR body and the shared worktree has unrelated later edits.

## Finding

**Blocker 1.** `docs/examples/discharge-to-readmission.ipynb:588–596` still promises valid intervals when treatment and censoring models are correct and the wrong event model ranks patients correctly. That ranking does not prevent fitted mechanism errors from splitting true level sets or eliminate the bounding remainder. The next line links to the heading removed by this diff. This is the sole remaining old anchor found in the sibling search. Qualify the neighboring ordinary interval statement as well, since correct mechanisms alone do not justify its standard error under hazard misspecification. Replace the ranking guarantee with a conditional description of the correction and link to `../user-guide/survival-fitting.md#when-a-survival-model-is-wrong`. Check the notebook prose and target before proceeding.

## Remediation

| Finding | Fixed in library commit | Reason and verification |
| --- | --- | --- |
| Blocker 1 | `9c5b9cd11804e99434a8da2ec7d2a375c5ed17f8` | The discharge tutorial now qualifies the ordinary standard error and explains why mechanism errors and limited weights can leave bias despite drift correction. It links to the revised survival guide. A focused Python check failed both old claims and the stale anchor before the edit and passed afterward. Both survival guide links resolve. Comparing parsed notebook JSON after excluding only the source of the `estimate-reading` Markdown cell confirmed identical code, outputs and metadata. `git diff --check` passed and a docs search found no remaining old anchor. This changes statistical prose only and requires fresh review. |
