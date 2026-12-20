# Independent review of X162-F1 and adjacent mediation labels

Library pin `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. The fixed-input check in
[`R-mediation.py`](R-mediation.py) uses seed 819 and 2,000 observations per fit. It compares
labels, estimates, standard errors, interval endpoints and influence curves. It makes no
repeated-sampling claim.

## What would refute the finding

The earlier X162-F1 concerns the result methods. Their repair is visible in
`src/cleverly/estimators/mediation.py:514–528,571–607` and the tests at
`tests/unit/test_mediation_result.py:147–175`. The user guide promises an experimental label
for natural risk ratios, derived functions and uncalibrated block ratios
(`docs/user-guide/mediation.md:168–181`). On one natural fit the check compares its reported
`nie_rr` with the ratio of blocks (1,1) and (1,0), through both result methods and both
general functions. A mismatch in operands, inference scale or curves would defeat this
comparison. An identity function on `nie_rr` tests whether an already experimental input
keeps its label. A second design with binary Z checks the three interventional risk ratios
and their reciprocals, an odds ratio, two effect inputs, a mixed pair and a self-ratio.

## Evidence and scope

The study's S law has a binary treatment-affected confounder Z. Sv retains it, S-cont
changes the outcome, and S0 removes Z and its terms. The study chooses the natural engine
when Z is absent (`tests/studies/_mediation_static_law.py:3–19,189–199,945–970`).
`tests/studies/mediation_static.py:517–525` includes ratio cells only for S. The committed
`tests/canonical/mediation_static/properties.csv:11–28,50,56,62` confirms that S0 has
blocks and differences while S has the three calibrated ratios. See also
`docs/technical-reference/evidence.md:654–657`,
`docs/technical-reference/method-evidence/mediation-effects.md:450–454,563` and
`docs/technical-reference/mediation.md:17–20,67–72,380–391`.

The indexed API accepts `InterventionalMediation(scale="ratio")` without Z. Its
identification assumptions differ from natural mediation. In that design the statistical
functional and computation coincide. The check changes only the estimand class on the same
study. `src/cleverly/study.py:6676–6689` records the confounder separately from the class.
The two static fits share `estimators/mediation.py:1135–1154` and the selected nuisance and
targeting paths depend on Z (`estimators/_mediation_nuisance.py:312–346`,
`estimators/_mediation_targeting.py:368–375,520–525,603–615`, under `src/cleverly/`).
Without Z the pseudo-outcome omits the mixture over Z and the influence curve drops its
Z term. Yet `estimators/mediation.py:127–134,1411–1424` classifies the fit by functional
and scale without asking which branch ran. The same omission affects the ratio method
at lines 584–596. A study covering ratios on the no-Z branch would refute this concern.

Both generic functions are exported by `src/cleverly/inference/results.py:79,86`.
`docs/technical-reference/inference.md:435,642` describes the helpers and names
`smooth_contrast`. The two functions are absent from the supported API inventory
(`docs/api/index.md:7–9`, `docs/api/object-index.rst:348–356`). They use
`combine_support` at `inference/results.py:891,1654`. A supported mediation block has
no row id, so `src/cleverly/_support.py:294–311` checks no row and returns the combined
input support. This is a different path from the indexed result methods.
