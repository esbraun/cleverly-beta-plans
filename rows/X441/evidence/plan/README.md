# Reproduction

Use the two pinned checkouts and the locked dev environment. Set py to the
environment's Python, E to the directory containing this note, PYTHONPATH
to tmle/src:tmle followed by E. Use one BLAS and OpenMP thread per worker.
Run probes/reproduce.py, probes/ordinary.py, then screen.py with
small12:0:50 ordinary:0:5 moderate:0:5 fold:0:3. Run oracle.py. Source
run.sh in Bash. When workers finish run summarize.py, attack.py and count.py.
All study numbers are diagnostic. The RNG root 1741938627 was searched in
the lean declarations before use. The key is [root,j+1,i,38,17]. The
main screen uses i=100000*(one-based position in laws)+shard start+offset.
Fixed fit split seed 71 comes from the law. The reproduction uses 0..199,
the ordinary audit uses 90000..90039. No registered driver runs.

The generator reuses the source of mar_hidden.one up to its first fit
call, replacing the random stream and adding PAR and PAF to the request.
small8 changes group prevalence to .008. more changes it to .018.
response and rare change conditional response to .05 and .005 respectively.
lower sets .65 risk in the group, reverse complements all small12 risks.
All changes are one at a time. Fold is cell 8, a five-fold stacked fit.
No extrapolation of smooth populations into a binary group.

screen.py instruments the two bound functions in memory, keeping the
unmodified returned variance and computing the alternatives side by side.
It then reconstructs the final estimates via dataclasses.replace, so real
interval maps, node deductions, MOVER and skew handling run. Clusters are
excluded from this iid replay. Each shard starts by checking the diagnostic
calibration-shift shortcut against a full fit. Print elapsed CPU seconds,
condition count and hit counts in BASE,A,B,C,D,E order for risk 1.
The separate attack uses actual refits without this shortcut.

paired.csv has one row per law, output and rule. Coverage and conditional
coverage have pointwise Wilson 95% Monte Carlo limits. Below means the
whole interval is below truth. Above is the reverse. Condition is the number
of fits with no observed treated W=1 outcome for discrete designs, even
for risk 0. On smooth designs it is any qualifying empty prefix for that
output. The separate empty_prefix column measures the latter on every law.
Widths are delivered upper minus lower, including for ratios, relative to
the same draw on BASE. Changed means relative width differs by over 1e-10.
Gained and lost count paired hit transitions. Pilot rows are excluded.

Run archive.py after the summary. Keep transient npz arrays in scratch.
The archived CSV index omits the law offset and output codes 0..7 are
rr, natural, or, risk0, risk1, difference, PAR, PAF. Shard zero is pilot.
The 63 main shards took 1900.9 CPU seconds exclusive of interpreter load.
D increased coverage by 187/3000 (paired SE .0044). No other output-law
cell in paired.csv for D was below .92. Only E among repairs fell below
on small8. See attack.txt for actual fresh replays. Retarget has the same
point and same added variance. The pre-existing base variance differs.
