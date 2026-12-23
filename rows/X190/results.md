# X190 point assessment measurements

On the H1 workload, the first complete assessment still cost more than the fit. In the candidate, the median excess across three warm pairs was 2.313 seconds. Inverse-weight redraws took a median of 3.201 seconds. The preview estimated 400 million binary indicators, matching the two measured 100,000-row streams of 2,000 draws. Each fit trained four models. The first and repeated calls trained none.

The full check stays on by default because it detected the planted propensity error. Deferral cut the warm first call to 0.196 seconds but omitted the entire model check, including that finding. A later full call recovered it. A repeat full read of the ordinary H1 result took 0.0029 seconds. These are observations on one machine and one law. The small differences between complete modes do not establish a general speed change.

The [declaration](declaration.md) fixes the tolerances, process boundaries and controls. The [29 records](evidence/) include the profiled H2 baseline, 14 smoke processes with two iterations each and 14 full processes with four each. All 85 fit iterations completed without an interruption. Each record retains individual measurements. The paired comparisons passed, including the named inverse-weight finding and unchanged unrelated statuses. The fault cell sets treatment probability predictions to 0.2 against fair assignments at 10,000 rows. H1 uses 100,000 rows and 100 features. The table labels no_refits and deferred denote the explicit False settings for include_refits and include_redraws respectively.

Baseline 6a08da3dad963ac066f1ece5abcb7a0e8b53be9c. Candidate 854900158a17539bb84bbca8910a3e4f5932b497. Plans driver e02e4b8d4ab0ba492c9652e57a4c81eb0d9f3c72. Measurements b3a681313d8b5b252b6336e08165f4219c824206.

## Complete calls in seconds

Warm values are medians of three fresh fits after the cold fit. Differences and ratios use matched calls within each iteration. Call means first use, preview alone, or the restored full call after a skip. Repeat means the second same-mode call, including a second partial assessment for deferred. H2 is profiled separately.

| Cell | Revision | Mode | Iteration | Fit | Skip | Call | Call minus fit | Call / fit | Redraw | Remainder | Remainder minus fit | Repeat |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| H1 | base | default | cold | 1.422305 | - | 3.676531 | +2.254226 | 2.585 | 3.220627 | 0.455904 | -0.966402 | 0.002975 |
| H1 | base | default | warm | 1.319567 | - | 3.657548 | +2.336183 | 2.768 | 3.223210 | 0.434338 | -0.880513 | 0.003039 |
| H1 | base | no_refits | cold | 1.438037 | - | 3.701854 | +2.263817 | 2.574 | 3.240905 | 0.460949 | -0.977088 | 0.002526 |
| H1 | base | no_refits | warm | 1.300771 | - | 3.664830 | +2.364103 | 2.818 | 3.233232 | 0.431598 | -0.869128 | 0.002920 |
| H1 | candidate | default | cold | 1.473053 | - | 3.676755 | +2.203703 | 2.496 | 3.216361 | 0.460394 | -1.012659 | 0.002712 |
| H1 | candidate | default | warm | 1.317920 | - | 3.630478 | +2.312558 | 2.755 | 3.201303 | 0.438614 | -0.880630 | 0.002923 |
| H1 | candidate | no_refits | cold | 1.445535 | - | 3.667796 | +2.222261 | 2.537 | 3.211730 | 0.456066 | -0.989469 | 0.002590 |
| H1 | candidate | no_refits | warm | 1.317420 | - | 3.655573 | +2.341819 | 2.778 | 3.220161 | 0.435412 | -0.889155 | 0.002732 |
| H1 | candidate | deferred | cold | 1.444398 | - | 0.210617 | -1.233781 | 0.146 | 0.000000 | 0.210617 | -1.233781 | 0.003209 |
| H1 | candidate | deferred | warm | 1.324729 | - | 0.195571 | -1.130002 | 0.147 | 0.000000 | 0.195571 | -1.130002 | 0.003392 |
| H1 | candidate | preview | cold | 1.476487 | - | 0.149294 | -1.327194 | 0.101 | 0.000000 | 0.149294 | -1.327194 | - |
| H1 | candidate | preview | warm | 1.333997 | - | 0.141054 | -1.193110 | 0.106 | 0.000000 | 0.141054 | -1.193110 | - |
| H1 | candidate | recovery | cold | 1.464693 | 0.212275 | 3.485283 | +2.020590 | 2.380 | 3.233060 | 0.252223 | -1.212470 | 0.002631 |
| H1 | candidate | recovery | warm | 1.351471 | 0.198630 | 3.436179 | +2.084709 | 2.543 | 3.191037 | 0.245058 | -1.106328 | 0.002847 |

| Cell | Revision | Mode | Iteration | Fit | Skip | Call | Call minus fit | Call / fit | Redraw | Remainder | Remainder minus fit | Repeat |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| fault | base | default | cold | 0.202943 | - | 0.298071 | +0.095128 | 1.469 | 0.249659 | 0.048412 | -0.154530 | 0.001415 |
| fault | base | default | warm | 0.078651 | - | 0.268325 | +0.188460 | 3.396 | 0.243566 | 0.025151 | -0.053865 | 0.001441 |
| fault | base | no_refits | cold | 0.203022 | - | 0.302295 | +0.099273 | 1.489 | 0.252892 | 0.049403 | -0.153619 | 0.001408 |
| fault | base | no_refits | warm | 0.077902 | - | 0.269527 | +0.191576 | 3.458 | 0.242343 | 0.024885 | -0.053066 | 0.001423 |
| fault | candidate | default | cold | 0.212420 | - | 0.301305 | +0.088885 | 1.418 | 0.248442 | 0.052863 | -0.159557 | 0.001509 |
| fault | candidate | default | warm | 0.079456 | - | 0.271223 | +0.191767 | 3.414 | 0.246048 | 0.025175 | -0.054218 | 0.001451 |
| fault | candidate | no_refits | cold | 0.209447 | - | 0.302094 | +0.092647 | 1.442 | 0.252138 | 0.049956 | -0.159491 | 0.001419 |
| fault | candidate | no_refits | warm | 0.078554 | - | 0.269402 | +0.191020 | 3.422 | 0.243952 | 0.025450 | -0.052622 | 0.001476 |
| fault | candidate | deferred | cold | 0.226341 | - | 0.029077 | -0.197265 | 0.128 | 0.000000 | 0.029077 | -0.197265 | 0.002119 |
| fault | candidate | deferred | warm | 0.078710 | - | 0.011390 | -0.066615 | 0.146 | 0.000000 | 0.011390 | -0.066615 | 0.001872 |
| fault | candidate | preview | cold | 0.211709 | - | 0.012195 | -0.199513 | 0.058 | 0.000000 | 0.012195 | -0.199513 | - |
| fault | candidate | preview | warm | 0.078754 | - | 0.007683 | -0.071080 | 0.098 | 0.000000 | 0.007683 | -0.071080 | - |
| fault | candidate | recovery | cold | 0.214226 | 0.028621 | 0.276191 | +0.061965 | 1.289 | 0.252507 | 0.023684 | -0.190542 | 0.001595 |
| fault | candidate | recovery | warm | 0.079661 | 0.011363 | 0.262829 | +0.183168 | 3.310 | 0.247897 | 0.015688 | -0.064470 | 0.001504 |

| Cell | Revision | Mode | Iteration | Fit | Skip | Call | Call minus fit | Call / fit | Redraw | Remainder | Remainder minus fit | Repeat |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| H2 | base | profile | profile | 0.272534 | - | 0.444539 | +0.172005 | 1.631 | 0.325087 | 0.119453 | -0.153082 | - |

## Candidate minus baseline in seconds by iteration index

| Cell | Mode | Iteration | Fit | First | Redraw | Remaining | Cached |
| --- | --- | --- | --- | --- | --- | --- | --- |
| H1 | default | cold | +0.050747 | +0.000224 | -0.004266 | +0.004490 | -0.000262 |
| H1 | default | warm | -0.001648 | +0.040923 | +0.050802 | +0.004276 | -0.000024 |
| H1 | no_refits | cold | +0.007498 | -0.034058 | -0.029175 | -0.004883 | +0.000065 |
| H1 | no_refits | warm | +0.006137 | -0.013446 | -0.014626 | +0.001204 | -0.000189 |
| fault | default | cold | +0.009477 | +0.003234 | -0.001217 | +0.004451 | +0.000094 |
| fault | default | warm | +0.000805 | +0.000281 | +0.000495 | +0.000024 | -0.000017 |
| fault | no_refits | cold | +0.006425 | -0.000201 | -0.000754 | +0.000553 | +0.000011 |
| fault | no_refits | warm | +0.001105 | +0.000549 | +0.001253 | +0.000010 | +0.000074 |

## Sampled absolute RSS in MiB and operation counts

Parent and recursive children at boundaries and every 20 ms. Peaks can miss spikes. Warm peaks are medians of individual peaks. Training sizes are rows per fit.

| Cell | Revision | Mode | Iteration | Phase | Start | Peak | Q fits | G fits | Q sizes | G sizes | Member calls | Case-control calls | Balance calls |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| H1 | base | default | cold | fit | 325.2 | 474.1 | 2 | 2 | 50000,50000 | 50000,50000 | 0 | 0 | 0 |
| H1 | base | default | cold | first | 455.4 | 534.2 | 0 | 0 | - | - | 2 | 0 | 0 |
| H1 | base | default | cold | cached | 456.2 | 456.2 | 0 | 0 | - | - | 0 | 0 | 0 |
| H1 | base | default | warm | fit | 475.4 | 590.2 | 2 | 2 | 50000,50000 | 50000,50000 | 0 | 0 | 0 |
| H1 | base | default | warm | first | 555.0 | 631.5 | 0 | 0 | - | - | 2 | 0 | 0 |
| H1 | base | default | warm | cached | 552.4 | 552.4 | 0 | 0 | - | - | 0 | 0 | 0 |
| H1 | base | no_refits | cold | fit | 325.5 | 474.0 | 2 | 2 | 50000,50000 | 50000,50000 | 0 | 0 | 0 |
| H1 | base | no_refits | cold | first | 454.5 | 533.2 | 0 | 0 | - | - | 2 | 0 | 0 |
| H1 | base | no_refits | cold | cached | 455.2 | 455.2 | 0 | 0 | - | - | 0 | 0 | 0 |
| H1 | base | no_refits | warm | fit | 474.4 | 589.1 | 2 | 2 | 50000,50000 | 50000,50000 | 0 | 0 | 0 |
| H1 | base | no_refits | warm | first | 554.0 | 629.0 | 0 | 0 | - | - | 2 | 0 | 0 |
| H1 | base | no_refits | warm | cached | 550.6 | 550.6 | 0 | 0 | - | - | 0 | 0 | 0 |
| H1 | candidate | default | cold | fit | 332.0 | 475.2 | 2 | 2 | 50000,50000 | 50000,50000 | 0 | 0 | 0 |
| H1 | candidate | default | cold | first | 454.1 | 533.6 | 0 | 0 | - | - | 2 | 0 | 0 |
| H1 | candidate | default | cold | cached | 455.5 | 455.5 | 0 | 0 | - | - | 0 | 0 | 0 |
| H1 | candidate | default | warm | fit | 550.9 | 666.1 | 2 | 2 | 50000,50000 | 50000,50000 | 0 | 0 | 0 |
| H1 | candidate | default | warm | first | 645.4 | 724.6 | 0 | 0 | - | - | 2 | 0 | 0 |
| H1 | candidate | default | warm | cached | 646.3 | 646.3 | 0 | 0 | - | - | 0 | 0 | 0 |
| H1 | candidate | no_refits | cold | fit | 334.0 | 475.7 | 2 | 2 | 50000,50000 | 50000,50000 | 0 | 0 | 0 |
| H1 | candidate | no_refits | cold | first | 453.9 | 533.4 | 0 | 0 | - | - | 2 | 0 | 0 |
| H1 | candidate | no_refits | cold | cached | 455.2 | 455.2 | 0 | 0 | - | - | 0 | 0 | 0 |
| H1 | candidate | no_refits | warm | fit | 549.9 | 668.2 | 2 | 2 | 50000,50000 | 50000,50000 | 0 | 0 | 0 |
| H1 | candidate | no_refits | warm | first | 645.2 | 723.6 | 0 | 0 | - | - | 2 | 0 | 0 |
| H1 | candidate | no_refits | warm | cached | 645.3 | 645.3 | 0 | 0 | - | - | 0 | 0 | 0 |
| H1 | candidate | deferred | cold | fit | 333.6 | 476.1 | 2 | 2 | 50000,50000 | 50000,50000 | 0 | 0 | 0 |
| H1 | candidate | deferred | cold | first | 454.9 | 456.9 | 0 | 0 | - | - | 0 | 0 | 0 |
| H1 | candidate | deferred | cold | cached | 456.9 | 456.9 | 0 | 0 | - | - | 0 | 0 | 0 |
| H1 | candidate | deferred | warm | fit | 457.1 | 574.9 | 2 | 2 | 50000,50000 | 50000,50000 | 0 | 0 | 0 |
| H1 | candidate | deferred | warm | first | 551.1 | 551.9 | 0 | 0 | - | - | 0 | 0 | 0 |
| H1 | candidate | deferred | warm | cached | 551.9 | 551.9 | 0 | 0 | - | - | 0 | 0 | 0 |
| H1 | candidate | preview | cold | fit | 331.3 | 476.2 | 2 | 2 | 50000,50000 | 50000,50000 | 0 | 0 | 0 |
| H1 | candidate | preview | cold | preview | 454.3 | 454.3 | 0 | 0 | - | - | 0 | 0 | 0 |
| H1 | candidate | preview | warm | fit | 546.0 | 661.0 | 2 | 2 | 50000,50000 | 50000,50000 | 0 | 0 | 0 |
| H1 | candidate | preview | warm | preview | 637.6 | 637.6 | 0 | 0 | - | - | 0 | 0 | 0 |
| H1 | candidate | recovery | cold | fit | 334.1 | 475.2 | 2 | 2 | 50000,50000 | 50000,50000 | 0 | 0 | 0 |
| H1 | candidate | recovery | cold | skip | 454.2 | 455.7 | 0 | 0 | - | - | 0 | 0 | 0 |
| H1 | candidate | recovery | cold | restored | 455.7 | 540.2 | 0 | 0 | - | - | 2 | 0 | 0 |
| H1 | candidate | recovery | cold | cached | 457.4 | 457.4 | 0 | 0 | - | - | 0 | 0 | 0 |
| H1 | candidate | recovery | warm | fit | 552.4 | 667.2 | 2 | 2 | 50000,50000 | 50000,50000 | 0 | 0 | 0 |
| H1 | candidate | recovery | warm | skip | 645.2 | 646.0 | 0 | 0 | - | - | 0 | 0 | 0 |
| H1 | candidate | recovery | warm | restored | 646.0 | 731.2 | 0 | 0 | - | - | 2 | 0 | 0 |
| H1 | candidate | recovery | warm | cached | 648.5 | 648.5 | 0 | 0 | - | - | 0 | 0 | 0 |
| fault | base | default | cold | fit | 252.8 | 291.6 | 2 | 2 | 5000,5000 | 5000,5000 | 0 | 0 | 0 |
| fault | base | default | cold | first | 291.6 | 377.4 | 0 | 0 | - | - | 2 | 0 | 0 |
| fault | base | default | cold | cached | 326.2 | 326.2 | 0 | 0 | - | - | 0 | 0 | 0 |
| fault | base | default | warm | fit | 334.3 | 334.3 | 2 | 2 | 5000,5000 | 5000,5000 | 0 | 0 | 0 |
| fault | base | default | warm | first | 334.3 | 398.1 | 0 | 0 | - | - | 2 | 0 | 0 |
| fault | base | default | warm | cached | 342.0 | 342.0 | 0 | 0 | - | - | 0 | 0 | 0 |
| fault | base | no_refits | cold | fit | 252.9 | 290.1 | 2 | 2 | 5000,5000 | 5000,5000 | 0 | 0 | 0 |
| fault | base | no_refits | cold | first | 290.1 | 372.3 | 0 | 0 | - | - | 2 | 0 | 0 |
| fault | base | no_refits | cold | cached | 325.2 | 325.2 | 0 | 0 | - | - | 0 | 0 | 0 |
| fault | base | no_refits | warm | fit | 333.2 | 333.2 | 2 | 2 | 5000,5000 | 5000,5000 | 0 | 0 | 0 |
| fault | base | no_refits | warm | first | 333.2 | 398.7 | 0 | 0 | - | - | 2 | 0 | 0 |
| fault | base | no_refits | warm | cached | 340.8 | 340.8 | 0 | 0 | - | - | 0 | 0 | 0 |
| fault | candidate | default | cold | fit | 263.2 | 291.8 | 2 | 2 | 5000,5000 | 5000,5000 | 0 | 0 | 0 |
| fault | candidate | default | cold | first | 291.8 | 372.8 | 0 | 0 | - | - | 2 | 0 | 0 |
| fault | candidate | default | cold | cached | 327.6 | 327.6 | 0 | 0 | - | - | 0 | 0 | 0 |
| fault | candidate | default | warm | fit | 335.7 | 335.7 | 2 | 2 | 5000,5000 | 5000,5000 | 0 | 0 | 0 |
| fault | candidate | default | warm | first | 335.7 | 399.5 | 0 | 0 | - | - | 2 | 0 | 0 |
| fault | candidate | default | warm | cached | 343.4 | 343.4 | 0 | 0 | - | - | 0 | 0 | 0 |
| fault | candidate | no_refits | cold | fit | 263.2 | 289.5 | 2 | 2 | 5000,5000 | 5000,5000 | 0 | 0 | 0 |
| fault | candidate | no_refits | cold | first | 289.5 | 373.9 | 0 | 0 | - | - | 2 | 0 | 0 |
| fault | candidate | no_refits | cold | cached | 324.8 | 324.8 | 0 | 0 | - | - | 0 | 0 | 0 |
| fault | candidate | no_refits | warm | fit | 332.8 | 332.8 | 2 | 2 | 5000,5000 | 5000,5000 | 0 | 0 | 0 |
| fault | candidate | no_refits | warm | first | 332.8 | 400.3 | 0 | 0 | - | - | 2 | 0 | 0 |
| fault | candidate | no_refits | warm | cached | 340.4 | 340.4 | 0 | 0 | - | - | 0 | 0 | 0 |
| fault | candidate | deferred | cold | fit | 262.6 | 291.7 | 2 | 2 | 5000,5000 | 5000,5000 | 0 | 0 | 0 |
| fault | candidate | deferred | cold | first | 291.7 | 294.0 | 0 | 0 | - | - | 0 | 0 | 0 |
| fault | candidate | deferred | cold | cached | 294.0 | 294.0 | 0 | 0 | - | - | 0 | 0 | 0 |
| fault | candidate | deferred | warm | fit | 294.0 | 302.0 | 2 | 2 | 5000,5000 | 5000,5000 | 0 | 0 | 0 |
| fault | candidate | deferred | warm | first | 302.0 | 302.0 | 0 | 0 | - | - | 0 | 0 | 0 |
| fault | candidate | deferred | warm | cached | 302.0 | 302.0 | 0 | 0 | - | - | 0 | 0 | 0 |
| fault | candidate | preview | cold | fit | 263.4 | 294.0 | 2 | 2 | 5000,5000 | 5000,5000 | 0 | 0 | 0 |
| fault | candidate | preview | cold | preview | 294.0 | 296.2 | 0 | 0 | - | - | 0 | 0 | 0 |
| fault | candidate | preview | warm | fit | 303.8 | 311.4 | 2 | 2 | 5000,5000 | 5000,5000 | 0 | 0 | 0 |
| fault | candidate | preview | warm | preview | 311.4 | 311.4 | 0 | 0 | - | - | 0 | 0 | 0 |
| fault | candidate | recovery | cold | fit | 264.7 | 290.5 | 2 | 2 | 5000,5000 | 5000,5000 | 0 | 0 | 0 |
| fault | candidate | recovery | cold | skip | 290.5 | 290.5 | 0 | 0 | - | - | 0 | 0 | 0 |
| fault | candidate | recovery | cold | restored | 290.5 | 364.2 | 0 | 0 | - | - | 2 | 0 | 0 |
| fault | candidate | recovery | cold | cached | 325.4 | 325.4 | 0 | 0 | - | - | 0 | 0 | 0 |
| fault | candidate | recovery | warm | fit | 333.1 | 333.1 | 2 | 2 | 5000,5000 | 5000,5000 | 0 | 0 | 0 |
| fault | candidate | recovery | warm | skip | 333.1 | 333.1 | 0 | 0 | - | - | 0 | 0 | 0 |
| fault | candidate | recovery | warm | restored | 333.1 | 404.5 | 0 | 0 | - | - | 2 | 0 | 0 |
| fault | candidate | recovery | warm | cached | 340.7 | 340.7 | 0 | 0 | - | - | 0 | 0 | 0 |
| H2 | base | profile | profile | fit | 252.8 | 291.3 | 2 | 2 | 5000,5000 | 5000,5000 | 0 | 0 | 0 |
| H2 | base | profile | profile | first | 291.3 | 365.7 | 0 | 0 | - | - | 2 | 0 | 0 |

## Preview and model checks

| Cell | Family | Draws per member | Work rows | Unit | Reading | Upper bound | Reuse |
| --- | --- | --- | --- | --- | --- | --- | --- |
| H1 | 4 | 2000 | 200000 | indicator_draws | 400000000 | 400000000 | cold |
| fault | 3 | 2000 | 20000 | indicator_draws | 40000000 | 40000000 | cold |

| Cell | Revision | Mode | Phase | Validation row | Diagnostics row | Validation passed | Model attention | Model omissions | inverse_weight_finding | Flagged p-values |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| H1 | base | default | cached | completed | completed | True | 0 | 0 | False |  |
| H1 | base | default | first | completed | completed | True | 0 | 0 | False |  |
| H1 | base | no_refits | cached | completed | completed | True | 0 | 0 | False |  |
| H1 | base | no_refits | first | completed | completed | True | 0 | 0 | False |  |
| H1 | candidate | default | cached | completed | completed | True | 0 | 0 | False |  |
| H1 | candidate | default | first | completed | completed | True | 0 | 0 | False |  |
| H1 | candidate | deferred | cached | deferred | deferred | False | 0 | 1 | False |  |
| H1 | candidate | deferred | first | deferred | deferred | False | 0 | 1 | False |  |
| H1 | candidate | no_refits | cached | completed | completed | True | 0 | 0 | False |  |
| H1 | candidate | no_refits | first | completed | completed | True | 0 | 0 | False |  |
| H1 | candidate | recovery | cached | completed | completed | True | 0 | 0 | False |  |
| H1 | candidate | recovery | restored | completed | completed | True | 0 | 0 | False |  |
| H1 | candidate | recovery | skip | deferred | deferred | False | 0 | 1 | False |  |
| H2 | base | profile | first | warning | warning | True | 1 | 0 | True | propensity[0] 0.00049975, propensity[1] 0.0009995 |
| fault | base | default | cached | warning | warning | True | 1 | 0 | True | propensity[0] 0.00049975, propensity[1] 0.00049975 |
| fault | base | default | first | warning | warning | True | 1 | 0 | True | propensity[0] 0.00049975, propensity[1] 0.00049975 |
| fault | base | no_refits | cached | warning | warning | True | 1 | 0 | True | propensity[0] 0.00049975, propensity[1] 0.00049975 |
| fault | base | no_refits | first | warning | warning | True | 1 | 0 | True | propensity[0] 0.00049975, propensity[1] 0.00049975 |
| fault | candidate | default | cached | warning | warning | True | 1 | 0 | True | propensity[0] 0.00049975, propensity[1] 0.00049975 |
| fault | candidate | default | first | warning | warning | True | 1 | 0 | True | propensity[0] 0.00049975, propensity[1] 0.00049975 |
| fault | candidate | deferred | cached | deferred | deferred | False | 0 | 1 | False |  |
| fault | candidate | deferred | first | deferred | deferred | False | 0 | 1 | False |  |
| fault | candidate | no_refits | cached | warning | warning | True | 1 | 0 | True | propensity[0] 0.00049975, propensity[1] 0.00049975 |
| fault | candidate | no_refits | first | warning | warning | True | 1 | 0 | True | propensity[0] 0.00049975, propensity[1] 0.00049975 |
| fault | candidate | recovery | cached | warning | warning | True | 1 | 0 | True | propensity[0] 0.00049975, propensity[1] 0.00049975 |
| fault | candidate | recovery | restored | warning | warning | True | 1 | 0 | True | propensity[0] 0.00049975, propensity[1] 0.00049975 |
| fault | candidate | recovery | skip | deferred | deferred | False | 0 | 1 | False |  |

## H2 cumulative profile in seconds

Cumulative times include nested calls and overlap.

| Function | Calls | Self | Cumulative |
| --- | --- | --- | --- |
| base.py:1710(assess) | 2/1 | 0.000 | 0.439 |
| _assessment_cache.py:389(_cached) | 14/3 | 0.000 | 0.439 |
| assessment.py:6584(validate_result) | 1 | 0.000 | 0.395 |
| assessment.py:6587(compute) | 1 | 0.000 | 0.391 |
| assessment.py:4880(_validation_items) | 1 | 0.000 | 0.377 |
| threading.py:641(wait) | 17 | 0.001 | 0.376 |
| assessment.py:4296(nuisance_models) | 2 | 0.000 | 0.363 |
| assessment.py:4312(compute) | 1 | 0.000 | 0.360 |
| nuisance.py:1121(nuisance_diagnostics) | 1 | 0.000 | 0.360 |
| nuisance.py:1140(_nuisance_diagnostics) | 1 | 0.000 | 0.360 |
| nuisance.py:1392(_with_weight_calibration) | 1 | 0.000 | 0.349 |
| _weight_calibration.py:1970(members) | 1 | 0.000 | 0.348 |
| _weight_calibration.py:2257(assemble) | 1 | 0.000 | 0.348 |
| _weight_calibration.py:2365(<genexpr>) | 3 | 0.000 | 0.343 |
| threading.py:327(wait) | 17 | 0.074 | 0.266 |
| {method 'acquire' of '_thread.lock' objects} | 69 | 0.170 | 0.183 |
| _weight_calibration.py:1507(member) | 4 | 0.000 | 0.160 |
| _assessment_cache.py:426(_detached) | 6 | 0.002 | 0.049 |
| benchmark.py:283(rss) | 17 | 0.000 | 0.048 |
| __init__.py:951(children) | 17 | 0.001 | 0.046 |
| assessment.py:3564(_run_all) | 2 | 0.000 | 0.044 |
| _pslinux.py:1562(ppid_map) | 17 | 0.003 | 0.040 |
| assessment.py:6594(assess_result) | 2/1 | 0.000 | 0.039 |
| _weight_calibration.py:1202(_drawn_statistics) | 6 | 0.023 | 0.035 |
| assessment.py:8332(_dispatch) | 5 | 0.000 | 0.031 |
| assessment.py:3790(_invoke) | 5 | 0.000 | 0.031 |
| assessment.py:3795(compute) | 4 | 0.000 | 0.028 |
| {method 'read' of '_io.BufferedReader' objects} | 2508 | 0.019 | 0.028 |
| _common.py:681(open_binary) | 2537 | 0.001 | 0.025 |
| <frozen importlib._bootstrap>:1358(_find_and_load) | 48 | 0.000 | 0.023 |
| omitted_variable.py:3920(_robustness_values) | 2 | 0.000 | 0.023 |
| <frozen importlib._bootstrap>:1306(_find_and_load_unlocked) | 6 | 0.000 | 0.023 |
