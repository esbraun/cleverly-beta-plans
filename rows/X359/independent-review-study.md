# X359 independent review of the study edits

Scripts and outputs: [evidence-study-review](evidence-study-review/). The report calls that folder `scratch`.

# Hold the declared study until the full pass probability is supported

**1 blocker · 2 major · 1 minor**

The test passes at **0.955488** for the events it includes. To clear 0.90 for the declared study, bound the remaining failure risk before starting. With a union bound across individual arms, the available allowance is **0.055322**. Keep the registered gates fixed.

## 1. Registered design — no finding on the combined edits

Each value below is the same before and after. The two intermediate blobs unavailable locally are listed below. References use file names under `tests/studies`, `tests/unit`, `tests/canonical/projection_methods` and `rows/X359`. Plan lines refer to rev 6 at `f8f53899f3`.

|Group|Rows × draws before = after|Outcome / mechanism|Stream|
|---|---|---|---|
|Known|4,000 × 5,600|wrong / known|property|
|Three|4,000 × 5,600|linear / known|property|
|Both|4,000 × 2,400|correct / GLM|property|
|GLM|4,000 × 17,600|wrong / GLM|property_r3|
|Slow|4,000, 16,000, 64,000 × 1,000 each|wrong / slow|property_r3|
|C-TMLE|4,000 × 2,400|correct / per-arm|property|
|Primary|4,000 × 2,400|known intercept|primary|

- `projection_methods.py:90-162,234-313,702-747,787-824`, `test_projection_methods_design.py:193-230`. Seeds 20261531 and 20261532, sample and fold routing, laws P and two, truths, cubic reductions, guard Q,g, bounds and slow offset unchanged. Law two keeps g = expit(0.6V − 0.4W), treatment effect 1 + V + 0.5W and interaction 1.5VW. P keeps g = expit(0.6W1 + 0.3W2) and outcome logit −0.2 + A(0.5 + 0.6W1) − W1 + 2W2.
- Existing budget 3,600, pilots 3,200 + 3,200, extension cutoff 0.90, fallback 0.95, cap 50,000, step 400. Three-term pilot 10,000, range 5,600–17,600. Planning ratios 1.105/1.00, coverages 0.970/0.950, spread 0.74, both ladder signs negative. Smoke cost limit 1.5. See `projection_methods.py:47-56,100-156,985`, `plan.md:290-293,315`.
- Same margins and rules. 95% Wald, 99% decision intervals, 10,000 bootstraps, absolute bias 0.25, ratio 0.93–1.07, coverage 0.92–0.98, sanity 0.8–1.2, coverage floor/ceiling 0.90/0.99, failure bound 0.01, shrink 0.70, inflated lower end >1.07. Pilot-only band 0.95–1.05. Joint threshold 0.90 newly tested as planned. Reporting policy retained. See `projection_methods.py:725-747,782-784,918-937`, `plan.md:205,293,315-316`, `regenerate.py:36-40`.
- `projection_methods_limit.py:57-74,309-333`, `projection_methods_limit.csv:2-278,287,299`. All 277 history CSV lines match byte for byte. Parquet history matches as decoded rows. The four smoke rows **per mode** became 1,000 GLM, 100 ladder and 400 per scale (0–3) distinct draws, two terms each. Limit design remains 200,000 rows, two Q,g, two Q and one empty guard per label. Fresh GLM ratios 1.150398 and 1.081945 average 1.116171, inside (1.07, 1.189). Historical check stays (1.12, 1.16). Replicate zero refit in all six modes. See `test_projection_methods_design.py:330-350,896-912`.

## 2. Withholding — major for interpretation, no finding for SE ratios

`projection_methods.py:657-682`, `test_projection_methods_design.py:1136-1147`. Keep every finite plug-in SE and matching estimate. Dropping high-leverage draws selects on the event that affects spread. Draw 1766 produced four finite rows. V and W both reported `few_deciding_units_plugin` and both scored covered. The test checks finiteness and row count only.

The study page must call this hypothetical plug-in Wald coverage. It hides unavailability and can credit a withheld interval as a success. Give counts and rates withheld by arm and reason, coverage among issued intervals, and the fraction of all draws that both issue and cover, counting withholding as a miss there. State which measure the gate uses. If the claim concerns delivered intervals, resolve that distinction before declaration. The few-cluster miss rule in `plan.md:312` belongs to a separate screen.

## 3. Whole-study probability — blocker

`test_projection_methods_design.py:1150-1207`, `projection_methods_rerun.csv:2-11`, `dr_known_three_4k/summary.csv:2-4`. Independent 80-node normal quadrature in `chance.py` uses the shared single-cell probability functions. The outer calculation subtracts summed failure probabilities. It gives a lower bound under the assumed probabilities, not an exact joint probability.

|Included event|Predictive pass|
|---|---:|
|GLM conservative / sanity|0.999999997 / ≈1|
|Known bias, both terms|≈1 each|
|Both bias, intercept / slope|0.999999971 / 0.999999988|
|Growth, intercept / slope|≈1 / 0.997690340|
|Known calibration family|0.992989853|
|Three calibration family|0.964807720|

**No finding** on the GLM and bias averages, endpoint arithmetic or selected size. The first two use each probe’s reported uncertainty. Growth assumes independent rungs and negative biases. Absolute rises are 0.696002 and 0.316547. The 99% hurdle uses 2.576 times the run SE (0.059309, 0.050200). Adding both probe variances for prediction gives SDs 0.079051 and 0.066106. This is a first-order approximation. The three arms alone clear 0.90 at the minimum 5,600. The separate declaration test checks equality to the run size (`test_projection_methods_design.py:1101-1107`).

Calibration uses pilot noise 1/√(2 × 9,999), not each measured SE. Singleton arms ignore the cross-arm correlations 0.06657, −0.00411 and 0.12821 (`correlations.csv:2-4`). Family products assume independence across arms sharing draws. Summing individual failure probabilities instead gives 0.955322, or 0.95759 with the measured SEs. Changing coverage counts to zero and SE errors to 0.5 in memory left three-term sizing unchanged. Ratio-based planning cannot independently validate empirical coverage.

**Missing risk** (`test_projection_methods_design.py:254-285,431-493,1194-1207`, `plan.md:293,315`). The shrunken and wrong-Q controls have strong historical checks. The inflated control has a prototype and a mutation test, no current pilot summary. Endpoint rung failure estimates are at most about 1.3×10⁻⁷ each, but growth does not imply the middle rung passes. The 16k probe is absent. GLM bias looks negligible, but the two ratio calls omit bias and coverage clauses. Primary uses a separate stream and a floor, so the property intercept does not certify it. C-TMLE can be treated as fixed only conditional on verified replay of passing rows (`plan.md:299`). Ungated spread readings can be excluded. Supply current bounds or documented deterministic checks for the omitted gates, including failure accounting. No evidence here establishes that the full chance is below 0.90 either.

## 4. V diagnosis — minor

`design-review.md:27`, `plan.md:204-205`, `summary.csv:3`. No stop. The normal 99% interval from 0.975298 ± 2.576 × 0.006716 is [0.9580, 0.9926]. It excludes one but lies inside the pilot band. The fresh sequence 0.974, 0.975, 0.989 is consistent with finite-sample attenuation. The rise is small relative to Monte Carlo error. Agreement of points and first-order curves does not check leverage-adjusted SEs. Describe this as a plausible explanation, not proof that no defect exists.

## 5. Pilot integrity — major

`test_projection_methods_design.py:1101-1107,1156-1157,1188-1207`. No finding for missing files. All three CSVs are read unconditionally. Compatible stale or foreign data can pass. Neither the source revision nor stream, content digest, exact probe counts or disjointness is verified. Even a header-only pair table works for singleton arms. The separate historical pilot test can skip at lines 618–621. Bind the three summaries to a manifest with generating revision, stream and seed ranges, counts, expected cells and hashes. Verify compatibility with the declared estimator. The tagged Parquet block at `f35641e0` does not authenticate these CSVs.

## Limits

Two missing local blobs (`401140889` and `8da9c5753`) prevented isolating the two edits to the study driver and design test. Their IDs agree at the first commit and the later baseline. I compared the outer versions for those files. An overly broad combined Python diff also displayed two unrelated library hunk headers and deleted comments. I excluded them from the review. No objects were retrieved. I did not regenerate large limit fits, raw pilots, fresh V draws or the declared run, inspect unlisted source implementations, or establish byte identity of re-encoded Parquet. The independent calculation shares the study’s probability kernels. The exact downstream verdict formulas were outside the permitted diff.

## Command and tool log

PowerShell via exec_command and write_stdin, Git, environment Python, NumPy, pandas, SciPy and installed study/test dependencies. Commands grouped by operation below, with repeated formatting and polling collapsed. The scripts contain the Python calls. No installs, pushes or explicit fetches. Git reported disabled lazy fetching and missing objects on the initial diffs.

```powershell
powershell.exe -NoLogo -NoProfile -NoExit -Command -  # stdin error, exited
$env:PYTHONPATH="$PWD\tmle\src;$PWD\tmle;$env:PYTHONPATH"
$env:PYTHONDONTWRITEBYTECODE=1
$env:OPENBLAS_NUM_THREADS=$env:OMP_NUM_THREADS=$env:MKL_NUM_THREADS=1
# Persistent session used [Console]::ReadLine(), Invoke-Expression and Write-Output
$a='835d13978d4e380181b67e6eb67de2a3bd813451'
$b='f7d3f720dbff9add26fdbdbf96c33849dfbf1459'
$c='32e529eb17395f278e05a97a298a1d63ae3acba5'
git -C tmle rev-parse HEAD
git -C plans rev-parse HEAD
git -C tmle diff --stat "$a..$b"
git -C tmle show --stat $c
$p='plans/rows/X359'
Select-String '^#' "$p/plan.md","$p/design-review.md"
$env:GIT_PAGER='cat'
$env:GIT_NO_LAZY_FETCH=1
git -C tmle --no-pager diff --no-renames --name-status "$a..$b"
git -C tmle --no-pager show --no-renames --name-status --format=%s $c
function Show-Lines($file,$lo,$hi){$i=0; Get-Content $file | ForEach-Object {$i++; if($i -ge $lo -and $i -le $hi){"$i $_"}}}
Show-Lines "$p/plan.md" 285 320
Select-String '2a.4|^4\.' "$p/plan.md"
Select-String '^\d|^\*\*' "$p/design-review.md"
git -C tmle --no-pager diff "$a..$b" -- '*.py'
git -C tmle --no-pager show --format=%s $c -- '*.py'
git -C tmle --no-pager diff --raw --no-abbrev "$a..$b"
git -C tmle --no-pager show --raw --no-abbrev --format=%s $c
git -C plans --no-pager log -3 --format=%h -- rows/X359/plan.md
$t='tmle/tests'
$d="$t/studies"
$u="$t/unit/test_projection_methods_design.py"
$m="$d/projection_methods.py"
Show-Lines "$p/plan.md" 205 209
Select-String 'def |^class ' $u
Get-Content "$d/dr_known_three_4k/summary.csv","$d/dr_known_three_4k/correlations.csv","$d/projection_methods_rerun.csv"
Show-Lines $u 1136 1250
Show-Lines $u 409 523
Show-Lines $u 1082 1110
git -C plans show f8f53899f3:rows/X359/plan.md | Select-String '^Rev [67]'
$files=@('tests/studies/projection_methods.py','tests/studies/projection_methods_limit.py','tests/studies/projection_methods_limit.csv','tests/studies/projection_methods_probes.parquet','tests/unit/test_projection_methods_design.py','tests/canonical/projection_methods/regenerate.py')
git -C tmle rev-list --objects --missing=print --no-object-names "$c^..$b" -- $files
git -C tmle rev-list --objects --missing=print --no-object-names --no-walk "$c^" $a -- $files | Select-String '^\?'
$rev=git -C plans show f8f53899f3:rows/X359/plan.md
$rev[201..206]
Compare-Object $rev (Get-Content "$p/plan.md") | Where-Object {$_.InputObject -in $rev[281..318]}
Select-String '^\w|plugin_std_error|coverage|growth|control' $m
$env:GIT_ALLOW_PROTOCOL='none'
foreach($ref in @("$c^",$c,$a,$b)){foreach($f in $files){git -C tmle cat-file -s "${ref}:$f"}}
Show-Lines $m 240 314
Show-Lines $m 733 786
Show-Lines $m 918 939
Show-Lines $u 542 570
$rev[282]
$rev[314]
git -C tmle diff "$c^" $b -- '*.py' | Where-Object {$_ -match '^[-+@]' -and $_ -notmatch '^\+    '}
git -C tmle diff "$c^" $c -- $files[1]
git -C tmle diff "$a..$b" -- $files[5]
git -C tmle diff "$c^" $b -- $files[0] | Select-Object -Last 23
Show-Lines "$d/projection_methods_limit.py" 286 335
Show-Lines $u 896 914
Show-Lines $m 853 886
$py='env/Scripts/python.exe'
& $py -c "from tests.unit import test_projection_methods_design as t; print(t.MARGINS); t.test_three_term_declaration(); t.test_the_third_run_passes_as_a_whole(); print('passed')"
$rev | Select-String '^## 5|^4. \*\*What ends|^\*The prediction' | ForEach-Object {$_.LineNumber}
git -C tmle ls-tree $a -- $files
git -C tmle ls-tree $c -- $files
Show-Lines $u 330 352
Get-Content "$d/projection_methods_limit.csv" -First 2
Get-Content "$d/projection_methods_limit.csv" -Tail 2
$env:NUMEXPR_NUM_THREADS=$env:BLIS_NUM_THREADS=1
git -C tmle show "$c^:$($files[2])" > scratch/before.csv
git -C tmle show "$c^:$($files[3])" > scratch/before.parquet
git -C tmle show "${b}:$($files[2])" > scratch/after.csv
# Set-Content / Add-Content -Encoding utf8 for check.py, chance.py and report.md
& $py -u scratch/check.py
Show-Lines $u 193 232
Show-Lines $m 787 811
Show-Lines $u 245 275
Select-String 'one_pass' scratch/after.csv | Select-Object -First 1
Select-String 'dr_glm_4k,"Q,g",.,\(intercept\),ratio,.*one_pass' scratch/after.csv
Show-Lines $m 653 665
Show-Lines $u 592 626
& $py -u scratch/chance.py
Show-Lines $m 128 144
Show-Lines $m 816 827
Show-Lines $u 50 59
Show-Lines $u 1109 1135
git -C tmle diff "$c^" $b -- $files[4] | Select-Object -First 20
git -C plans rev-parse f8f53899f3
& $py -u scratch/chance.py > scratch/numbers.txt
Get-Content scratch/numbers.txt -Tail 28
Show-Lines "$d/projection_methods_limit.py" 42 103
Show-Lines $u 275 287
Show-Lines $m 700 724
$rev[289..293]
Get-Content scratch/report.md -First 2
Get-Content scratch/report.md -Tail 3
(Get-Content scratch/report.md).Count
Get-Content scratch/report.md | ForEach-Object {"$($_.Length) "+$_.Substring(0,[math]::Min(44,$_.Length))}
# Final UTF-8 transfer via $encoded chunks and [IO.File]::WriteAllBytes
[IO.File]::WriteAllBytes("$PWD/scratch/report.md",[Convert]::FromBase64String($encoded))
[Convert]::ToBase64String([IO.File]::ReadAllBytes("$PWD/scratch/report.md")) -ceq $encoded
exit
```
