**Not clear.** The truth bound is preserved or tightened everywhere, but the opposite-direction checks are weakened at eight sites. All still pass.

**(a)** Of 53 targets, 36 retain MAIN’s unit and 17 have a smaller one. Below, M = MAIN reported SE, H = HEAD1 reported SE, S = HEAD1 `sampling_error`. SEs and reductions are in **millionths**. The last column gives the naive and maximum mutation departures in S units, respectively, at affected sites (floor 3). Their only deliberate mutation is `delta`. The closest is `arm.repeats`’ naive answer, 3.814 versus 3.735 on MAIN. At the natural-course sites `ey_obs` wins the mutation maximum throughout, so the smaller `par` and `paf` units do not determine the observed pass.

| Site | Target | M | H | S | S/M | H/S | M−S | Naive / delta |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| arm.linear_fluctuation | ate | 14476.49 | 30719.38 | 14476.49 | 1 | 2.122 | 0 | |
| | ey[1] | 11368.20 | 19786.90 | 11368.20 | 1 | 1.741 | 0 | |
| arm.one_step | ate | 13596.15 | 20787.87 | 13596.15 | 1 | 1.529 | 0 | |
| | ey[1] | 10539.22 | 14585.05 | 10539.22 | 1 | 1.384 | 0 | |
| arm.weighted_fluctuation | ate | 16045.93 | 23415.63 | 16045.93 | 1 | 1.459 | 0 | |
| | ey[1] | 12167.37 | 20827.33 | 12167.37 | 1 | 1.712 | 0 | |
| arm.fold_evaluated | ate | 13596.11 | 20788.08 | 13596.11 | 1 | 1.529 | 0 | |
| | ey[1] | 10539.95 | 14586.09 | 10539.95 | 1 | 1.384 | 0 | |
| arm.att_atc | att | 19997.26 | 19997.26 | 19997.26 | 1 | 1 | 0 | |
| | atc | 6573.06 | 6573.06 | 6573.06 | 1 | 1 | 0 | |
| arm.split_plan | ate | 13596.15 | 20787.87 | 13596.15 | 1 | 1.529 | 0 | |
| | ey[1] | 10539.22 | 14585.05 | 10539.22 | 1 | 1.384 | 0 | |
| **arm.repeats** | ate | 13638.02 | 20699.25 | 13358.69 | .97952 | 1.549 | 279.33 | 3.814 / 12.272 |
| | ey[1] | 10561.88 | 14523.20 | 10454.35 | .98982 | 1.389 | 107.53 | |
| arm.weights | w_ate | 14275.85 | 14275.85 | 14275.85 | 1 | 1 | 0 | |
| | w_ey[1] | 12419.90 | 12419.90 | 12419.90 | 1 | 1 | 0 | |
| arm.clusters | ey[1] | 11327.11 | 11897.60 | 11327.11 | 1 | 1.050 | 0 | |
| | ate | 14463.18 | 15893.95 | 14463.18 | 1 | 1.099 | 0 | |
| arm.strata | ate | 13526.96 | 20332.70 | 13526.96 | 1 | 1.503 | 0 | |
| | ey[1] | 9729.99 | 14204.02 | 9729.99 | 1 | 1.460 | 0 | |
| | ate[S=1.0] | 21565.54 | 36877.62 | 21565.54 | 1 | 1.710 | 0 | |
| arm.bootstrap | ate | 13596.15 | 20787.87 | 13596.15 | 1 | 1.529 | 0 | |
| | ey[1] | 10539.22 | 14585.05 | 10539.22 | 1 | 1.384 | 0 | |
| **nc.repeats** | ey_obs | 6444.87 | 6444.87 | 6439.92 | .99923 | 1.001 | 4.95 | 18.573 / 13.405 |
| | par | 11404.77 | 14446.81 | 7187.72 | .63024 | 2.010 | 4217.05 | |
| | paf | 18528.24 | 23837.21 | 11926.24 | .64368 | 1.999 | 6602.00 | |
| **nc.split_plan** | ey_obs | 6447.94 | 6447.94 | 6447.94 | 1 | 1 | 0 | 18.549 / 13.392 |
| | par | 11717.11 | 14497.51 | 7431.71 | .63426 | 1.951 | 4285.40 | |
| | paf | 18968.69 | 23962.77 | 12328.68 | .64995 | 1.944 | 6640.00 | |
| **nc.linear_fluctuation** | ey_obs | 8881.57 | 8881.57 | 8881.57 | 1 | 1 | 0 | 13.467 / 9.723 |
| | par | 11850.13 | 26263.37 | 10033.98 | .84674 | 2.617 | 1816.14 | |
| | paf | 36970.11 | 43260.19 | 16104.36 | .43560 | 2.686 | 20865.76 | |
| **nc.one_step** | ey_obs | 6447.94 | 6447.94 | 6447.94 | 1 | 1 | 0 | 18.549 / 13.392 |
| | par | 11717.11 | 14497.51 | 7431.71 | .63426 | 1.951 | 4285.40 | |
| | paf | 18968.69 | 23962.77 | 12328.68 | .64995 | 1.944 | 6640.00 | |
| **nc.weighted_fluctuation** | ey_obs | 8118.73 | 8118.73 | 8118.73 | 1 | 1 | 0 | 14.732 / 10.636 |
| | par | 11811.91 | 13429.79 | 10208.21 | .86423 | 1.316 | 1603.71 | |
| | paf | 27225.84 | 27396.47 | 16824.14 | .61795 | 1.628 | 10401.70 | |
| **nc.bootstrap_crossfit** | ey_obs | 6447.94 | 6447.94 | 6447.94 | 1 | 1 | 0 | 18.549 / 13.392 |
| | par | 11717.11 | 14497.51 | 7431.71 | .63426 | 1.951 | 4285.40 | |
| | paf | 18968.69 | 23962.77 | 12328.68 | .64995 | 1.944 | 6640.00 | |
| **nc.bootstrap_in_sample** | ey_obs | 6438.39 | 6438.39 | 6438.39 | 1 | 1 | 0 | 18.577 / 13.412 |
| | par | 11241.81 | 14296.38 | 7429.24 | .66086 | 1.924 | 3812.57 | |
| | paf | 18321.30 | 23635.53 | 12329.54 | .67296 | 1.917 | 5991.76 | |
| nc.weights | w_ey_obs | 6458.43 | 6458.43 | 6458.43 | 1 | 1 | 0 | |
| | w_par | 5788.51 | 6080.64 | 5788.51 | 1 | 1.050 | 0 | |
| | w_paf | 10927.62 | 11432.36 | 10927.62 | 1 | 1.046 | 0 | |
| nc.clusters | ey_obs | 7867.98 | 7867.98 | 7867.98 | 1 | 1 | 0 | |
| | par | 8140.32 | 10774.33 | 8140.32 | 1 | 1.324 | 0 | |
| | paf | 13722.23 | 18266.73 | 13722.23 | 1 | 1.331 | 0 | |
| nc.continuous_outcome | ey_obs | 3597.40 | 3597.40 | 3597.40 | 1 | 1 | 0 | |
| | par | 4265.73 | 4265.73 | 4265.73 | 1 | 1 | 0 | |
| drtmle.weights | w_ate | 12354.58 | 12354.58 | 12354.58 | 1 | 1 | 0 | |

**(b)** Keep the between-split component if the intent is to remove only the hidden-outcome allowance. HEAD1 already retains the uninflated aggregate variance in `_split_base`. Using it increases S by 0.000279331 and 0.000107530 for `arm.repeats`, and 0.000004952, 0.000298743 and 0.000497110 for `nc.repeats`, in table order. The corrected SEs are 0.0136380243, 0.0105618799, 0.0064448747, 0.0074864663 and 0.0124233548. MAIN already included a hidden-outcome allowance for those `par` and `paf` estimates, explaining the remaining difference. Replace the helper and, to preserve the mutation floors on the remaining seven affected sites, amend `se_of` as follows.

```python
def sampling_error(result: Any, name: str) -> float:
    estimate = read(result.estimates, name)
    variance = estimate._split_base
    return float(np.sqrt(estimate.variance if variance is None else variance))
```

```python
se_of = {name: sampling_error(result, name) for name in site.targets}
if site.targets == ("ey_obs", "par", "paf") and not site.cluster:
    for name in ("par", "paf"):
        se_of[name] = read(result.estimates, name).std_error
```

**(c)** No explicit label, status or availability assertion was redirected. The old arithmetic did implicitly require a usable reported SE, so restore that safeguard below. All 53 variances were present, finite and positive. On scratch copies with the hidden additions zeroed, `sqrt(variance) == std_error` exactly for every target and every repeated split, including `paf`, weighted and clustered estimates, with their finite-sample factors intact. No separate risk-ratio target occurs here. The cluster check still measures the sampling variance correctly (iid/cluster ratios 0.908106 and 0.855981, both below 0.95). Add immediately after `estimate = read(result.estimates, name)` in the witness loop.

```python
assert estimate.std_error is not None
assert np.isfinite(estimate.std_error) and estimate.std_error > 0
```