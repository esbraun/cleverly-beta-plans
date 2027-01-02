# X441 — Ready for independent review

**Plan only, S2.** No library change. A new Google confirmation is needed before shipping, budgeted at 23 CPU-hours.

## Rule

For a binary arm risk, keep today's interval calculation and also check each empty prefix at both endpoint risks.
Use the smallest symmetric normal radius for that endpoint's displacement and moved noise, deducting the original noise variance once.
Take the larger allowance per treatment level, preserving the existing slope floor, node deduction and split pooling.

## User impact and evidence

On 3,000 fresh small12 draws, treated-risk coverage rose from 89.33% to **95.57%** (95% Monte Carlo interval 94.77–96.25%).
Among 2,326 empty groups it rose from 87.79% to 95.83%. Misses below truth fell from 304 to 117, with 16 above in both versions.
The truth-aware pilot rescued 2 of 50 fits. The first public example keeps .04146 and moves [.03034,.05642] to [.02815,.06067], covering .0602.
BASE showed experimental and OutcomeTailWarning. The supplied supported label did not reproduce. No label work or new caution.
Median width rose 18.8% on small12, zero in ordinary and 2.1% under moderate overlap (95th percentile increase 23.0%).
Removing the credit outright cost 14.3% at the moderate median. The other six outputs retained their limits across the paired screen.

## Hardest inputs and decisions

A cluster example still missed .0602 with upper .06004. A zero-weight example barely covered at .06030. Three repeats covered at .06117.
On small8 the proposed rule hit 280/300, against 274/300 for a one-SE gate. Confirm this and the grouped law. No finite-sample guarantee.
Keep other targets unchanged. Their small12 coverage was 94.17–95.67%. The remainder remains a product of nuisance errors.
No historical rerun identified. X426 has 26 candidate risk cells, X428 and X433 score attributable outputs only. The screen took 0.53 CPU-hours for the main shards.
Exact changed historical draws require missing fit data. Open branch row folders and joined X385/X413 behavior were unavailable. Check thin_data / poor_overlap against the pre-addition error on integration.
