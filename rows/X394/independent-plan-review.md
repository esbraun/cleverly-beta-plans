# X394: independent review of plan rev 1

**Verdict: amend then implement.** Plan commit `c93bd8af`, code `fcae02df`. 0 blockers, 3 majors, 2 minors.
The rule is right and does not change, so the amendment needs no second round. The builder puts the
corrections below into the plan as its first commit, and I read that text with the finished change. No hold.

## The rule, derived apart from the plan

One fit files, per restriction node, a level under `head[A @ t]` for every label A and a difference
under `head[A vs R @ t]` for every A other than the reference R. The suffix is the same on both, and the
map from A to `A vs R` is injective. So the only possible duplicate is a label L = `A vs R` for a
declared A other than R. Causes and nodes add nothing, because the engine refuses ` @ t=` in a
label or cause on every curve, and `, ` on a competing one. This is the plan's test, neither wider nor
narrower. A label with ` vs ` in it is not enough.

## What was checked

| claim or question | result |
| --- | --- |
| the fault, and the numbers of section 1 | reproduced: 1.858529 and 0.057862 under one name |
| 360 ordered declarations, 24 clashes, no disagreement | reproduced |
| mediation, blip, exact-time, policy and stratum witnesses | reproduced with the values the plan states |
| look-alike labels stay accepted | yes: `never vs always` with reference `never`, `always vs never` with reference `always`, `never vs never`, and `always vs Never` each store every row ([contrast.py](review-probes/contrast.py)). `never vs always` with reference `always` stores 8 of 10, and the plan refuses it |
| a zero risk omits a ratio, so could the exact-time check refuse a sound fit? | no: a ratio name repeats only when the matching difference name does |
| no committed study uses clashing names | screen rerun, 0 of 249. No longitudinal study sets `restricted_horizons=`; the only ones are the exact-time studies, with two fixed arms |
| no study moves, 0 CPU-hours | agreed. No fit with distinct names changes a number |
| the refusal comes before any learner in preview, fit and refit | the anchors in `longitudinal/estimator.py` are right |

## Majors

**1. The reads by role miss two places, and one gives a wrong refutation of a correct estimate.**
Section 3 lists the places that split a label at ` vs `, but not these:

- `validation/refute.py:2791` and `:2868` split every label that holds ` vs `, a level's too.
  They need no restricted mean, so the refusal never protects them.
- `validation/_learner_longitudinal.py:268` reads a level whose name ends in ` vs <reference>` as a
  contrast. Its tilts come back as (2.0, 1.0) where the level's own is (0.5) ([ipsi.py](review-probes/ipsi.py)).

[plasmode.py](review-probes/plasmode.py), 600 people, seed 0, the same third regimen (1, 0) under three names:

| name of the third regimen | true level used by `plasmode` (right: 1.0) | what `refute()` prints for the level, 20 draws |
| --- | --- | --- |
| `switch` | 1.0 | bias 0.14 standard errors, coverage 0.90 |
| `always vs never` | 2.0 | bias −7.42 standard errors, coverage 0 |
| `switch vs usual` | `KeyError: 'switch'` | `simulated_outcome` refuses it as a policy that is not static |

The contrast of that regimen with `never` has the same fault (2.0 for 1.0). The plan keeps `switch vs usual`
as its ordinary, accepted control, so this reaches users who meet no refusal.
*Smallest fix, tried:* take the sides from the estimate's scale and the fit's reference. A level is its own
label; a contrast is the declared A with `A vs R` equal to the label. All three names then give 1.0, 1.0 and
2.0. Use one private helper for this in `study.py`, `_summary.py`, `refute.py` and `_learner_longitudinal.py`.
*Test:* the table above, level and contrast, for `plasmode` and `simulated_outcome`.

**2. The plan refuses one report that is right today, against its own stop rule.**
`RegimeContrast` with the clashing label returns 8 of 8 estimates equal to the clean rename in value, interval
and support label, in both orders ([contrast.py](review-probes/contrast.py)). In one order two parameter keys
name the wrong regimen. Section 1 refuses this fit ("raw rows later hidden"), and section 2a(4) stops the row on
"a new refusal of a unique report".
*Decision:* keep the refusal. The engine's fit has lost two levels, the same regimens under `RegimeMean`
give a wrong report, and one rule for one declaration is easier to use than one that depends on the estimand.
The cost is a rename, before any fitting, for a label that spells out the fit's own contrast, and only with
`restricted_horizons=`. *Fix:* except this case by name in 2a(4), test it, and say it in the PR body and in
`survival-fitting.md`. Without `restricted_horizons=` such a label stays accepted.

**3. One PR is too wide. Split it in two, both built now.**
The reproduced fault and its reads by role sit in the longitudinal code. The rest is about ten other modules
that share only a small duplicate check, and the most invasive part (names of point fits before their axes
are resolved) mostly turns a loud late error into an early one. A defect there should not delay or endanger the first fix.

- **X394:** the shared check; grid restricted means (LTMLE, SDR, tuned, separable, placebo preflight); all
  longitudinal reads by role, with major 1; T1, T2 and the ordinary keys and summaries.
- **[X400](../X400/scope.md):** everything else in section 3, silent faults first. It needs only the shared check.

## Minors

1. Section 3 says that unchecked writes "can replace" conditional rows, and shows only TMLE's late error. For
   `AdaptiveIPTW` the loss is silent: with regimens `a` and `a][S=1`, 5 of 6 rows are stored and 0.4153
   is replaced by 0.7779 ([strata.py](review-probes/strata.py)). This goes among the silent faults of X400.
2. T3's clustered contrast of four labels cannot fail on numbers. No interval moved in 18 contrasts, three references
   by two seeds ([reads.py](review-probes/reads.py)). Assert the arm codes directly, and do not claim corrected intervals.

## Not checked

The tuned-policy suffix rules were read and run on the plan's three labels only. The review of X400's build covers them.
