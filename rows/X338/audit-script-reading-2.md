# X338: independent reading of the repaired audit scripts

This reading ran without the installed library. The scripts it names stayed in its own workspace.

**The second side may run on verified intact ledgers with sufficient CPU headroom. Do not accept the result on `audit_status.py` exit 0 alone.**

**2 blockers · 3 majors · 1 minor**

## 1. The eight original findings

| Finding | Verdict | Evidence |
|---|---|---|
| B1 — Checkpoint integrity | **Blocker — open** | Group and source checks do not establish ledger lineage. `audit_checkpoint.py:18–36,39–57` |
| B2 — Lost CPU and stop marker | Closed — no finding for new checkpoints | `audit_checkpoint.py:53,66–82` |
| B3 — Whole-audit projection | **Blocker — open** | The forecast includes all families but can materially underprice pending work. `audit_status.py:74–82` |
| M1 — Atomic save | Closed — no finding on the original failure | `audit_checkpoint.py:41–61` |
| M2 — Missing families | Closed — no finding | `audit_status.py:15–33,40–73` |
| M3 — Unstable requests | Closed — no finding | `registered_audit.py:70–72,995–996,1036–1046` |
| M4 — Reporting after stops | **Major — partly open** | Status can report completion despite unresolved calculations. `audit_status.py:55–73` |
| m1 — Cap validation | Closed on the repaired side — no finding | `registered_audit.py:50–52` |

### Synthetic checkpoint tests

| Test | Observed |
|---|---|
| Foreign tagged part | Save and restore refused |
| Missing middle part | Both refused |
| Swapped parts | Both refused |
| Falling stored CPU | Both refused |
| Conflicting source digest | Both refused |
| Missing `--lost` | Restore refused |
| Restore 30 seconds plus one lost hour | 3,630 seconds charged, stop marker restored |
| Interrupted replacement | Previous three parts readable, retry succeeded |
| Restore A's chain into B | **Accepted** |
| Foreign legacy part without group metadata | **Accepted** |
| Different ledger with matching group and digest | **Silently combined histories** |

**B1 remains a blocker.** I changed all three existing results in a second ledger, added a fourth result and saved against the original history. Restore returned the original three results and the second ledger's fourth. The cursor checks row count, without checking whether the preceding rows belong to the same history.

`audit_checkpoint.py:26–35,40–49,56–62,71–79`

B2 depends on an honest upper estimate of lost CPU. An old checkpoint cannot supply a stop marker it never recorded.

## 2. Request identity without addresses

**No finding for these pinned requests.** All 300,910 generated requests were unique within their respective families after normalization.

Only `lmtp_ltmle_msm` contains function-bearing keys.

| Kind | Count | Remaining identity |
|---|---:|---|
| Primary | 800 | Scenario, replicate, sample size |
| `_fit_set_rows` | 25,700 | Function name, property family, label, configuration, replicate, sample size, requested count, law |
| `_band_rows` | 4,000 | Function name, replicate, band count |

The fit-set keys cover double robustness, root-n and efficiency, interval calibration, type-I error, power, targeting necessity, projection necessity and crossfit overfitting.

The function names remain distinct. The replicate and primary/property tags also survive. Arbitrary strings containing address-like text could collide under the regex, but none of the registered requests did.

`registered_audit.py:62–72,302–303,369,995–996`  
`crossfit_longitudinal_msm_properties.py:379–435,770–790`

## 3. Compatibility with the older first side

**No finding.** I enumerated the original and repaired scripts in separate Python processes. Their ordered, normalized request digests matched for every family. The original JSON serialization also round-tripped through the repaired comparison.

- **Keys** retain `(family, number, side)` and the same enumeration order.
- **Digests** differ legitimately. The runner checks each side independently.
- **Screens** retain the same trace, fallback and stored fields.
- **Clipped draws** retain the same selection. Base requires the corresponding change row, skips unclipped requests and performs full fits for clips.

The existing study-module change concerns a reading in `working_model_few_events.py:326–331`. It does not change request construction.

`registered_audit.py:848–850,873–884,953–1009`  
Original `registered_audit.py:843,865–876,945–1002`

The old change script still needs its explicit cap environment variable.

## 4. `audit_status.py`

### Expected counts

**No finding.** All 17 counts match the generated requests after proof exclusions.

| Family | Requests |
|---|---:|
| `blip_projection` | 66,600 |
| `projection_thin_cells` | 62,000 |
| `working_model_few_events` | 18,500 |
| `longitudinal_repeated_crossfit` | 28,000 |
| `three` | 410 |
| `blip_projection_ladder` | 2,000 |
| `replicate_thin_projections` | 0 |
| `hazard_msm` | 31,600 |
| `hazard_multinode` | 8,800 |
| `ltmle_msm` | 14,500 |
| `lmtp_ltmle_msm` | 30,500 |
| `longitudinal_sdr` | 8,000 |
| `longitudinal_mtp` | 2,000 |
| `stochastic_categorical_ltmle` | 4,000 |
| `long_horizon_ltmle` | 0 |
| `in_sample_design_width_longitudinal` | 20,000 |
| `default_bands` | 4,000 |
| **Total** | **300,910** |

`audit_status.py:15–33`; `registered_audit.py:281–416,912–929`

### Completion

| Synthetic condition | Exit |
|---|---:|
| Complete expected IDs and pairs | 0 |
| Missing family | 1 |
| Missing screen row | 1 |
| Missing pair | 1 |
| Change-side top-level error | 1 |
| Base-side top-level error | 1 |
| Missing `clip` and `error` fields | **0** |
| Stored `fits[].matched.unresolved` | **0** |
| Above CPU cap | 2 |

**Major — M4.** The nested unresolved calculation is a real runner exception path. Status inspects only top-level `error` and `clip`. It also accepts a pair by number without validating its comparison payload or examining unresolved verdicts in the delta.

A recovered `screen_error` is legitimately different from an unsuccessful full fit.

`audit_status.py:55–73,90`; `registered_audit.py:546–557,733–735,761–764,984–988`

### Projection before base starts

**Blocker — B3.** The projection is a heuristic and cannot establish compliance with the prescribed stopping rule.

- An unstarted family reserves no pairs.
- A screened prefix with no clips projects no subsequent clips.
- Before 200 base observations, the estimate uses 1.5 times the larger of the change rate and slowest clipped change.
- Actual base timings are ignored until 200 observations. There is no explicit retry allowance.

I supplied an 11-second base observation with four remaining pairs. The script continued pricing those pairs at 1.5 seconds each.

The brief calls for status at checkpoints, while the plan requires whole-audit projection at the first 200 IDs and subsequently. Those schedules do not necessarily coincide.

`audit_status.py:43–47,74–90`; `registered_audit.py:1015–1035`; `audit-brief.md:42–48,53`; `plan.md:306`

## 5. Additional regressions

**Major — A rejected save can poison the checkpoint chain.** Falling live CPU caused the fifth part to be published before validation failed. Subsequent reads failed as well. Validate the candidate before replacement.

`audit_checkpoint.py:40,52,58–62`

**Major — Restore loses required request manifests.** Checkpoints omit `change-*-requested.json`. Base writes only its own manifests. A restored, completed change ledger therefore cannot satisfy status without recovering or regenerating those files.

`audit_checkpoint.py:46–54,74–82`; `registered_audit.py:918–927`; `audit_status.py:67–73`

**Minor — Misleading family status.** A family with a stored top-level error printed `done` while the overall process correctly returned 1.

`audit_status.py:73,83–85`

## Limits

Both requested revisions were verified. Missing Python imports were mocked for enumeration. I did not run statistical fits, inspect live ledgers, measure actual audit expenditure, independently certify numerical proofs or reproduce historical verdicts. The reported 53-hour forecast remains unverified.

## Commands and tools

The complete Markdown report is saved as `report.md`, including the command transcript and Python test harnesses. The separate transcript, `commands.sh`, passed `bash -n`.

One persistent Bash session was used throughout.

- **Shell execution:** `bash`, `mkdir`, `cd`, `export`, `history`, `fc`, `jobs`, `wait`, `ps`, `df`.
- **Git:** `clone`, `sparse-checkout set`, `checkout`, `diff`, `show`, `rev-parse`.
- **Inspection and recording:** `cat`, `nl`, `sed`, `grep`, `head`, `tail`, `cut`, `sort`, `uniq`, `wc`, `diff`, `printf`.
- **Python:** `python -V`, import probes, `enumerate.py`, `oldjobs.py`, `direct.py`, `check.py`, `status_test.py`, `forecast.py`, and inline count and cap checks. Tests used SQLite, gzip, JSON, subprocesses, temporary ledgers, hashing and mocked imports.
- **Execution guidance:** Cloud runtime instructions and shell execution/input tools.

No installations, pushes, sign-ins, browser use or repository source edits.
