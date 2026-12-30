# X369 probe results

cleverly-tmle `3e2fe8ff`, Python 3.13, one thread a run.

1. `compare.py <rule> <clusters> <draws> <seed> <effect>`: main's jackknife (`again`), the held one (`held`) and the influence curve (`ic`) on the same samples. It holds the policies by patching `fit_policy` in memory, so it runs on main.
2. The same with `ic` as the last argument: 700 to 1,500 samples for the SD.
3. `routes.py`: single fits of each route. Run it once on main and once on a copy with `held.patch`. Its line `oracle` compares the patch with a step that returns the recorded policies again.

Means over samples, as `read.py` prints them. "Cover" at few samples is only a sanity check.

```text
fixed  J=  30 b0=0.3 n=40 bias +0.0089 SD 0.1202 | ic: mean SE 0.1012 rms 0.1022 max/median 1.4 cover 0.950 | again: mean SE 0.1189 rms 0.1201 max/median 1.4 cover 0.950 | held: mean SE 0.1189 rms 0.1201 max/median 1.4 cover 0.950 | failed [0. 0.] again/held over 1.25 in 0.00, over 2 in 0.00
top30  J= 100 b0=0.3 n=10 bias -0.0092 SD 0.0676 | ic: mean SE 0.0548 rms 0.0550 max/median 1.2 cover 0.900 | again: mean SE 0.0564 rms 0.0565 max/median 1.2 cover 0.900 | held: mean SE 0.0568 rms 0.0571 max/median 1.1 cover 0.900 | failed [0. 0.] again/held over 1.25 in 0.00, over 2 in 0.00
top30  J=  30 b0=0.3 n=60 bias -0.0118 SD 0.1096 | ic: mean SE 0.0984 rms 0.0995 max/median 1.4 cover 0.950 | again: mean SE 0.1158 rms 0.1173 max/median 1.5 cover 0.967 | held: mean SE 0.1152 rms 0.1165 max/median 1.5 cover 0.967 | failed [0. 0.] again/held over 1.25 in 0.00, over 2 in 0.00
best   J= 100 b0=0.0 n=12 bias -0.0110 SD 0.0615 | ic: mean SE 0.0549 rms 0.0552 max/median 1.3 cover 0.917 | again: mean SE 0.0811 rms 0.0879 max/median 2.6 cover 1.000 | held: mean SE 0.0570 rms 0.0572 max/median 1.3 cover 0.917 | failed [0. 0.] again/held over 1.25 in 0.42, over 2 in 0.17
best   J=  30 b0=0.0 n=40 bias -0.0163 SD 0.1038 | ic: mean SE 0.1000 rms 0.1009 max/median 1.3 cover 0.975 | again: mean SE 0.1678 rms 0.1746 max/median 2.0 cover 1.000 | held: mean SE 0.1163 rms 0.1170 max/median 1.2 cover 1.000 | failed [0. 0.] again/held over 1.25 in 0.68, over 2 in 0.12
best   J=  30 b0=0.0 n=40 bias +0.0096 SD 0.1231 | ic: mean SE 0.0974 rms 0.0987 max/median 1.4 cover 0.850 | again: mean SE 0.1490 rms 0.1649 max/median 3.0 cover 0.900 | held: mean SE 0.1117 rms 0.1132 max/median 1.4 cover 0.900 | failed [0. 0.] again/held over 1.25 in 0.38, over 2 in 0.07
best   J=  30 b0=0.3 n=40 bias +0.0348 SD 0.1031 | ic: mean SE 0.0980 rms 0.0987 max/median 1.3 cover 0.950 | again: mean SE 0.1144 rms 0.1151 max/median 1.2 cover 1.000 | held: mean SE 0.1144 rms 0.1151 max/median 1.2 cover 1.000 | failed [0. 0.] again/held over 1.25 in 0.00, over 2 in 0.00
blip   J=  30 b0=0.3 n=40 bias +0.0001 SD 0.1156 | ic: mean SE 0.0989 rms 0.1000 max/median 1.4 cover 0.875 | again: mean SE 0.1249 rms 0.1262 max/median 1.3 cover 0.975 | held: mean SE 0.1167 rms 0.1178 max/median 1.3 cover 1.000 | failed [0. 0.] again/held over 1.25 in 0.03, over 2 in 0.00
fixed  J=  30 b0=0.3 n=1500 bias -0.0011 SD 0.1076 | ic: mean SE 0.0986 rms 0.0997 max/median 1.5 cover 0.937 | failed [0. 0.] 
top30  J= 100 b0=0.3 n=700 bias +0.0014 SD 0.0586 | ic: mean SE 0.0570 rms 0.0572 max/median 1.3 cover 0.931 | failed [0. 0.] 
top30  J=  30 b0=0.3 n=1500 bias -0.0021 SD 0.1067 | ic: mean SE 0.0985 rms 0.0996 max/median 1.6 cover 0.937 | failed [0. 0.] 
best   J= 100 b0=0.0 n=700 bias +0.0015 SD 0.0629 | ic: mean SE 0.0558 rms 0.0560 max/median 1.3 cover 0.906 | failed [0. 0.] 
best   J=  30 b0=0.0 n=1200 bias -0.0013 SD 0.1158 | ic: mean SE 0.0966 rms 0.0977 max/median 1.5 cover 0.894 | failed [0. 0.] 
best   J=  30 b0=0.3 n=1200 bias -0.0004 SD 0.1072 | ic: mean SE 0.0993 rms 0.1004 max/median 1.7 cover 0.931 | failed [0. 0.] 
blip   J=  30 b0=0.3 n=1200 bias +0.0002 SD 0.1070 | ic: mean SE 0.0981 rms 0.0992 max/median 1.6 cover 0.914 | failed [0. 0.] 
```

## Probes for rev 2

4. `ties.py`: standard error over the true spread, and coverage, by the gap between the two best policies. A cluster-mean model with no library call. Since rev 3 its default has the shipped cluster multiplier. Output: [output-ties.txt](output-ties.txt).
5. `oracle.py`: test T1 of the plan, on a copy of the library with `held.patch`. Refits by hand, on the path that holds nothing, equal the fit's in every bit. Four mutations of the holding code each break the equality. Output: [output-oracle.txt](output-oracle.txt).
6. `own_choice.py`: the choice reads a covariate and not the outcome. Output: [output-own-choice.txt](output-own-choice.txt).
7. `library_ties.py`, read by `read_library.py`: `LTMLE` fits at a cut and at a tie, [declared first](library-ties-declared.md). Output: [output-library-ties.txt](output-library-ties.txt), samples: [library-ties](library-ties).
8. `converge.patch`, on top of `held.patch`: a refit that did not converge is a failed refit. Tried on seeds 369 to 383 of the review's `convergence.py` with `step_bound=.1, max_iter=5`: every fit with a flagged refit is withheld and every other fit keeps its number. Columns of [output-converge.txt](output-converge.txt): seed, limit, full fit converged, failed refits, (standard error, recorded failures), then a flag per refit.
9. `floor_flags.py`: refits that did not converge in the first draws of a registered study's jackknife cells: 0 of 2,808 ([output](output-floor-flags.txt)).
10. `modifier.py`: rules that read only an effect modifier, as a switch of the whole group and as a cut for each row. Output: [output-modifier.txt](output-modifier.txt).
11. `atom.py`: a row-wise cut on tied covariate values. Output: [output-atom.txt](output-atom.txt).
12. `note.patch`, after `held.patch` and `converge.patch`: the sentence on ties by estimate, and the refusal of several splits. `note_scope.py` ([output](output-note-scope.txt)) and `draws.py` ([main](output-draws-main.txt), [patched](output-draws-patched.txt)) show both.
13. `open_refits.py`, [declared](open-refits-declared.md) before its draws: does a refit that did not converge make the held interval of a fitted policy wrong? Groups: [output](output-open-refits.txt), made by `read_open_refits.py`. Samples: `open-refits/samples.tar.xz`. Silent intervals of the fitted policy, the full fit converged and at least one refit did not:

    | design | silent | RMS SE / RMS error | coverage | read |
    | --- | ---: | ---: | ---: | --- |
    | cap-apart | 316 | 1.12 | .965 | sound |
    | bound | 245 | 1.94 | .955 | sound |
    | bound-rare | 192 | 1.60 | .990 | sound |
    | cap (tie) | 113 | 1.00 | .938 | reported only |
    | bound-tie (tie) | 111 | 1.36 | .946 | reported only |

    No judged group is unsound, so the declared decision is to take item 3.5 and T7 out. The fixed plan of the same designs agrees with X393: with the node bound its silent intervals cover .581 (93) and .885 (191).

    Not declared, read afterwards. (a) `open_refits_bound.py` ([output](output-open-refits-bound.txt)): in all 437 silent samples of the two bound designs every flagged refit is one whose data the bound excludes in a fold. So X393's rule takes all of them. Without the bound the same samples show an interval in 168 of the 437, and those cover 1.000. The bounded ones cover .990 (105) and 1.000 (63) there, and .929 (140) and .984 (129) where the unbounded fit shows none. (b) In the bound design coverage falls with the number of flagged refits: 1.000 with one (167), .887 with two or three (71), 4 of 7 with four or more, so 67 of 78 with two or more. The other two designs show no such fall (214 of 221 and 65 of 67). (c) `open_refits_groups.py`: both folds chose the second arm in all 437 samples with a bound and in 304 of 316 with the cap. The fixed plan's silent samples overlap these in 24, 38 and 2 cases.

    A fault of the shipped code met on the way: `_fold_fluctuations` (`longitudinal/sequential.py`, `combined = replace(solves[0], ...)`) keeps the `failure` of the first fold only, and `FoldFluctuation` has no `failure`. When only a later fold is excluded, the step says `converged=False` with `failure=None`. A mark that reads `failure` misses it: the first run of (a) missed 179 of the 437. The script therefore also counts a fold that did not converge and took no step.
