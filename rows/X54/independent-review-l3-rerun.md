# X54 (l) three independent review, registered rerun

**Verdict — Request changes.** The new floor table agrees with the committed experiment. The main weakness is the evidence for retaining first-run results after the interval change. I also found two gaps in the record checks and one inaccurate description of the reference distribution.

**0 blockers · 2 major · 2 minor**

I found no demonstrated incorrect shipped floor and no unsupported promotion to `supported`.

## Findings

### (1), (2) Major — The selection rule can leave an optimistic floor

**Where:** `rows/X54/raise-rule-l3.md:11–24`, `rows/X54/diag/l3-register/raise-l3.py:22–41`, `docs/technical-reference/method-evidence/few-cluster-longitudinal-msm.md:3–9`, `tests/canonical/recorded-before.md:43`.

**Confidence:** High that the selection effect exists. Medium that it affects a retained floor.

The probe screens for newly hidden intervals and changes in median standard errors. The full decision also depends on **extreme standard errors among shown intervals**, because the second control clause imputes those extremes to lost fits.

The rerun itself supplies a counterexample to the screening assumption.

#### A real missed failure

Take cross-fitted `k2_l2_censored_survival`, estimated mechanisms, equal clusters of 40, coefficient `W1_s`.

| Link | Clusters | Original C2 bound | Rerun C2 bound | Lost fits | Withheld |
|---|---:|---:|---:|---:|---:|
| Identity | 12 | 1.0079 | 1.2357 | 52 | 5 |
| Identity | 13 | 1.0290 | 1.2423 | 36 | 7 |
| Logit | 12 | 1.0053 | 1.2630 | 52 | 6 |
| Logit | 13 | 1.0165 | 1.2263 | 36 | 7 |

The ceiling is 1.20.

At 13 clusters, the first 100 paired audit draws of **the entire key and count** contain zero newly hidden intervals for either link. The largest stage-one projected width bounds are 1.1197 and 1.1150. The probe therefore clears that count, while the full run fails it.

The actual registration catches these failures because the neighbouring count of 12 triggered the rerun.

#### Calculation of selection bias

I repeated the screen with circular shifts of the 100 committed audit draws, preserving their pairing across coefficients. This is a resampling diagnostic, not 100 independent experiments.

For both links, the newly hidden intervals at 12 clusters occur at just two distinct draw IDs, 16 and 75, on the unequal-size law. Neither is on the coefficient and size law responsible for the full control failure.

Of the 100 possible starts for a 30-draw screen:

- 60 encounter a newly hidden interval.
- 40 encounter none.
- None fail the median-width screen.

At 13 and 14 clusters, all 100 starts clear the screen.

Consequently, under this resampling of the selection rule, 40% of starts leave the first floor of 12 in place even though the full rerun gives 14. The average registered floor would be

\[
0.40(12)+0.60(14)=13.2,
\]

an underestimate of 0.8 clusters against the full result.

Whole-configuration replacement is appropriate. The selection of **which** configurations receive that replacement creates the problem. Reusing the same draws also means that the probe is not an independent validation sample.

#### Why this matters for the retained rows

There are 15,564 retained first-run cells at or above their new measured floors. Of these, 3,058 have at least one lost fit. For 55 keys below 40, even the measured floor itself comes entirely from the old interval calculation.

A particularly relevant retained cell is `properties.csv:3474–3475`:

- Cross-fitted estimated identity, `k2_l2_none_survival`, `W1_s`, 11 equal clusters of 40.
- 47 lost fits in 8,000.
- Recorded C2 upper bound 0.994569.
- Largest shown standard error 2.23 times its mean.

I made a **contrived sensitivity perturbation** to this real cell, replacing one shown standard error with 30 times its recorded mean and updating the corresponding moments. That magnitude actually occurs on the neighbouring censored design. The registered imputation calculation then gives **1.204288**, a failure.

This does not establish that the uncensored cell fails on the new code. It establishes that the probe can miss the relevant mechanism, including at a retained floor.

**Smallest fix:** Narrow the claim that the remaining verdicts stand to an explicit screening-based judgement. Extend the rerun to retained, floor-relevant cells exposed to the lost-fit/extreme-SE interaction, beginning with the uncensored survival cells. For future registrations, include a screen for that interaction or use an independently selected validation sample. Preserve the existing whole-configuration replacement.

### (6) Major — The record test accepts missing or stale rerun losses

**Where:** `tests/studies/few_cluster_longitudinal_record.py:973–990,1152–1175`, `tests/unit/test_few_cluster_longitudinal_committed_record.py:33–41`, `tests/unit/test_few_cluster_longitudinal_record.py:553–587`.

**Confidence:** High.

The committed-record test replays every 200th draw key. I used precisely that selection with the record checker and changed just the loss input.

| Mutation | Record checker output |
|---|---|
| Replace the current loss file with the base file | `[]` |
| Remove every loss belonging to the rerun | `[]` |

Both mean the checker found no problem.

The explanation is unusually clear in this particular experiment:

- There are 1,231 draw keys; the test replays seven.
- Only ten rerun configurations enter that sample.
- **Zero rerun losses enter it.**
- The rerun actually holds 2,234 losses across 217 configurations.
- The base file holds 2,123 losses for those configurations.

With the stale file, my independent reconciliation finds **156 cells** whose retained plus lost draw counts disagree with the requested counts. The replicate-ID sums and squared-ID sums also disagree on 156 cells. All three checks give zero discrepancies on the committed file.

The constructed rerun fixture also chooses 5 and 6 equal clusters, whereas its scripted cross-fitted whole-fit losses occur at 4 clusters. That fixture does not exercise replacement of a genuinely different loss history.

The manifest digest protects against an accidental edit after registration. It would not protect against a faulty merge followed by ordinary regeneration of the manifest.

**Smallest fix:** Check the count and two replicate-ID identities against the loss file for every configuration. These are inexpensive group-by operations and do not require replaying every statistical decision. Give the constructed rerun at least one changed whole-fit loss as well.

### (6) Minor — A wrong configuration declaration of the right length passes

**Where:** `tests/studies/few_cluster_longitudinal_record.py:1013–1024`, `tests/unit/test_few_cluster_longitudinal_committed_record.py:283–288`.

**Confidence:** High.

I replaced the following member of the rerun stamp:

```text
ltmle_cross_fitted_estimated_identity-k1_l2_censored_end__equal40__j10
```

with the existing, first-run-only configuration:

```text
ltmle_cross_fitted_estimated_identity-k1_l2_censored_end__equal40__j12
```

After sorting, the list still contains 1,842 distinct configurations.

```text
_rerun_differences(mutated_stamp, timing) → []
```

The test's two commit comparisons and length comparison also remain satisfied.

The stamp checker establishes that the configurations exist in the combined record. It cannot establish that the declared configurations are the ones selected by the rerun brief.

**Smallest fix:** Pin the exact expected configuration set, preferably by reconstructing it from a small committed declaration of the 65 original floors and probe entries. A digest of the independently declared sorted configuration list would also catch this mutation.

### (4) Minor — The validation grid still describes the old degrees of freedom

**Where:** `docs/technical-reference/method-evidence/validation-grid.md:80`, compared with `docs/technical-reference/method-evidence/few-cluster-longitudinal-msm.md:22–26`.

**Confidence:** High.

The changed validation-grid row still describes the experiment as using two fewer degrees of freedom than effective clusters, specifically \(J-2\) for equal clusters.

Take the primary configuration's cross-fitted known identity coefficient `s`, `k2_l2_censored_end`, ten equal clusters.

The committed audit block gives:

```text
reference_df, first 100 draws
minimum    5.565533
mean       7.811466
maximum    8.000000

replicate 2    6.668937
replicate 3    7.910116
```

Equal cluster sizes do not ensure eight degrees of freedom after the coefficient-specific leverage correction. The detailed method page qualifies this in its next sentence. The validation grid omits that qualification.

**Smallest fix:** State that the rerun uses coefficient-specific deciding-cluster degrees of freedom, which can be smaller than \(J-2\) even for equal clusters.

## Answers and checks that passed

### (1) Selection and replacement

**Finding above.** Selection can bias the registered floor downwards relative to applying the new procedure everywhere.

**No finding** in the implementation of whole-configuration replacement. I reconstructed the expected scope from the original measured floors, original raises, and the next count on the actual ladder.

| Check | Result |
|---|---:|
| Original measured keys below 40 | 120 |
| Selected keys | 65 |
| Selected draw keys | 322 |
| Rerun configurations | 1,842 |
| Configurations missing or extraneous | 0 |
| Gated cells replaced | 8,806 |
| Property rows replaced | 17,612 |
| Originally failing gated cells among those replaced | 0 |

The retained properties, looks and moments compare equal to the base after removing the selected configurations.

I also reconstructed the probe decisions on the available paired rerun audit rows, including the additional two-count reads. They reproduce the 65 recorded probe entries.

### (2) Retained first-run cells

**Finding above.** The recorded-before policy permits a judgement based on a probe. The evidence is insufficient for the stronger statement that all remaining verdicts are beyond doubt.

Several distinctions matter:

- Keeping existing reds below the floor is conservative for this change.
- Every one of the 65 selected keys has new-code measurements at its resulting measured floor.
- The 14 former entries of 40 receive the full relevant ladder through 39.
- The concern concerns surviving passes, especially those exposed to a changed tail of the standard-error distribution.

I found no direct evidence that any particular surviving pass actually fails on the new code.

### (3) Measured and shipped floors

**No finding.**

I independently reconstructed the gated decisions from the committed bounds, allowance, licensing and heavy-tail flags. All 32,385 agree with the deciding looks. Taking the first ladder count above the highest gated failure gives all 180 recorded floors, including the 20 keys without a red.

The ladder is 4 through 20, then 30, 39 and the fallback 40, with the in-sample family starting at 6.

| Comparison | Result |
|---|---:|
| Independently reconstructed versus `point-floors.csv` | 180/180 |
| Independently reconstructed versus `MODEL_FLOORS` | 180/180 |
| Shipped entries versus method-page tables | 180/180 |
| Shipped entries falling versus base | 60 |
| Shipped entries rising versus base | 2 |
| Shipped entries unchanged | 118 |
| Entries falling from 40 | 14 |

The 14 entries falling from 40 are:

| Family | Design | Identity | Log | Logit |
|---|---|---:|---:|---:|
| In sample | `k2_l3_none_end` | 30 | 30 | 19 |
| In sample | `k2_l3_censored_end` | — | — | 30 |
| Cross-fitted | `k2_l3_none_end` | 20 | 19 | 17 |
| Cross-fitted | `k2_l3_censored_end` | 30 | 30 | 19 |
| Cross-fitted | `k3_l2_none_end` | 15 | 13 | 11 |
| Cross-fitted | `k3_l2_censored_end` | — | 15 | — |

The five remaining adjustments above the measured floors are correct:

- In-sample `k1_l2_none_end`, all three links, 6 → 12.
- In-sample `k2_l3_censored_end`, identity, 30 → 39.
- Cross-fitted `k3_l2_censored_end`, identity, 15 → 17.

The two shipped increases are cross-fitted `k2_l2_censored_survival`, identity and logit, 13 → 14.

### (4) Method-page numbers

**No finding in the recomputable changed numerical results.** The evidence qualification under (2) and the validation-grid wording above remain relevant.

| Changed claim | Independent reading |
|---|---|
| Rerun passes and failures | 8,398 and 408 |
| Coverage failures | 404 |
| Withheld fraction there | 3.1375%–33.1625% |
| All-draw coverage there | 0.65387–0.90863 |
| Shown-only coverage there | 0.922028–0.985501 |
| Only gated control failure | 4 cells |
| Their SE ratios | 1.0212–1.0275 |
| Their withheld draws | 5, 7, 6, 7 of 8,000 |
| Their maximum shown SE divided by mean | 22.86, 31.68, 26.30, 30.03 |
| Measured floors rising / unchanged among selected | 38 / 27 |
| Lost fits | 188,023 |
| Single-outcome follower refusals | 187,601 |
| Other losses | 254 no-followers and 168 convergence failures |
| Curve keys decided by refusals | 88 of 96 |
| Remaining curve keys | 6 coverage, 2 control |
| Coverage of the six | 0.900875–0.908375 |
| End-of-study deciding reds attributable to excess losses | 0 |
| Measured floors of 40 | 60 |
| Bias-only deciding keys | 5, coverage 0.93737–0.97625 |
| Heavy cells / gated red heavy cells | 6,097 / 1,447 |
| Decided / passing / red cells | 32,385 / 26,721 / 5,664 |
| Passing cells with red control alone | 8,487 |
| Red rows | 19,486 = 5,637 positive + 13,849 control |
| Unlicensed-only red controls | 8,882 |
| Other undecided rows paired with a failure | 372 |
| Passing property rows | 45,284 of 64,770 |
| Primary coverage / SE ratio | 0.9430 / 0.977521 |
| Primary bias / Monte Carlo SE | 0.000423 / 0.001551 |
| Primary 99% bias interval | −0.003573 to 0.004418 |
| Primary standardized bias | 0.003049 |

I checked all 180 generated key rows against the row counts and all 65 transition entries against the two floor tables. The 58,833 cells without verdicts remain below their keys' floors. Of these, 58,732 have zero draws and 101 have partial draws.

The 924,382 paired selected audit rows have zero maximum absolute estimate movement. They show 9,089 newly withheld intervals. The median SE increase on this **selected** population is approximately 1.00%. The page's 0.4% refers to a different probe population, which I could not reconstruct completely.

### (5) Experimental becoming supported

**No finding.**

I followed the working-model classification through `src/cleverly/longitudinal/estimator.py:7010–7068`, the support-key construction at `src/cleverly/_support.py:3250–3257`, and the coverage comparison at `src/cleverly/_support.py:1064–1079`.

I also enumerated the actual longitudinal support rows. All nine containing the `msm` family have dependence `iid`. None covers the clustered or few-cluster dependence key.

A fit can lose its few-cluster warning under the new table. That change alone cannot make a clustered MSM coefficient supported by an unrelated regimen or IID study.

The term-count, plan, weighting and truncation restrictions remain in place. I found no changed bypass of those restrictions.

### (6) Mutation checks

I exercised the individual calculations and record-checking functions with one input or branch changed at a time. I did not run a test suite.

| Mutation | Observed result |
|---|---|
| Restore original measured table, keep new lookup | 36 shipped entries wrong |
| Restore old raise lookup and raises, keep new measurements | 60 shipped entries wrong |
| Remove identity-link protection | 2 shipped entries wrong |
| Remove binary-node protection | 2 shipped entries wrong |
| Restore original properties only | 1,260 verdict/look disagreements |
| Restore original looks only | 1,260 verdict disagreements and 434 timing-set differences |
| Restore original timing only | 434 timing-set differences |
| Restore original audit rows only | Sampled block-zero comparison fails |
| Restore original moments only | Sampled block-zero comparison fails |
| Restore original lost rows only | **Survives** |
| Omit replacement losses | **Survives** |
| Exchange one declared configuration for another existing configuration | **Survives** |

The first four mutations violate the committed-entry comparison at `tests/unit/test_few_cluster_longitudinal_committed_record.py:170–182`.

The new scripted tests cover partial configurations, incompatible declarations, mixed stamps, altered decisions, and ungated rows of step configurations. I read those tests without executing their fixtures.

## Limits of the review

- I did not execute the study, fit new models, or run any test suite.
- The original probe outputs for the unselected keys are absent from the supplied material. I could not independently establish their 0.4% median change or exclude rare new failures.
- The circular resampling and the single-SE sensitivity calculation are diagnostics. Neither proves that a retained production floor is wrong.
- I checked the historical bias-replay statement's context and counts. I did not independently reproduce its alternative-variance replay or the historical scope simulations.
- I checked the committed sufficient statistics and audit rows. The complete individual draws beyond the audit block are unavailable.
- The mutation results concern the specified checking functions and assertions. I cannot claim that every other repository test would accept a surviving mutation.

## Commits read

| Purpose | Commit |
|---|---|
| Library base | `7780ae2730076a470e21ea10aebe9dafda487c2d` |
| Library change | `3bfad3c251a3a097cfe9a181a655f14524a8ced3` |
| Plan | `271dfe5be6aac98364035a93f28fc58f498c47f7` |
| Rerun implementation, inspected for subsequent differences | `54a175bc1513982ff132ae654584789a8c20b3d3` |

The recorded first-run commit is `e5c227d3f537193dc0a74cd1540916cc70b0762f` and the regenerated primary names `b7bbd76ff873435b4e2b576126f2736cfd2e9b74`. I read those identifiers from the records.

## Commands and tools

Only Bash and its command-line programs were used, through one persistent shell. No app, connector, browser, `gh`, push, post or external communication was used. The only downloads were the public repositories and Python dependencies. Working files were confined to `/dev/shm`.

Here is the command list in shortened form, grouping repeated inspections and omitting output redirections and pagination.

```bash
cd /dev/shm
exec bash --noprofile --norc
unset HISTFILE
export TMPDIR=/dev/shm PYTHONDONTWRITEBYTECODE=1
export GIT_TERMINAL_PROMPT=0 GIT_PAGER=cat
stty -echo
df -h .

git clone -q --filter=blob:none --no-checkout \
  https://github.com/esbraun/cleverly-tmle.git tmle
cd tmle
git fetch -q origin claude/x54-l3-rerun-register main
git sparse-checkout init --no-cone
printf '/*\n!/tests/canonical/*/\n/tests/canonical/few_cluster_longitudinal_msm/**\n' \
  > .git/info/sparse-checkout
git checkout -q 3bfad3c251a3a097cfe9a181a655f14524a8ced3

cd /dev/shm
git clone -q --filter=blob:none --no-checkout \
  https://github.com/esbraun/cleverly-beta-plans.git plans
cd plans
git checkout -q 271dfe5be6aac98364035a93f28fc58f498c47f7 -- \
  rows/X54/plan.md rows/X54/rerun-l3-low-brief.md \
  rows/X54/raise-rule-l3.md rows/X54/diag/l3-register
cd /dev/shm/tmle

b=7780ae273007
h=3bfad3c251a3
d=tests/canonical/few_cluster_longitudinal_msm
p=../plans/rows/X54
a=$p/diag/l3-register
f=src/cleverly/_longitudinal_floors.py
i=src/cleverly/_inference_status.py
r=tests/studies/few_cluster_longitudinal_record.py
u=tests/unit/test_few_cluster_longitudinal_committed_record.py
m=docs/technical-reference/method-evidence/few-cluster-longitudinal-msm.md

git rev-parse HEAD $b
git -C ../plans rev-parse 271dfe5be6aa
git diff --stat $b $h
git diff --numstat $b $h -- $d
git diff $b $h -- $f $i src/cleverly/_reruns_pending.py
git diff $b $h -- tests/studies/*looks.py tests/studies/*msm.py $r
git diff $b $h -- tests/unit/*few_cluster_longitudinal*
git diff $b $h -- docs
git diff $b $h -- tests/canonical/{recorded-before,provenance-revisions,reruns-pending}.md
git diff $b $h -- $d/{manifest.json,performance-tests.csv,summary.csv,point-floors.csv,property-run.json,property-timing.csv,property-not-decided.csv}
git diff --name-only 54a175bc1513 $h -- src
git diff 54a175bc1513 $h -- src/cleverly/longitudinal/msm.py

git show $b:$f > ../old.py
git show $b:$i > ../oldi.py
git show $b:$d/properties.csv > ../old.csv
git show $b:$d/property-audit-rows.parquet > ../old.pq
git show $b:$d/property-lost.parquet > ../lost.pq
git show $b:$d/property-timing.csv > ../time.csv
git show $b:$d/property-moments.parquet > ../base-m.pq
git show $b:$d/property-looks.parquet > ../base-l.pq

ls -lh $d
ls -R $a
wc -l $p/*.md ../old.csv
cat $p/{raise-rule-l3,rerun-l3-low-brief}.md
cat $a/{raise-l3,rerun-gates,probe-x319,probe-x319-read,next,replay}.py
head -48 $a/scope-sims.py
head -18 $a/scope-share.py
grep -inE 's-l3|working model|floor|bias' $p/plan.md
sed -n '1,50p;275,302p;335,386p;535,553p;1627,1648p;1830,1899p' $p/plan.md

nl -ba $m
head -3 $d/{properties,point-floors,property-timing,property-not-decided,pilot-timing}.csv
cat $d/{summary.csv,run.log}
sha256sum $d/manifest.json
grep -nE 'commit|versions|rerun|survival' $d/property-run.json
grep -nE 'k2_l2_(none|censored)_survival' $d/properties.csv

# Repeated source inspections, using cat, grep, sed, nl,
# head, tail and cut on the following files.
cat $r $f $i $u
cat tests/studies/few_cluster_{longitudinal_looks,longitudinal_msm,longitudinal_designs,sequential,moments,floor}.py
cat tests/unit/test_{few_cluster_longitudinal_record,few_cluster_sequential,estimand_floors,recorded_before,reruns_pending}.py
cat tests/canonical/{recorded-before.md,recorded_before.py}
grep -ril msm src/cleverly
cat src/cleverly/{_support,_support_rows}.py
cat src/cleverly/_support_families/{_ltmle,_build,_theory}.py
cat src/cleverly/longitudinal/estimator.py
cat src/cleverly/inference/_projection_leverage.py
grep -A20 '^dependencies' pyproject.toml

python -V
python -c 'import pandas,pyarrow,scipy'
export PYTHONPATH=/dev/shm/lib:src:. PIP_NO_CACHE_DIR=1
python -m pip install --target ../lib --no-deps pyarrow
python -m pip install --target ../lib --no-deps narwhals cloudpickle
python -c 'import cleverly,pyarrow'
python -c 'from cleverly import _inference_status'

mkdir ../stale
for n in "$d"/*; do ln -s "$PWD/$n" ../stale/; done
ln -sfn /dev/shm/lost.pq ../stale/property-lost.parquet

# Scripts created with cat <<'PY', adjusted with sed,
# run with python or python -u, some as background jobs.
python ../check.py
python ../pair.py
python ../more.py
python ../mut.py
python ../screen.py
python ../extra.py
python ../st.py
python ../verify.py
python ../last.py
python ../parts.py
jobs
wait
```

### Probe scripts, short form

These combine the repeated exploratory passes into their essential calculations. The common setup uses the variables and base files above.

```python
import json, ast, inspect
from pathlib import Path
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from scipy.stats import t
import old

D = Path("tests/canonical/few_cluster_longitudinal_msm")
stamp = json.loads((D/"property-run.json").read_text())
R = set(stamp["rerun"]["configurations"])
ladder = [*range(4,21), 30, 39, 40]

for path in D.glob("*.parquet"):
    f = pq.ParquetFile(path)
    print(path, f.metadata.num_rows, f.schema.names)
    print(next(f.iter_batches(1)).to_pylist())

def parse(x):
    x = x.copy()
    x["conf"] = x.cell.str.replace(
        r"^([^-]+-[^-]+)-.*?(__[^_]+(?:_step)?__j[0-9]+).*$",
        r"\1\2", regex=True)
    x["key"] = x.conf.str.split("__").str[0].str.replace(
        "_(known|estimated)_", "_", regex=True)
    x["j"] = x.conf.str.split("__j").str[-1].astype(int)
    x["rr"] = x.conf.isin(R)
    return x

def table(rows):
    return {
        f"{f}_{l}-k{k}_l{str(n)[0]}_{c}_{y}": v
        for f,(k,n,c,y),vs in rows
        for l,v in zip(("identity","log","logit"),vs) if v
    }

x = parse(pd.read_csv(D/"properties.csv"))
z = parse(pd.read_csv("../old.csv"))
L = parse(pd.read_parquet(D/"property-looks.parquet"))
l = L[L.decision != "open"]
M = pd.read_parquet(D/"property-moments.parquet")
T = pd.read_csv(D/"property-timing.csv")
O = table(old.MODEL_FLOORS)
A = table(old.MODEL_ENTRY_RAISES)
```

**1. Scope, independent verdicts, floors and page checks**

```python
def decide(x):
    y = x[x.role=="positive"].reset_index(drop=True)
    c = x[x.role=="control"].reset_index(drop=True)
    ok = (
        np.where(y.final_look, y.decision_lost<=y.allowance,
                 (y.lost_share_bound<=.01) & ~y.heavy)
        & (y.nonfinite==0)
        & (y.coverage_bound>=.9)
        & (y.bias_lower_bound>=-.25)
        & (y.bias_upper_bound<=.25)
        & (c.se_ratio_bound<=1.2)
        & (~c.licensed | (c.paired_ratio_bound<.8))
    )
    red = y[~ok].groupby("key").j.max()
    floors = {
        k: ladder[ladder.index(red[k])+1]
        if k in red else (6 if "in_sample" in k else 4)
        for k in y.key.unique()
    }
    return floors,y,c,ok

assert decide(z)[0] == O
new,y,c,ok = decide(x)
assert np.array_equal(
    l.set_index("cell").loc[y.cell.str[:-13]].decision=="pass",ok)

upper = {k:ladder[min(ladder.index(j)+1,len(ladder)-1)]
         for k,j in A.items()}
w = x[x.key.isin(A) & (x.j>=x.key.map(O))
      & (x.j<=x.key.map(upper))]
assert set(w.conf)==R
assert x[~x.rr].equals(z[~z.rr])
assert z[z.rr].gated_decision.eq("pass").all()

F = pd.read_csv(D/"point-floors.csv")
F["key"] = F.family+"_"+F.kind.str[4:]+"-"+F.design
assert (F.floor==F.key.map(new)).all()
g = parse(pd.read_csv(D/"property-not-decided.csv"))
assert (g.j<g.key.map(new)).all()

page = Path("docs/technical-reference/method-evidence/"
            "few-cluster-longitudinal-msm.md").read_text()
for q in F.itertuples():
    assert q.reds == ((~x.passed)&(x.key==q.key)).sum()
    assert q.not_decided == (g.key==q.key).sum()
    line = next(s for s in page.splitlines()
                if f"{q.family}/{q.design}/{q.kind}`" in s)
    assert f"floor {q.floor} ({q.route}); {q.reds} red rows" in line

from cleverly import _inference_status as I
lf = I._longitudinal_floors
assert table(lf.MODEL_FLOORS)==new
S = table([(f,d,[I.LONGITUDINAL_ESTIMAND_FLOORS[
    f,I.PanelDesign(*d),k] for k in lf.MODEL_KINDS])
    for f,d,_ in lf.MODEL_FLOORS])

for n,line in enumerate(page.splitlines(),1):
    if 57<=n<=121 and "| `k" in line:
        d,*v = line.strip("| ").replace("`","").split(" | ")
        f = "ltmle_in_sample" if n<88 else "ltmle_cross_fitted"
        assert list(map(int,v)) == [
            S[f+"_"+link+"-"+d] for link in ("identity","log","logit")]
    if 174<=n<=196:
        f,d,*v = [a.strip(" `") for a in line.split("|")[1:-1]]
        for value,link in zip(v,("identity","log","logit")):
            k = "ltmle_"+f.replace("-","_")+"_"+link+"-"+d
            want = "" if k not in A else str(O[k])+(
                " to "+str(new[k]) if new[k]!=O[k] else "")
            assert value==want
```

**2. Numerical claims, coverage, lost fits and primary**

```python
H = M.groupby("cell").agg({
    "scmax":"max", "ps1":"sum", "np":"sum",
    "hits__t_reference":"sum", "shown__t_reference":"sum",
    "present":"sum", "withheld":"sum"})
Y = H.loc[y.cell.str[:-13]].reset_index(drop=True)
assert np.array_equal(Y.hits__t_reference,
                      (y.all_draw_coverage*y.requested_draws).round())

v = y.rr & (y.gated_decision=="fail")
print((y.withheld_draws/y.requested_draws)[v].agg(["min","max"]))
print(y.all_draw_coverage[v].agg(["min","max"]))
print((Y.hits__t_reference/Y.shown__t_reference)[v].agg(["min","max"]))
u = y.rr & y.passed & (c.gated_decision=="fail")
print(y[u],c[u],(Y.scmax*Y.np/Y.ps1)[u])

red = y[~ok]
top = red.groupby("key").j.max()
curve = red[~red.key.str.endswith("end")]
print((curve.decision_lost>curve.allowance).groupby(curve.key).all().sum())
print(red[(red.j==red.key.map(top)) &
          (red.coverage_bound>=.9) &
          ((red.bias_lower_bound<-.25)|(red.bias_upper_bound>.25)) &
          (red.decision_lost<=red.allowance)])
print(pd.crosstab([x.role,x.passed],x.gated_decision))
print(y.heavy.sum(), (y.heavy & ~ok).sum())
print(pd.read_parquet(D/"property-lost.parquet").error.str[:35].value_counts())

b = pd.read_parquet(D/"replicates.parquet")
print(b.covered.mean(), b.std_error.mean()/b.estimate.std(),
      (b.estimate-b.truth).mean(), b.estimate.std()/8000**.5)

cell = ("ltmle_cross_fitted_known_identity-k2_l2_censored_end-"
        "msm_regimen[s]__equal40__j10")
print(pd.read_parquet(D/"property-audit-rows.parquet",
      filters=[("estimate_cell","=",cell)]).reference_df.describe())
```

**3. Paired screen and circular resampling**

```python
def audit(path):
    q = pd.read_parquet(path, columns=[
        "estimate_cell","replicate","estimate","std_error",
        "trigger","reference_df","truth"])
    k = parse(pd.DataFrame({"cell":q.estimate_cell.unique()}))
    return q[q.estimate_cell.isin(k[k.rr].cell)].set_index(
        ["estimate_cell","replicate"])

q = audit(D/"property-audit-rows.parquet").join(
    audit("../old.pq"),rsuffix="_o",how="outer").reset_index()
print(len(q),(q.estimate-q.estimate_o).abs().max())
q["ratio"] = (q.std_error/q.std_error_o).where(
    q.trigger.isna() & q.trigger_o.isna())
q["hid"] = q.trigger.notna() & q.trigger_o.isna()

ctl = z[z.role=="control"]
C = ctl.set_index(ctl.cell.str.rsplit("__",n=1).str[0]).se_ratio_bound
for link in ("identity","logit"):
    key = "ltmle_cross_fitted_"+link+"-k2_l2_censored_survival"
    for j in (12,13,14):
        cells = l[(l.key==key)&(l.j==j)].cell
        h = q[q.estimate_cell.isin(cells)]
        flags = []
        for start in range(100):
            s = h[(h.replicate-start)%100 < (30 if j==12 else 15)]
            width = s.groupby("estimate_cell").ratio.median()*C.reindex(cells)
            flags.append((s.hid.any(),(width>1.2).any()))
        print(link,j,np.sum(flags,axis=0),
              sum(not any(f) for f in flags))

# Reconstruct the 100-draw stage and extension decisions.
def covers(suffix):
    return q["trigger"+suffix].isna() & (
        (q.estimate-q.truth).abs() <=
        q["std_error"+suffix]*t.ppf(.975,q["reference_df"+suffix]))
q["d"] = covers("").astype(int)-covers("_o").astype(int)
e = q.groupby("estimate_cell").agg(
    d=("d","mean"),sd=("d","std"),m=("d","size"),
    p=("hid","mean"),r=("ratio","median"))
e = e.join(l.set_index("cell")[["key","j"]]).dropna(subset="key")
p = e.groupby(["key","j"]).p.transform("mean")
B = z[z.role=="positive"].set_index(
    z[z.role=="positive"].cell.str[:-13]).coverage_bound
proj = B.reindex(e.index)+e.d-2.33*np.where(
    e.sd>0,e.sd/np.sqrt(e.m),np.sqrt(p*(1-p)/e.m))
e["fail"] = ((proj<.9)&(p>0)) | (e.r*C.reindex(e.index)>1.2)

# Aggregate the stage-one 15/30-draw flags by key and count.
# Initially use the first three counts through 12, or two above.
# If the last count fails, add two full 100-draw counts.
# The next ladder count above the last failure reproduces A.
```

**4. Extreme-SE sensitivity**

```python
from tests.studies import few_cluster_moments as fm
from tests.studies import few_cluster_sequential as seq

cell = ("ltmle_cross_fitted_estimated_identity-k2_l2_none_survival-"
        "msm_regimen[W1_s]__equal40__j11")
row = fm.combine([M[M.cell==cell]],blocks=False).iloc[0].to_dict()
a = pd.read_parquet(D/"property-audit-rows.parquet",
    filters=[("estimate_cell","=",cell)]).iloc[0]
mean = row["ps1"]/row["np"]
lost = 8000-int(row["present"])
print(seq.imputed_bounds(row,8000,lost,2.584,["C2"]))

# Contrived replacement of one shown SE.
delta = 30*mean-a.std_error
err = a.estimate-a.truth
row["scmax"] = 30*mean
row["ps1"] += delta
row["ps2"] += (30*mean)**2-a.std_error**2
row["pse1"] += delta*err
row["pse2"] += delta*err**2
print(seq.imputed_bounds(row,8000,lost,2.584,["C2"]))
```

**5. Lookup and support mutations**

```python
from cleverly._support_rows import LONGITUDINAL_ROWS
print([(r.id,r.key.dependence) for r in LONGITUDINAL_ROWS
       if "msm" in r.key.family])

def extract(code,env):
    node = next(n for n in ast.parse(code).body
                if isinstance(n,ast.FunctionDef) and n.name=="_model_floor")
    exec(ast.unparse(node),env)
    return env["_model_floor"]

def make(rows,fn):
    return {(f,d,k):fn(f,d,k,v) for f,d,vs in rows
            for k,v in zip(lf.MODEL_KINDS,vs)}

cur = inspect.getsource(I._model_floor)
before = extract(open("../oldi.py").read(),
                 vars(I)|{"_longitudinal_floors":old})
want = make(lf.MODEL_FLOORS,I._model_floor)
for rows,fn in [
    (old.MODEL_FLOORS,before),
    (old.MODEL_FLOORS,I._model_floor),
    (lf.MODEL_FLOORS,before),
    (lf.MODEL_FLOORS,extract(cur.replace(
        'if kind == "msm_identity":','if False:'),vars(I).copy())),
    (lf.MODEL_FLOORS,extract(cur.replace(
        'if PanelDesign(*design) == IN_SAMPLE_LTMLE_DESIGN:',
        'if False:'),vars(I).copy()))]:
    got = make(rows,fn)
    print(sum(got[k]>want[k] for k in got),
          sum(got[k]<want[k] for k in got))
```

**6. Record mutations and independent loss reconciliation**

```python
from tests.studies import few_cluster_longitudinal_record as rec
from tests.studies import few_cluster_longitudinal_msm as msm
from tests.studies import few_cluster_longitudinal_looks as looks

gates = pd.read_csv(D/"pilot-gates.csv.gz")
keys = looks.property_keys(msm.S_L3,gates)[::200]
settings = dict(spec=msm.S_L3,table=gates,replayed=keys)
P = pd.read_csv(D/"properties.csv")
ll = pd.read_parquet(D/"property-looks.parquet")
oldM = pd.read_parquet("../base-m.pq")

print(rec._looks_differences(ll,pd.read_csv("../old.csv"),T))
print(rec._looks_differences(ll,P,pd.read_csv("../time.csv")))
print(rec._looks_differences(pd.read_parquet("../base-l.pq"),P,T))
print(rec._audit_differences(Path("../old.pq"),M[M.block==0],keys))
print(rec._audit_differences(D/"property-audit-rows.parquet",
                             oldM[oldM.block==0],keys))
print(rec.record_differences(Path("../stale"),**settings))

original = rec.read_rows
def omit(path,*args,**kwargs):
    frame = original(path,*args,**kwargs)
    if path.name==rec.LOST:
        return frame[~rec._configurations(frame).isin(R)]
    return frame
rec.read_rows = omit
print(rec.record_differences(D,**settings))
rec.read_rows = original

remove = sorted(R)[0]
insert = sorted(set(rec._configurations(T))-R)[0]
stamp["rerun"]["configurations"] = sorted((R-{remove})|{insert})
print(rec._rerun_differences(stamp,T))

def conf(u):
    return u.fit+"-"+u.design+"__"+u.sizes+"__j"+u.clusters.astype(str)

h = parse(M.groupby("cell")[["present","rid1","rid2"]].sum().reset_index())
n = h.conf.map(T.set_index(conf(T)).replicates)
for path in ("../lost.pq",D/"property-lost.parquet"):
    loss = pd.read_parquet(path)
    for power,column,want in [
        (0,"present",n),
        (1,"rid1",n*(n-1)/2),
        (2,"rid2",n*(n-1)*(2*n-1)/6)]:
        gone = (loss.replicate**power).groupby(conf(loss)).sum()
        print(path,column,
              ((h[column]+h.conf.map(gone).fillna(0))!=want).sum())
```

The final reconciliation is the inexpensive check I would add first. It catches the stale-loss mutation across the entire committed experiment without performing a single model fit.