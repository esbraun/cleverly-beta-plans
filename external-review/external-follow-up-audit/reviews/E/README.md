# E finding review

Pin `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. Windows 11 build 26300, 16 logical processors, 31.7 GiB, Python 3.13.18, NumPy 2.5.5, pandas 3.1.2, scikit-learn 1.10.0. The local editable package is cleverly 0.2.11. From the plans root I used an unchanged copy of [the probe](../../probes/E/stress.py) in this directory to preserve the original outputs.

```powershell
$env:OMP_NUM_THREADS = $env:OPENBLAS_NUM_THREADS = $env:MKL_NUM_THREADS = "1"
../efa-env/Scripts/python.exe -B external-review/external-follow-up-audit/reviews/E/stress.py main 0 1 10
```

The [E-1](../../briefs/E-1.md) and [E-2](../../briefs/E-2.md) rules use 500 draws per cell with seed components 20261219, cell id and draw index. At nominal .95 the coverage MCSE is .00975. The lower-tail exact binomial alarm is p < .001 with one repeat for p in [.0001, .01]. Same-seed reruns check reproducibility and add no independent precision.

## E-001

The population ATE is +.25. Both shocks have conditional expectation zero because E[exp(3Z−4.5)] = 1 and 1000 × .001 = 1. Their moments are finite. Treatment is randomized at .5, and the declared learners include both true conditional means. X151-F5 and X151-F18 concern concentrated arm weights, and X150-F5 and X151-F1 concern dominant clusters. These cells have neither feature.

I checked the support, inference and evidence locations in [E.md](../../E.md) against the pin. The quickstart discloses a gap for unbounded outcomes. The asymmetric Wald limitations discuss a skewed subgroup mean and the canonical continuous law was bounded. None of those checks measures the population ATE under these costs. The sparse-influence warning in the user guide under longitudinal inference does not protect this point-treatment path.

The comparator matches byte for byte at 478/500 covered (.956, MCSE .00917). Halving the distances from each endpoint to the estimate leaves 337 covered, triggering the alarm. Review of both shock cells is in progress.
