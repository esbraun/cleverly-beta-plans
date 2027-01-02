# X443 report

**Ready for review, S3.** One arithmetic repair. Document the remaining limitations.

## Rule
Keep the stored distinction between a failed restoration with _level_loss and a bare refusal without it.
For constant-level component pairs below unit spacing, compute df and acceleration in risk units only when variance and squared spacing are normal.
Keep the row mask, variance, allowance and refusal checks unchanged.

## User impact and reach
On the two-visit panel at 1e-150, BASE stores the risk interval but a fresh
contrast loses it beside withheld RMST and RMTL siblings. The trial returns
[−0.20046438,−0.10290477] again and both signed time intervals.
No ordinary subtraction lost its point in six weighted hazard fits.
These fixed examples measure conditional reach, not population prevalence.

- At mixing probability 0.3 the original risks give −0.02367682532168179
  [−0.03160600,−0.01584694]. The fit emits DataWarning and SparseInfluenceWarning.
  The derived calls were experimental with no new warning. Two of three controls
  without constant levels had no fit warnings. One emitted SparseInfluenceWarning.
- After save/load, result.contrast and linear_functional lost a requested
  +5e-10 in 3/3 constant-level fits and 0/3 controls. A numerical slope
  −1+1e-8 withheld in all three affected fits. A tangent quadratic inherited
  the direct interval. Transforming that difference still withheld.
- With identical policies, passing two identity results to linear_functional
  or smooth_contrast in a hand-built mapping exposes ±0.00675709 and both
  transformed intervals despite direct refusal. No private edits are needed.
  The separate competing refusal in the scope does need private replacement.
  A public near-linear refusal can coexist with a valid exact pair.

## Evidence and limits
All 14 normalized comparisons passed. At 1e-90 BASE silently gave infinite df.
At 1e-150 acceleration also failed. At 1e-160 the first trial lost the allowance,
so the final rule excludes subnormal variance. Six veto checks passed.
Across 52 comparison lines only 11 changed, all at extreme spacings.
The oracle smoke took 1.91 CPU seconds (0.00053 CPU-h).

No affected study identified. No new study or rerun, 0 CPU-h.
The audit used committed source and manifests. Seven manifests lacked a module
index. Dynamic dispatch and omitted replicate rows were not verified.

**Open question.** Should every bare refusal win? No. A near subtraction can
carry the same components. Use original risks and document the limitation.
Identity and tangent callbacks cannot certify provenance from local data.
The small-offset point error remains. No full suite or branch integration ran.
X385 was archived at the plans commit. X396 and X413 row files were outside
the checkout. Overlap was checked from history, BASE and the caution guide.
