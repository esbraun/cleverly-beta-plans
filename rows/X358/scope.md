# X358: count the bootstrap's replicate records in the memory checks of working-model and blip fits

Found by reading during the review of cleverly-tmle PR 1339, which closed X298. Outside that row, so not fixed there.

**The concern.** X336 made a full-refit bootstrap keep a record for each replicate. The check that PR 1339 added for projections counts these records. The memory checks of longitudinal working models (`LTMLE(msm=)`) and of blip fits do not, nor perhaps does that of point working models. A fit with many replicates may then use more memory than the check forecasts, and stop late in place of being refused at the start.

**Not measured.** No fit has been seen to pass a check and then exceed its forecast for this reason. The first step is to measure it: one fit on each route with many replicates and few rows, its peak against its forecast.

**The work.** If a forecast is short by more than its margin, add the records to it, as the projection check does. If not, close the row with the measured numbers. No estimate, interval or label changes.
