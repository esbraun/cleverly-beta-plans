# X334: the groups and draws that can run on other machines

Copied on 2026-12-30 at 13:02 UTC from the working files of the running study build, which is not finished. The library is `codex/x334` at 61b1a14a8c32c4103160033fb8ba3a2fbd89c47b.

- The replay needs nothing beyond that commit. The build has uncommitted edits in the library, but they are the "Recorded before" lines that `ledger.py` writes in 18 pages of `docs/technical-reference/method-evidence/` and in `tests/canonical/recorded-before.md`. No script here needs them, and they are left out.
- The boundary pilot needs `boundary-pilot.patch`: two new files, `tests/studies/mtp_boundary_pilot.py` and `tests/studies/mtp-boundary-pilot.md`.
- No study declaration exists yet. Part 3 of the build has not begun. The only text fixed so far is `studies-build/design-rule.md`, which says how a pilot becomes a chance. Nobody should read or summarise the numbers of the two boundary cells before the declarations are written.

## Open groups

`audit.py` starts no group that needs more than 3 core-hours. The table lists 14 of the groups above that limit with several treatment decisions whose gate needs a refit; the other 74 are in [open-2.md](open-2.md). Groups in one set come out of the same fits, so a set is paid for once. Core-hours are the seconds of one fit on the laptop, times the keys.

| set | study | groups (number in the file name) | keys | core-hours | seconds per key in a trial |
|---|---|---|---|---|---|
| `ipsi-folds5` | longitudinal-repeated-ipsi | `repeated_folds_5`, odds x0.5 (1, 2) and x2 (4, 5) against the natural course at t=2, t=3 | 2,400 | 7.2 | 8.3 |
| `ipsi-in-sample` | longitudinal-repeated-ipsi | `interval_calibration`, `ipsi_0.5_vs_1.0` (1, 2) and `ipsi_2.0_vs_1.0` (4, 5) at t2, t3, `__in_sample` | 6,800 | 9.6 | 4.1 |
| `ipsi-crossfit` | longitudinal-repeated-ipsi | `interval_calibration`, `ipsi_0.5_vs_1.0_t3__crossfit` (0), `ipsi_2.0_vs_1.0_t3__crossfit` (1) | 6,800 | 20.5 | 8.3 |
| `sdr-mtp-up` | longitudinal-sdr | `interval_calibration/mtp_up__correctly_specified` (0) | 4,000 | 23.0 | 18.8 |
| `categorical-crossfit` | stochastic-categorical-ltmle | `crossfit_overfitting/cross_fitted_policy_ltmle` (0) | 40,000 | 5.7 | 0.34 |
| `mtp-crossfit` | longitudinal-mtp | `crossfit_overfitting/cross_fitted_mtp_ltmle` (0) | 10,000 | 17.6 | 5.4 |
| `mtp-n8000` | longitudinal-mtp | `root_n_and_efficiency/up__n_8000` (0) | 600 | 4.8 | 25.5 |

That is 14 groups in 7 sets and about 88 core-hours. The two groups of longitudinal-mtp do not appear in a reading yet, because the build is still refitting the smaller groups of that study. They are above the same limit.

The build may stop at a supported row that turns red. None had when this was copied.

## What each set reads

From the library, whole folders. A set reads its study's `replicates.parquet` and `property-replicates.parquet`, and the small tables and `manifest.json` beside them.

| study | folder under `tests/canonical/` | sha256 of `replicates.parquet` | sha256 of `property-replicates.parquet` |
|---|---|---|---|
| longitudinal-repeated-ipsi | `ipsi_repeated` | `6a80cc00642aa631cb3d399c8099eaf3a07ba5b44430fa2af097c4e357474091` | `4786c58070f5165cbfb481f2ebb91b8d6636e62a4fed97dfbc33e1f7ae97b746` |
| longitudinal-sdr | `longitudinal_sdr` | `dcfbc3fad344d2dc325f87aec4d558222174ee70f47df6e58fe2fc1f7e6c10eb` | `f6464f8be2bfdbcabc7aec00326ae765d46733bd3269b508c085f4285fc51a99` |
| stochastic-categorical-ltmle | `stochastic_categorical_ltmle` | `52de6cd59db1f1ae05fd089d94fa7d2823ebed0220570d0fde956435c5453aff` | `6354b7106e74bdbc7d9d9fab503bbf5ce0f09cbabd9020f3e980b4e6978ad95d` |
| longitudinal-mtp | `longitudinal_mtp` | `c8c930f69bba5568dd8a704f3e60c7e918a21f20dac92aa71ba5f482b1e1e51d` | `890193ff4b13f375da97ca298df035cba5f4655881ee6bfd49806d4bf8e789b2` |

From this folder: `registered-margins.csv`, `se-length-refits.csv` and `audit-groups.csv` (the same files as in `../evidence/`), and `studies-build/cost-<study>.csv`.

## Commands for a set

The library checkout `tmle` and this repository `plans` stand side by side, and the commands run from `tmle`. The build ran on Python 3.13.7, numpy 2.5.5, scipy 1.18.1, pandas 3.1.2, scikit-learn 1.10.0 and pyarrow 27.0.0, on Windows.

```sh
git sparse-checkout add 'tests/canonical/<folder>/**'      # in a lean checkout only
export PYTHONPATH="$PWD/src:$PWD" PYTHONDONTWRITEBYTECODE=1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
G=../plans/rows/X334/open-groups

python $G/open_groups.py list                              # the table above, from the code
python $G/open_groups.py fit SET --part I --of N           # one process per part, I from 0 to N-1
python $G/open_groups.py join SET --of N                   # when all N parts are complete
```

A part writes one line per key to `../scratch/open-groups/<stem>.<I>of<N>.jsonl` and goes on from there after a stop, with the same `N`. Parts of one set can run on different machines: copy their files into one folder before `join`. Never run two processes on one part.

`open_groups.py` was written for this folder; the build has no such script, because `audit.py` skips these groups. It calls `audit.py`'s own functions on the same keys and seeds. Tested on `sdr_policy/ate_regimen[mix vs low]` of longitudinal-sdr, which the build had finished: two parts, one interrupted and resumed, gave a table identical byte for byte to the build's.

## How a result joins the build's own

1. `join` stops if a key is missing or if the replicates are not those of the committed rows. It then writes `studies-build/<stem>-<number>.parquet`, the name and format of `audit.py`. The stems are printed by `list`.
2. Those tables go to `rows/X334/evidence/studies-build/` beside the build's own. No name there is used twice. This repository ignores `*.parquet`, so a runner that hands tables over through git has to add them with `git add -f`; each stays under 5 MB.
3. `verdicts.py` marks a group above 3 core-hours as "over budget" before it looks for its table. `verdicts-over-budget.patch` changes that one line, so that a group with a table is read. In a test on longitudinal-sdr the patched script gave the build's readings.
4. Then run `verdicts.py <study>` with the tables of all groups of that study present, then `ledger.py` and `table.py`. That belongs to whoever finishes the build. It stops when a supported row turns red.

## Rows that do not replay exactly

One key of each set was fitted and compared with its committed row. In six sets the estimate and the standard error agree to 1e-15. In `categorical-crossfit` they do not: over nine keys the estimate differs by 6e-6 to 6e-5 and the standard error by 1.4e-5 to 3.3e-5, against a standard error of about 0.065. The replay tolerance of the repository's own refit tools is 1e-9. The library has changed since those rows were recorded; `recorded-before.md` names X337 among the changes that can move estimates of this study, but the cause was not traced. In all nine keys the added part was zero. `verdicts.py` applies the ratio of the two new standard errors to the committed one and reports the largest difference in `max_replay_error`; it does not stop on it. Say so in the reading.

## The boundary pilot

`boundaries_ltmle_p4`, draws 373 to 999: 627 draws of about 24.4 CPU-seconds, 4.25 core-hours. `boundaries_sdr_p4` is complete with 1,000 draws, needs no run and is not copied. `pilot/` holds the LTMLE draws 0 to 372 as the checkpoint files of shards 0, 1 and 2, line for line from the build's checkpoint. They replace the initial `boundaries_ltmle_p4.parquet` that `mtp-boundary-pilot.md` names, because this repository ignores Parquet files. Do not put both in one folder: the script stops at a draw that it finds twice.

```sh
git apply ../plans/rows/X334/open-groups/boundary-pilot.patch      # in the library checkout, not committed
cp -r ../plans/rows/X334/open-groups/pilot ../scratch/pilot
for j in 2 3 4 5 6 7; do                                           # may run side by side, one process per shard
    python -m tests.studies.mtp_boundary_pilot boundaries_ltmle_p4 ../scratch/pilot --shard "$j"
done
python -m tests.studies.mtp_boundary_pilot boundaries_ltmle_p4 ../scratch/pilot
```

It reads no committed study rows. Shard `j` holds draws 125j to 125(j+1)-1; shard 2 goes on at 373 from its file here. A shard writes `boundaries_ltmle_p4-<j>.ndjson` and resumes from it. The last command needs all shards in the folder and writes `boundaries_ltmle_p4-complete.parquet`, which goes to `rows/X334/evidence/studies-build/`. Before the run it stops with "First missing draw 373", as it should. It prints CPU-hours and peak memory, and no result.

- Draw 200 was fitted again with the patched checkout: every field equals the saved one. The process peaked at 562 MB.
- On 64-bit Windows `peak_bytes` fails with "The handle is invalid", so the script stops at its first draw there. On Linux it takes another branch. The script here is unchanged; the build has still to repair it.
- The build had not yet formatted or tested these two files when they were copied. If it changes them later, the seeds and the draw must stay as they are here.

## Files and hashes

`notes/` holds the build's own progress notes, its ledger and its readings of three of the four studies; there is none yet for longitudinal-mtp. Its remarks about which workers run are of 03:56 local time.

| file | sha256 |
|---|---|
| `audit-groups.csv` | `378a7ee65cb33179f2d4423f31384fd6d5d30f0f2514f9669efe9ce5a76ec034` |
| `boundary-pilot.patch` | `52d988572a1c02578e0719e510e48190b2baef4403d3fdaa0c39be4c266af2bd` |
| `notes/ledger.csv` | `322d34fc202ecfcb2d6084a0e0b9230deca914a4649af0765347cfe4235b5b6d` |
| `notes/progress.md` | `61df4a9b25b0116cb92ebeac1db67b9371896793b278c55c0768e2c84ee3f25d` |
| `notes/read-longitudinal-repeated-ipsi.csv` | `6828bee98aea51c1999dfe4a5a4372ed4ad63d369bd997529236599612b7f6e5` |
| `notes/read-longitudinal-sdr.csv` | `0774209d3a25786856879f3ed690b8709a5246e0c3089d29250c591f2f37321c` |
| `notes/read-stochastic-categorical-ltmle.csv` | `e67a0c328f0c873d9490eb68c84ef61d91ede0418ed5cc8d442c9c72c5f7c2db` |
| `open_groups.py` | `6125a2ae649bd6ad92e5a48b2d3bb879fe315a8a1b3d55f1e88968fcdde7bf92` |
| `pilot/boundaries_ltmle_p4-0.ndjson` | `6e0958dc2250dcd715d15d06e34dce4bfe5c69d9e38e430d106faa4dca5e758f` |
| `pilot/boundaries_ltmle_p4-1.ndjson` | `04a566d8660fda69a7aee64a27271aabfc0ed461374ffb030809fe65ddf4d9e2` |
| `pilot/boundaries_ltmle_p4-2.ndjson` | `02a5fdffec73dbe8600d5fca65fff9503147c8e83b10d03ba4f77aca2ad90228` |
| `registered-margins.csv` | `4eb53a4cbf32c4aaead9991208c49faa98936d585311e506f70ccf0932383584` |
| `se-length-refits.csv` | `ea7839eda41e00435d495d844c69048f81313e3fbc8da72d752e554905d8ad13` |
| `studies-build/audit.py` | `26b9a98697bb861e8aff56143bd7c47d0a82dc5c2f934caee6d0e511d01e1c94` |
| `studies-build/checkpoint.py` | `6873f9ef390f09f805382a53c57c7542f5fe6d735cb5cbffd40b0b3604fcd0a8` |
| `studies-build/cost-longitudinal-mtp.csv` | `d6f48e647f006f7a72a4693421169b92567f7985e335ac8019b1be2015f39e84` |
| `studies-build/cost-longitudinal-repeated-ipsi.csv` | `464e5d4a9085e648ab43d8337fb0491244d0dde4737a53d851b8b847b1bb41a8` |
| `studies-build/cost-longitudinal-sdr.csv` | `ca88d4a805c4bce95c2e668228c1e423a64cbb1d1c84ebd3ae7ca7f875db1352` |
| `studies-build/cost-stochastic-categorical-ltmle.csv` | `8aa9f529b0be2a76dea9b9c2a459d1129398c8f2c7a867e40d16660e5940f3c3` |
| `studies-build/design-rule.md` | `99ba249d139c90395f982b2391bb72abd802e891bd99557683c555b65e659692` |
| `studies-build/ledger.py` | `6490fdb3b4c1274a10fbe82fe54ad7c252d0be50d6d15ec7b86898a980ee21cf` |
| `studies-build/pilot.py` | `08ad609fd949a2abd7777a7f26cd787628fce42612392ea2d32b16db7f995d60` |
| `studies-build/table.py` | `3d9246112be2611d3ba9af21f9409b3f5f0754a41bf4a21be814cdd0e0fae124` |
| `studies-build/verdicts.py` | `0d335b0f266b9e55cd4d980ec4f6cbf31782b022b138c8cefbdd44a3fe023ffe` |
| `verdicts-over-budget.patch` | `1b8c982dded9996fdf533e9195d1139fb4b800bf9ddf2ec169ac6e592480695d` |
