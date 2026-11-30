"""Rev 3 check (review 2 M1): readings and power of the confirmation (plan 5.1).

112 gating cells at 3,000 draws each. Per cell the exact one-sided p-value of H0: coverage >= 0.90
is P(Bin(3000, 0.90) <= hits), which is the 99% Clopper-Pearson upper-end test at one-sided level
0.005. A cell reads "fail" when its Holm-adjusted p-value over the 112 cells is at most 0.005,
"adequate" when its 99% lower end is at least 0.90, and "inconclusive" otherwise. Confirmed: at
least one fail. Computed exactly for the smallest p (Holm's first step decides "at least one").
"""
from scipy import stats

N, CELLS, ALPHA = 3_000, 112, 0.005
# Holm's first step: some cell fails iff min p <= ALPHA / CELLS.
k_fail = int(stats.binom.ppf(ALPHA / CELLS, N, 0.90))
while stats.binom.cdf(k_fail, N, 0.90) > ALPHA / CELLS:
    k_fail -= 1
print(f"a cell fails (Holm, first step) at {k_fail} covered draws or fewer of {N} ({k_fail / N:.4f})")
k_unadj = int(stats.binom.ppf(ALPHA, N, 0.90))
while stats.binom.cdf(k_unadj, N, 0.90) > ALPHA:
    k_unadj -= 1
print(f"unadjusted 99% upper end below 0.90 at {k_unadj} or fewer ({k_unadj / N:.4f})")


def p_cell_fails(c):
    return stats.binom.cdf(k_fail, N, c)


for c in (0.925, 0.92, 0.91, 0.90):
    p = p_cell_fails(c)
    print(f"all {CELLS} cells at {c}: P(confirmed) {1 - (1 - p) ** CELLS:.5f}")
for c in (0.89, 0.88, 0.875, 0.87, 0.86, 0.85):
    p = p_cell_fails(c)
    print(f"one cell at {c}, the rest at 0.925: P(confirmed) {p:.3f}; "
          f"the 48 ATE cells at {c}: {1 - (1 - p) ** 48:.3f}; the 12 ATE cells of one configuration and law at {c}: {1 - (1 - p) ** 12:.3f}")
for c in (0.909, 0.92, 0.93):
    lo = sum(stats.binom.pmf(k, N, c) for k in range(N + 1) if stats.beta.ppf(0.005, k, N - k + 1) >= 0.90)
    print(f"a cell at {c}: P(adequate) {lo:.3f}, P(fail) {p_cell_fails(c):.2e}, P(inconclusive) {1 - lo - p_cell_fails(c):.3f}")
