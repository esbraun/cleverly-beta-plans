# Summary contract

In longitudinal/estimator.py:7155,7221 keep the binding prefix's regimen, visit, positive-weight distinct site count R, count of sites matching just its fixed visits while observed B, and unrounded effective K. Save scalar facts per estimate and split in _Reported and LongitudinalRepeat (:6106,12831). No arrays or label changes. Only where the new arms lower design K and the old reader would drop them. Choose the lowest arm count under the actual joint test, first contributing plan then earliest visit on ties. For repeats choose minimum K, earliest tied split. Never infer an arm count from df or the horizon outcome count.

From longitudinal/_summary.py:1396 pass a name-to-reason map to _summary/_estimates.py:561 for short and full output. At :726 group by status and reason, replacing the generic reason and count for these names only when the final status is no_cluster_variance_plugin and design K≥3>K. Leave diagnostic labelling intact.

“Plan {plan}, through visit {t}. People in {B} clusters followed the fixed treatment while still observed. {R} clusters contributed after the policy was applied. Their weights give {K} effective clusters. Fewer than three effective clusters carry this information, so no confidence interval is available. Report the estimate alone or collect data from more independent clusters that follow the plan.”

BASE has no separate caution. Keep existing status text. When X413's thin_data / few_clusters fires on a shown interval, use its single reason slot. For a reduced final reference use

“Plan {plan}, through visit {t}. People in {B} clusters followed the fixed treatment while still observed. {R} clusters contributed after the policy was applied. Their weights give {K} effective clusters. The interval uses {df} degrees of freedom and is wider because so few clusters carry the information. It can still miss too often. Collect data from more independent clusters that follow the plan.”

Use the final reported df. If a tighter cap already applied, replace the widening sentence with “The interval uses {df} degrees of freedom.” Use singular for one cluster or degree, prefix “Split {s}. ” for repeats and the estimate name once. Round K and df to two decimals, strip trailing zeros, show “just under 3” if a sub-three K rounds to 3. Test B=R=4,K=2.29, B=R=8,K=8,df=6 and B=8,R=5,K=5,df=3. With censoring before visit 2, B=R=6 at visit 2. No new threshold.
