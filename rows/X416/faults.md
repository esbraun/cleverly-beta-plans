# Deterministic BASE controls

Run python plans/rows/X416/faults.py from the workspace root with the indicated library on PYTHONPATH, bytecode disabled and one numerical thread. One attempt each, no RNG. The fixtures isolate readers, not published results.

| Fault | Observed at 30b94302 |
|---|---|
| missing coverage, infinity, zero | tests/studies/evidence/properties.py:942–948,984 gave [1.0], [1.0], [0.0]. In contrast schema.py:153 rejects invalid hits and replication.py:203 checks the full interval quartet. |
| drop, repeat, foreign | tests/studies/mediation_incremental_pilot.py:342 loaded cells [1], [1,2], [1,2,3] without complaint for two expected logs. Real tests/canonical/sharded_run.py:272 rejected gap 2 and doubled 1. It returned no refusal for an extra 3/2 with matching run stamp and a synthetic selector returning no expected paths outside range. A normal selector may itself throw. Wrong key and head together produced two refusals. Mixed totals also have a guard at 278–302. |
| interrupted save | same pilot ignored a torn JSON tail. At replication.py:465 an injected interruption left zero final files. Real process death tested separately. |
| foreign checkpoint | replication.py:390,452 returned old when asked for new using identical fit coordinates in reused scratch. This bypasses the outer driver's directory isolation deliberately. |
| failed fit | replication.py:400,655–676 kept failed position 1 as fitting_failure among three and refused the singleton all-failed call. These are positive controls, not bugs. |

Tests for existing guards must fail on removal of the guard. Do not require a green existing control to fail on BASE.
