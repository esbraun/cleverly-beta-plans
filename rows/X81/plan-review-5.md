# X81 plan review 5

**Verdict: implement.** (Fold in the one minor and the nit at implementation. Neither needs
another review.)

Read: `rows/X81/plan.md` rev 5 at plans main `17589e54` (rev 5 commit `f96c8253`), with
`git diff 3f7cbe78 f96c8253 -- rows/X81/plan.md rows/X81/proto/rem3_sizing_design.py`, review 4
(`rows/X81/plan-review-4.md`) and its remediation table, `guide/studies.md` "Sizing", and
`tests/studies/mtp_study_tools.py` at cleverly-tmle `197a7f5c`. This is a narrow repeat review.
Only the three fixes and the text they touched were checked: 2.4 step 4 and the Lemma 2 summary,
the 3.4 docstring paragraph, the section 7 PR 4 row, 5.1 steps 1, 5 and 6, "Diagnosis of a
confirmed departure", the red-row reading's defect clause, and 8 item 3. Settled items are not
re-raised: the accepted findings of reviews 1 to 4, Eric's Q1 decision, and the guide's red-row
reading.

Counts: blocker 0, major 0, minor 1, nit 1.

Every command was run from `/home/user/cleverly-tmle` with `.venv/bin/python`. This review adds
no script.

## Review 4 findings

| finding | fix verdict | note |
| --- | --- | --- |
| 1 (major) screen and `OFF_MEAN` recorded with no consequence | fixed | The trigger, what the diagnosis reads, and what it decides are all declared before the run. The trigger is the stricter choice, a 99% interval that excludes 1. The diagnosis decides between a defect and a finite-sample case, and each outcome has a concrete consequence. No outcome moves R, a threshold or the family. The figures reproduce, apart from one count off by one (nit 1). The `ey_s` reading is conditional, and the evidence it cites supports it. Firing in 76-92% of runs is what the gate's readings predict, so it does not show a misdesigned trigger. One residual issue, about labelling a cause, is new finding 1 |
| 2 (minor) the defect trigger's consequence | fixed; no finding | One consequence everywhere: stop, no R, back to review, and stage 2 is not run on the trigger's account. 5.1 steps 1 and 5, 8 item 3 and the script's docstring agree, and `procedure` agrees too (it returns `None, "defect trigger"` before anything else, and the stage loop breaks on any reason other than `"per_arm no R"`). The red-row clause now reads correctly: no declared row can carry such an interval |
| 3 (minor) Donsker clause for $R_{3,n}$ | fixed; no finding | Step 4 now covers both nuisances in $D_{H^r_n}$. For $g_n$ the class is preserved by the clip. For $\bar Q^r_n$ on the clipped index the class is an assumption at that bound. $1/x$ is Lipschitz on $[\delta, 1]$, Lipschitz maps of bounded Donsker classes stay Donsker, and $\epsilon$ is bounded (it is $O_P(n^{-1/2})$), so the class of $D_{H^r_n}(\bar g^*_n)$ is Donsker. Consistency is now stated as conditional on step 2's assumed rate. The Lemma 2 summary, the 3.4 docstring paragraph and the section 7 PR 4 row carry the same wording |

## Checks on fix 1

**Declared before the run, and the guide is followed.** `guide/studies.md` "Sizing" (line 139)
requires the per-arm fallback to "diagnose a confirmed departure before the declaration". Step 6
and the new paragraph do that. The diagnosis runs at the stage that ends the procedure, before
the declaration commit, and PR 3's sequence (8 item 3) lists it. The wrong exchangeability
rationale is gone, and the text now says correctly that both checks test each cell against 1.
No finding.

**The outcomes are concrete.**
- *Defect.* There are three kinds. (a) The sizing fits do not reproduce the gate's: the same
  `FITS` entries, keys and base seed, and no repeated frame, all of which code can check. The fix
  is to repair the code and rerun the same stage on the same frames under the same procedure.
  That draws nothing new, so it cannot be used to pick an R. (b) A departure traced to the
  repeat rule. (c) A single-draw estimator defect. Both (b) and (c) go back to review, and (c)
  also goes to the gate's owner.
- *Finite-sample (inherited).* All of these must hold: the fresh frames reproduce the reading,
  $d_j$ is unresolved or within ±0.01, and no defect is found. The consequence is that the cell
  is recorded for the gate's owner, kept in the family and in `per_arm_replicates`, and R stays
  at step 3's value.
- *Not reproduced.* The case is recorded with both readings, and with no defect it is treated as
  finite-sample.

No branch changes the band, the R rule, the family or a target, and the closing paragraph says
so. No finding.

**The `ey_s` reading is supported by the evidence it cites.** The plan states it as a
conditional ("If they do and no defect is found"), not as a conclusion. Two pieces of cited
evidence support it. First, H2 and review 2's paired readings: $d_j$ is near 0, so the repeated
cell inherits the single-draw ratio. Second, the gate's own readings. The gate's coverage for
`ey_s` matches an SE about 3% short, as the diagnosis is told to check:

```
$ .venv/bin/python -c "…groupby('cell'): SE ratio = mean(std_error)/sd(estimate), coverage…"
ey_s__known_regimes__correctly_specified       SEratio 0.9712 cov 0.9425 bias/sd 0.002
ey_s__one_step_known_regimes__correctly_spec   SEratio 0.9695 cov 0.9420 bias/sd 0.003
$ python3 -c "…erf(1.96*0.97/sqrt(2)); 2.576*0.0174*sqrt(2000/13200)"
cov at ratio .97 0.9427   hw at R=13200 0.01745
```

At R = 13,200 a repeated reading of 0.97 has the interval [0.9525, 0.9875], which lies inside
[0.93, 1.07], as the plan says. The diagnosis's conclusion is not pre-judged, because the
reproduction and $d_j$ readings decide it. The one residual issue is the plan's example cause
(new finding 1).

**Firing in 76-92% of runs is expected, not a misdesign.** The trigger tests each cell's ratio
against exactly 1. Two facts make it fire often. First, the gate already shows real spread
between cells: the moment τ is 0.016, and the readings run from 0.9695 to 1.0246, so `ey_s` sits
0.031 below 1. Second, at P = 6,000 the half-width is 2.576 × 0.0098 = 0.025, and at 14,000 it
is 0.0165. Every truth model draws one departure per distinct cell with SD 0.016 to 0.03, so some
cell of 7 is confirmed off 1 in most runs. The band, ±0.07, still certifies those cells. The
false-trigger rate when every cell is exactly at 1 is about $1 - 0.99^7 \approx 7\%$, because the
two rows of each cell are nearly identical. That is a reasonable rate for a diagnosis that is not
a stop. The trigger behaves as a "confirmed departure" detector should, and the plan says so
("the expected case, not an alarm"). The diagnosis reads only committed replicates, so firing
often costs little. No finding.

Reproduced counts:

```
$ SIMS=0 .venv/bin/python /home/user/cleverly-beta-plans/rows/X81/proto/rem3_sizing_design.py
the procedure at today's readings and a pilot of 6000: R 13200 (ok (diagnose ey_s__known_regimes, ey_s__one_step_known_regimes)); pooled 20-row rule R None; duplicate check at R 0.9874
the procedure at today's readings and a pilot of 14000: R 9200 (ok (diagnose ate__…, ate_s__…, ey1__…, ey_d__…, ey_s__…, or__…, rr__… [14 rows])); …   (4.6 s)

$ SIMS=500 SCEN=taumom …   (1 m 48 s)
P(no R) 0.018; P(no R | every true ratio in [0.95, 1.05]) 0.010 …; P(second stage) 0.082; {'ok': 120, 'ok (diagnose cell)': 331, 'ok (diagnose cell) (diagnose family)': 39, 'ok (diagnose family)': 1, 'per_arm no R': 9}; R mean 16165 sd 7616 q05/50/95 [7200, 14400, 31600]; … realised family pass mean 0.991
$ SIMS=500 SCEN=tau80 …
P(no R) 0.078; … {'ok': 50, 'ok (diagnose cell)': 392, 'ok (diagnose cell) (diagnose family)': 19, 'per_arm no R': 39}; R mean 19837 …
$ SIMS=500 SCEN=flat …
P(no R) 0.196; … {'ok': 33, 'ok (diagnose cell)': 358, 'ok (diagnose cell) (diagnose family)': 11, 'per_arm no R': 98}; R mean 21510 …
```

P(no R), the stage-2 rate and the R distribution are unchanged from review 4, as the plan claims.
The τ80 and flat counts match (cell 411 and 369; family 19 and 11), and so does the moment
family count (40). The moment cell count is 331 + 39 = 370, not the 371 the plan gives (nit 1).

**Not reproduced: how often it happens by chance.** At F = 4,000 the fresh interval's half-width
is 0.0317. With no defect, the gate's reading falls outside it with probability 0.137 per
triggered cell, and the reverse happens with probability 0.035 (`python3 -c` from the per-frame
SD 0.0174 × √(2000/F)). The branch will therefore come up now and then. Treating it as
finite-sample once the fit-identity check has passed is sound, because that check is what rules
out the defect a mismatch would point to. No finding.

## New findings

### 1. minor: the finite-sample outcome's example cause is not supported by any declared reading

Evidence. The *Finite-sample (inherited)* bullet records "no defect found (or the cause it names,
such as a finite-sample SE bias of that estimand at n = 2,000)". None of the declared readings
separates a finite-sample SE bias from a defect in the single-draw variance estimator for the
stochastic regime `s`:
- the single-draw intervals on the gate frames and on the fresh frames;
- coverage on the P frames;
- the paired $d_j$;
- the fit-identity check.

Both explanations predict the same ratio near 0.97, and the same coverage of about 0.942 (above).
So the listed readings can support "no defect found", but they cannot support naming the cause
as finite-sample bias. The band verdict and R are unaffected, which is why this is minor. But a
declaration that names a cause with no evidence for it is the unsupported claim the record is
meant to avoid, and the gate's owner would act on it.

Remediation. Choose one:
- Record an inherited departure as "inherited from the gate's cell; no defect found; cause not
  established", and delete the example cause.
- Or add one declared reading that does tell the two apart, so the record can name the cause. For
  example, compare the cell's mean SE with the efficient influence function's SD under the known
  mechanism (a large exact-law draw) at n = 2,000. A mean SE that matches the EIF SD while the
  empirical SD exceeds it is finite-sample. A mean SE below the EIF SD points to the variance
  estimator.

### nit 1: the moment-truth cell-trigger count is 370, not 371

5.1 says "at least one cell triggers in 371 of 491". The script prints 331 runs with a cell
trigger only, 39 with a cell and a family trigger, and 1 with a family trigger only. So 370 runs
have a cell trigger, and 371 have any trigger. Read 370, or say "a trigger fires in 371".

## Remediation (plan rev 5.1)

| finding | adopted or rejected | section | note |
| --- | --- | --- | --- |
| minor 1 (unsupported example cause) | adopted | 5.1 step 6, finite-sample outcome | records "cause not established" |
| nit 1 (370, not 371) | adopted | 5.1 step 6 | count and percentage corrected |

Minors and nits only, so the review loop ends here (guide/process.md, "Repeating a review").

