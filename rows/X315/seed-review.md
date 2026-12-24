# X315 pilot allocation reviews

Independent reviews of the amendment at 138f8bfdafff and library
c7f6f61e36b..823ce50cbd3. Static. No streams opened.

## Design and plan

Implement. Queue for sizing only after implementation clearance. No
blockers or should-fixes. The protected set preserves first available
claimants in law and draw order. The F + 7,200 exclusion bound holds.
Expect 3,618 distinct fit integers and 7,290 checked keys and states
including smoke and target keys. Report actual assignments on the VM.

All nine laws retain 400 draws, 6,500 planned fits, pairing and controls.
At nominal coverage the single gate admits 18 misses and passes with
probability .377067. With .30 activation, P(m≥100)=.988378 and joint
≥.953511. At loss rate .002, zero losses in 120 has probability .786439.
M1 z scores 11.1/10.6 and derived 36.80/37.68 remain model-dependent.
No pilot certification. Zero stops at 400 give a 99% upper rate .011447.
Justify the much lower conditional rate separately before acceptance.

Both smoke digests match archived headers. The repeated 3,709.67 core
second estimate, ideal 464 seconds on eight workers, 629.5 MB and two
VM hours remain reasonable.

## Implementation

Needs another review. Two majors and no blockers. Verified allocation
order, protected originals, S pair keys, CMC point reductions, pilot
smoke verification and checkpoint matching.

- M1. seeds.py:102–109 omits CMC LTMLE latent and outcome generator
  states used at cluster_mass_concentration_laws.py:342–344, derived
  via clustered_longitudinal_laws.py:113,158. Fingerprint both per
  reduced law seed and test collision.
- M2. run.py:323–328,342–347 trusts the constant smoke digest in the
  pilot header during forecast. Verify all restored smoke files on
  forecast and its verification. Test damaged restoration.

Use the [continuation brief](pilot-requeue.md) in place of first-attempt
pins and generation commands, updating the reviewed pin before launch.

## Remediation

| Finding | Resolution | Test |
| --- | --- | --- |
| M1 | de00a605a04 fingerprints both actual child states for every CMC longitudinal seed. | Synthetic state collision |
| M2 | f56f55498c6 verifies the original 18 records before either forecast mode. | Missing and corrupt records |

Both adopted. All 22 driver tests and Ruff passed. No real streams opened.
The continuation brief supplies both Git pins and the existing smoke checkpoint.
