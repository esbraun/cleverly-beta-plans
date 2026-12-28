# X368 Four refuter calibration studies cannot run on current main

Opened on 2026-12-28 from [X355](https://github.com/esbraun/cleverly-beta-plans/blob/a5053a9bb8f22cd39f1a378d07d744b75e363d2b/rows/X355/studies.md)'s replay of the registered studies. This page is the short plan.

## Finding

`_replicate` in `tests/studies/refuter_calibration_longitudinal_properties.py` and `tests/studies/refuter_calibration_band_properties.py` calls `json.dumps(result.configuration, sort_keys=True)`. Commit `e4d742a3` (X341) added `uncounted_models`, a `frozenset`, to the fit configuration (`src/cleverly/validation/_interpretation.py`). Each trial now raises `TypeError: Object of type frozenset is not JSON serializable`. All nine longitudinal and band placebo cells tried did.

`refuter_calibration_point_properties.py` and `refuter_sampled_properties.py` have the same call. By reading only, they fail too.

Rank S4: only a future rerun is affected. The committed results stand.

## Fix

Write the configuration in one place that these studies share, with a set as a sorted list. The committed rows hold the old text, so the reader that checks for one configuration per cell must not compare old and new text of different runs.

## Acceptance

1. One trial of one cell of each of the four studies runs in the fast tier, or in the study smoke test if the repository has one. The mutation that puts back plain `json.dumps` fails.
2. No committed artifact changes.
