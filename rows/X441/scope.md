# X441: cover the risk of one arm when nobody in a small high-risk group responds

Found on 2027-01-02 by the [reading of X426's study](https://github.com/esbraun/cleverly-beta-plans/blob/23e2755a48d46bc4c1157c71108b81ca8fac2773/rows/X426/study-reading.md).

**What happens.** In `small12` (2,000 people, 1.2% in a group whose treated risk is .9 against .05 elsewhere, and
2% of whose treated outcomes are seen) the 95% interval of the treated risk covers 14,336 of 16,000 (89.6%). When
nobody in the group responds it covers 88.4% of 12,571. Without X426's allowance it is 80.6%. RR, OR and the
natural ratio cover 94.4% to 94.5%, the difference 95.9%.

**Why.** `_mar_bound` subtracts the residual variance of the arm's followers from every squared reach. At a cut without a
responder the reach `(D + zS')² − z²S²` is already net of the standard error, and its group has no
follower whose residual could be credited. For one arm's risk the credit is nearly the whole variance, so it
is taken off twice.

**What is known.** Dropping the credit at such cuts covers 97.1% for the treated risk on 800 new draws, but widens
fits that cover well today: in the smooth law with moderate overlap (cell 9) the median width goes to 1.16 (risk), 1.22
(difference) and 1.19 (RR).

**Severity.** S2. A supported interval below 92% on one law, already better than before X426.

**The work.** After X426, X428 and X433 merge, compare at least:

- no credit at cuts without a responder, for every output;
- the credit only on the part of the standard error that the group's own followers carry (none when empty), but keeping the reach at the slope floor as now;
- a change for the risk of one arm alone, which is the only output found short.

Report coverage on `small12`, `small8`, `extrap` and the smooth laws, and the width in the smooth laws. The same credit is in the
PAR and PAF rules (`observed_variance`, `_cluster_bound`): check whether they need the same change.

**Out of scope.** Groups that show both outcomes, and wrong response models.
