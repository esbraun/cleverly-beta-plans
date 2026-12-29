# X345 build report

## Open questions

**Section 5 stop. How should the gated correction control be evaluated when its corrected SDR estimate loses inference?** The control gates on bias but asks for the corrected public standard error. Section 2.2a takes it away. The registered harness stops before the verdict. Rev 5 does not authorize changing that control, its reader or the gate.

Run `evidence/gate.py` from base with the environment below. The first witness is replicate 8 (seed 608841307). At visit 3 the dynamic rule has 30 treated followers, all with Y3 = 0. The other level has 210 zeros and 86 ones. The following short reproduction isolates the failing read without an estimator fit.

```python
from tests.studies import sdr_repeated_properties as s
from cleverly.exceptions import CapabilityError, refuse_inference
from cleverly.validation._failures import recordable

spec = next(x for x in s.FIT_SETS if x[0] == "correction_necessity")
p, = s._payloads((spec,))[8]
f = s._draw(p)
y = f.Y3[(f.A1 == 1) & (f.A2 == (f.Y1 > 0)) & (f.A3 == (f.Y2 > 0)) & (f.A3 == 1)].dropna()
assert len(y) == 30 and y.eq(0).all()
try:
    refuse_inference("constant_node_plugin", operation=".std_error")
except CapabilityError as error:
    assert not recordable(error)
```

The longer witness uses the actual study row builder with committed points and synthetic curves, changing only the inference status between calls. All 16 reads fail at sdr_repeated_properties.py 731. All ten published cells currently pass. Even if recorded, the losses exceed 10. This is a projected loss of a gated verdict, not an observed rerun.

**Should a partially constant node suppress separation on its varying level?** Section 3 line 12 expands constant_nodes. Today longitudinal/estimator.py 7074 excludes every time it returns from _separated. A supplement on one level could therefore hide a failed solve on another. This is a code-path question, not an observed fit. The following shows the interaction at the function boundary.

```python
from types import SimpleNamespace as NS
from unittest.mock import patch
from cleverly.longitudinal import estimator as e

fit = NS(steps=[NS(time=2, fluctuation=NS(rooted=False))])
for flagged in [(), (2,)]:
    with patch.object(e, "constant_nodes", return_value=flagged):
        print(e._separated(fit))  # True, then False
```

## Study result in three lines

- Gated longitudinal-repeated-sdr loses the correction control on 16/1,000 draws against 10 allowed, with a fatal accessor refusal.
- Six primary LTMLE draws widen across three streams. Four change label. Two primary reporting SDR draws lose intervals.
- studies.md indexes 247 registrations and records the screens completed at the stop. The remaining counts are unresolved.

## Scope and changes

No library code, tests, shared files, documentation, study declarations, committed data, gates or labels changed. No prototype patch used. Both library worktrees remain at 15be3f699. The plan checkout is 2f2c08b42632. No commit or push.

Only rows/X345 in plans changed. It contains build-report.md, studies.md and evidence/{catalog,arms,followers,repeated,wide,sdr,gate,index}.py. The sdr.py calculation tests a hypothetical recorded loss. It does not override the fatal reader. No study run. The count scripts used roughly 22 CPU minutes, including six allowed widened refits and a second check of the fatal witness.

## Citation check before implementation

Paths below omit src/cleverly and docs/technical-reference. The old locations follow rev 5, including its X336 and X337 overrides. The right column is 15be3f699.

| Old place | Current place | Finding |
| --- | --- | --- |
| architecture-invariants 296–327 | 317–362, _inference_status 1472,1545,1975,2194,2554,2720 | The page lists only four parameter statuses. The registry orders unseen history, cumulative truncation, constant node, constant arm, separated score and range in that order among these six. estimator 6107 uses precedent_status despite the broader wording at 6071. |
| tmle 11160–11303, X337 11288 | _estimates_for 11643,11825–11912 | Binary or unrooted. The inherited range at 11898 lacks its own family check. |
| targets/base 580, builtin 1029 | reads 582, _conditional 1078 | _unsolved_codes 12640 and _with_arm_components 12687 still distinguish reads. |
| direct_effect 365, tmle modifier and arm masks | targeted_rows 365, _modifier_cells 11947, _arms_read_by_code 12740, _carry_cell_status 12985 | observed at 11875 still misses the fixed level. |
| influence 1787, tmle 12079 | constant_outcome_cells 1870, distinct_rows call 12910 | Limit only for contrast. |
| X337 tmle 1455,1526–55 and _outcome_floor 133–162 | score_verdict_support 1507, _support.score_reason 4997, _separated_outside_constant_arms 1580, constant_arm_rows 134 | Whole-fit skip remains. The family check is in constant_arm_rows. |
| iptw 2013,2035–80 | _targets 1998, _assemble 2015, rebuild 2060 | _targets precedes assembly. |
| mediation 1353,1402 and _mediation_targeting 1286–1305 | 1396,1445 and 1286–1305 | Contrasts 1414–18,1464. |
| atmle_result 1165, X336 effect_curves 2909–25 | 1203 and 2914–27 | Working-model stamp and binary checks remain. |
| sequential 5093,5128 | constant_nodes 5245, boundary_cells 5280, boundary_loadings 5330 | Hazard and constant_terms dispatch first. |
| longitudinal/estimator 6681,6858–66,6946 and msm 712 | 6319,7225,7367 and 715 | _parameter_status 7046 and _separated 7074 both read constant_nodes. _boundary_reach at 12556. |
| baselines 657–71 and gformula 2606 | 666–72 and 2606 | Separate follower and pooled checks. |
| targeting_curves 1334,198,1591 | same, study 7769/7943 and _curve_assessment 988/1178 | Both call targeting_fit. |
| _inference_status 2050,1838,1108 | 2194,1975,1186 | Status texts and band note. |
| X337 ATT test | test_outcome_floor_witnesses 175 | Existing experimental case. |
| marginal 597, _tilt_targeting 756, refute 7690, assessment 5510 | 597,756,7701–08,5522–55 | Consumer checks and notes. |
| effect_curves 308,877,925 | 308–12, std_error 864, band 891 | Withheld coefficient checks. |
| inference small-sample and status rows, roadmap F41 | 274–329,1647,1653 and roadmap 2794 | Yes/no wording. |
| point-treatment-tmle 1133, scope-and-refusals 158, capabilities 179 | 1228,1569 and 169,191 | Score label and arm wording. |
| sequential-baselines 110, parametric-gformula 204–211, hard-stop-review 130, validation-methods 3856 | 110,204–211,130,4031 | Constant target and withheld rows. |

## Checks and departures

The study stop ends the build before section 8 implementation. T1, T2, T3, T4, T5, T6, T7, T8, T9, T10, T11, T12, T13, T14, T14a, T14b, T15, T16, T17, T18, T19 and T20 all have the same disposition. No test written, no named mutation applied, no pass or fail claimed. No comparisons with the prototype numbers or recorded_limit. No implementation to compare bit for bit. No section 6 operations, section 7 edits, affected-route or memory tests, library lint, mypy or docs build. No shared test changed.

The static baseline ran early to check this machine independently. The two expected ledger failures did not reproduce. The 13 scope failures show bash returning 1 with E_ACCESSDENIED. No repairs attempted. No missing study artifact was needed to demonstrate the stop. The registry index is partial as an impact audit. No conclusion on remaining laws, label changes, property gates or refit streams. The numeric pairing screen skipped m_insample, m_rate_insample and three c_l3 scenarios where isfinite rejected object data. The two unfinished scans were ended at the stop. No additional sparse checkout.

## Commands and last results

All Python commands below use env/Scripts/python.exe from the workspace, working in base, with absolute base/src and base first on PYTHONPATH, bytecode off, OPENBLAS_NUM_THREADS=1 and scratch under tmp. The import check printed base/src/cleverly/__init__.py. Script names below have prefix ../plans/rows/X345/evidence/. Scratch names are relative to tmp.

| Command | Last result |
| --- | --- |
| git -C tmle status -sb and rev-parse HEAD | codex/x345, 15be3f69926f266fc10ccc891739fb1c2d70752c |
| CLEVERLY_TEST_TIER=static python -m pytest -q -n 4 --dist loadgroup tests/unit --basetemp=ABS/staticbase -o cache_dir=ABS/cachebase (ABS is absolute tmp) | 13 failed, 12066 passed, 1 skipped in 258.91s. base-static.log |
| python -m pytest -q tests/unit/test_red_cell_ledger.py --basetemp=../tmp/ledgerbase2 -p no:cacheprovider | 85 passed in 81.19s. ledger2.txt. First standalone attempt with relative cache path failed pytest cache validation, ledger.txt |
| python catalog.py | 247 registrations, 144.42 CPU seconds. catalog.json, catalog.log |
| python followers.py | sdr_survival, 2 hits in 1000. followers.log |
| python arms.py tmle_cde mediation_static mediation_incremental mediation_incremental_slow_g adaptive_tmle_trial adaptive_tmle_selective adaptive_iptw adaptive_iptw_repeats adaptive_iptw_pairing adaptive_iptw_regime_missing_crossfit score_assessment score_assessment_compositions tmle3 tmle3_msm repeated_crossfit | partial, assess_weighted_2k 2400 draws 0 whole-arm hits. arms.txt |
| python wide.py | rule t3 mean ratio .96467809 to .96470028. wide.txt |
| python sdr.py | hypothetical paired accounting empty red table. sdr.txt |
| python repeated.py | partial, crossfit_glm 8000 draws 0 hits. repeated.txt |
| python gate.py | fatal 16, allowance if recordable 10. gate.txt and verified.txt |
| python index.py | 247 registrations. Reads catalog.json, arms.txt and repeated.txt |
| ruff format and ruff check --no-cache plans/rows/X345/evidence | 8 files unchanged after formatting and lint fixes. All checks passed |
| report snippets on base | assertions passed, True then False |
