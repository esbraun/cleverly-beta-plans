# H2 post-fit run-b results and host review

**Accept the 56 measurements for the next reader. The run-b host qualifies as a reference for separately reviewed forecast holds.** I found no contradictory start, missing predecessor or breached admission gate in deposit `c56c4023968b8a8e6975b70f97c72d944861be1d`. The records add 54 L0 and two L1 measurements to the [R1 snapshot](H-post-R1-results.md). Expect 88 L0 and 36 L1 measured keys, 420 unmeasured and five separate smoke records before further work. This static review used the deposited evidence only. The coordinator reports all 173 packets verified, 56 successful status and digest checks and cleanup of worker and disk. I did not repeat those private checks, re-fit models or run a reader.

## Host eligibility

Use `host_job` **`scale-post-main-run-b`** and integer `total` **33664737280** when citing this review. The [check header](runs/H-post-main/scale-post-main-run-b/check.jsonl#L1) and [environment](runs/wave-scale-post-main-run-b.txt) establish a qualifying boot in the inclusive 31 to 33 GiB range. They record eight CPUs and eight in affinity, 32,845,991,936 bytes initially available, CPU quota max with 100,000 period and memory high and max unlimited at all three reported ancestor levels. The [preflight](probes/H2/post_main.py) requires GCE, Linux, unified cgroups, the original H1 environment, Agg, hash seed zero and one thread in each of six native pools. Debian 12, Python 3.13.18, CatBoost 1.2.10, matplotlib 3.11.2 and library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e` match. All decisions and verification receipts agree on total RAM.

Apply the [admission rule](probes/H2/post_main_plan.py) at **3,300 s or 30,443,511,808 bytes** projected absolute tree RSS, including equality. The latter subtracts 3 GiB from this actual total. Use same-series whole elapsed and absolute peak. The 31 GiB pricing floor, initial available memory and operation RSS increment cannot substitute for host total. The [four R1 A and B scenarios](H-post-R1-results.md#successor-challenge) use the identical total and each exceeds the time threshold alone. Require an exact matching projection and independent reason per unattempted hold under the [reader contract](briefs/H-post-final.md). A descendant requires a terminal predecessor for blocked status. This host review supplies no automatic disposition, purchase or launch authority.

## Order and gate evidence

The [frozen sheet](runs/H-post-main/scale-post-main-run-b/reviewed.json) matches [price-b line 17](runs/H-post-main/scale-post-main-price-b/price.jsonl#L17) verbatim. The [order](runs/H-post-main/scale-post-main-run-b/order) matches the sheet's label sequence without a difference. All [decisions](runs/H-post-main/scale-post-main-run-b/decisions/) cite run-b, plans `7d50aaff3f08dd920a815d9a277e32e42b4df405` and digest `7f65e96986573d8444dedd3906d251cfe9f9e47bcaeefde4e29d91cf76b9ccbc`. Restore the additional approval from the [independent price review](reviews/H-post-price-b.md) with the historical dispatcher digest. The [inventory](runs/H-post-main/scale-post-main-run-b/inventory.jsonl) shares its Git blob with price-b, 73 originals and zero invalid. The check footer records passing controls and the expected partition. The [transfer controls](runs/H-post-main/scale-post-main-run-b/boundaries.txt) reject 3,499 s, admit 3,500 and reject failed transfer at equality.

| Order positions | Requested work | Admission inputs | Largest forecast seconds / bytes |
|---|---|---|---:|
| 1–2 | Grouped L0 sensitivity and refutation at A | P, step 3 | 76.634 / 971,390,976 |
| 3–15 | Numeric L0 A | P, step 3 | 43.478 / 1,189,711,872 |
| 16–28 | Numeric L0 B | P, step 10 | 144.926 / 3,965,706,240 |
| 29–41 | Numeric L0 C | P and A, anchored at A | 22.770 / 1,544,014,507 |
| 42–54 | Numeric L0 E | B and C, anchored at C | 32.741 / 2,058,547,200 |
| 55–56 | Grouped L1 sensitivity at A and B | P, steps 3 and 10 | 509.003 / 5,367,234,560 |

The two maxima in a row can come from different tools. All 30 direct and 26 conditional decisions say start with empty holds. Each conditional decision has the required earlier same-series inputs. C uses the elapsed n slope and E the width slope, floored at zero, with the separate linear peak rule. The [driver](probes/H2/post_main.py) rechecks work signatures for conditional starts. Available memory exceeded 32 billion bytes at every entry against 4,294,967,296 required for A, B and C and 5,621,225,472 for E.

All labels have [start and verification records](runs/H-post-main/scale-post-main-run-b/logs/). Gate, stderr and verification error logs are empty. The [exit](runs/H-post-main/scale-post-main-run-b/exit.txt) records done at the last ordered label, status zero and 1,329 s. No no-start or inflight receipt appears. The entire supervisor clock was below the 1,650 s snapshot interval. Commit order alone cannot establish transfer order. The largest observed whole peak was [1,168,367,616 bytes](runs/H-post/plot_curve-num-L0-100000-300.jsonl). Some conditional clocks exceeded their admission estimates, for example [C weights](runs/H-post/plot_weights-num-L0-100000-100.jsonl) took 30.711 s against 22.770 s. This is a forecast miss far below the live cap. Keep actual clocks for successor decisions.

## Numeric results

The table transcribes componentwise warm median operation wall seconds from the [original measurements](runs/H-post/). Each cell has one cold and three warm fresh fit and operation pairs. A is 30,000 by 100. B, C and E have 100,000 rows and 20, 100 and 300 columns respectively. The [pilot](H-post-pilot-results.md) supplies P at 10,000 by 100. The numeric operations used no supplied learners. Residual time includes instrumentation.

| L0 tool | A | B | C | E |
|---|---:|---:|---:|---:|
| Support | .016699 | .053743 | .053723 | .054453 |
| Influence | .004218 | .012678 | .012758 | .012693 |
| Score equations | .001215 | .001695 | .001679 | .001705 |
| E-value | .002328 | .003258 | .003416 | .003373 |
| Elements | .002751 | .005117 | .005044 | .005182 |
| Contour | .004336 | .006696 | .006738 | .006727 |
| Binary marginal bounds | .031484 | .097434 | .097540 | .097193 |
| Forest plot | .056458 | .061352 | .061677 | .061872 |
| Overlap plot | .112587 | .118428 | .119662 | .123153 |
| Influence plot | .070067 | .077963 | .079166 | .078075 |
| Repeats plot | .060447 | .064308 | .064040 | .064650 |
| Curve plot | .087472 | .100413 | .101297 | .100681 |
| Weights plot | .217111 | .234538 | .236402 | .234402 |

**Eleven cold plot calls exceeded the paired fit.** Forest, overlap and influence ratios respectively were 3.094, 2.922 and 2.771 at A, 2.489, 2.622 and 2.493 at B, and 1.226, 1.328 and 1.244 at C. Repeats crossed at A and B with 2.218 and 1.776. No other repeat crossed. For example [A forest](runs/H-post/plot_forest-num-L0-30000-100.jsonl) took .910 s cold against .294 s to fit, then .056 s median warm. Preserve the cold costs, which include drawing. These data do not isolate import or renderer startup, establish persistent excess or resolve the earlier balance signal.

P–A–C and B–C–E now supply candidate numeric segments. Leave regression to the separately released reader. Zero P rises preclude n-axis RSS slopes for all seven non-plots. The first six also have zero B and C rises. The small positive E-value rise at E cannot repair those gaps. Preserve all zero increments.

## Grouped results

| Cell | Whole s | Cold / warm fit s | Cold / warm operation s | Warm paired ratio |
|---|---:|---:|---:|---:|
| [L0 A sensitivity](runs/H-post/sensitivity-cat-L0-30000-100.jsonl) | 14.346 | .349 / .213 | .05166 / .04917 | .23031 |
| [L0 A refutation](runs/H-post/refute-cat-L0-30000-100.jsonl) | 51.526 | .350 / .215 | 9.660 / 9.684 | .75198 |
| [L1 A sensitivity](runs/H-post/sensitivity-cat-L1-30000-100.jsonl) | 61.499 | 12.621 / 12.126 | .05199 / .05009 | .00414 |
| [L1 B sensitivity](runs/H-post/sensitivity-cat-L1-100000-20.jsonl) | 44.771 | 7.979 / 7.975 | .13804 / .13690 | .01714 |

The sensitivity report includes omitted confounding, robustness value, elements, contour and E-value. Benchmark, simulated confounding and marginal bounds were deferred. Missingness and tipping did not apply. Sensitivity recorded zero operation rise. At [L1 A cold fit](runs/H-post/sensitivity-cat-L1-30000-100.jsonl#L3), RSS rose 284,610,560 bytes over 354,324,480, or **8.012685** design units of 35,520,000 bytes. The largest absolute fit peak came later. Retain this crossing for buffer review without inferring simultaneous copies.

The first refutation followed preview (.06184 s cold, .05890 s median warm). Each seed-402 call delivered 20 finite placebo, random common cause and subset draws apiece with zero failures. The 60 four-model refits give 80 model fits in each serial block, within 40–80, exactly 80 and 40–80. Total 240 against 160–240. Warm learner union and residual were .888 and 8.796 s. The ratio divides operation wall by 60 then by the paired fit. No per-test clock follows. Inner targeting and sensitivity solver paths remain unresolved. The verified records show no warning category, prediction-only access or price-review alert. Report-member status is separate. These observations support neither a joint-size claim nor a statistical verdict.
