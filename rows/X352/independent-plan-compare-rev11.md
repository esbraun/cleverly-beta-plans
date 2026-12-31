# X352 comparison of plan rev 11 with its evidence

This review ran without the installed library. What it names as `scratch` was not kept: scripts that it does not print in full are not available.

**Verdict — The hold cannot yet be lifted.** The five amendments are present, and all 45 numerical result cells in the new coverage table match the evidence after rounding. The remaining problems are in the specification and interpretation of withholding, including the study denominator and the claim that coverage floors automatically stand.

## 1. Do the five amendments match the check?

| Finding | Answer | Evidence |
|---|---|---|
| Blocker — the slope misses a large hidden change | **Yes, with qualifications below.** The plan adds withholding, its mirror case, T15, `tilt_few`, and the separate X399 work. | `independent-plan-read-rev10.md:13–22`, `independent-plan-read-rev10-check.md:9,15–28`, `plan.md:107–113,203–219,334,372,382`, `X399/scope.md:1–11` |
| Major — the paired control was incorrectly called “one residual” | **Yes.** Section 5 specifies the full rev 9 record. T12 isolates the residual mutation. Both the isolated mutation and the repaired rule had two upper misses in 500 fits, whereas the full old record had 18. | `independent-plan-read-rev10.md:24–35`, `independent-plan-read-rev10-check.md:10`, `plan.md:268,333,388`, `evidence-review/rev10/gate.txt:12–16`, `evidence/paf_tilt.py:57–60` |
| Major — incorrect `paf_missing` labels | **Yes, locally.** The three labels are corrected, the stress cell remains, `paf_missing_plain` is added, and label counts are required. Some general statements still need qualification. | `independent-plan-read-rev10.md:37`, `independent-plan-read-rev10-check.md:11`, `plan.md:185–187,201,370–371,383`, `evidence/tilt_withhold.txt:1–12,37–48` |
| Minor — shared coefficients approximate the credit | **Yes.** The approximation is expressly acknowledged. The reported .946 versus .944 agrees with the 500-fit comparison. | `independent-plan-read-rev10.md:39–41`, `independent-plan-read-rev10-check.md:12`, `plan.md:103` |
| Minor — coverage outside the supported range | **Partly.** The descriptive label and poor positive-gamma results are recorded, but the sentence omits the negative-gamma result and consequently understates the full range. | `independent-plan-read-rev10.md:43–51`, `independent-plan-read-rev10-check.md:13`, `plan.md:105,219` |

The additional correction concerning the treatment chance, .012 versus .4, is also present in T12 (`independent-plan-read-rev10-check.md:30–32`, `plan.md:333`).

## 2. Numerical comparison

### Section 2a.1 — Few responders with one outcome value

I compared all nine rows, including both endpoints of each reported range, using decimal rounding to three places. **There are no mismatches in the five result columns.**

| Plan | Matching output | Result |
|---|---|---|
| `plan.md:207` | `evidence/tilt_withhold.txt:49–50` | All five match |
| `plan.md:208` | `evidence/tilt_withhold.txt:53–54` | All five match |
| `plan.md:209` | `evidence/tilt_withhold.txt:61–62` | All five match |
| `plan.md:210` | `evidence/tilt_withhold.txt:69–70` | All five match |
| `plan.md:211` | `evidence/tilt_withhold.txt:65–66` | All five match |
| `plan.md:212` | `evidence/tilt_withhold.txt:73–74,77–78,81–82` | All ranges match |
| `plan.md:213` | `evidence/tilt_withhold.txt:85–86,89–90,93–94` | All ranges match |
| `plan.md:214` | `evidence/tilt_withhold.txt:97–98,101–102,105–106` | All ranges match, including “all covered” |
| `plan.md:215` | `evidence/tilt_withhold.txt:109–110,113–114,117–118` | All match, including zero withheld |

The first-column law descriptions agree with `evidence/tilt_withhold.py:10–15`, allowing for rounding 1.44 expected responders to 1.4 and complementing the risk for the mirror laws.

For the surrounding and following text, these are the discrepancies and qualifications.

| Location | Plan | Evidence | Correct wording |
|---|---|---|---|
| `plan.md:203` | A quarter of the rows for every sparse law | .25 for most, **.30** for `confirm` (`evidence/tilt_withhold.py:11`, `independent-plan-read-rev10.md:18`) | “The sparse stratum has a quarter of the rows, except at the second law, where it has .30.” |
| `plan.md:217` | “The third to the last rows approach the condition from outside.” | The four additional pairs begin at **row 6**, with 4, 8, 16 and 30 expected responders (`evidence/tilt_withhold.py:13–15`). Rows 3–5 are the original sparse and mirror cases. | “The last four rows examine laws with 4 to 30 expected responders.” |
| `plan.md:219` | .68 miss rate with two events among three responders | No corresponding subgroup result in `evidence/tilt_withhold.txt`. The earlier `evidence-review/rev10/edge.txt:27–40` also lacks that breakdown. | “In an earlier draw, the estimated miss rate was .68 among samples with two events in three responders.” Supply the subgroup counts and source, or omit the number. |
| `plan.md:219` | Tree fits cover .828–.866 | **.958, .828, .866** at gamma −3, +2, +3 respectively (`independent-plan-read-rev10.md:47–49`). | “With 40 levels and trees, rev 10 tilted `par` coverage was .828 at gamma 2, .866 at gamma 3 and .958 at gamma −3.” |

The other numerical statements check out.

- **.894** among the earlier `targeted` bounds is 714/799 (`independent-plan-read-rev10.md:17`). The new draws have 2,000 fits per law.
- **.955 minimum** among shown bounds in the table is correct (`evidence/tilt_withhold.txt:102`).
- **5/2,000** withheld at the second ordinary law at gamma −1 is .0025. The ordinary-law shown `par` range is **.950–.990** (`evidence/tilt_withhold.txt:1–48`).
- At two expected responders, risk .22 and gamma −1, **.6275 rounds to .628**. Coverage is 1.000 overall, among shown bounds and among withheld bounds (`evidence/tilt_withhold.txt:57–58`).
- Shown tilted `paf` coverage **.941–.997** is correct (`evidence/tilt_withhold.txt:60,72`).
- **.977** shown coverage at the first law is correct (`evidence/tilt_withhold.txt:50`). The aggregate output cannot establish its particular subgroup composition.

### Section 5 — Changed and new cells

The forecast figures agree with `evidence/size.txt`.

| Cell or quantity | Evidence value | Comparison |
|---|---:|---|
| `paf_missing`, five gated reads | Each 1.0000, each current interval fails its floor with probability 1.0000 | Matches `plan.md:370,381,387,390`, `evidence/size.txt:30–34` |
| `paf_missing_plain`, five gated reads | .9990, 1.0000, 1.0000, 1.0000, 1.0000 | Matches `plan.md:371,381,387,390`, `evidence/size.txt:35–39` |
| `tilt_few`, shown | 1.0000 | Matches `plan.md:372,382,390`, `evidence/size.txt:40` |
| `tilt_few`, nothing withheld fails floor | .9996 | Matches `plan.md:387,390`, `evidence/size.txt:40` |
| Full rev 9 paired controls, `paf`, `par` | .9987, .9979 | Matches `plan.md:388,390`, `evidence/size.txt:46–47` |
| Nothing added, tilted `par` at gamma 2 | .9999 | Matches `plan.md:388,390`, `evidence/size.txt:48` |
| Joint forecast | .974, approximately .97 | Matches `plan.md:390`, `evidence/size.txt:52` |

The other summary minima also agree — .9941 for `part_first`, .9982 for the weakest floor control, .9934 for the weakest paired control and .9990 for the weakest length gate (`evidence/size.txt:15,21,43,49`).

**One numerical qualification is needed for the gates.** `plan.md:379–380` gives .9310 and .04825 for every cell. Those are the cutoffs at 4,000 observations (`evidence/size.txt:1`). The sizing script separately calculates `tilt_few` using 3,152 expected shown bounds (`evidence/size.py:33–36`).

| Gate | Plan's universal cutoff | At 3,152 shown bounds |
|---|---:|---:|
| Coverage | .9310 | 2,939/3,152 = **.93242** |
| Each tail | .04825 | 155/3,152 = **.04918** |

Correct wording — “At 4,000 fits these cutoffs are .9310 and .04825. For `tilt_few`, recompute the exact binomial cutoffs using the actual eligible denominator.”

The sample sizes 3,000 and 2,000 in the cell table are rows per fit. The proposed study has 4,000 fits per cell (`plan.md:343,347,370–372`). The law parameters agree with `evidence/tilt_withhold.py:8–12`. The core-hour estimate at `plan.md:394` cannot be verified from `size.txt`.

## 3. Does the withholding rule match the reference?

**The central calculation agrees for the unweighted, 95% reference fits.** Some wording needs tightening to specify exactly what the code does.

| Part | Comparison |
|---|---|
| Direction | Correct. Positive gamma with all events and negative gamma with no events are the two directions of concern (`plan.md:107`, `evidence/ratio_hidden.py:94–96`). |
| Probability change | Correct at alpha .05. The reference documents \(q=1-(\alpha/2)^{1/k}\) and uses 1 for an empty cut (`evidence/ratio_hidden.py:95,105`). |
| Exact change | Correct. The reference uses \(m(q)\) for no events, \(1-m(1-q)\) for all events, and 1 for no followers. These equal the plan's endpoint differences (`evidence/ratio_hidden.py:98,106`). |
| Reach | Correct for unit weights. The code sums the absolute signed coefficient times the exact change, takes the maximum over eligible cuts within a level, and divides by \(n\). The reference has no observation-weight argument (`evidence/ratio_hidden.py:100–108`). |
| Two added variances | Correct in intent. The reference keeps the same outcome credit and takes the larger **reach** within each level before squaring and subtracting credit (`evidence/ratio_hidden.py:108`). |
| Strict 1.1 limit | Correct. `tilt_check` returns the two variance additions. Its caller computes the ratio and withholds only above 1.1 (`evidence/tilt_withhold.py:16,28–30,39`). Equality is shown. |

The precise rule, writing \(A\) for the slope addition, \(B\) for the addition using the larger reach, and \(V_0\) for the underlying estimate's variance, is

\[
\text{withhold}\quad\Longleftrightarrow\quad
\sqrt{\frac{V_0+B}{V_0+A}}>1.1.
\]

Two details matter.

- `plan.md:107–109` can be read as restricting the calculation to the two named sign/outcome combinations. The code evaluates **every eligible constant or empty cut**, including the appropriate prediction cuts, without an explicit gamma-sign filter (`evidence/ratio_hidden.py:101–106`). The directions explain why the rule matters. They are not a separate eligibility test.
- “The larger of the slope and the exact change” should read **“the larger of the maximum slope-based reach and the maximum exact reach, separately at each level, with the same credit.”** This also avoids an unintended unit-by-unit maximum.

**Section 3, T15 and the study cell are consistent in intent.**

- `plan.md:302` assigns the calculation to `finish`, includes the status and reason, and uses 1.1. It should explicitly refer to both variance additions and the ratio above.
- `plan.md:334` tests the mirror, the two sides of 1.1, mixed responders, retention of the point, separate gamma decisions and the reason. Its examples must be constructed to produce the specified ratios. Two responders with two events alone do not determine the ratio. Add an equality case and an empty-cut case.
- `plan.md:372,382,387` specifies the correct positive-gamma law, conditional gates and the all-fit control. The mirror is covered by T15 and the pilot evidence. The study does not expressly fail a run that withholds **every** bound. It needs a defined outcome for an empty eligible denominator.

## 4. Was the limit committed before the output?

**Yes.** The path-specific Git history establishes the order.

| Commit | Commit time, UTC | Relevant change |
|---|---|---|
| `c523e904b` | 2026-12-30 09:40:04 | Adds `evidence/tilt_withhold.py`, including `LIMIT=1.1` at line 16 and the strict comparison at line 40 |
| `efb041f55` | 2026-12-30 09:52:44 | Adds `evidence/tilt_withhold.txt` and amends the plan |

The second commit has the first as its direct parent. The only intervening change to the pilot script is removal of a CSV export. The limit, laws, calculation and comparison are unchanged.

This proves the limit was committed before the **output was committed**. Git alone cannot prove the wall-clock start of the draws or independently verify their seed. The check records the preliminary exploration and subsequent seed-3550 run at `independent-plan-read-rev10-check.md:23`.

## 5. Overclaims, contradictions and conditional coverage

The new table distinguishes all-fit, shown and counterfactual withheld coverage correctly (`plan.md:205–215`). The following text explicitly identifies shown coverage at `plan.md:217,219`, and the study does so at `plan.md:286,382,387`.

**That qualification is not carried through consistently.** These are the remaining corrections I would make before lifting the hold.

| Location | Problem | Words that would be right |
|---|---|---|
| `plan.md:22,443` | Blanket `supported` claims conflict with the `experimental` entries at lines 185–186, the descriptive tilted results and the mixed labels at line 201. | “`paf` and `par` have supported routes. Individual fits retain their existing support classification, subject to the withholding rule for tilted bounds.” |
| `plan.md:30,38` | “Nothing is newly refused or withheld” and “This row chooses no limit of its own” are too broad after adding the 1.1 rule. | “Nothing in these out-of-scope routes is newly withheld. The longitudinal flag retains X334's 1.3 limit. Tilted bounds have the separate 1.1 rule of section 2.” |
| `plan.md:187,192–199` | The earlier tilted coverage is presented as “the rule” without identifying that these pilot results precede withholding. `evidence/paf_tilt.py:57–60` scores the slope addition on all fits. | “These are the earlier all-fit results using the slope addition without withholding. Coverage conditional on showing the bound is reported below.” |
| `plan.md:201,268,371` | “No supported route” and “every read is supported” can imply guarantees from observed label counts. Tilted `paf` remains descriptive even at the fourth law (`evidence/tilt_withhold.txt:39,43,47`). | “In the checked fits, the product-model stress cell had experimental untilted estimates and descriptive tilted `par`. The fourth law had supported untilted estimates and targeted tilted `par`. Tilted `paf` remained descriptive.” |
| `plan.md:203` | The statement that agreement is likely throughout the table is too strong for the larger groups. For example, conditional on 30 responders with risk .90, the probability of unanimity is about .042. | “The laws vary the expected number of responders and their risk to examine how often unanimous cuts arise.” |
| `plan.md:217` | “The rule covers all” is numerically correct in that example, but obscures the distinction between withheld and shown bounds. | “At gamma −1, .628 were withheld. All shown bounds covered, and all withheld bounds would also have covered.” |
| `plan.md:219` | “No cut is hidden” does not follow from disagreement in one group. A subset or another level can still be hidden (`evidence/ratio_hidden.py:101–106`). | “That mixed-outcome cut is not hidden. Other eligible cuts may still be hidden.” |
| `plan.md:227,269` | The wording implies withholding whenever a few responders agree. At the first pilot law only .2115 are withheld (`evidence/tilt_withhold.txt:50`). | “A tilted bound is withheld only when the section 2 standard-error ratio exceeds 1.1.” |
| `plan.md:290` | The permitted replacement tests stop at T14, omitting the new withholding test. | “A test of T1 to T15 that kills the same mutation.” |
| `plan.md:377–383` | The general lost-or-withheld rule conflicts with the later exception. “Every read” also includes an explicitly ungated descriptive read if taken literally. | “A lost or withheld fit counts as a miss except for section 2 withholding in `tilt_few`. Each gated read has its own coverage and tail gates. Report the eligible count and withheld share.” |
| `plan.md:390` | The joint forecast includes a conditional gate with an assumed shown fraction. Its denominator assumption is absent from the summary. | “The joint forecast is .974, assuming about .788 of `tilt_few` fits yield shown bounds.” |
| `plan.md:398` | **Material contradiction.** “The new interval holds the old one, so coverage floors stand” does not establish that conclusion for newly withheld tilted bounds. Selection changes the denominator, and withholding can remove bounds that would have covered. The same paragraph specifically includes `missingness_tilt_inference`. | “Containment preserves coverage floors for intervals always reported on the same fits. For affected tilted studies, recompute withholding counts and coverage under their registered scoring rules, including previously covered fits that may now be withheld.” |

The final issue is particularly important. The example at `evidence/tilt_withhold.txt:57–58` demonstrates the distinction directly. Shown coverage is 1.000, yet .6275 of fits lose their bounds. Counting those as misses would yield .3725 coverage over all fits. Conditional coverage cannot establish an unconditional floor.

## What I could not check

- The .68 subgroup miss rate, its numerator, denominator and asserted rarity.
- The omitted library implementation of `hazard_bound`, weighted generalization of `tilt_check`, and actual library status, summary and interval behavior.
- The timing of execution independently of commit order, the seed independently of the written record, and the core-hour estimate.
- Performance of the future implementation or registered study. No simulation or library run was performed.

## Commands

The comparison used one persistent shell session. No repository files were changed.

```bash
git clone -q --filter=blob:none --no-checkout \
  https://github.com/esbraun/cleverly-beta-plans plans
git -C plans checkout -q efb041f5582f
git -C plans diff 11b4980b8db1 efb041f5582f -- rows/X352/plan.md

cd plans/rows/X352
git rev-parse HEAD

for f in plan.md independent-plan-read-rev10{,-check}.md \
  evidence/{ratio_hidden.py,tilt_withhold.py,tilt_withhold.txt,size.py,size.txt} \
  evidence/{paf_tilt.py,paf_tilt.txt,paf_missing_cv.txt} \
  evidence-review/rev10/{gate.txt,edge.py,edge.txt} \
  evidence-review/repeat/missing.txt X399/scope.md (closed row)
do
  nl -ba "$f"
done

git log --format='%h %cI %s' 11b4980b8db1..HEAD -- .
git log --name-status --format='%h %p %cI %s' -- evidence/tilt_withhold.{py,txt}
git show c523e904b:rows/X352/evidence/tilt_withhold.py | grep -n LIMIT
git diff c523e904b HEAD -- evidence/tilt_withhold.py evidence/ratio_hidden.py
git --no-optional-locks status --short -- .
```

The numerical table comparison used the following read-only script.

```bash
python3 -B - <<'PY'
import re
from decimal import Decimal as D, ROUND_HALF_UP

p = open("plan.md").read().splitlines()
t = open("evidence/tilt_withhold.txt").read().splitlines()

def values(i):
    a, b = t[i-1:i+1]
    return (re.findall(r"(?:today|slope) ([\d.]+)", a)[:2]
            + re.findall(r"(?:withheld|slope) ([\d.]+|-)", b))

def fmt(xs):
    if "-" in xs:
        return "-"
    if set(xs) == {"1.000"}:
        return "all covered"
    if set(xs) == {"0.0000"}:
        return "0"
    ends = sorted({min(map(D, xs)), max(map(D, xs))})
    return " to ".join(
        str(v.quantize(D(".001"), rounding=ROUND_HALF_UP))[1:]
        for v in ends
    )

groups = [[49], [53], [61], [69], [65], [73,77,81],
          [85,89,93], [97,101,105], [109,113,117]]
for j, ids in enumerate(groups, 207):
    row = [fmt(col) for col in zip(*(values(i) for i in ids))]
    expected = [x.strip() for x in p[j-1].split("|")[2:-1]]
    print(j, row, row == expected)

for r in [range(1,49,4), range(3,120,4), range(49,120,4)]:
    x = [values(i)[3] for i in r]
    print(min(x), max(x))
PY
```

All nine row comparisons returned `True`. The cutoff check used exact binomial tail sums, without simulated draws.

```bash
python3 -B - <<'PY'
from math import exp, lgamma, log
for n in (4000, 3152, 1577):
    def tail(k, p):
        return sum(exp(lgamma(n+1)-lgamma(j+1)-lgamma(n-j+1)
                       + j*log(p)+(n-j)*log(1-p))
                   for j in range(k, n+1))
    for p in (.92, .04):
        k = int(p*n)
        while tail(k, p) > .005:
            k += 1
        k -= int(p == .04)
        print(n, p, k, k/n)
PY
```

**The numerical evidence supports the proposed withholding calculation. The hold should remain until the plan reconciles withholding with its coverage claims and study rules, corrects the law descriptions, and qualifies or sources the unsupported subgroup result.**
