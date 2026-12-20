# R · X151-F6 clustered SE comparison

**Accept the arithmetic and close the missing comparison in [review item 3](reviews/R-open-0406.md).** The conservative SE signal reproduces. For fixed allocation, the historical ATT statistic was **1.1443454283241747** (MCSE 0.022260654867542085, pointwise 99% interval [1.090762420684147, 1.2045617415892567]). Even the less favorable lower-tail rank exceeds both 1 and 1.07. The separate supported EY0 coverage blocker did not recur in the earlier 40-cluster audit check. This reconstruction adds no coverage evidence. The current public SEs raise a narrow documentation issue below.

Library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`, worker plans `f169cff412f7ee04363610fc7d7d4dee1651fcdd`, [excluded pilot](reviews/R-F6-pilot.md) `bd67a5e4c0f4ffcfcfdfbf7a1f16d7b0844a2982`, [main evidence](runs/R-F6/main/) `9171c680ad6c69c109aae89195a212c12d6c5ea7`. Independent review on December 20, 2026. I read the frozen code and receipts and recalculated the point statistics from scalar records. I did no fitting, generation of inputs or bootstrap resampling.

## Which result reproduces

[Original X151-F6](../library-audit-2026-12-06/findings/X151-F6.md) raised a blocker on conditional EY0 coverage at the old revision `7fec4e78`. D1 reported .925 [.914, .936] over 4,000 draws. Its lower exact limit missed the old .92 floor. Support was checked separately with ATT omitted. The [current audit rule](briefs/R-primary-main.md) instead alarms on an upper exact 99% limit below .95 with eligibility and control requirements. The [earlier audit run without ATT](R-primary-results.md#main-comparisons-beyond-att) observed 1,767/1,831 supported EY0 hits at 40 clusters (.96505, MCSE .00429, [.95245, .97515]), no alarm. At 100 clusters, 41/45 (.91111, MCSE .04242, [.74574, .98466]) was insufficient. Keep these denominators separate.

The named command in the old finding targeted a different quantity. It specified 1,500 attempts in each of two laws with ATT included, even though the older conditional pilot quoted 2,000. I checked the [design](briefs/R-F6-design.md), [assignment](briefs/R-F6-worker.md), [archived path](../../rows/X151/fixes/F1/screen/cand5.py), [observer](probes/R/f6_sample.py) and [reader](probes/R/f6_stats.py). This reconstructs the named statistic at a new library pin. In each attempt the observer retained one unchanged fit. [D1's metadata reader](../../rows/X151/fixes/F1/d1/d1.py#L207-L230) encountered `AttributeError: 'ParameterEstimate' object has no attribute 'floor_count'` exactly four times per attempt, 6,000 per cell. Its reviewed fallback used `n_clusters` for discarded `lib_J` only. The old shell invocation therefore did not run unchanged. Archived fit warnings were suppressed, precluding a warning assessment.

## Two laws and two variances

Each attempt used 40 clusters of 50, six independent standard normal row covariates W, a standard normal cluster covariate V, and an independent cluster offset B of SD .8. Fixed (`ctk20_equal40`) treated the first 20 of a random permutation. Conditional (`ct_equal40`) assigned each cluster independently with probability expit(.8 V). Binary outcomes had logit −.4 + .7 A + .8 W0 − .5 W1 + .4 A W3 + .5 V + B. Unweighted default stacked cross-fitted TMLE adjusted for W and V, identified clusters by cl and requested ATE, EY1, EY0 and ATT jointly. Both learners used logistic regression with max_iter 2000. Q added pairwise interactions. The fit seed was i and draw entropy was [CRC32("fable:" + literal law name), i], i = 0…1499. The 14 pilot indices across cells were excluded. Exactly 20 clusters received treatment in all fixed attempts and 183 conditional attempts (conditional range 11–29). Conditioning on that count would preserve selection on V. These are distinct data streams.

Preflight checked the independent 96- and 128-node integrations at tolerance 1e−9. The 128-node receipt gives EY1 .5546574753873721, EY0 .42597432028916177, ATE .12868315509821032, fixed ATT .12868315509821038 and conditional ATT .12836792977009273. These values only check the law. The ratio targets one under equality of mean estimated variance and repeated-sampling variance.

* Historical uses [rank5.comps](../../rows/X151/fixes/F1/screen/rank5.py#L40-L46) and the [rank6 header](../../rows/X151/fixes/F1/screen/rank6.py#L75-L81). The numerator is the square root of mean V3, where all-row shares are 1/40 even for ATT. This reduces to 40 times the sample variance of the 40 influence-curve sums divided by 2,000².
* Public uses RMS issued `std_error` from the same fits. For cluster sums S and shares s, the base variance is (39/40) Σ[(Sⱼ − sⱼ ΣS)/(1 − sⱼ)]² / 2,000². ATT uses treated shares. Other keys use equal shares. The public variance includes the leverage multiplier. See pinned `src/cleverly/estimators/tmle.py:10692–10714`, `src/cleverly/inference/cluster.py:201–256` and `src/cleverly/inference/influence.py:3037–3098`.
* Both use the sample SD of the corresponding psi (divisor 1,499). All 1,500 attempts qualified for each version and key, exceeding 1,425. The intersection is identical. No support filtering.

## Results

Each entry reports the ratio, bootstrap MCSE in parentheses and pointwise 99% percentile limits. See complete [fixed](runs/R-F6/main/logs/rmain-f6-main-a/fixed-summary.jsonl) and [conditional](runs/R-F6/main/logs/rmain-f6-main-a/cond-summary.jsonl) summaries for full precision.

| Law | Key | SD psi | RMS historical / public | Historical | Public |
|---|---|---:|---:|---|---|
| Fixed | ATE | .05120108 | .05755504 / .06319626 | 1.124098 (.021065) [1.072824, 1.179558] | 1.234276 (.023656) [1.176536, 1.297212] |
| Fixed | EY1 | .03916689 | .04314904 / .04677114 | 1.101671 (.021041) [1.049933, 1.159455] | 1.194150 (.023608) [1.135716, 1.258582] |
| Fixed | EY0 | .03994591 | .04352486 / .04701051 | 1.089595 (.020228) [1.039350, 1.143679] | 1.176854 (.022252) [1.121823, 1.236503] |
| Fixed | ATT | .05268986 | .06029540 / .06743315 | **1.144345 (.022261) [1.090762, 1.204562]** | 1.279813 (.026074) [1.216484, 1.349647] |
| Conditional | ATE | .06332013 | .06812065 / .08840724 | 1.075813 (.025215) [1.015250, 1.144456] | 1.396195 (.035119) [1.311648, 1.492063] |
| Conditional | EY1 | .04539528 | .05111816 / .06358702 | 1.126068 (.029917) [1.055379, 1.209453] | 1.400741 (.045367) [1.294342, 1.526787] |
| Conditional | EY0 | .04675958 | .04952797 / .06121632 | 1.059205 (.023507) [1.001739, 1.124168] | 1.309172 (.031671) [1.231375, 1.397658] |
| Conditional | ATT | .07019183 | .07285067 / .09518913 | 1.037880 (.024435) [.979005, 1.104839] | 1.356128 (.033543) [1.274347, 1.446943] |

The sole primary, historical fixed ATT, has low ranks 70 and 130 of 1.0869466926289821 and 1.0926803224217523. The lower percentile and both ranks exceed 1.07. Upper ranks 70 and 130 are 1.2069811050474435 and 1.2023523163488403. Every other ratio is descriptive. In particular, conditional historical EY0's nominal lower limit is just above one, but its lower ranks .997747 and 1.003242 straddle one. Historical conditional ATT includes one. The fixed result cannot stand in for both laws. Historical seed reuse limits the interpretation of nominal uncertainty. No simultaneous inference, coverage test, top-up, between-law causal comparison or attribution of the original coverage miss follows.

## Issuance, counts and controls

Across each cell and key, 1,500/1,500 issued experimental intervals on the identity scale, with the T11.stacked family mismatch and no matched support row. There were 0/1,500 supported, withheld, invalid, refused or errored outputs in every case. All fits reported `influence_curve`. So did every fixed estimate and every conditional ATE. For conditional EY1, EY0 and ATT separately, 1,364/1,500 estimates reported `influence_curve` with only the family reason, and the same 136/1,500 reported `few_cluster_estimand_plugin` with an added floor explanation. The latter occurred exactly when the smaller arm had fewer than 15 clusters (`src/cleverly/_inference_status.py:603,609`). The reference df always equalled smaller arm count minus two, 18 fixed and 9–18 conditional (median 16).

| Count per key | Proportion | Plug-in MCSE | Exact 99% limits |
|---|---:|---:|---|
| 1,500/1,500 | 1 | 0 | [.996474, 1] |
| 0/1,500 | 0 | 0 | [0, .003526] |
| 1,364/1,500 | .909333 | .007414 | [.888577, .927436] |
| 136/1,500 | .090667 | .007414 | [.072564, .111423] |

The leverage fields are continuous. Medians below are over the same 1,500 attempts per key. Every observed multiplier matched 1 + 2/max(factor count, 1.01), consistent with treatment constant within each cluster.

| Law | Key | Factor count | Label count | Variance multiplier |
|---|---|---:|---:|---:|
| Fixed | ATE | 16.43685 | 801.41961 | 1.121678 |
| Fixed | EY1 | 17.71208 | 870.09654 | 1.112917 |
| Fixed | EY0 | 17.83632 | 875.41483 | 1.112131 |
| Fixed | ATT | 13.76967 | 1420.15652 | 1.145247 |
| Conditional | ATE | 5.03423 | 238.86958 | 1.397280 |
| Conditional | EY1 | 8.54429 | 409.14251 | 1.234075 |
| Conditional | EY0 | 8.63365 | 413.24142 | 1.231652 |
| Conditional | ATT | 4.35353 | 406.10107 | 1.459398 |

**Independent checks.** The coordinator authenticated nine packets, 60 chunk hashes and 19 sources. I also matched every chunk to its verification SHA-256, checked metadata against the stamps, contiguous ordered indices, seed pairs, 3,000 distinct input digests, status totals, finite ordered intervals and positive SEs. Six exits were zero, stderr files empty, both separate verification passes fitted zero chunks and all holds were empty. Over 12,000 key records the largest absolute V3 versus recorded direct variance difference was 6.94×10⁻¹⁷. The largest issued SE² versus base times multiplier difference was 1.11×10⁻¹⁶. All 9,000 non-ATT bases matched direct variance, while all 3,000 ATT bases differed at the specified tolerance (1e−12 + 1e−9 times the absolute reference). The largest point ratio discrepancy against independent standard-library arithmetic was 2.220446049250313×10⁻¹⁶.

**Uncertainty check.** I inspected the reader's eligibility, ratio, draw generation, rank and control paths. SeedSequence entropy [20261220,151,6,1,j] uses j=0 fixed and j=1 conditional. Resetting each stream across versions and keys gives common resamples. Each of 200 batches draws 100 sets of 1,500 whole attempt indices with replacement using int64 in [0,1500). The same indices select psi, SE and eligibility. Every ratio recomputes both RMS and sample SD. The reader uses linear .005 and .995 quantiles and the sample SD of 20,000 ratios as MCSE. Zero dispersion or insufficient sample blocks interpretation. Sorted offsets 69, 129, −70 and −130 implement one-based ranks from the two tails.

[Driver fixtures](probes/R/f6.py#L181-L214) and [reader fixtures](probes/R/f6_stats.py#L150) cover swapped shares on a nonzero total, omitted multiplier, incorrect averaging or SD divisor, malformed and incomplete records, eligibility, intersections and strict rank separation. The preflights passed. For all 16 ratios, the main reader multiplied SE inputs by 2 and .4 before aggregation. Every point, MCSE, endpoint and rank scaled with a maximum absolute discrepancy of 1.1102230246251565×10⁻¹⁶. Even the smallest guarded lower value after doubling was 1.9505186879537242 and the largest guarded upper after shortening was .6130247350014051. These controls detect scaling and direction errors. They cannot independently establish bootstrap sampling validity. The receipts preserve scalar variance checks and summaries, without raw frames, cluster vectors or bootstrap draws. Verification of those steps rests on the frozen code, worker checks and receipts.

## Documentation disposition

**R-114 / EFA-106, S3, confirmed documentation issue, seam / DOCS, related to X151-F6.** In [How every method reports uncertainty → The effective number of clusters](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/inference.md#L779-L783), the sentence “Under cluster-level treatment at about 40 clusters the SE is 7% to 17% too large” cites a measured limit without identifying the variance version. This can materially understate the RMS SE excess an analyst sees now. The clearest example holds the 20-of-40 design, keys, estimates and draws fixed. Historical ATT reads 14.43% high while public ATT reads 27.98% high (pointwise interval for the latter excess 21.65%–34.96%). Even for conditional ATE, where centring is unchanged, the ratio moves from 1.07581 to 1.39619 after the multiplier.

The page explicitly describes these as measured limits. [Arm leverage correction](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/inference.md#L281-L288) discloses widening, and lines 341–351 flag experimental clustered ATT and other conservative cells. The reported pilot median percentage widening across allowances is a different statistic. This review does not challenge the historical 12-treated example or treat 17% as a promised ceiling. The issue under [audit §4](../external-follow-up-audit.md#4-what-has-already-been-audited-read-this-first-do-not-redo-it) is the scope of the current numerical description. Identify 7–17% as an earlier measurement and link to the leverage correction there, explaining that the issued SE can show larger excess. Keep the current values tied to experimental joint requests. No new estimator, support-label or coverage finding.

## Reproduction and environment

The [recorded environment](runs/wave-rmain-f6-main-a.txt) used Debian 12 Linux x86_64, 8 vCPUs, 32 GiB provisioned (31 GiB reported), seven single-thread workers, Python 3.13.18, cleverly 0.2.11 from source, NumPy 2.5.4, SciPy 1.18.1, pandas 3.1.1 and scikit-learn 1.9.1. Coordinator-reported maximum process-group RSS was 1,796,264 KiB. For provenance, the released main command from the audit directory under the [worker protocol](briefs/R-F6-worker.md) was

```bash
bash briefs/short.sh rmain-f6-main-a f169cff412f7ee04363610fc7d7d4dee1651fcdd 6600 30 pilot=bd67a5e4c0f4ffcfcfdfbf7a1f16d7b0844a2982 fixed cond
```

The following smaller check reads the deposited results from the audit directory at the evidence commit. It requires only standard Python and does no simulation.

```bash
python -I -B - <<'PY'
import gzip, json, math, statistics, zlib
from pathlib import Path
from hashlib import sha256
root = Path("runs/R-F6/main")
logs = root/"logs/rmain-f6-main-a"
def close(x,y):
    return abs(x-y) <= 1e-12 + 1e-9*abs(y)
for c,law in (("fixed","ctk20_equal40"),("cond","ct_equal40")):
    def records(suffix):
        return map(json.loads,(logs/(c+suffix)).read_text().splitlines())
    hashes = {x["verified"]:x["sha256"] for x in records("-0-verify.log") if "verified" in x}
    data = {k:[] for k in ("ate","ey1","ey0","att")}
    for j in range(30):
        p = root/"main"/c/f"{j:05}.json.gz"
        b = p.read_bytes()
        assert sha256(b).hexdigest() == hashes[p.name]
        a = json.loads(gzip.decompress(b))["attempts"]
        assert len(a)==50
        for i,x in enumerate(a,j*50):
            assert x["rep"]==i and x["seed"]==[zlib.crc32(("fable:"+law).encode()),i]
            assert not x["archive_error"]
            for k in data:
                r = x["estimates"][k]
                assert r["state"]=="issued" and not r["problems"]
                assert close(r["v3"],r["direct"]) and close(r["se"]**2,r["base"]*r["multiplier"])
                data[k].append(r)
    for z in records("-summary.jsonl"):
        assert not z.get("holds")
        if "raw" not in z:
            continue
        rows = data[z["key"]]
        sd = statistics.stdev(r["psi"] for r in rows)
        h = z["version"]=="historical"
        rms = math.sqrt(statistics.mean(r["v3"] if h else r["se"]**2 for r in rows))
        assert z["m"]==1500 and close(rms/sd,z["raw"]["point"])
        for k,v in z["raw"].items():
            assert close(z["doubled"][k],2*v) and close(z["shortened"][k],.4*v)
        assert min(z["doubled"][k] for k in ("low70","low130","lower"))>1.07
        assert max(z["shortened"][k] for k in ("high70","high130","upper"))<1
        print(c,z["key"],z["version"],sd,rms,rms/sd,z["raw"]["mcse"])
PY
```
