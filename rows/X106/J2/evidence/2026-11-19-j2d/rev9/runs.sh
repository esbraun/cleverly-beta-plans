#!/bin/bash
# J2d rev 9 calibration on the J2g base (claude/x106-part-j2d a4ac5ab, frozen copy /tmp/claude-0/wt_j2d_grid), threads at 1,
# four shards in parallel (traced peaks are per process; seconds are not compared).
cd "$(dirname "$0")"
export PYTHONPATH=/tmp/claude-0/wt_j2d_grid/src OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
P=/home/user/cleverly-tmle/.venv/bin/python
ALL="im f10 wide extra mtp msm hz_point hz_back hz_path hz_policy ext variants"
$P grid.py 20000 g20a.jsonl im > g20-a.log 2>&1 &
$P grid.py 20000 g20b.jsonl mtp msm f10 > g20-b.log 2>&1 &
$P grid.py 20000 g20c.jsonl wide extra hz_point hz_back hz_path hz_policy ext variants > g20-c.log 2>&1 &
($P grid.py 5000 g5.jsonl $ALL > g5.log 2>&1; $P grid.py 100000 g100.jsonl big > g100.log 2>&1) &
wait
$P grid.py 5000 gap.jsonl gap > gap.log 2>&1 &
($P rss.py 20000 rss.jsonl 1; $P rss.py 20000 rss.jsonl default) > rss20.log 2>&1 &
wait
($P rss.py 100000 rss.jsonl 1; $P rss.py 100000 rss.jsonl default) > rss100.log 2>&1
$P workers.py 100000 workers-100k.jsonl > workers-100k.log 2>&1
$P fit.py constants.json g5.jsonl g20a.jsonl g20b.jsonl g20c.jsonl g100.jsonl gap.jsonl > fit.out 2>&1
# Added while the grid ran (before it ended): refit the cells the unpenalized GLM refused as
# singular with a least-squares outcome regression (refit.py), then refit the constants.
for N in 5000 20000 100000; do $P refit.py $N refit-$N.jsonl g5.jsonl g20a.jsonl g20b.jsonl g20c.jsonl g100.jsonl > refit-$N.log 2>&1; done
$P fit.py constants.json g5.jsonl g20a.jsonl g20b.jsonl g20c.jsonl g100.jsonl gap.jsonl refit-5000.jsonl refit-20000.jsonl refit-100000.jsonl > fit.out 2>&1
# Added after the preliminary fit (separable fits under-predicted 3x as one-node hazard): the
# hazard_separable family, then the constants again.
$P grid.py 5000 sep.jsonl hz_sep > sep5.log 2>&1 &
$P grid.py 20000 sep.jsonl hz_sep > sep20.log 2>&1 &
wait
$P fit.py constants.json g5.jsonl g20a.jsonl g20b.jsonl g20c.jsonl g100.jsonl gap.jsonl refit-5000.jsonl refit-20000.jsonl refit-100000.jsonl sep.jsonl > fit.out 2>&1
# Final: fit.py (checked-cell family fix) and packet.py over the committed runs; witness.py probes.
# $P fit.py constants.json g5.jsonl g20a.jsonl g20b.jsonl g20c.jsonl g100.jsonl gap.jsonl refit-*.jsonl sep.jsonl > fit.out
# $P packet.py constants.json > packet.out
# $P witness.py constants.json witness-probe.jsonl [fixture ...]
# Rev 10 (after design-review-j2d-rev9.md; declared before these runs):
# $P grid.py 5000 rev10.jsonl rev10; $P grid.py 20000 rev10.jsonl rev10; $P grid.py 100000 rev10.jsonl rev10_big
# J2D_WORKERS=f10 $P workers.py 100000 workers-f10-100k.jsonl
# J2D_RSS=rev10 $P rss.py 20000 rss10.jsonl 1; J2D_RSS=rev10 $P rss.py 20000 rss10.jsonl default; J2D_RSS=rev10 $P rss.py 100000 rss10.jsonl 1
# grid twins for the RSS cells: $P grid.py 20000 rev10.jsonl @twins.json (twins.json below), $P grid.py 100000 rev10.jsonl @twins100.json
# J2D_MARGIN=1.35 $P fit.py constants.json <all grids> rev10.jsonl > fit.out; J2D_MARGIN=1.35 $P packet.py constants.json > packet.out
# J2D_MARGIN=1.35 $P witness.py constants.json witness-probe.jsonl ltmle_RSJ_RHJ ltmle_eos_RT hz_back_more width sdr_width sep2_RSJ
# The container restarted at about 13:38 UTC and stopped every rev 10 run; the separable R 2 cells
# had refused (a separable fit needs a static arm), so R 2 is now one static and one separable arm,
# and R 3 adds the second separable arm; those refused records were dropped. Every run resumes.
# Rev 10b (declared before these runs, after reading the F 10 worker rows: the parent's traced peak at
# j > 1 grew to 1.6-1.8 draws for SDR and IPSI at F 10, against 1.10 at F 3, and w rose to 1.4-1.5):
# binding cells per family at 20k (draw / peak at most 1.01 under the rev 9 constants, binding.py),
# cold RSS at threads 1 and default; F 5 worker rows for SDR and IPSI at 100k (the shape in F);
# the arithmetic width and the fit_counts cost on the candidate (alloc.py, hwcheck.py).
# J2D_RSS=rev10b $P rss.py 20000 rss10b.jsonl 1; J2D_RSS=rev10b $P rss.py 20000 rss10b.jsonl default
# J2D_WORKERS=f5 $P workers.py 100000 workers-f5-100k.jsonl
# Rev 10c (declared before this run, after kfactor.py found the F 10 SDR and IPSI rows' parent traced
# plus the sum of per-worker RSS peaks above the predicted worker phase): the concurrent footprint
# (parent RSS rise plus every child's RSS above idle at one instant; a child started in the fit
# counts whole) for SDR and IPSI at F 3, 5, 10, SDR MTP and LTMLE at F 10, 100k, j 1, 2, 4.
# The worker term is chosen against this footprint.
# OMP_NUM_THREADS=1 J2D_WORKERS=conc $P workers.py 100000 workers-conc-100k.jsonl
# Rev 11 (declared before these runs, after design-review-j2d-rev10.md, REVISE):
# finding 1: hazard paths R 4 x J 2 at T 4, 8, 12, F 1 and 3, H = T, fitted (family rev11) at 5k and 20k;
# findings 2 and 6: the cold worker footprint, one fresh process per case, n and n_jobs (coldworkers.py),
# SDR and IPSI at F 3, 5, 10, 20 (20k) and F 3, 10 (100k), every other family at F 10 (20k; MTP and paths
# also 100k), two parallel bootstraps; the worker term is re-chosen against the adjusted footprint.
# $P grid.py 5000 rev11.jsonl rev11; $P grid.py 20000 rev11.jsonl rev11
# $P coldworkers.py coldworkers.jsonl
# J2D_MARGIN=1.35 $P fit.py constants.json <rev 10 grids> rev11.jsonl > fit.out; J2D_MARGIN=1.35 $P packet10.py constants.json > packet10.out
# Rev 11b (declared before these runs, after design-review-j2d-rev11.md, READY WITH CHANGES): the worker
# term counts j started workers (j WORKER), not min(j, F); coldterm.py re-derives w with it over the rev 11
# rows plus these confirming cold rows: F 2 at j 4 (LTMLE end of study, hazard paths, hazard one node, 5k),
# a two-replicate parallel bootstrap at j 4 (5k), SDR F 7 (5k), SDR and IPSI F 3 and 10 at 5k, hazard
# paths F 3 and LTMLE survival F 3 at 20k.  The 5k and F 7 rows are checks: w and m are re-derived from the
# rev 11 rows only, and the new rows must read at least 1 against the adjusted cold footprint.
# J2D_COLD=b $P coldworkers.py coldworkers-b.jsonl
# Rev 11c (declared before these runs, after the registered-cell probe found longitudinal_mtp and
# longitudinal_sdr at B 320, n 2,000 predicted 2.2 GiB against 1.6 GiB traced; Eric chose a bins
# calibration): checked high-bin cells, cold workers at high B, and RSS at B 320.  Constants unchanged.
# $P grid.py 2000 bins.jsonl bins; $P grid.py 5000 bins.jsonl bins
# J2D_COLD=c $P coldworkers.py coldworkers-c.jsonl
# J2D_RSS=rev11c $P rss.py 2000 rss11c.jsonl 1
# then extbox.py (rev 11c: lower bounds, excluded cells inside a box drop it) > extbox.out
# Rev 11c amendment (declared before the refit, after sdr_mtp n 5k T 4 R 1 F 5 B 40 read 1.20 inside the
# fitted range): the bins cells are fitted; refit the two continuous families; extbox.py as rev 11b.
# J2D_MARGIN=1.35 $P fit.py constants.json <rev 11 grids> bins.jsonl bins-5k.jsonl > fit.out; extbox.py > extbox.out
# Rev 11c second amendment (declared after fit11c-sum.out failed k: sdr_continuous 3.99 > 3.5): the two
# continuous families minimise the sum of prediction / peak; only their constants.json entries change.
# J2D_RELATIVE=ltmle_continuous,sdr_continuous J2D_MARGIN=1.35 $P fit.py /tmp/c11c.json <rev 11 grids> bins.jsonl bins-5k.jsonl > fit.out
# Rev 11c third amendment (declared before these runs, after design-review-j2d-rev11c.md): bins_low fitted at
# n 2,000 (B 5, 20), bins_check held out; refit (relative objective for the continuous families); merge only
# their entries; extbox.py fails on a checked cell below 1.32 inside the fitted bounds or a box.
# $P grid.py 2000 bins-low.jsonl bins_low; $P grid.py 2000 bins-check.jsonl bins_check; $P grid.py 5000 bins-check.jsonl bins_check
# J2D_RELATIVE=ltmle_continuous,sdr_continuous J2D_MARGIN=1.35 $P fit.py /tmp/c11c.json <rev 11 grids> bins.jsonl bins-5k.jsonl bins-low.jsonl bins-check.jsonl > fit.out
# $P merge11c.py /tmp/c11c.json; $P extbox.py > extbox.out
# Rev 11d (declared before these runs, after acceptance-review-j2d.md, REVISE): the density route.
# $P grid.py 2000 dens.jsonl dens; $P grid.py 5000 dens.jsonl dens; $P grid.py 20000 dens.jsonl dens; $P grid.py 100000 dens.jsonl dens
# $P grid.py 5000 dens-check.jsonl dens_check
# J2D_COLD=d $P coldworkers.py coldworkers-d.jsonl; J2D_RSS=rev11d $P rss.py 20000 rss11d.jsonl 1
# Rev 11d fit (after the runs): J2D_RELATIVE=<the two rev 11c families and the four new ones> J2D_MARGIN=1.35 $P fit.py /tmp/c11d.json
#   <rev 11c grids> dens.jsonl dens-5k.jsonl dens-20k.jsonl dens-100k.jsonl dens-check.jsonl > fit.out; only the four new
#   families' entries are added to constants.json; extbox.py > extbox.out; coldterm.py > coldterm.out (new families' w, m
#   from coldworkers-d.jsonl 20k rows; the 5k rows check).
# Rev 11e (declared before these runs, after review-j2d-rev11cd.md): the band on and off, checked.
# $P grid.py 2000 band.jsonl band; $P grid.py 5000 band.jsonl band; $P grid.py 20000 band.jsonl band; $P grid.py 100000 band.jsonl band
# $P band_check.py band.jsonl > band_check.out   (every band-on cell >= 1.32 under rev 11d constants + BAND)
# Rev 11e amendment (after band_check-outside.out failed the floor at 1.30): BAND inside MARGIN.
# J2D_BAND_INSIDE=1 $P band_check.py band-2k.jsonl band-5k.jsonl band-20k.jsonl band-100k.jsonl > band_check.out
bash bitall.sh postmerge /tmp/claude-0/wt_post_j2d   # post-merge main 1c64e423 vs bit-base
bash bitrun.sh parent /tmp/claude-0/wt_parent_j2d bit-parent.jsonl survival_ctmle   # merge parent of 1c64e423, isolates survival_ctmle diff
