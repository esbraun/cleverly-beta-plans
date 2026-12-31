# X382: reading of the merge with X353

Scripts and outputs: [merge-reading](merge-reading/). The report calls that folder `scratch`; a file it names `NAME.log` is kept as `NAME-log.txt`. The two snapshots `main.txt` and `tmle.txt` (425 kB each, sha256 48e0737e93eb79bd and 48e0737e93eb79bd) and `old.txt`, the test file at the parent of aa2594d4, are left out: `check.py` writes the snapshots again.

**Do not merge yet.** Zero-weight rows can materially narrow a newly restored interval.

0 blockers · 1 major · 3 minors, including one inherited floor issue

Reviewed `f6d786418` against `aa2594d4` and `edd7cb45`.

## 1. Deletion agreement

**Major — rounding can erase a group with no followers.** In `src/cleverly/longitudinal/sequential.py:5379–5385,5401–5420`, zero-weight rows contribute zero mass and order. But `src/cleverly/data/validate.py:632` scales weights to the full row count. That common factor changes which positive orders round together at nine significant digits in `src/cleverly/inference/node_variance.py:146–158,209–227`.

`witness.py` uses two treatments, one fold, cell means, positive weights 1 and 1.000000001, and 117 discordant zero-weight followers. Output from `witness.log` follows.

```text
585 influence_curve experimental (2,) psi 0.1666666666 node variance 0.0001785003 CI 0.119014 0.228451
cut, mass/n, followers [(4.16666667, 0.833333, 117)]
468 influence_curve experimental (2,) psi 0.1666666666 node variance 0.0289241969 CI 0.017396 0.693198
cut, mass/n, followers [(3.33333333, 0.5, 117), (3.33333334, 0.333333, 0)]
```

Deletion exposes a cut carrying one-third of the mass with no followers. Main withheld the discordant fit’s interval and shows the same rounding effect with concordant zero-weight rows. The other parent gave both fits node variance 0.0001785003. The merge makes this sensitivity visible on the newly eligible fit. In `trial.py`, multiplying only the order by the positive-row fraction before rounding restored both cuts and node variance 0.0289241969. Keep the mass of positive-weight nonfollowers.

**Minor — inherited cluster cutoff sensitivity.** In `floor.py`, one of 40 clusters has weight 1.3167588915641046 per row. With and without zero-weight rows the effective counts are 39.49999999999999 and 39.50000000000001. Status flips from `unmeasured_estimand_plugin` to `influence_curve` and the interval from [0.090806, 0.242528] to [0.093252, 0.240081]. The label stays experimental. Main reproduces this with concordant rows. Moving the weight by ±0.000001 restores agreement on each side. See `src/cleverly/inference/cluster.py:1848,2013–2024,2143–2156` and `floor.log`.

**Other laws — no finding.** Both fits refused the zero-only cell. One positive follower gave `sparse_arm_plugin`. With variation only on zero-weight rows, both identified the same constant nodes. Status, label, node selection and interval access agreed for fixed five-fold splits, competing events, hazard fits, SDR and ordinary 39/40-cluster cases. Fixed-split values agreed within 2e−15. Unclustered limits moved by up to 0.000248 with the sample-size correction. Redrawing folds moved a point by 0.00334. See `src/cleverly/longitudinal/sequential.py:3895–3915,5334–5341`, `src/cleverly/inference/cluster.py:484` and `docs/technical-reference/longitudinal-tmle.md:1608–1613`.

## 2. Preservation of both changes

**Positive weights — no finding.** `check.py` produced byte-identical snapshots on the merge and main for the tested positive-only laws, including cell masks, order and mass arrays, reported values, intervals, node variances, 628 floor entries and 396 unmeasured keys. See `src/cleverly/_inference_status.py:810–840`.

**Zero weights — no finding in cell selection.** The merged mask selects both the target and the cell rows. The loading calculation separately counts carriers and reads all positive mass at `src/cleverly/longitudinal/sequential.py:5503–5528`. The reporting exceptions are in §1.

## 3. Merged documentation

**Inference — no finding** at `docs/technical-reference/inference.md:1854` for the positive-weight rule and supplement within reach.

**Minor — distinguish an event-free visit from an event-free horizon** at `docs/technical-reference/scope-and-refusals.md:69–73`. With no positive-weight event through either visit, both LTMLE algorithms returned risk zero, `out_of_range_plugin` and no interval. The node variance was diagnostic only. Specify an interior risk with events at another visit for the supplemented interval, and require positive-weight support. See `docs/technical-reference/longitudinal-tmle.md:1618–1620,1690` and `src/cleverly/longitudinal/sequential.py:5352–5354,5375–5385`.

## 4. One-bin control

**Minor — partly closed.** At `tests/unit/test_deep_ltmle_stack_screen.py:167–176`, the revised test passes normally and fails at line 171 when only `tests/studies/deep_ltmle_stack_screen.py:767` forwards ones. The prior test passes that mutation. Ignoring weights in the shared solve at `src/cleverly/longitudinal/sequential.py:4919` still passes both tests. Both iteration lists change from [1, 0] to [1, 1]. The visit-two predictions move from zero to 3.79e−13. Assert zero iterations and unchanged predictions on positive fitted rows independently, as requested in `rows/X382/fix-reading.md:30`. See `control.log`.

## Limits and commands

No suite or large-study rerun. Bitwise agreement covers the sampled laws and installed floor tables. All four worktrees were clean. Scripts checked `cleverly.__file__` against the selected tree. Runs were serial with bytecode disabled and one numerical thread.

```powershell
$env:GIT_ALTERNATE_OBJECT_DIRECTORIES = git -C tmle rev-parse --path-format=absolute --git-path objects
$env:GIT_OBJECT_DIRECTORY = "$PWD\scratch\objects"
git -C tmle show --remerge-diff f6d786418
git -C tmle show aa2594d4
git -C tmle diff edd7cb45 HEAD -- src/cleverly/longitudinal/sequential.py
git -C tmle show 'aa2594d4^:tests/unit/test_deep_ltmle_stack_screen.py' | Set-Content scratch/old.txt
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:OPENBLAS_NUM_THREADS = $env:OMP_NUM_THREADS = $env:MKL_NUM_THREADS = $env:NUMEXPR_NUM_THREADS = '1'
$env:TEMP = $env:TMP = "$PWD\tmp"
function Set-Tree($tree) { $env:PYTHONPATH = "$PWD\$tree\src;$PWD\$tree" }
foreach ($tree in 'tmle','main') {
    Set-Tree $tree
    env/Scripts/python.exe scratch/check.py $tree
    env/Scripts/python.exe scratch/floor.py $tree
    env/Scripts/python.exe scratch/witness.py $tree
}
Get-FileHash scratch/main.txt,scratch/tmle.txt
Set-Tree main
env/Scripts/python.exe scratch/witness.py main concordant
Set-Tree before
env/Scripts/python.exe scratch/witness.py before
Set-Tree tmle
env/Scripts/python.exe scratch/trial.py tmle
env/Scripts/python.exe scratch/control.py tmle
```
