# X424 rev 3 — ready for independent review

**S1. Google study pending** in `runner-brief-paf.md`. No observed law had coverage below .90 among intervals without an X413 caution. Only four laws had any such fits, and one had just two. No build, registered draw, study launch, commit or push.

**Rule in three sentences.** For each unanimous cut set the responder risk to q after zeros or 1−q after ones, trying both endpoints when empty. Replace the reference solve’s contribution across that cut for the reference arm and the natural solve’s contribution only on rows receiving the arm, using Y for complete outcomes. Recompute the fraction, average signed fold changes before taking magnitude, reject invalid denominators and retain the larger of the ratio movement and the slope before subtracting credit once.

**User effect.** On `extrap` draw 6 the point stays .271734 and the supported interval widens from [−.576260, 1.090122] to [−.797267, 1.303413], covering −.675676. No label change. In five-fold `extrap`, hits rose from 298 on BASE and 420 on rev 2 to 481 of 500. Among empty groups the counts were 14, 136 and 196 of 213.

## Laws

Each method column gives hits out of N and median length. None, same and mixed give rev 3 hits/count by focal responders. FE counts X413 few_events. Quiet gives rev 3 hits/count with no caution, identical for all three methods on that subset. 0/0 means no observations.

    law N BASE rev2 rev3 none same mixed FE quiet
    fold10 200 197/3.680 198/3.680 197/3.680 33/36 161/161 3/3 197 0/0
    fold7 200 193/3.468 196/3.468 197/3.468 38/41 154/154 5/5 195 0/0
    shrink 200 198/3.327 198/3.327 198/3.327 48/48 145/146 5/6 194 0/0
    additive 200 189/3.437 193/3.437 193/3.437 33/34 157/157 3/9 191 0/0
    weights 200 183/3.522 192/3.522 192/3.522 39/46 150/151 3/3 200 0/0
    strata 200 199/3.929 200/3.929 200/3.929 42/42 154/154 4/4 196 0/0
    rare 200 200/0.218 200/0.218 200/0.218 31/31 166/166 3/3 197 0/0
    response 200 175/1.498 190/1.505 191/1.505 162/170 29/30 0/0 200 0/0
    three 200 197/2.198 197/2.198 197/2.198 55/57 140/141 2/2 198 0/0
    complete 200 194/0.090 194/0.090 194/0.090 18/18 168/174 8/8 0 194/200
    mixed 200 188/0.772 200/1.280 200/1.280 12/12 77/77 111/111 89 0/0
    extrap5 500 298/7.469 420/7.469 481/7.469 196/213 285/286 0/1 499 0/0
    regular 300 284/0.206 284/0.206 284/0.206 0/0 10/13 274/287 0 284/299
    rareRef 280 279/13.339 279/14.081 279/14.276 13/13 112/112 154/155 280 0/0
    partial 300 283/1.156 283/1.156 283/1.156 0/0 77/77 206/223 77 2/2
    ordinary 150 143/0.303 143/0.303 143/0.303 0/0 0/0 143/150 0 143/150
    few 150 140/3.688 147/3.688 147/3.688 29/29 81/81 37/40 110 0/0
    ref_p2 150 144/3.980 150/3.980 150/3.980 18/18 76/76 56/56 94 0/0
    extrap 150 90/7.575 141/7.575 141/7.575 55/63 86/87 0/0 150 0/0

New laws use n=2000. They include 7 and 10 stacked folds, shrinkage C=.015, omitted interaction, unequal weights with zeros, stratum Z=0, 3% treatment, .0005 response, three arms and complete Y with .003 treatment in W=1. The rare reference law had 20 further constant-arm fits without finite limits. The five-fold review and four in-sample laws use review keys.

**Where it still fails.** Under misspecification, 0/6 with one of each outcome covered. With unequal weights only 39/46 empty groups covered. X413 marked every positive addition, including empty `extrap` draw 6. Its few_events code does not detect every sparse group. All nine mixed additive cases had a caution, none had few_events. Keep the mixed limit in the docs. These short screens cannot certify conditional coverage.

**Open questions.** Use each solve’s own surface. For AdaptiveIPTW hold the correction fixed, since neither reported form simply averages the regression. Keep the guard and existing exclusions. X428 owns cluster inference. X399 can reuse the helper with separate tilted surfaces. A fresh reading must clear B2 before implementation.

**Studies and limits.** Eight cells, 32,000 fits, 0.773 projected CPU-hours. The 13 historical studies stand. Missing canonical replicate files prevent individual recounts. The archived X396 plan was absent. I checked its branch history and BASE implementation. The prototype used extended precision prefixes. Production compensated sums and the post-build control hooks still require tests.

## Commands and last results

Start `date -u` was Fri Jan  1 21:38:51 UTC 2027. The old shell was gone. Sites used were GitHub and the Python package index with its file host.

- Both filtered clones succeeded. `git fetch origin claude/project-thread-xc31t1` ended with “couldn't find remote ref”. Fetching the exact SHA succeeded. Sparse checkouts ended at ac97cb6c7 and ab7b9df6a.
- `uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project` ended with wcwidth 0.9.4. Import resolved to the library checkout.
- `targeted.one` serial replay of extrap:0 cf 500 ended with empty 213, hits 14/136/196, maximum gap 1.67e−16, zero poles.
- `python probes/stress.py` on paired outputs ended with extrap quiet 0/0, few_events on 63 empty and 87 unanimous fits.
- `python probes/paths.py` ended with per-arm CTMLE generated_design_plugin [−.047346,.284147]. `python probes/count.py` ended with 13 154600.
- `python probes/study.py smoke` ended with 6.955967271 seconds and 0.7728852523333333 CPU-hours projected. Synthetic merge ended with initial control clear. Library status and plans diff checks were clean.
End `date -u` was Fri Jan  1 21:59:40 UTC 2027.

