# X315 rev 4 plan repeat

Independent repeat of the remediation diff at dec0ec740595 in
plans 72e0f24b3568. Replan. One major, zero blockers and minors.
This review does not clear the outside hold.

## Moderate bias with heterogeneous residuals

Plan lines 180–217, 355–364 and 508–531. Take unit weights and
two regions with 20/200 and 1,600/3,200 treated. Use raw and bounded
scores .128 and .5. The fine factors are .78125 and 1. The squared
difference .04785 passes the .05583 cutoff. The union factor
(20/.128+3200)/3400 is .98713235. Controls have 180 and 1,600
carriers, so stay separate. Both marginal K (312.77 to 580.14) and
pooled odds K (185.74 to 396.67) stay above floor and concentration
does not switch.

With equal true means, saturated region-by-treatment Q and treated
residual variances 16 and 1, the true conditional variance of the
standardized treated mean is (32000+6400)/3400². For balanced diffuse
residuals ±4 and ±1, write a=1/(.128T), b=2/T for the union.
The assignment SD relative to the correct conditional SD falls from
one to √[(320a²+1600b²)/38400]=.83247. This is conditional algebra,
not measured coverage. Compatible levels can still cause large error
when the vulnerable region carries much of the variance. Add a
moderate-bias heteroskedastic challenge with direct calibration gates
on exposed and full populations. Reassess the method.

## Other changes

The fixed-level variance and risk identities hold under their stated
assumptions. Severe gap protection, the support witness, absolute
coverage and scale gates, laws 23–24, case-control priority, failure
accounting and consolidation answer the original findings. Joint power
still needs verification. No studies or forecasts ran.

## Owner remediation in rev 5

| Finding | Disposition | Plan sections and evidence |
|---|---|---|
| Moderate bias and heterogeneous residuals, major | Adopted | §3 projects inverse multipliers subject to balance, bounded movement and a carrier-specific variance contribution floor. §4 pins the moderate witness, three-level projection and new support crossing. §5 adds laws 25 and 26 with full, exposed and active checks, correct-model and unprotected controls and conditional algebra. |

The .96653 ratio is for the assignment component in the witness.
Total interval calibration remains unverified. Independent repeat and
outside clearance still required.
