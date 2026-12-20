# R longitudinal sampling pilot and proposed main design

- Auditor: Codex, R. Excluded pilot on 2026-12-19.
- Library: `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. No wheel check.
- Pilot plans: `9a2998a7e749f1e996e971a58821367f5ae463e3`.
  [Declaration](R-long-sampling.md), [brief](briefs/R-long-sampling-pilot.md)
  and [driver](probes/R/long_sampling.py).
- Evidence: snapshot `b1135aea274`, [raw records](runs/R-long-sampling/pilot.jsonl),
  [GNU time](runs/R-long-sampling/pilot.time) and
  [environment](runs/wave-long-sampling-pilot.txt).
- Machine: GCP, Debian 12 x86_64, 8 vCPU, 31 GiB reported RAM. Python
  3.13.18, cleverly 0.2.11, NumPy 2.5.4, pandas 3.1.1, SciPy 1.18.1,
  scikit-learn 1.9.1. Serial process with one thread per native pool.

## Pilot state

The coordinator confirmed wrapper exit 0 and `finished long-sampling-pilot`,
verified both backups and removed the worker and disk. Probe status 0,
empty stderr. The terminal record reports 176 attempts in 224.878 s.
GNU time gives 230.14 s wall and 1,061,544 KiB peak RSS. No pilot
observation contributes to statistical performance or a later study.

The [read-only verifier](probes/R/long_sampling_check.py) runs via
`one long-pilot-check runs/R-long-sampling/check 180 probes/R/long_sampling_check.py`.
It imports neither the library nor the pilot. It checks the environment
and full ordered manifest, truth records, controls, status selection,
warning counts, support explanations, timing and memory. The public
interval accessor checks and the match between requested and realized K
are assertions in the original pilot. The deposit contains only the
realized K and a single diagnostic triple per returned target, so those
assertions cannot be independently replayed from the deposit. The verifier
can check realized counts, control assignments, paired identities, flag
inputs and the recorded state. No pilot distribution test.

**Pending verifier output.** Reconcile its exit code and every issue before
review. No main run or confirmation released by this note.

## X164-F5

The historical target is a five-decision repeated outcome. Treatment
arity is indexed by node in `src/cleverly/_support.py:2573–2578,2620`.
G27 and G38 in `src/cleverly/_support_rows.py:5838–5843,6102–6124`
require three binary decisions. The separate cumulative-bound-rate study
declares no support row (`_support_rows.py:9123–9127`). A five-decision
result can therefore return a public interval and still miss support.
Inspect the actual reason and inference status independently. The support
mismatch by itself would protect against the original claim of a
supported interval. It would not demonstrate repaired calibration.

The pilot truth record gives the never, always and contrast targets
0.5611915528, 0.7534770399 and 0.1922854872. Deleting the outcome lag
moves never to 0.4422038787. The monitored close variant supplies the
same resolved bound numerically at n=8,000. Any issuance change under
this variant must be explained by the auto-only sparse influence check
or a level that passes its status to the contrast. A difference in
issuance alone is consistent with the declared rule.

## X165-F10

For the original c=6.4 law the two quadratures give a per-row rare-cell
probability of about .000514150583. From the binomial law,
P(K≥6)=.000682492276. This is an upper bound on issuance if the floor
works. It is not an observed acceptance rate. In the eligible stratum
P(K=6 | K≥6)=.8563893691. The eight pilot draws cannot validate the
conditional distribution. Reserve the exact K=6 frequency check and
its stuck-at-six mutation for all 4,000 independent main tail attempts,
before filtering on learner success, issuance, label or warning. Use the
predeclared two-sided binomial test at .001. Any failure holds inference.

The four fixed targets are 2, .7, .5 and 3.2. Inspect the node-two
DataError at missing level and again below five effective rows. The K=5
message rounds to “about 5.0” while uv/(u+v) is strictly below five.
The K=6 comparison exercises the other side. G42.two_nodes at
`src/cleverly/_support_rows.py:6907–6914` includes the five-fold route.
[R-101](R-continuation.md) remains a distinct deterministic recoding result.

## Main design for review only

Preserve the original declaration's seeds, study laws, exact interval
tests, alarms, confirmation policy and failure handling. The initial
sampling release is contingent on the pilot audit and an independent
review of the final runnable brief. No pilot IDs may reappear.

1. Give priority to the 200 original r04b attempts, then the independent
   4,000 tail, 4,000 milder and 2,000 dense SNMM attempts. Preserve the
   historical stream for fidelity and separate ordinary from conditional
   samples. Require the K gate for every accepted tail estimate and no
   observed counterexample below six in the ordinary streams. Give the
   product P(K≥6) × P(issued | K≥6) only when the implication holds.
   Report each refusal and withheld interval in the flow. Never redraw.
2. Retain the historical q05 800-seed comparison under the old, current
   and small bounds, with both estimators and both folds. Keep its first
   400 five-fold LTMLE observations solely for fidelity. Any five-node
   comparison under an experimental label measures the diagnostic or
   public experimental behavior only. Review the case for each prospective
   X164 row after reconciling the support mix. A three-decision change
   would require a new declaration, truth calculation and study review.
3. Require **at least 500 supported issued intervals per alarm**, within
   one method, law, sample size, arm, fold setting, target and stage.
   Apply the 500 minimum separately to every descriptive coverage rate,
   including plug-in diagnostics, warning strata and paired common subsets.
   Below that threshold report the denominator and missing count only.
   Never promote a diagnostic or experimental interval into a supported
   denominator. No clearance claim below 1,600 supported issued intervals.
   Retain the .0002 one-sided lower-tail rule and independent 4R near-line
   policy. No redistribution of multiplicity budget from ineligible rows.
4. Use the verifier's slowest-attempt projections with 50% reserve as
   worker compute only. Before dispatch, measure concurrent throughput,
   setup, supervisor footprint and transfer costs. Maximum seven workers
   per VM with ≥3 GiB free. Freeze ranges fitting the 45-minute plan and
   55-minute cap. Push verified partials every five minutes and at every
   block end. Preserve completed and failed IDs on restart. Reserve the
   fourfold confirmation budget before releasing an affected cell. The
   runner must keep the session active by foreground sleep-and-check
   polling every few minutes until cleanup.
