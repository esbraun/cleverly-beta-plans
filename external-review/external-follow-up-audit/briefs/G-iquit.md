# Missing-outcome sensitivity on the published iQuit treatment totals

Hold for independent preflight. This is a deterministic reconstruction of a published arithmetic example and a separate point-search exercise. No study, original patient records, clinical conclusion, variance comparison or placebo assessment.

## Reference and estimand

Read directly in [Jackson, White, Mason and Sutton, Addiction 2014, DOI 10.1111/add.12721](https://pmc.ncbi.nlm.nih.gov/articles/PMC4241048/), estimation example following Eq. 2. Eq. 1 shifts the log odds of smoking among missing outcomes relative to those recorded in each treatment and baseline smoking stratum. For the iQuit treatment group the paper gives 41 smokers among 65 respondents out of 131 initially nonsmoking participants. Among 746 initially smoking participants 230 of 286 respondents smoked. With shifts of +1 in both strata the paper gives 82% and 92% for those missing and 85% for the whole treatment arm. This is the calculation to reproduce. No individual reconstruction, published comparison arm or clinical effect is inferred.

Use one synthetic row per count, with W the baseline stratum, A=1, R the availability flag and Y the smoking indicator or NaN when absent. Mirror the same counts into a synthetic A=0 arm, leaving the published arm intact. Standardizing over both arms now gives exactly the same stratum weights as the treated group. In each cell the observed risk and response fraction are functions of binary W alone, so main-effect logistic models can represent both. At the cell fractions the residuals for each observed-outcome and observation equation sum to zero within each cell. Multiplying by an arm and stratum function preserves zero. Check the finite fit anyway.

In the [fixed probe](../probes/G/iquit.py), use the counts directly as odds. With multiplier z=exp(g), the two missing fractions are 41z/(24+41z) and 230z/(56+230z). Add their contributions on 66 and 460 missing observations to the 271 observed smokers and divide by 877 to obtain f(g). At +1 the result should be 0.8523264, at zero 0.7782906. With the synthetic reference held at zero shift the contrast is f(g)−f(0). Only this one arm calculation comes from the published worked example.

## Frozen checks

Use one in-sample binary TMLE with the unpenalized logistic fits, seed 921019, no simultaneous intervals. Record original labels, inference and warnings. Compare the public tilted treatment mean and ATE with the exact formula at −2, −1, 0, log(2), 1 and 2. Require all scalar errors ≤1e−6, origin agreement with the fitted estimate ≤1e−12, the rounded 85%, unique full grids and strict increase. At each nonzero point require separation >1e−4 from no tilt, reversed tilt and unweighted averaging of the two missing fractions. The latter separation is smallest at log(2), about 0.00229.

For a separate synthetic point check, strict increase makes the crossing unique. Set the target directly from the independent formula at .83 and −.47, without reading a fitted estimate. The point search on [−2,2] should return those values within 1e−4. Reversing the multiplier for the .83 threshold must yield −.83. An ATE threshold of .5 is unreachable. No claim about CI tipping, monotonicity of arbitrary contrasts or confidence calibration. A bad control, unexpected key or missing output prevents clearance.

## Single release after review

Coordinator supplies a clean pushed plans SHA REV. Pin library e42b72ba6b8aea7dde178f4c02ab8eb85654a62e. Check budget, unused prefix and eight-vCPU slot. One private expiring GCP worker, 32 GiB, one hour including setup. Use the locked dev stack, one thread per native library and the existing 3 GiB stop. Run `bash briefs/short.sh tilt-iquit "$REV"` once from the audit directory. Expect 21 records, comprising one fixture, three baseline rows, twelve grid readings, four searches and one end record. Check every flag, both endpoints of each grid, numerical controls, reported status and warnings. Treat exceptions as unresolved until investigated.

Keep the session active with foreground polling every few minutes through cleanup. Verify hashes of private snapshots and inspect the environment, runs/G-iquit/tilt.{jsonl,time,stderr,status} and exit code before retiring the VM and disk. The coordinator commits and pushes each partial or final packet. Reconcile receipts after interruptions and resume only unstarted work. Preserve failures.
