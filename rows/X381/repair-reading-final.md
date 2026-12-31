# X381: final reading of the repairs

Scripts and outputs: [repair-reading-final](repair-reading-final/). The report calls that folder `scratch`; the files it names `*.log` are kept as `*.txt`. `f00-source.txt` is `src/cleverly/effect_curves.py` of cleverly-tmle at f00c0d6c, and is left out. Local folder prefixes are cut from the outputs.

**Do not merge `831dd8b5`.**

**1 blocker, 2 majors, 1 minor.** Documentation is counted with the behavior. EC means `src/cleverly/effect_curves.py`. ε is machine epsilon. SEs and missed errors expressed in ε are normalized by the largest absolute paired curve value.

### 1. Original findings

**No finding on the original cases** (EC:2760–2763, 3048–3060). `supported.py` now refuses at 33.883, `bias.py` at 5.089 and 3.480, and `smaller.py` at 25.94. All padded cases, 8/8 orders and 96/96 `vary.py` fits were refused. All ten million-row helper ratios returned to 3.323 or 2.503. All 24 cluster and eight unequal-weight labels match main. Missing outcomes, fitted copies and the six earlier tests had no finding.

**Minor — row order still matters at a different boundary** (EC:2983–2987). In `ties.py`, choosing the first tied maximum anchors the line at zero or ±3e−15. Four orders pass and two are refused on the same data (`replay.log`).

### 2. Choice of rule

Keep rev 4’s two limits for measurable SEs (`rows/X381/plan.md:80,211`). A gap alone would keep six wrong-sign results 47–48 direct SEs off (`rule1.py`). A conservative fallback where division is undefined is reasonable. The plan gives no waiver for a real omitted direction. The implementation also uses the gap **above** the switch through `held` (EC:2981–2982, 3060).

`edge.py` keeps 14.08ε and refuses 16.09ε at the same lost share of 1.7e−8. The unmasked ratios are 2.33 million and 2.04 million. The gap and rank checks do not establish safety below the switch.

### 3. Direction count

**Blocker — a wrong sign reads `supported`** (EC:2983–2990, 3050–3051). In `sign.py`, 800 identical clusters have gap/spread 1.054e−7. At S = −½, Z = S + g with g = 5·2⁻²⁷. At S = 0, Z = ±d with d = 7.5ε. These are exact binary values. The two Z values at zero have opposite treatment effects of ±½. The tolerance based on the distant endpoint calls this linear, so rank two passes despite three independent columns.

| `sign.py` · `final.log:2–13` | Estimate | SE |
|---|---:|---:|
| Shipped, `supported` | −6.93884e−16 | 6.71e−24 |
| Fit with the omitted sign direction | +1.38784e−16 | 1.45e−26 |

The cell means independently give (d − d² − g²)/2 = +1.38778e−16. Lost share is 4.47e−8, paired SE zero and missed error **33.55 million ε**. `bd5f8c44` refuses. The sign reversal persists without instrumentation.

**Major — the log-ratio count is an upper bound** (EC:2140–2161, 2991–2995). Difference rank is the rank of [1,S,Z]. On the log scale, arm differences lie in that space. The bounds are cells plus the arm-difference rank, and two arm constants plus two columns per binary score or three otherwise, subtracting two shared calibration columns for affine pairs. In 792 checks at 60-digit precision with 2, 3, 4, 5, 6, 7 and 20 values, including offsets, `ranks.py` found no mismatch. Generic affine ranks are 2 on difference and 4, 5, then 6 on log ratio.

- `gridcheck.py` uses {0,1}² plus (2,2). Each first-arm column is additive in S and Z, so the four grid values obey one rectangle identity. Five cells give at most four first-arm values plus three arm differences. The count is eight. The fit refuses at share 2.76e−15. Capping at seven in memory recovers main’s 0.01997428229 (`final.log:21–34`).
- `flat.py` sets both arm means to ½. Calibration intercepts repeat arm constants. For −S, the risk difference also repeats the slope direction. With 3, 4 and 12 values, main keeps rank 4 against counts 5, 6 and 6. For S + ¼ with 4 and 12 values it keeps rank 5 against 6. All five are now refused. Difference scale has no finding (`flatbase.log`, `final.log:35–51`).

### 4. Rounding the missed error to zero

**Major — yes, above the switch too** (EC:3059–3060). In `above.py` two opposite outcome changes preserve the cell means. The missed error is 14.83ε in both fits.

| Paired SE | Raw ratio | Returned | Earlier helpers at `f00c0d6c` |
|---:|---:|---:|---|
| 15.89ε | 0.9333 | 0 | kept |
| 16.34ε | 0.9073 | 0 | refused |

Both now give −1.6653e−16, versus +2.9143e−16 with the direction restored and +3.3307e−16 from cell means (`final.log:14–20,118–125`). The upper case exceeds 0.02 by 45×. The code treats `held` as proof of redundancy. Check actual dependence before waiving either limit.

### 5. Tests and documentation

`tests/unit/test_score_silent_cells.py:998–1114` — all 18 pass. Seven fail on `bd5f8c44`, 15 on `0d8a2302`. One failure on each is a signature mismatch at line 1098, where the test reads the old curve array as a Boolean. With only the two `f00c0d6c` helpers restored, the two log-ratio cell cases and the row-order test fail.

`docs/technical-reference/conditional-effects.md:455–465` — the design and pre-correction reference are right. Algebraic repetition is not assured, and the above-switch exception to the 0.02 limit is missing.

### Limits and commands

Two of 72 extended `identical.py` fits stopped before the guard at 400 clusters and 10,000-fold weights, also on `bd5f8c44` and `0d8a2302` (`limit.py`). No full million-row fit, suite or study ran. I did not test the switch with replicate weights. All five trees were clean.

```powershell
git -C tmle diff bd5f8c44 831dd8b5
git -C tmle diff f00c0d6c 831dd8b5 -- src/cleverly/effect_curves.py
git -C tmle show f00c0d6c:src/cleverly/effect_curves.py | Set-Content scratch/f00-source.txt
$env:PYTHONDONTWRITEBYTECODE='1'
$env:OMP_NUM_THREADS=$env:OPENBLAS_NUM_THREADS=$env:MKL_NUM_THREADS=$env:NUMEXPR_NUM_THREADS='1'
$env:TEMP=$env:TMP="$PWD\tmp"
function Invoke-Group($tree) {
  $env:PYTHONPATH="$PWD\$tree\src;$PWD\$tree"
  env/Scripts/python.exe -u scratch/probes.py $tree @args
}
Invoke-Group base clusters heavy missing target identical grid flat
Invoke-Group tmle supported bias pad smaller order clusters heavy missing target checks cases vary million edge binary ties count identical
foreach ($t in 'parent','before','tmle') { Invoke-Group $t newtests }
foreach ($t in 'parent','before') { Invoke-Group $t checks bias supported order limit }
Invoke-Group before sign flat
Invoke-Group tmle sign above gridcheck flat ranks rule1 intermediate unobserved
foreach ($t in 'tmle','before','base','parent','plans') {
  git -c safe.directory="$((Resolve-Path $t).Path.Replace('\','/'))" -C $t status --porcelain
}
```
