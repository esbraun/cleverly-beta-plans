## Bug fixes

- `cleverly.inference.results.transform_estimate` now raises `ValueError` for a pooled median or an already transformed estimate. Either operation could give incorrect intervals. Pass the desired transform to `result.contrast()` on the original fit.
