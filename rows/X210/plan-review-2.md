implement

# X210 repeat plan review, rev 2

Reviewed plans commit `7ee81a72d380` as merged at `b8c5ed0c5e4d` against library `e4fbbc29054e`. Scope limited to finding 1, its remediation and the changes since `c0fa1d57b296` in §§3, 4 and 7.

Blocker 0 · major 0 · minor 0 · nit 0

| Claim | Verdict |
| --- | --- |
| Finding 1, default study | Closed. §7 covers both the control row and the wrapped result in default-simultaneous-bands.md:30,140–149. The artifact counts below support the revised reading. The plan retains reporting, band-finite-sample ownership and both oracle comparisons. |
| Finding 1, stacked study | Closed. §7 distinguishes the observed intervals at stacked-arm-indexed-missing-outcome-cvtmle.md:265–272 from the Gaussian calculation and quantile check at 288–306. The accepted range permits below-nominal coverage. Neither gate identifies a cutoff effect. |
| Design and code comments | No finding. mar_arm_indexed_laws.py:379–389 simulates the pointwise limit. test_arm_indexed_cvtmle_method_study.py:175–183 checks that limit separately from the committed max-t comparison and Šidák and Bonferroni mutations at 452–471. §3 also preserves the paired scale rule at property_verdicts.py:927–932 while correcting the pointwise interpretation there and at test_method_evidence.py:2125–2126. |
| Paragraph and table checks | No finding. The search below located the prose in inference.md:2176–2180, the default table row and both results passages. The survival table at ordinary-survival-curve-longitudinal-tmle.md:122–123 includes a different subject from the adjacent curve-only rows. §4 requires section and subject selection, failure on absence, separate table rows and normalized whole paragraphs. Both wrapped mutations must fail even with correct caveats present. This catches line splitting and checks that only look for required phrases while allowing independent scale and quantile claims. |
| Scope | No finding. These revisions change explanations and their checks only. They introduce no nuisance learner, study, rule, theory, plot or assessment change. |

## Findings

None outstanding.

## Reproduction

From the library root, `git grep -inE 'X210|does work|wider critical|restores the nominal' -- docs 'tests/*.py'` located the passages above. Adjacent lines supply the subjects of the wrapped sentences. The following read-only PowerShell check counted the published intervals.

```powershell
foreach ($study in 'default_bands','tmle_mar_arm_indexed_cvtmle') {
  $r = Import-Csv "tests/canonical/$study/properties.csv" | Where-Object property -eq simultaneous_coverage
  $c = $r | Where-Object role -eq control
  $b = $r | Where-Object role -eq positive
  $bad = @($b | Where-Object { !([double]$_.coverage_ci_lower -ge .92 -and [double]$_.coverage_ci_upper -le .98) })
  "$study controls $($c.Count) below $(@($c | Where-Object { [double]$_.coverage_ci_upper -lt .95 }).Count) bands $($b.Count) inside $($b.Count-$bad.Count) outside $($bad.cell -join ',')"
}
```

```text
default_bands controls 25 below 25 bands 25 inside 23 outside categorical_ltmle__simultaneous_band,cde_z0__simultaneous_band
tmle_mar_arm_indexed_cvtmle controls 4 below 4 bands 4 inside 4 outside
```
