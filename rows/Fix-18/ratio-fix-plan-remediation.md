# Remediation of the review of the Fix-18 ratio-fix plan, rev 1

Answers `ratio-fix-plan-review.md` (written against plans `main` 3b41e70). Plan rev 2 is
`ratio-fix-plan.md`. This table is its own file because the review had not reached `main` when
rev 2 was written; the row's thread may fold it into the review file.

| finding | result | where in rev 2 | note |
| --- | --- | --- | --- |
| B1 contrast form | adopted | section 3, "One-step estimator", "The variance", "Check"; section 5 test 2 | Derived for every pair of levels, with one bracket per ratio direction, so the covariance is defined. `stage6/so_contrast_check.py` confirms it on a level, two contrasts with `natural` and a contrast of two moving plans. Mutation reusing the single-level bracket added. |
| B2 plug-in Q rewards overshoot | adopted | section 2 readings 2 and 3; S1 readings, selection and go rules, controls | The primary reading is the S-weighted relative MSE on every law and size. No rule reads plug-in Q "above". r^1.2 control added. |
| B3 variance must not gate reading 3 | adopted | summary 4; S3 claims 1 and 2; question 3 | The shipped curve gates the library as `lawh-study.md` says; the one-step variance gates only its own interval, and over-coverage fails it. |
| M1 claims beyond the theory | adopted | section 3 "What it is and is not"; section 7 docs sentence; question 1 | The user-harm sentence is gone. |
| M2 member is not a sieve in the history | adopted | section 4 "What is claimed"; section 5 test 5 | The arm replacing the ensemble is withdrawn. No consistency claim. A *growing* setting is screened but still claimed only as a working model. Out-of-span witness and law O added. |
| M3 rounded or discrete doses | adopted | section 3 scope (lattice refusal); section 4 (member not added; pre-image outside support) | Threshold: more than 5% of off-atom rows sharing a dose value. |
| M4 Ŝ unspecified, S1 blind to it | adopted | section 3 "Ŝ"; S1 synthetic residual variance | The cross-fitting departure is stated and measured in S2. |
| M5 S2 at 100 draws; `up` bound | adopted, one part corrected | S2 | 400 draws on Stage 4's seeds. The 0.93 bound on `up` is Stage 4's check 6 (`plan.md`, declared reading 6), and it now applies only to the shipped curve through that check; the one-step variance on `up` is read by S2's own readings. |
| M6 selection and go on the same draws | adopted | S1 "Two seed blocks" | |
| M7 regeneration scope if default | adopted | section 3 scope, last bullet; question 1 | The option is not the default in this row, so no registered study moves. The list is required before the default question is asked again. |
| M8 medians against 1 | adopted | S1 readings and controls; S2 reading 2 | Read against the oracle arm's own median, with the 10th percentile. |
| minor 1 fallback | adopted | section 3 scope | Warning, recorded rate, stop above 1%, and the reason for no maximum. |
| minor 2 test law | adopted | section 5 tests 2 and 3 | |
| minor 3 guard and test | adopted | section 1 "Still to do" | |
| minor 4 evidence not reproducible | adopted in part | section 0; `stage6/perdraw.csv`, `perdraw.py`, three new logs | The held-out predictions total 19 MB and are not committed; per-draw summaries are. The rev 1 claim about withholding groups on two stand-in laws had no file and is withdrawn. The P row with the stacked-loss sieve is dropped from the table (it is in `members.log`). |
| minor 5 "within a few percent" | adopted | section 2 reading 1 | |
| minor 6 S1 laws | adopted | S1 laws | B, G and O are in every no-harm rule. |
| minor 7 S3 seeds | adopted | S3 pilot arms | Replicates 50 to 99. |
| minor 8 tails | adopted | section 4 "What is claimed"; S1 readings | |
| minor 9 cost | adopted | S1 cost; section 4 cost stop | S1 uses the probe's implementation, so nothing is built before the screen. |
| minor 10 sources | adopted | section 0 | Requested from the local research thread. |
| nits | adopted | throughout | "One-step variance"; S as the recursion's S_k; "below the nonparametric bound"; "per-draw"; the screen margin labelled. |
| item 5 and Q3 evidence (row thread's note) | adopted | section 1 "What is void"; section 3; question 2 | Nothing leans on the void H1 numbers. Whether the shipped interval over- or under-covers on law H is stated as unmeasured. |
| recommended answer 1 (option, not default) | adopted | question 1 | |
| recommended answer 2 (decline the replacing arm) | adopted | section 4 | |
| recommended answer 3 (state the limit) | adopted with a change | question 2 | Rev 2 recommends one S3 pilot on the fixed harness first, because the default-change decision has no valid law H numbers. |

Beyond the findings: part C is now built in the library only if S1 passes it, and rev 2 states
before any run that it expects part C to fail S1's go (probe gains of 4 to 8% against a required
25%) and no library here to pass law H's reading 3.

## Rev 3: the re-review of rev 2 (`ratio-fix-plan-rereview.md`)

| finding | outcome | where |
| --- | --- | --- |
| R2-M1 law O fourth moment | adopted | S1 laws: O truncated to [0, 6], with the reason |
| R2-M2 no decision for the option | adopted | S2 "Decision for the option"; S3 claim 2; question 3 |
| R2-M3 question 2(a) waives gated readings | adopted | question 2: pilot first, then an explicit waiver card; the ESS clause is dropped |
| R2-M4 1e-8 reproduction | adopted | S2 arms: A/B replay with `--rtol 0`, drift against committed rows reported only |
| R2-m1 oracle control wording | adopted | S1 controls: mean within MC error of 1 |
| R2-m2 positive control, the 0.75 margin | adopted | S1 arms and controls; go for part C states the margin's reason |
| R2-m3 lattice threshold | adopted | section 3 scope: spacing against a quarter of the median move; the default route warns |
| R2-m4 test 2 tolerance | adopted | section 3 "Check"; section 5 test 2: 4 SE, mutations above 10 SE, a `scale` plan |
| R2-m5 out-of-span witness cost | adopted | section 5 test 5: member alone, error floor; law O is the fit-level witness |
| R2-m6 indefinite Σ̂_os | adopted | S2 readings: PSD check and refusal, rate recorded |
| R2-m7 which sizing rule | adopted | S3 claim 1: rev 7's remedy-noise rule |
| R2-m8 S1 sizing source | adopted | S1 seed blocks: 40 and 80 are floors, sized from the smoke |
| R2-n1 contrast with `natural` | adopted | section 3 "The variance": explicit φ |
| R2-n2 replicates 0 to 3 | adopted as a to-do | S3 pilot arms |
| R2-n3 oracle arms in S2 | adopted | S2 arms and cost |
| local readings (plans #1053) | adopted | section 0; section 3 the outcome-error term −E[r̂²(Q − Q̂)²] and test 2; section 4 Stone's theorem does not cover part C |

Rev 3 check (Opus, PROCEED): the outcome-error term's placement (plug-in only), the longitudinal
definition, the `cross_fit=True` requirement, a dose-dependent Q̂ error in test 2, the separate
b28b848 replay in S2's cost, and a fixed λ and basis for test 5 are applied.
