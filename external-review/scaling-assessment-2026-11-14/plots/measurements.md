# Plot benchmark measurements

Exploratory single runs. Times in seconds; RSS is absolute MiB, not allocation above the fit.
Fresh subprocess, one BLAS thread;180s wall/4096MiB RSS guard. Stage RSS is sampled every5ms, whole-process outer RSS every25ms; kernel ru_maxrss is also in raw JSON.
Construction includes any internal layout/draw-without-rendering. Actual Agg canvas.draw() is timed separately after construction. PNG/SVG saves include their own render/layout; in-memory output bytes retained in raw results. Imports are excluded from the stage table.

| Case | n (or fixture label) | Setup incl fit | Fit only | Summary prep | Construct | Agg draw | PNG save | SVG save | Process peak MiB | PNG KiB | SVG KiB | Status |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
|influence|1,000|0.000|—|0.000|0.034|0.198|0.138|0.101|219.2|48.9|53.3|ok|
|forest|1,000|0.001|—|0.000|0.054|0.102|0.127|0.119|219.5|16.9|33.6|ok|
|overlap|1,000|0.182|0.179|0.000|0.089|0.127|0.158|0.180|229.0|35.9|73.1|ok|
|balance|1,000|0.149|0.146|0.000|0.174|0.066|0.102|0.110|227.4|26.4|47.6|ok|
|calibration|1,000|0.135|0.134|0.000|0.045|0.175|0.222|0.176|227.1|43.7|74.0|ok|
|weights|1,000|0.872|0.254|0.000|0.205|0.149|0.243|0.200|263.2|59.7|71.0|ok|
|curve_longitudinal|1,000|0.767|0.221|0.000|0.081|0.255|0.209|0.182|266.1|42.8|60.9|ok|
|curve_effect|1,000|0.294|0.292|0.000|0.461|0.108|0.132|0.246|258.7|40.7|221.1|ok|
|learners|300|0.430|—|0.000|0.056|0.111|0.123|0.106|229.0|31.0|50.5|ok|
|bootstrap|1,000|0.000|—|0.000|0.042|0.105|0.125|0.114|220.2|48.7|62.0|ok|
|confounding|300|2.139|—|0.000|0.234|0.265|0.353|0.456|311.3|54.2|67.1|ok|
|sensitivity|1,000|0.996|0.253|0.739|0.100|0.409|0.414|0.408|259.5|39.9|70.8|ok|
|targeting|300|0.596|—|0.000|0.091|0.095|0.111|0.135|236.2|40.3|55.6|ok|
|zipper|100|0.717|—|0.000|0.757|0.200|0.308|0.308|228.9|41.4|111.8|ok|
|repeats|1,000|0.188|0.186|0.000|0.025|0.078|0.099|0.095|228.9|32.9|50.4|ok|
|influence|100,000|0.009|—|0.000|0.078|0.098|0.102|0.093|226.7|48.9|53.0|ok|
|overlap|100,000|0.412|0.376|0.000|0.131|0.102|0.131|0.119|258.6|36.1|73.1|ok|
|weights|100,000|12.903|12.256|0.000|0.324|0.158|0.343|0.224|395.3|59.0|72.3|ok|
|balance|100,000|0.402|0.377|0.000|0.184|0.068|0.116|0.104|258.6|25.8|47.0|ok|
|calibration|100,000|0.435|0.399|0.000|0.377|0.148|0.193|0.170|259.2|42.0|70.5|ok|
|curve_effect|100,000|16.265|16.232|0.000|0.776|0.203|0.254|1.700|306.4|37.9|3423.7|ok|
|forest_result|100,000|0.343|0.324|0.000|0.068|0.099|0.100|0.088|259.6|23.3|42.6|ok|
|influence|300,000|0.025|—|0.000|0.130|0.096|0.122|0.093|242.1|49.0|53.6|ok|
|overlap|300,000|0.875|0.786|0.000|0.271|0.101|0.133|0.115|325.8|35.3|73.1|ok|
|weights|300,000|36.629|35.841|0.000|0.302|0.152|0.225|0.205|570.9|61.8|76.0|ok|
|balance|300,000|0.905|0.812|0.000|0.251|0.062|0.142|0.099|326.2|25.8|47.0|ok|
|calibration|300,000|0.832|0.742|0.000|0.999|0.129|0.176|0.203|326.9|41.3|70.5|ok|
|curve_effect|300,000|82.083|82.022|0.000|0.858|0.162|0.193|1.554|383.6|38.5|3423.8|ok|
|forest_result|300,000|0.890|0.799|0.000|0.066|0.063|0.092|0.084|326.5|24.1|43.4|ok|
|influence|1,000,000|0.138|—|0.000|0.357|0.168|0.167|0.153|295.9|48.9|53.1|ok|
|overlap|1,000,000|3.017|2.616|0.000|0.996|0.136|0.189|0.175|562.4|35.3|73.1|ok|
|weights_no_simultaneous|1,000,000|14.912|13.508|0.000|0.649|0.185|0.251|0.351|1095.9|59.8|72.6|ok|
|balance|1,000,000|2.042|1.837|0.000|0.436|0.109|0.120|0.093|562.2|26.0|47.0|ok|
|calibration|1,000,000|2.178|1.915|0.000|3.757|0.149|0.186|0.148|561.6|41.8|70.5|ok|
|curve_effect_no_simultaneous|1,000,000|—|—|0.000|—|—|—|—|686.4|0.0|0.0|timeout|
|forest_result|1,000,000|2.249|2.067|0.000|0.102|0.099|0.099|0.094|561.3|24.2|43.0|ok|
|balance_summary|1,000,000|2.787|1.985|0.476|0.260|0.110|0.157|0.142|562.1|26.0|47.0|ok|
|calibration_report|1,000,000|6.637|2.811|3.572|0.039|0.181|0.241|0.156|561.6|41.8|70.5|ok|
|influence_clustered|1,000,000|0.083|—|0.000|0.095|0.087|0.105|0.086|274.8|49.0|54.6|ok|
|curve_longitudinal_no_simultaneous|1,000,000|13.711|12.542|0.000|0.322|0.142|0.167|0.156|1096.8|45.9|61.8|ok|
|overlap_longitudinal_no_simultaneous|1,000,000|12.198|11.094|0.000|0.412|0.368|0.621|0.392|1096.9|87.4|187.6|ok|
|targeting|300|0.681|—|0.000|0.039|0.097|0.120|0.114|236.4|40.7|55.7|ok|
|curve_effect_ep|1,000,000|4.511|4.381|0.000|0.259|0.151|0.178|1.511|606.1|31.7|3414.3|ok|

## Existing-library AUC candidate

Single observations in one process; order and equivalence fixtures in raw JSON. Not plot timings.

| Distribution | Implementation | Seconds | AUC |
| --- | --- | ---: | ---: |
|continuous_unique|cleverly_python_tie_loop|1.161|0.833680687901|
|continuous_unique|existing_sklearn_roc_auc_score|0.472|0.833680687901|
|rounded_ties|existing_sklearn_roc_auc_score|0.298|0.833680330499|
|rounded_ties|cleverly_python_tie_loop|0.366|0.833680330499|
