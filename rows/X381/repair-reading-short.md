# X381: short reading before the merge

Scripts and outputs: [repair-reading-short](repair-reading-short/). The report calls that folder `scratch`. The byte store of `bits.py` (15 MB) is left out; the script writes it again. Local folder prefixes are cut from the outputs.

**May merge cf59a67b.**

**0 blockers, 0 majors, 1 minor.**

## 1. Refusal — no finding

`src/cleverly/effect_curves.py:2754–2765` calls the check only when rank is below the column count. At `:2391–2392,3022–3024`, the design SE of the first-order paired curve divided by its largest absolute value is compared with 16ε, inclusive. Here ε is double-precision machine epsilon. At or below the cutoff, the helper returns `None` before division and the caller raises the named `DataError`. A rank-3-of-3 control with identical clusters bypassed the helper. Both zero-spread JK1 cases reached the refusal.

| Rerun | Result in `recheck.txt` |
|---|---|
| `sign.py` | Zero SE refused. Restoring the direction gave +1.38784e−16. |
| `above.py` | 15.89ε refused by the switch. At 16.34ε the error ratio was 0.90734, above 0.02. |
| `edge.py` | 14.075ε refused by the switch. At 16.0875ε the ratio was 2,039,593. |
| `ties.py` | All six orders refused by the switch. |
| `supported.py` | Refused by the original error limit at 33.88278. |

## 2. Above the switch — no finding

`src/cleverly/effect_curves.py:3022–3035` retains both formulas for positive covariate norm. `bits.py` found **zero byte differences** against `0d8a2302` in 80 comparisons. All 60 serialized assessments matched, including 50 with dropped directions. All 20 refusals matched in type and message. Both helper values matched wherever computed. The grid covered both scales, rows, clusters, weights, weighted clusters and JK1. The zero-norm repair below is an intentional exception to literal equivalence.

## 3. Small real SEs — no finding

A real SE can fall below the cutoff through cluster cancellation. In `near.py`, changing one outcome in 40 otherwise identical clusters by 1.12e−13 gave 15.765625ε. The parent kept it as experimental with error ratio 0.01927. The switch refused it. At 1.15e−13 both kept it at 16.1875ε (`control.txt`, `trial.txt`). This is within the settled rule at `rows/X381/repair-reading-check.md:7–9`.

No ordinary comparison hit the switch in the grid, including units of 1e−25 and 1,000-fold weights. Normalization removes a common curve scale. For independent rows with a centered curve of maximum magnitude one, the sum of squares is at least one, so the SE is at least about 1/n. Cluster sums can cancel. In ten million-row helper calls with 1,000-fold weights, the smallest normalized SE was 90,151ε. The error ratios remained 3.3225 and 2.5032 (`large.py`, `tmle.txt`).

## 4. Repairs, documentation and tests

**Repairs and wording — no finding.** At `src/cleverly/effect_curves.py:3025–3027`, zero observed covariate norm gives infinite lost share. Both scales refused the 1e−12 missing-outcome example without division by zero. The 0.3 examples stopped earlier at a singular Hessian. At `src/cleverly/study.py:7592–7597,7948–7952`, finiteness still covers every row. Both public methods caught fitted copies on positive-weight rows in either argument. The message at `src/cleverly/effect_curves.py:2758–2763`, `src/cleverly/study.py:7677–7682` and `docs/technical-reference/conditional-effects.md:462–465,1097` agree on the refusal and separate assessments. The table makes the dropped-direction condition explicit.

**Minor — the tests do not pin 16ε.** All 12 changed cases in `tests/unit/test_score_silent_cells.py:970–1072` passed on the change. Ten failed on `0d8a2302` and eight on `831dd8b5`, four of those eight on message matching. The cases at `:1025,1038` passed on both earlier versions. In `mutate.py`, all 12 still passed at **1ε and 1,024ε** (`mutate.txt`). Add a controlled SE exactly at 16ε and one just above, asserting the named refusal and the ordinary ratio respectively.

## Limits and commands

I read only the four-file library diff and used the test helpers at runtime. I removed obsolete logging from the copied probes and recorded helper returns without changing fit inputs. I ran individual test functions directly, no suite or study. The million-row runs exercised the helper only. The byte comparison covers the stated grid. All four worktrees were clean.

```powershell
git -C tmle diff 0d8a2302 cf59a67b
$p='plans/rows/X381'
(Get-Content "$p/plan.md")[40..213]
Get-Content "$p/repair-reading-final.md","$p/repair-reading-check.md"
$env:PYTHONDONTWRITEBYTECODE=$env:PYTHONUTF8='1'
$env:OMP_NUM_THREADS=$env:OPENBLAS_NUM_THREADS=$env:MKL_NUM_THREADS=$env:NUMEXPR_NUM_THREADS='1'
$env:TEMP=$env:TMP="$PWD\tmp"
function Invoke-Probe($tree) {
  $env:PYTHONPATH="$PWD\$tree\src;$PWD\$tree"
  env/Scripts/python.exe -u @args $tree
}
Copy-Item earlier/repair-reading-final/*.py scratch/
Invoke-Probe tmle -c "import sys,cleverly,pathlib; assert pathlib.Path(cleverly.__file__).resolve().is_relative_to(pathlib.Path(sys.argv[1],'src').resolve()); exec(open('scratch/adapt.py').read())"
Invoke-Probe tmle scratch/recheck.py > scratch/recheck.txt
foreach ($t in 'tmle','parent','before') {
  Invoke-Probe $t scratch/checktests.py > scratch/$t-tests.txt
}
$env:PYTHONHASHSEED='0'
function Invoke-Group($tree) {
  $env:PYTHONPATH="$PWD\$tree\src;$PWD\$tree"
  env/Scripts/python.exe -u scratch/group.py $tree @args
}
Invoke-Group parent real bits > scratch/parent.txt
Invoke-Group tmle real bits large > scratch/tmle.txt
Invoke-Group tmle near jk > scratch/trial.txt
Invoke-Group parent near > scratch/control.txt
Invoke-Group tmle mutate > scratch/mutate.txt
Invoke-Group tmle full > scratch/full.txt
foreach ($t in 'tmle','parent','before','plans') {
  git --no-optional-locks -c safe.directory="$((Resolve-Path $t).Path.Replace('\','/'))" -C $t status --porcelain
}
```
