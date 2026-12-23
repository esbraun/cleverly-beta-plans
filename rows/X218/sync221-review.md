Merge after fixes. No fixes required for this sync.

0 blockers, 0 majors, 0 minors, 0 nits.

Independent integration review of 8fe45cf8626 against X218 at 4faad1b3ba6 and main at 8777b6397e2. Earlier reviews cover unchanged implementation and study claims.

## Verified, no finding

- Compared both parent diffs from e4a8e5bc0d. Replaying line edits independently with SequenceMatcher reproduced all seven automatic overlaps exactly (three technical reference pages, _support.py, estimators/base.py, estimators/tmle.py and tests/studies/support_cases.py). In the eighth file, _support_rows.py, the only difference from combining the edits was the placement of the T21 constants before STUDIED_TUNERS and adjacent whitespace. The Git remerge diff removes only conflict markers.
- All eight G41 tuner restrictions survive. A population quantile regression passes the tuner check for G41.ltmle and fails for G41.sdr. G41.ltmle_cross_fitted allows that regression for the fold average only. The longitudinal reader checks the declared tuned policy and the fitted tuner separately. Component tuning still uses the whole mixed policy. test_measured_targets.py has the every_tuner negative control.
- For a known in-sample fit the intact 320-bin core admits both listed shifts against natural. At 20 only the capped +0.5 versus natural difference in either direction gets the both-correct Python qualification. A missing key, a mean at 20, a collapsed core or absent diagnostics cannot acquire primary evidence. The learned row checks explicit 40 and stacked fitting. The support fixture still requests 320 and main's additional cases are preserved.
- The stored map records and route are attached after the fitted arms return to declaration order. Replay verifies the maps, order, cached reference, actual folds and fitted route on each draw. The discrete arm label lookup in interventions/base.py and TMLE, plus arm-specific ATT/ATC centring, leave the continuous policy reference path intact.
- Reconstructed density bands still check every retained draw and preserve fresh gaps. The measured-band exception needs an exact nonempty registered target set. Neither density row can use it. test_policy_map_label.py retains the changed-reference, redeclared-map, inconsistent-draw, learned-route and rebuilt-band controls. Main's narrow-band and individual-member controls remain.
- The reference index and point chapter preserve the evidence split. The longitudinal chapter distinguishes requested, surviving and refined counts alongside the tuned-policy scope. No new learner certification, exemption, weaker test floor or change to a study result in the resolution.
- git diff --check 8777b6397e2 8fe45cf8626 passed. Static integration review only. The parent owns runtime and documentation gates. No studies ran.

## Findings

None.
