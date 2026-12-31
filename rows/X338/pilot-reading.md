# STOP — the declared run may not start

**1 blocker · 2 majors · 2 minors**

The pilot supports the proposed discrimination rule. The remaining problems are in the run instructions and the independent calculation that can stop a valid run.

## 1. Amended start rule

**Sound with a condition.** Retain explicit review of the absolute number of shown misses in controls under `plan.md:281`.

I would have restricted the .90 floor to streams making shown-coverage claims before the pilot. The old rule could pass with zero shown intervals or sufficiently lucky hits. With one to nine shown, however, a single miss stops the study. The control design provides no .90 guarantee for that selected subset.

The replacement catches substantial leakage through the 15,872/16,000 caught quota (`plan.md:259`) and its predictive calculation. The retained .03 discrimination check concerns withheld draws only (`msm_cumulative_bound_pilot.py:307–311`).

There is a residual gap. The predictive probability of meeting the caught quota with \(m\) shown among 12,000 pilot draws is

```python
betabinom.sf(15871, 16000, 12000-m+.5, m+.5)
```

| Shown | Predictive pass |
|---:|---:|
| 60 | .999071 |
| 100 | .389410 |
| 180 | .0000000198 |

Even 60 misses among 60 shown could escape the automatic rule. That warrants the retained human review. The observed three and five misses do not justify stopping on their own. The new test covers the larger leakage case (`test_msm_cumulative_bound_design.py:618–628`).

## 2. Recalculated numbers

**No finding on the arithmetic.**

I recomputed both tails for every gate using its eligible count, hits, quota and required successes, then subtracted the sum of failure probabilities from one (`plan.md:271–272`).

| Calculation | Original CSVs | Including recovered pair |
|---|---:|---:|
| Plug-in | .999999001049 | .999999001049 |
| Predictive | .999334264039 | .999334264039 |

The closest streams are C5 (.99969905), O (.99971538) and Mix (.99996624). None is close to the .90 start threshold.

| Selected intervals | Bounded | Small bound |
|---|---:|---:|
| C1 shown | 3/6 | 3/6 |
| I8 shown | 8/13 | 10/13 |
| Mix shown | 51,321/56,120 (.91449) | 53,718/56,120 (.95720) |
| Mix shown, low R | 47,998/52,557 (.91326) | 50,321/52,557 (.95746) |

Sources are `readings.csv:4,60,137–138` and `decisions.csv:2,10,16–22`.

**Mix passes its own claim.** The first qualifying samples give 26,533 against 26,232 required and 24,658 against 24,427 required (`gates.csv:58–59`). Nevertheless, the shown intervals lose 4.27 percentage points of coverage.

**Minor 1.** `plan.md:261–262` expressly limits the claim to .90. `pilot-result.md:23–24` prints the comparison without explaining that limit. The runner brief omits it, reasonably for an operational document. The promised evidence page was absent. Print the limitation beside the result before publication.

## 3. Failed draw and repair

**No finding on the diagnosis, recovery selection or unchanged comparison tolerances.**

I replayed I8 5737 at the merged revision. The restored W loading at row 3185 was approximately \(5.57245\times10^{-10}\) of its maximum. One contribution was \(1.2568582\times10^{-9}\), matching `failures.csv:5–8`.

The recovered bounded fit had R=.440900, H=14.718660, was withheld and missed. Its reference covered. The correction follows the pre-existing convention in `plan.md:73,107–113`, independently of the library answer.

The recovery record precedes the result tables in Git history. It names the precise ID and recovery criterion (`pilot-failed-draw.md:7–15`). Its condition concerning other stops subsequently required the disclosed start-rule amendment. The original CSVs correctly retain the failure.

**Major 1 — repair before the run.** The revised independent calculation still subtracts a cleared original loading at `msm_cumulative_bound.py:609–615`. The plan requires subtracting the stored first-order curve, which is unrounded (`plan.md:109–113`, `longitudinal/msm.py:1174–1182`, `_omission.py:389–413`).

A counterexample uses an intercept and slope.

```python
import numpy as np
x = np.c_[np.ones(3), [-1., 7.5e-10, 1.]]
for w in (np.ones(3), np.array([1., 1., 2.])):
    l = (x*w[:,None]) @ np.linalg.inv(x.T@(x*w[:,None])/3)[:,1]
    print(l[1], l[1]/max(abs(l)), 1e-11+1e-9*abs(l[1]))
```

```text
 7.50000024e-10   5.00000016e-10   1.00000008e-11
-2.72727272e-01  -1.66666666e-01   2.82727272e-10
```

For a unit score contribution, clearing the original loading changes the subtraction by \(7.5\times10^{-10}\), exceeding the allowed \(2.83\times10^{-10}\). A valid draw can fail again.

Keep the comparison tolerances. Compute the restored score and subtract the unrounded curve. Also compare independently reconstructed threshold decisions, since numerical closeness alone does not guarantee agreement across a cutoff (`msm_cumulative_bound.py:567–583,668–673`).

## 4. Merge

**No finding on the library's range-weighted repair.**

`git show --remerge-diff` confirms the substantive change at `blip.py:762–773`. Under feature rescaling, each map coefficient acquires the reciprocal scaling of its corresponding moment, apart from the common output-coefficient scaling. Multiplying by moment range therefore makes the relative clearing decision invariant.

My independent fixture readings gave the following outer ratios.

| Feature unit | Ratios |
|---|---|
| 1 | .11664239, .53333611, .39902083 |
| 10⁻⁶ | .11664239, .53333611, .39902083 |
| 10⁶ | .11664239, .53333611, .39902083 |

Reaches also agreed. A zero feature was refused as collinear. Exact collinearity remains subject to the normalized rank check (`msm.py:230–268`). A genuinely zero map entry remains zero, and constant moments are excluded.

Working-model loadings already compare values within one output coefficient after solving (`_omission.py:322–351`). I found no equivalent mixed-unit fault there.

**Major 2 — repair before the run.** The independent prefix calculation still uses the complete nonconstant map at `msm_cumulative_bound.py:639–645`. It does not implement the merged range-weighted clearing rule.

For example, an active map contribution of magnitude \(5\times10^{-10}\) times a unit range is cleared against a largest contribution of one. With residual .5, the independent projection retains \(2.5\times10^{-10}\), exceeding the absolute tolerance of \(10^{-11}\). Prefix restoration can amplify the difference.

Reconstruct the map and its range-weighted zero convention independently, and reconcile `plan.md:90` with that convention.

**Pilot applicability.** No demonstrated change to a pilot verdict. `row.md:43` reports identical results for the first 50 pairs of every pilot stream. Ordinary pilot feature units and that comparison support continued use of the pilot. They do not establish equality of every draw.

## 5. Registered audit

**No finding.**

Summing `evidence/audit/run.md:41–57` gives 300,910 screened requests and 2,334 clipped, paired requests.

| Term | Previously public | Gross losses | Chargeable |
|---|---:|---:|---:|
| Intercept | 2,000 | 633 | 41 |
| d | 2,000 | 578 | 5 |
| V | 2,000 | 580 | 5 |
| Total | 6,000 | 1,791 | 51 |

`delta-C.json:809–883,919–945` confirms 1,740 shared losses and **51/6,000 = .85%** chargeable.

The denominator is explicitly per configuration across previously public coefficient intervals (`plan.md:264–267`). The intercept's 2.05% is important to report but does not independently trip that stop. The separate gross-loss review exempts this named design. Supported-label denominators are empty and remain unassessed.

All four recorded few-event gate verdicts agree before and after (`delta-C.json:948–1059`). Their replacement procedure is expressly authorized by `plan.md:309–310`.

## 6. Runner brief

**Blocker — reconcile the brief and enforce the declared stops before dispatch.**

| Limit | `plan.md:288–289` | `run-brief.md:9,28–29` |
|---|---|---|
| CPU per shard | 20 reserved, also references pilot's 21 | 25 |
| Total CPU | At most 160 reserved across eight shards | 200 |
| Wall time | 7 hours under imported pilot limits | Absent |
| Worker memory | 12 GB | 12 GB |
| Failed draws | Pilot limit of five imported | Continue, no limit |

The plan itself needs clarification between the 20-hour reservation and imported 21-hour cutoff. The brief exceeds both. An hourly manual check can also overshoot a hard stop.

Additionally, `run-brief.md:21` omits `VECLIB_MAXIMUM_THREADS=1` and `NUMEXPR_NUM_THREADS=1`. Both are required by `rm18_shared.py:590–596` and `declared_run.py:68–74`. A detached checkout also fails the upstream requirement at `rm18_shared.py:571–573`.

**No finding on the allocation.** Twenty-one streams give \(17(16,000)+2(30,000)+80,000+4,000=416,000\) pairs. Each shard gets 52,000 contiguous pair IDs. Shard eight adds 400 C4 primary fits.

The pilot uses phase 1 and declaration phase 2, with the stipulated root, cell order and purposes (`_msm_cumulative_bound_law.py:16–38,104–110`, `msm_cumulative_bound.py:47–75`, `msm_cumulative_bound_properties.py:51–76`).

**Failure accounting.** A recorded fitting failure is checkpointed and reused. A missing gated pair makes its stream red (`msm_cumulative_bound_properties.py:191–219`). An assertion mismatch is fatal (`_failures.py:29–41`). The distinction matters because shard completion checks checkpoint existence, including recorded failures (`sharded_run.py:263–270`). The brief must distinguish these cases and require the defect stop in `plan.md:252`.

## 7. Other finding

**Minor 2.** The reported .9993 is a conservative combination of the fixed-count and quota probabilities. The separate full-sample conflict veto is absent from that calculation (`msm_cumulative_bound.py:103–124`, `msm_cumulative_bound_pilot.py:267–274`).

Integrating the binomial Chernoff upper bound for each additional wrong-side full-sample result against its pilot beta posterior gives a summed additional risk below .0000061. That does not change the rounded conclusion. Describe the scope of the probability accurately.

## Verification limits

I did not run a suite, the declared study, the remaining pilot draws or the registered audit. I could not independently verify the other 49 refitted pairs, the complete recovered table, all cross-commit draw comparisons, raw audit ledgers, or the future evidence page. The replay used available Python 3.12 dependencies rather than the recorded audit environment.

Both pinned revisions were verified. Both repository trees remained clean. Nothing was pushed.

## Commands and tools

One persistent Bash session through `exec_command` and `write_stdin`. The complete chronological shell transcript, including inline Python and unsuccessful dependency checks, is saved as `commands.txt` in the review workspace, with location and remote placeholders.

Complete command inventory, grouping repeated invocations:

- `bash --noprofile --norc`, `mkdir -p`, `cd`, `stty -echo`, `export`, `unset`, `history`, `echo`, `which`, `df -h`.
- `git clone -q --filter=blob:none --no-checkout` for both specified repositories, the supplied `git sparse-checkout set --no-cone` patterns, and both supplied `git checkout -q` revisions.
- `git rev-parse HEAD`, `git status --short`, `git ls-files`, `git log --format`, `git diff --stat d41222c4..7d548cbf`, `git diff d41222c4..477fd17a`, `git diff 477fd17a..064885c8`, `git diff d41222c4..7d548cbf`, `git diff --name-only`, `git diff 6af4c88a0..HEAD`, `git show --remerge-diff --format= 7d548cbf`, `git show --no-patch`, `git show HEAD:tests/canonical/sharded_run.py`, `git show HEAD:tests/canonical/declared_run.py`.
- `ls`, `find`, `cat`, `nl -ba`, `grep`, `sed`, `head`, `tail`, `cut`, `awk`, `wc`.
- `python -V`, `python -m pip cache list`, `python -m venv --system-site-packages --without-pip`, `uv pip install --no-cache --python` with `--no-deps` separately for `narwhals`, `cloudpickle`, `pyarrow`, all inside the review virtual environment.
- `python -c`, `python -`, and virtual-environment Python with `-c`, `-` and `-W ignore -` for dependency checks, CSV recalculation, I8 5737 replay and loading inspection, synthetic loading and prefix calculations, isolated censored-fixture rescaling, audit JSON aggregation, recovered probabilities and conflict-risk bounds.

## Note on the files

The transcript `commands.txt` that the report names was not kept. Scripts that the report does not print in full are not available.
