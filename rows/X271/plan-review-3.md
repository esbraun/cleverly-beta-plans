implement

X271 rev 3 at plans 86bc025de50cd8624eda9ba9832f54e913a07e4e against library bdeda5662418857d758475b5b8d540aefb53ce54. Blockers 0, majors 0, minors 0, nits 0.

| Claim | Verdict |
| --- | --- |
| Rev 2 finding 1, §1 evidence | Resolved. tests/studies/clustered_in_sample_properties.py:185–205,274–319 scores plugin limits in the positive normal_reference record. The iid control drops clustering and the diagnostic substitutes a J−2 critical value. Neither qualifies. The positive line numbers and size offsets match tests/canonical/clustered_in_sample_tmle/properties.csv:83–136. |
| §1 gates and restrictions | No finding. The study declaration at lines 24–46 gates coverage floor and bias throughout and adds the calibration band only at J=100. The plan preserves the descriptive readings and design and propensity restrictions in src/cleverly/_support_rows.py:527–557. |
| §4 regression | No finding. The study checks the raw reference with the curve and both masks at lines 289–298. The final clustered reference additionally applies the available leverage cap in src/cleverly/inference/influence.py:2148–2149,2189–2201. Nonzero SE and distinct endpoints discriminate the diagnostic substitution. Isolating each role separately checks that only the positive can license the registered procedure. |

No findings. Static repeat review limited to the T12 remediation. No tests or studies run.

Inventory check from library root

~~~powershell
$rows = Import-Csv tests/canonical/clustered_in_sample_tmle/properties.csv
$rows[81..134] | Group-Object role | Select-Object Name,Count
foreach ($i in 83..136) {
    if ($rows[$i-2].role -eq 'positive') { "$i $($rows[$i-2].cell)" }
}
~~~

Result summarized across log_or and log_rr and all three designs. Each role occurs 18 times. All positives use normal_reference. J=100 positives occur at lines 84, 93, 102, 111, 120 and 129, followed in each group by J=40 and J=60 at offsets 3 and 6.
