"""Pilot 8: the loss against d_K / m_K, K = 2 and 3. Usage: pilot8.py OUT REPS"""
import sys; from law import run
C = []
for K in (2, 3):
    for r in (.02, .05, .1, .2):
        n = 2000 * (K - 1); m = n / 2 ** K
        d = round(r * m); C.append(dict(name=f"base-K{K}-r{r}", K=K, n=n, p=max(d, 1)))
        q = max(1, d // (2 * (K - 1))); C.append(dict(name=f"tv-K{K}-r{r}", K=K, n=n, p=max(1, d - q * (K - 1)), q=q))
if __name__ == "__main__": run(C, int(sys.argv[2]), sys.argv[1])
