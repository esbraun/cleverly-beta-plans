# Independent review of the case-control evidence pages

2026-12-19 · [Library pin e42b72ba6b8aea7dde178f4c02ab8eb85654a62e](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) · Windows 11 Home, 16 logical processors, 31.7 GiB, Python 3.13.7 standard library. I checked the published definitions, implementation, source history, support limits and committed results. No fits, installations, simulation, study reruns or cloud jobs. Both reproductions below use deterministic arithmetic, so no seed applies. Run each with `python -B -` on standard input from the library root.

## D-019 · Case-control summaries still report the original all-pass results

**Retain S3, confirmed, seam, DOCS.** This changes what readers learn about interval validation. Accurate tables and a named limitation on the same route reduce the severity. There is no new evidence here of undercoverage or a wrong fitted estimate.

The [2,000-case study, Result](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/case-control-known-prevalence.md#L137-L150) says “every `interval_calibration` verdict” passed. The [evidence overview, Where the repeated-sampling evidence lives](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/evidence.md#L105-L108) says “pass every primary row and property cell”. [Two-phase and case-control samples, Evidence](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/point-treatment-tmle.md#L834-L838) explicitly counts 52 property passes. The pending rerun named there concerns two-phase TMLE. The same claims occur in `tests/studies/case_control_known_prevalence.py:3–7` and `tests/canonical/case_control_known_prevalence/README.md:3–6`. The [500-case companion, Result](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/case-control-known-prevalence-small.md#L41-L45) and its canonical README at line 6 likewise say all 12 passed.

```python
from csv import DictReader

def read(name, suffix=""):
    with open("tests/canonical/case_control_known_prevalence"+suffix+"/"+name+".csv") as f:
        return list(DictReader(f))

def report(name, rows):
    print(name, len(rows), sum(r["passed"]=="True" for r in rows))
    for k in ("coverage", "se_ratio"):
        x = [float(r[k]) for r in rows]
        print(k, f"{min(x):.4f}", f"{max(x):.4f}")

for suffix in ("","_small"):
    report("primary"+suffix, read("performance-tests",suffix))
p = read("properties")
for role in ("positive","control","diagnostic"):
    x = [r for r in p if r["role"] == role]
    print(role, len(x), sum(r["passed"]=="True" for r in x))
for s in ("design_i_", "design_ii_"):
    report(s,[r for r in p if s in r["cell"] and r["role"]=="positive"])
for i,r in enumerate(p,2):
    if r["passed"]=="False":
        print(i, r["cell"], round(float(r["se_ratio_ci_upper"]),4))
```

| Committed evidence | Passed | Coverage range | SE ratio range |
| --- | --- | --- | --- |
| 2,000 cases, primary, 1,200 replicates per design | 12/12 | 0.9375–0.9642 | 0.9860–1.0444 |
| Design I, positive calibration, 3,600 per design | 8/8 | 0.9422–0.9525 | 0.9935–1.0161 |
| Design II, positive calibration, 3,600 per design | 1/4 | 0.9522–0.9642 | 1.0192–1.0481 |
| 500 cases, primary only, 1,200 per design | 11/12 | 0.9475–0.9867 | 0.9862–1.1523 |

All 40 control verdicts pass, so **49/52** scored properties pass. Eight diagnostics have no gate even though their CSV flag is true. [Properties, lines 38–47](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/case_control_known_prevalence/properties.csv#L38-L47) give SE-ratio upper endpoints 1.0805 (ATE), 1.0710 (treated mean) and 1.0828 (log RR), each above 1.07. The SE-ratio **point estimates** themselves are inside the band. The decision uses the interval per `docs/technical-reference/method-evidence/how-to-read.md:46–47` and the study's lines 229–234. The [500-case log RR](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/case_control_known_prevalence_small/performance-tests.csv#L13) misses the separate 1.20 primary screen with upper endpoint 1.2149. These are existing verdicts. No new Monte Carlo alarm is being applied.

**Attempted refutation.** The original study did pass. Applying the same reductions to the historical blobs (`git show 914d8b4940:tests/canonical/case_control_known_prevalence/properties.csv`, its `performance-tests.csv` sibling, and `git show 0fba614d3e:tests/canonical/case_control_known_prevalence_small/performance-tests.csv`) reproduces the prose ranges exactly, including 1.0026–1.0126 for Design II. An explicitly historical sentence about when rows were added could stand. The tables cite current filenames without dating those figures and the overview still uses present tense. The registered policy is now `reporting` (`manifest.json:26`, declaration lines 333–335). The large study's lines 32, 111, 117, 120 and 188–190, `validation-grid.md:46`, `red-cells.md:1261–1264`, `tests/studies/evidence/support_dispositions.py:1411–1441` and `src/cleverly/_support_rows.py:2900–2904` disclose the exception. The small record licenses nothing (`_support_rows.py:9111–9116`).

A further trap in updating the summary is that “Measured values” gives selected rows with stale extrema labels. In the large study, lines 198–199 and 203, 206 miss the actual extrema. Line 203's 1.0393 ignores the passing Design II untreated mean at 1.0192. In the small study lines 74–76 even put the “lowest” SE ratio above the “highest”. Regenerate verdicts, controls and ranges from all applicable rows, including the companion and the overview. Label any retained historical result with the run it describes. A check against the whole column would catch changes of extremizing row.

## D-020 · The study introduction gives incompatible per-control weights under its cited convention

**Retain S3, confirmed, seam, DOCS.** The discrepancy affects independent reproduction. The package computes the weights for `CaseControl` users and refuses separate `weights=` with this design (`docs/technical-reference/point-treatment-tmle.md:817`). No evidence here establishes a defect in the fitted estimator.

The [study opening, lines 3–9](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/case-control-known-prevalence.md#L3-L9) says “weights each control” and omits the case weight. Write q for prevalence and p for prevalence in matching stratum m. I read [van der Laan (2008), §1.1, pp. 4–5](https://www.degruyterbrill.com/document/doi/10.2202/1557-4679.1114/pdf?licenseType=free#page=6) and [§2, Definition 1, unnumbered display, p. 10](https://www.degruyterbrill.com/document/doi/10.2202/1557-4679.1114/pdf?licenseType=free#page=12) in the full publisher PDF. The case has weight q. The sum over controls in each set is divided by J.

| Design | Printed per control | Per control with case weight q | Implemented control / case |
| --- | --- | --- | --- |
| I, independent | q / ((1−q)J) | (1−q)/J | (1−q)/(qJ) |
| II, matched | q(1−p)/p | q(1−p)/(pJ) | (1−p)/(pJ) |

The [linked reference, lines 746–749 and 765–768](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/point-treatment-tmle.md#L746-L768), the [actual weight calculation](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/two_phase.py#L594-L628) and the [study's fixed-weight comparisons](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/_case_control_known_prevalence_law.py#L240-L247) agree after normalization. The primary uses `CaseControl` (study law lines 270–284), which installs the computed weights before fitting (`two_phase.py:997–998,2091–2095`).

```python
from fractions import Fraction as F
q = F(1,10)
for j in (1,3):
    for c in ((1-q)/j, q/((1-q)*j)):
        print(j, c, c/q, q/(q+j*c))
m,j = F(1,5),2
for c in (q*(1-m)/(m*j), q*(1-m)/m):
    print(j, c, c/q, q/(q+j*c))
```

Each pair prints J, control weight, control/case ratio and weighted case share, first using the reference and then the introduction at the same case weight. With q = 1/10, Design I gives 1/10 versus 9/19 for either registered J. In an illustrative stratum with p = 1/5 and J = 2, Design II gives 1/5 versus 1/9. Its printed control weight is the entire set's control mass on the reference scale.

**Attempted refutation.** A common multiplier cancels from these shares. Since the opening never specifies a case weight, for fixed J one could rescue its numbers by assigning cases q²/(1−q)² in Design I or Jq in Design II. Neither normalization is stated, used in the linked reference or needed by the code. In particular 1/9 at J = 1 is a printed weight, not necessarily a ratio. State both case and per-control weights on the paper's common scale and mention the final mean-one normalization. This check is confined to the formulas, without a claim about other aspects of efficiency or inference.

## Deduplication and follow-up

These are two separate text defects. Group the 500-case and 2,000-case stale results under D-019. X151-F5 owns the recorded conservative intervals. X151-F12 covers user weighting, X172-F2 a placebo permutation, X182-F13/F14 clustered scope, and D-018 the Design I odds-ratio label. EFA-053 concerns another study's summary. I found no duplicate in the earlier deep review, scaling reports, X145–X183 findings or consolidated follow-up. The known-limit and refusal pages do not resolve either contradiction. No separate statistical run or S1/S2 runtime replay is needed for these two S3 documentation findings.

