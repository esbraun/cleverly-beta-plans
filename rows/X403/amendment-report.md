# X403 amendment

**Ready to implement.** All five findings confirmed and addressed in rev 2. No Google run is needed. The prototype matched 20/20 report snapshots bit for bit, including both save/load routes. No library changes, commit or push.

- **Major 1** — 198/198 structural split estimates had supported intervals despite 3/3 solo refusals. They now fall under the same planned view.
- **Major 2** — OR 1.292 has spread 0.262 on the log scale. The prototype printed both scales and preserved the values.
- **Minor 1** — Copying draw 2 silently selected index 0. The plan moves 218 reader lines in 54 files to private records.
- **Minor 2** — Three remedies now specify a separate eligible fit. Draw 1 reproduced point and interval in 3/3 longitudinal checks.
- **Minor 3** — The replay identity check moved from 16099 to 16971. Anchors were refreshed at the pinned base.

| Class | Public access | Today | Planned |
| --- | --- | --- | --- |
| TMLEResult | repeats[r] | Full estimates and inference | PointSplit |
| RieszResult | repeats[r], stacks | Full estimates and stages | PointSplit, stages retained |
| LongitudinalResult | repeats[r] | Full estimates | LongitudinalSplit |
| StructuralNestedMeanResult | repeats[r] | Full estimates, reference design | StructuralSplit |
| BlipProjectionResult | node_fit, node_fits | Full nodes and slim bypass | NodeSplit at 2–4 folds, no slim |
| EffectCurveResult | fit.repeats, model.draws | Full parent draws and arrays | Parent views, arrays retained |
| AdaptiveTMLEResult | fit.folds | Assignments | Unchanged |
| DoseResponseResult | nuisance_record.folds | Assignments | Unchanged |
| MediationResult | nuisance.folds | Assignments | Unchanged |
| ContinuousSurvivalResult | record.censoring_steps.fold | Fold indices | Unchanged |
| ContinuousLongitudinalResult | record.step_runs[i].fold, treatment rows | Fold indices | Unchanged |

**Limits.** Blip and the five assignment-only engines rejected repeats, so I checked single fits. I checked restored values, not compressed archive bytes. I did not run the finished build, plot suite, X413 branch, study gates or the historical 17-cell smoke. The recount covered 253 studies and 771,700 available CSV rows. The 913 omitted files prevent a full replicate comparison. I updated the row and progress records alongside the two requested documents.

## Commands and last relevant output

`date -u` at start — Fri Jan  1 18:22:35 UTC 2027

- `git clone --filter=blob:none --no-checkout` for both repositories, then `git sparse-checkout set --no-cone --stdin`, `git checkout --detach` and `git rev-parse HEAD` — ab7b9df6ae9d323ca24831803b1a2ad1e06a211b and c0033762af8be4a051284bddd2967cfa9b2ed17f.
- `uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project` — + wcwidth==0.9.4. Verified cleverly.__file__ in the pinned source.
- `python review-probes/snm_draws.py` — seed 2 solo MethodConfigurationError, 66 with CI, 66 supported, after save/load same True.
- `python -P review-probes/ratio_scale.py` — 12 clusters OR 1.384, spread 0.274, limits 0.751–2.548 versus 0.846–1.921.
- Scratch checks `python minor.py`, `python inventory.py`, `python fits.py`, `python more.py`, `python walk.py`, `python scale.py` — LTMLE 0 False, TMLE 15/15 supported, direct log spread 0.1135344114968381.
- `python readers.py` on source and studies, `python patch.py`, `python weight.py` — 54 files, 218 lines, copied draw norm 1.676336971622199.
- `python equal.py` and `python continuous.py` each with `base` and `new` — 20/20 matched, 138 points. Last continuous digest 83fbba9ed4e1c3d3.
- `python count.py` and `python extra.py` — 253 studies, 771700 rows, 913 omitted, 56 focused dependencies, IPSI 1529665512 [True].
- `git diff --check` — clean. `git status --short` — four X403 files, clean library.

Sites used were github.com for the two partial clones and the Python package index for locked dependencies. A shell wait failed across subshells. The plans clone finished after checkout and reset HEAD. A status check triggered automatic Git object downloads. I disabled lazy fetching, verified the index matched the requested commit and detached HEAD there again.

`date -u` at end — Fri Jan  1 18:36:01 UTC 2027

