from cleverly.learners.density import hazard_design_bytes, default_density_bins
import inspect
print(inspect.signature(default_density_bins))
for n in (100_000, 1_000_000):
    for p in (100, 500):
        K = default_density_bins(n)
        for k, io in ((K, False), (K, True), (20, False), (10, True)):
            print(n, p, k, 'index' if io else 'onehot', round(hazard_design_bytes(n, k, p, index_only=io)/2**30, 1), 'GiB')
