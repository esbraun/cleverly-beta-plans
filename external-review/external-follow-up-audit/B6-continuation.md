# External follow-up audit findings

- Auditor: Codex (GPT-6)
- Date: 2026-12-19
- cleverly-tmle commit: e42b72ba6b8aea7dde178f4c02ab8eb85654a62e
- PyPI version checked: 0.2.11 by A, B6 continuation uses source only
- Machine: Windows 11 build 26300, 10 cores and 16 logical CPUs, 31.69 GiB usable RAM, shared. BLAS, OpenMP, MKL and NumExpr threads set to 1, n_jobs=1.
- Time spent: in progress, workstreams run: B6

## Summary

Continuation of [B6](B6.md). Pinned HEAD verified. The same-frame experiment uses a separately randomized program, alongside a continuously varying dose. The target of the mediation analysis is the program's effect. The original continuous-treatment refusal remains B6-001. Checking whether the plot and export distinguish experimental simultaneous inference from supported point estimates.

## Journey reports

### B6 Dose and mediation, continuation

One fixed sample, no Monte Carlo study. See `probes/B6/program_dose.py`. A uniform dose A on [0,5] precedes a separate randomized binary program R. A and R both affect M and Y. R also affects the intermediate Z. With the probabilities in the probe, the population dose response is 0.307 + 0.065 a. Both declared bandwidths reproduce this linear function by the two kernel moment identities in the dose-response reference. Shifting up 0.5 only where A + 0.5 <= 4 moves the mean by 0.065 × 0.5 × 3.5 / 5 = 0.02275. The program's interventional direct effect is 0.1 + 0.1 × 0.4 = 0.14. Its indirect effect is 0.3 × (0.2 + 0.2 × 0.4) = 0.084. These are distinct interventions on the same records. The mediation analysis adjusts for A and W. No binning of the dose.
