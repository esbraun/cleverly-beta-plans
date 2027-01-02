# X434 stopped at 2a, question 1

Two rules failed the same check. Keep S3 for the width finding. Leave the current interval and SE in place pending an owner decision. No plan, label change or study launch.

## Rule in three sentences

BASE multiplies the combined SE by t on the identity route. The proposed split prices estimated V at t and the entire net allowance at z. The second trial keeps the move fixed and prices the noise, its cross term and the estimated credit at t before taking the positive part.

## What a user sees

At 325a6ae3d36588dd45c34cb3aa1e6276390457f7, tests/studies/mar_hidden.py:74-191, grouped extrap, fresh draw 11, ey1 is .027519, truth .03, SE .245798, limits [-3.09564, 3.15068]. The half-width divided by SE is 12.7062 (one df). Disabling just X426 gives [-.06452, .11956]. Status sparse_arm_plugin, OutcomeTailWarning and PositivityWarning. These are fit warnings. The first probe records status, not the support label.

Ordinary screen on BASE, 20 people per clinic, independent treatment and response with probabilities .5 and .8, binary covariate prevalence .2, shared clinic risk shift, true treated risk .088. Positive _added and t together occurred in 7/100, 0/100 and 0/100 fits at 12, 24 and 48 clinics. This isolates the addition above variance, excluding any allowance already inside variance. At 12 the median reduction was zero, maximum 9.44%, six above 5% with df above one. These are design-specific widths, not coverage or population frequencies.

At 12, draw 2, estimate .0538215, SE .0427653, df 9.8705, identity limits [-.04164, .14928], few_cluster_estimand_plugin, experimental, OutcomeTailWarning. The split gives [-.03262, .14026]. Thus the issue reaches ordinary fits. Keeping the same SE after a split would give two different intervals by hand and in print. With no change, SE stays sqrt(variance + _added) and the symmetric t calculation stands. X413 meets this at thin_data/few_clusters (mapping.md:10) and the pre-MAR SE (X426/plan.md:164). Preserve both.

## Why the split fails

All code locators below are under src/cleverly/inference at BASE. influence.py:3062-3068 takes the net addition, :3734-3743 forms the SE and :3835-3890 sends it to the limits. delta.py:234-266 selects the quantile. _hidden.py:996-1006 squares grouped residual totals, :1061-1073 forms the raw noise Gram matrix and :1144-1265 takes the largest reach before credit. Apply the pending X426 independent-build-review.md blocker to a linear mean, using :1018-1030 for an empty cut.

A displacement D in risk units needs no quantile. The normal divisor is a conversion of units. For nonempty cuts the opposite-risk bound already depends on alpha and distinct responders (_hidden.py:447-494). Sampling noise at the moved gradient needs the sampling reference, including in 2DtS'. An estimated credit is a subtraction of overlapping variance, with no independent reference distribution. To cancel a component it must match that component's scale and correction. Multiplying a raw credit by t squared does not establish that overlap.

Exact conditional stress law, separate from the fitted screen. Each of k independent equally weighted clinics has a visible binary rate (j+1)/22 with probability proportional to exp(-b j), j=0 through 20. Condition on no responses in a fixed mass D in each clinic, independently of the visible rates. Its prediction is zero and truth one. This is a limiting empty-cut calculation with one active level, no other floors above D, no node addition and all visible variation in follower residuals. It tests the arithmetic, not the frequency of this configuration in fitted regressions.

Write X for the rate times (1-D). Estimate mean(X), target E(X)+D. Cluster contributions are (X_i-mean(X))/k. Thus raw noise squared and credit both equal C=sum(contribution squared), while equal-mass delete-one V=kC/(k-1) by cluster.py:435-455. Use t at max(1,k-2) df by cluster.py:2518-2538. Two is a mathematical stress only, below the three-cluster reporting minimum. No claim that every fitted stamp uses these df.

With S'=S=sqrt(C), subtracting old noise from (D+aS)^2 leaves D^2+2aDS. After credit the extra squared width is B(a)=max(0,D^2+2aDS-a^2 C). Compare post-X426 current scaling t^2(V+B(z)/z^2), split t^2 V+B(z), and repriced t^2 V+B(t). Even the latter falls below (D+t sqrt(V))^2 for D,C positive. When active the gap is 2Dt(sqrt(V)-S)+t^2 C. The credit takes away noise still needed at the endpoint.

The truth-aware check shifts the center by the known D and keeps t sqrt(V). Its symmetric envelope around the original center needs D+t sqrt(V), by taking the farther endpoint. Require the repair to retain that endpoint protection when the bound is attained. Enumerate all multisets with multinomial weights. At b=.1 and D=.15 the 95% coverages are

| k | shifted truth | current scaling | split | repriced | envelope |
|---|---|---|---|---|---|
|2|.92953|1|.89484|.90969|.94887|
|3|.98020|1|.96790|.97026|.98222|
|4|.94770|.99818|.91094|.91874|.95344|
|5|.93483|.98276|.89623|.90451|.94225|
|6|.93337|.97045|.89457|.90253|.94170|

Three hard inputs illustrate the decision.

- Four clinics with numerators 1,2,3,7 at b=.1, D=.15. Error .317214, V .00258125, C .00193593. Current half-width .495033, split .297860, repriced .302061, envelope .368600. Both trials miss the truth.
- Four at b=.1, D=.35. Current coverage 1, split .88146, repriced .93050, envelope .95349.
- Four at b=.2, D=.15. Current 1, split .86094, repriced .89865, envelope .93230. Even the envelope has no universal 95% guarantee.

## Decision and limits

Retain the wide interval now. The owner could separately authorize investigating an envelope for empty cuts using the full corrected moved noise without a second credit. It would reduce the first witness by 25.5% and retain the truth. No general rule for ratios, multiple cuts or folds follows from this example.

Ordinary smoke 15.18 CPU seconds (.00422 hours), enumeration 4.50 (.00125 hours). Registered reruns and new studies zero CPU-hours for no change under docs/development/method-benchmarking.md:680-705. No registered keys used. Stopped before the reader inventory, route attacks and gate census. No lean row files were requested or counted and no claims about affected gates follow. X396 row.md was absent in the pinned sparse checkout. Branch logs were available. No external theorem or inaccessible paper underlies the calculation.
