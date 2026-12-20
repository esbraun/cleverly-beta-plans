# X158 · Truth and probability planning for a bounded covariate

**Hold for review and separate release.** This assignment performs deterministic numerical integration and binomial probability calculations only. No observations, simulations, fits, study regeneration, pilot reads, coverage reads or launches of later phases. The [prospective design](../R-dose-support.md) and [standalone program](../probes/R/dose_support_plan.py) belong to a new experiment. The authors had seen the old unbounded alarm results when they chose these questions.

## Proposed command

Library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. The coordinator supplies REV, a full immutable plans SHA including this brief, the design, script and dispatcher. Use the existing audit worker and locked dev environment with Python 3.13, no additional checkout paths or libraries. From the clean pinned plans audit directory the only proposed command is

~~~bash
bash briefs/short.sh dose-support-plan "$REV"
~~~

The dispatcher uses `one dose-support-plan runs/R-dose/support-plan 300 -I probes/R/dose_support_plan.py "$2"`. Ensure `runs/R-dose/` exists, with no previous files under the new prefix. Keep the prior pilot and all other artifacts untouched. The program runs in isolated mode, imports NumPy and SciPy, checks the plans revision, four file blobs and six single-thread settings, and emits JSON lines to stdout. The wrapper verifies the library pin and creates the environment record. No extra PYTHONPATH, estimator imports in the program, test modules, archived law, historical outputs or random draws are needed.

Use one clean worker with the existing 3 GiB free-memory stop and five-minute program cap. Provision separately for setup, upload and teardown. Keep the session active in the foreground through completion, monitoring and checking every few minutes. Preserve and push the wrapper's environment and program checkpoints through the coordinator, including partials on interruption. Reconcile partial records and snapshots before recovery. No overwrite, changed settings or retries to change results. Verify upload and worker and disk cleanup. No other stage is authorized by this brief.

## Checks fixed before execution

Integrate the normalized truncated-Gaussian outcome regression at orders 80 and 160. In the first calculation use Gauss–Legendre nodes in x and z, analytic moments of .75(1−z²) on [−1,.5/h], and its local-linear equivalent kernel. Independently form the two weighted normal equations in dose units using a second quadrature implementation, Gaussian normalization by CDF differences and explicit Bernoulli mixing. For each bandwidth require positive determinants, W mass and equivalent kernel mass within 10⁻¹² of one, equivalent first moment within 10⁻¹² of zero and agreement across all four targets within 10⁻¹⁰. The local-constant mutation must have absolute first moment above 10⁻⁴. Replacing the upper limit by 1 must change the target by more than 10⁻⁶ against the corresponding direct intercept. Require φ(4.6) > 10⁻⁵. Record both full-precision order-160 equivalent-kernel targets and independently verify them before freezing their actual numeric values and the deposit SHA in a separate pilot brief. An alarm or pilot must never use a stale unbounded truth.

For a single pair let ρ be the probability that an attempt yields a supported issued interval and p its conditional coverage. Given iid attempts with those probabilities, M ∼ Bin(T,ρ) and H | M=m ∼ Bin(m,p). Use all eligible denominators m = 500,…,48,000. With U the two-sided exact 99% upper bound, direct means U < .948. Near means .948 ≤ U ≤ .952 and 20H < 19m. This calculation assumes every required control works. It measures neither control power nor a familywise error rate.

Compute the two last eligible hit counts using binomial inversion at .005, checking both adjacent beta quantiles for the strict and inclusive boundaries. Cap the near region at floor((19m−1)/20). Reconcile the fixed anchors in [the earlier exact planning table](../R-dose-pilot-results.md#exact-planning-checks) at m = 500, 3000, 4000, 12000 and 16000. Evaluate conditional direct, near and quiet probabilities by CDF and survival function. Mix each over all m ≥ 500, keeping shortfall S_T = P(M < 500) separate. Its contribution to both direct and near is zero. T is 12,000 or 48,000 independently. For each ρ ∈ {.4,.5,.6,.8} and p ∈ {.925,.93,.935,.94,.95}, preserve the three disjoint outcomes

- Alarm with probability D_R + N_R D_4R.
- Unresolved with probability S_R + N_R S_4R + N_R N_4R. The last term is a second near result.
- No alarm with probability Q_R + N_R Q_4R, where Q_T is the eligible quiet probability.

Report both stages' shortfalls, triggered shortfall, second-near residual and normalization errors. At p=.95 the alarm probability is a nominal false alarm. For the other p values it is detection power. Require at least .90 final power at p=.935 and ρ=.5. The unknown actual ρ and p can differ from these scenarios. No Monte Carlo standard errors apply to deterministic probabilities.

No denominator indices are truncated. The program separately checks shortfalls by log-summing the lower 500 masses, preserving natural log probabilities where the CDF rounds to zero. For any m ≥ 500 whose PMF rounds to zero it upper-bounds their total numerically by their count times their largest log-PMF converted back to probability, requiring that bound below 10⁻¹⁰⁰ at each stage. The combined lost eligibility weight in a two-stage probability is at most the sum of the two lost weights. These are numerical tail checks, separate from ordinary floating-point error. Require each probability partition and weight sum within 10⁻¹⁰ of one.

## Required handoff

Verify `runs/wave-dose-support-plan.txt` against REV, library pin and package versions. Check `runs/R-dose/support-plan.{status,stderr,time,jsonl}` for status zero, empty stderr, timer exit zero and 37 finite JSON records in order. Require one start, two truths (.8 then 1.2), five cutoff illustrations, eight eligibility records, all 20 distinct scenarios and one terminal `complete` with `passed=true`, `fits=0`, `draws=0`. Null fields denote inapplicable quantities. Any error, missing row or bound failure holds further use. The lead reviews the artifacts before scheduling any new work. This packet does not authorize a pilot or test the future sampling, fitting, support or warning code.
