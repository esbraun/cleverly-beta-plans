# X130 plan review 17 (rev 19)

**Verdict: amend then implement.** No blockers, 1 major, 1 minor, 1 nit. Rev 19 resolves every
review 16 finding. The separation rule, its controls, the level disclosure and the drift-reading
text are now sound. The one defect is in the new tool-versus-study `Delta` rule, which rev 19 added
to resolve review 16 m1. As written, the rule cannot catch a sign defect in the one case it was
added for: the fallback, where P-slow fails entry (ii). It would also turn cell 3 red for a
correct tool about one time in four. The fix is local to one paragraph. After that, the plan is
ready to implement.

I read rev 19 on plans `origin/main` (`33840322`), diffed it against rev 18 (`cdb60375`), and read
review 16 with its remediation table and the `progress.md` change. Reviewer: Opus plan review,
2026-11-30.

Counts: **0 blockers, 1 major, 1 minor, 1 nit.**

## Review 16 findings: status

| finding | rev 19 | status |
| --- | --- | --- |
| M1 controls not built to fail separation | control (c) replaces each interval with one that contains its whole band; control (a) must fail separation; control (b) is printed only against separation | resolved (see checks) |
| M2 undisclosed move of the level | rev 18's lowering to 0.5 is stated together with the pilot's confident-fail figure (about 6 of 7, interval 0.42 to 0.996); options are presented neutrally; the declaration carries 0.8 until Eric answers | resolved |
| m1 `Delta` comparison has no rule | a rule now exists: a cell 3 rule, read first, on five sets | rule added, but defective (M1 below) |
| m2 false source in `progress.md` | the rev 17 sentence now says its source "did not exist, review 15" | resolved |
| m3 "reading" half-specified | the changed code and docs passages are listed; cell 3's P-ok and P-slow rules are read only while drift is a flag | resolved (nit N1 on one leftover clause) |
| m4 numbers deferred | counts and both power curves are in the plan | resolved |
| N1 label collision | the parts are named "separation part" and "level part" | resolved |
| N2 parenthetical | repaired | resolved |

## Checks that hold

- **Control (c) fails the separation part with certainty.** Every interval contains its whole
  band, so no reading lies wholly outside it. P-mis's confident-fail count is then 0 in every
  cell, and its Clopper-Pearson lower bound is 0. P-ok's upper bound is at least 0.045 (0 of 80),
  so the separation part fails deterministically. The level part also fails. Control (a) fails for
  the same reason, as review 16 confirmed. Both controls now check only that the rule reads its
  intervals. Neither tests whether the rule detects a partial understatement. The plan claims
  nothing more ("built to fail ... with certainty"), so this is not a finding.
- **Dropping control (b) from the separation verdict is honest.** Review 16 offered dropping it.
  The reason given (the readability condition was set for the agreement floor, and the
  confident-fail share at zero bias is not measured) is accurate, and nothing that gated before is
  silently removed.
- **The counts and curves are correct.** Recomputed with `scipy.stats.beta`: P-ok's per-cell upper
  bound is 0.0451 at 0 of 80 and 0.2618 at 13. P-mis then needs 5 and 14 of 30. The level part
  needs 105 of 120 at `L = 0.8` and 72 at `L = 0.5`. The table matches review 16's.
- **No loosening.** Until Eric answers, the declaration carries the stricter level (0.8). The
  agreement floors (30 of 30), `reporting` and the publication terms are unchanged. Merging now
  requires both parts of the separation rule (`plan.md` line 77). The provenance paragraph states
  rev 17's and rev 18's history accurately. It also says that 0.8 comes first only because it was
  the level first proposed, and that it is not chosen from the pilot.
- **The drift "reading" text is now specified.** The list covers the code (`reading`,
  `would_show`, `LearnerCheck.flagged`), the `nuisance-learners.md` row, `validation-methods.md`
  and 2.3's heading. Section 1 item 4 does not mention a flag, so it needs no change. The blind-spot
  sentence and the `Delta` comparison stay rules under either answer.

## Owner questions

Both are posed correctly and need no change. (1) `L`: both power curves are beside the options,
and the plan recommends neither. (2) Drift as a reading: review 15's assessment stands. It is a
reading under the recommended option and loosens no rule.

## Findings

### M1 (major). The tool-versus-study `Delta` rule cannot see a sign defect in the fallback it was added for, and it false-alarms on a correct tool about 23% of the time

Location: section 5, True status, P-slow entry (ii): "Rule (a cell 3 rule, run on the P-slow and
P-ok tuning sets and the cell's data sets whether or not P-slow qualifies): the 95% interval of
the mean paired difference, tool `Delta(1/2)` less study-code `Delta(1/2)`, over each set's data
sets contains 0."

The stated purpose is that "a sign defect in the tool shows as a disagreement and is diagnosed as
a red cell, not absorbed by the fallback". The mean-paired-difference statistic does not serve
that purpose, for three reasons.

**1. It has no power where the purpose needs it.** If the tool's sign is flipped, each paired
difference is about `-2 Delta_D`, and their mean is `-2` times the study's mean `Delta`. That is
the quantity entry (ii) already tests. On a P-slow set (between-data-set SD 0.41, review 13), the
mean difference has SE of about `0.82/sqrt(200) = 0.058`. Its 95% interval excludes 0 exactly when
the study's own mean `Delta` excludes 0, which is the condition for (ii) to pass. I simulated 200
data sets with `Delta_D ~ N(0.04, 0.41)`, study and tool share-draw noise of SD 0.025, and a
sign-flipped tool. Conditional on (ii) failing, the rule caught the flip with probability
**0.009**. When (ii) passes, its power is 0.86 at a mean `Delta` of 0.088 SE (review 13's value),
0.54 at 0.06 and 0.28 at 0.04. On P-ok and P-mis, whose mean `Delta` is about 0, its power is the
false-alarm rate. This is the exact-law blindness that CLAUDE.md warns about: the term the rule
needs, the mean `Delta`, vanishes in the case the rule exists for. Review 14 recorded that P-slow
is expected not to qualify, so that case is the likely one.

**2. A correct tool turns cell 3 red about 23% of the time.** The rule runs five 95% tests: the
P-slow and P-ok tuning sets, and cell 3's P-slow, P-ok and P-mis sets. Any one of them turns cell
3 red. With identical estimands that gives `1 - 0.95^5 = 0.23`. The rate is higher if the rule is
also read on each retune of P-slow's tuning set. The plan's other cells are designed to red a
correct tool about 2% to 5% of the time.

**3. It tests implementation coincidence at a precision the plan has not pinned.** The two
`Delta`s use different random shares, which is fine: each estimates `E[psi(1/2) | data] -
psi(1)`, and the paired difference has mean 0 *if both draw shares by the same scheme*.
`_TrainingShare` stratifies every class of a classification target, draws by group, and has its
own rounding of the share size (test 14). The study code trains "on a half share in study code".
The plan does not say that it stratifies the propensity's treatment classes, how it rounds, or
how many draws it averages. At the tool's 0.05 SE half-width and a comparable study-code
precision, the paired mean's SE is about 0.0025 SE. So a scheme difference of about 0.007 SE in
the conditional mean (for example, unstratified against stratified treatment counts) turns the
cell red for a correct tool. If the study code uses one draw per data set, the precision
coarsens, but it is still undeclared.

A sign defect is pinned with certainty elsewhere. Test 14 checks "`Delta(1/2)` of the known sign
and size" on an exact law. The study rule is the in-situ check, so it should be built to see what
it claims to see.

Fix, keeping it a rule and loosening nothing:

1. Read agreement per data set, not through the mean. For example, pool the five sets and regress
   tool `Delta_D` on study `Delta_D`. Rule: the slope's 95% interval lies above 0.5, or else
   per-set Spearman correlations are positive with a stated bound. Between-data-set spread
   (SD 0.41 on P-slow, 0.15 on P-ok) dwarfs share-draw noise of about 0.03, so a correct tool
   gives a slope near 1 and a sign flip gives a slope near -1, on every set and whether or not
   P-slow qualifies. Make it one pooled test, or state a family-wise level, so that a correct
   tool reds the cell at a declared rate of 5% or less.
2. Add the mutation control that the rule exists for: the tool's `Delta` negated must fail it,
   and with a slope rule it does so with near certainty on P-ok alone.
3. Pin the study code's share scheme to `_TrainingShare`'s: stratification by class, group
   draws, share-size rounding and draw count. If the mean paired difference is kept, keep it as a
   rule only under that pinning and at the family-wise level. Otherwise print it with its interval
   as a reading.

### m1 (minor). The budget omits the study-code `Delta` refits that the rule now needs

The budget table's cell 3 row counts the tool's share refits on cell 3's sets and the two tuning
sets. Before rev 19, the study code's own `Delta` ran on P-slow's tuning set only. The rule now
needs study-code `Delta`s on all five sets (850 data sets). At the tool's draw count, that is up to
68,000 more fits and about 10 CPU-h. At one draw per data set it is about 1,700 fits. Fix: state
the study code's draw count (see M1, fix 3) and add the row.

### N1 (nit). A leftover unconditional clause in cell 3

Cell 3's fallback bullet still says "the cell reads P-ok's ceiling and P-mis's blind spot". The
P-ok bullet above it now limits that rule to "while drift ships as a flag". Add "(P-ok's ceiling
only while drift is a flag)" so that the two bullets agree.

## Commands

```
cd /home/user/cleverly-beta-plans
git fetch -q origin main
git diff cdb60375 33840322 -- rows/X130/plan.md rows/X130/progress.md

cd /home/user/cleverly-tmle
.venv/bin/python -c "..."   # Clopper-Pearson bounds via scipy.stats.beta;
                            # 1 - 0.95**5; normal power of the mean-difference test;
                            # 20,000-rep simulation: Delta_D ~ N(0.04, 0.41), 200 data sets,
                            # share noise SD 0.025, tool sign-flipped; P(rule fires | (ii) fails) = 0.009
```

## Remediation (rev 20)

| finding | decision | section changed | note |
| --- | --- | --- | --- |
| major (`Delta` rule) | adopted | 5, True status | One pooled test at 5%: the slope of the tool's `Delta(1/2)` on the study code's over the 400 tuning data sets has a 95% interval above 0; a negated tool must fail it; the study code draws shares by `_TrainingShare`'s scheme at 20 draws per share. |
| minor (budget) | adopted | 5, budget | 8,000 study-code refits, about 1 CPU-h, on the tuning sets only. |
| nit (fallback bullet) | adopted | 5, cell 3 | P-ok's ceiling is read in the fallback only while drift ships as a flag. |
