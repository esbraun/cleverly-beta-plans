# X151-F1 D2 smoke

Plan rev 5.1, section 4. Library cleverly-tmle `7fec4e78` (worktree at that commit, `src` clean),
plans working tree after `3d5660f1` (the D2 files uncommitted, so every run below is `--smoke`).
Smoke seeds `d2smoke:` and `d2smoke-att:`, disjoint from D2's `d2:`. Machine: 4 cores, Python
3.13.14, numpy 2.5.5, pandas 3.1.2, scipy 1.18.1, scikit-learn 1.9.1. Commands run from `d2/`
with `PYTHONPATH=<cleverly 7fec4e78>/src`.

## 1. Every cell runs (`d2.py run --smoke --seed-prefix d2smoke: --reps 10 --unit 10 --jobs 4`)

All 61 cells, 10 replicates each (610 fits): 23 s wall, 0 errored replicates. `smoke.py read`:

- the library floor equals `cells.FLOORS` in every replicate of every cell;
- rule 1's identity: V3 equals the library's variance to at most 5.5e-16 relative in every
  replicate of the seven rule 1 cells (`re+_equal100` included);
- `Tw` and Ktest's branch are stored for every estimand; `d2_select.py --allow-partial` reads the
  610 replicates end to end (verdicts under every option of (a) and (b), the D2 tables, the `Tw`
  split, lead/W's relabelled draws, the ATT table, the G4 mutations at their witnesses) and counts
  17 `att` readings under (D-b) and six (cell, estimand) pairs under (D-f) option (i).

## 2. Ten cells at 40 replicates (`--reps 40 --unit 20`)

`iid_mix30`, `re+_equal100`, `ctk12_equal40`, `ctk36_equal40`, `re_lnorm1_J30`,
`ltmle_re+_ltmle5`, `jk1_iid_lnorm1_J60`, `iid_giant0.1`, `iid_floor9`, `ct_geom_J50`: 400 fits,
21 s wall, 0 errors. Readings that show the new fields behave as the plan says (40 replicates, so
shares only):

| cell (estimand) | `Tw` rejects | Ktest branch | lead supported |
| --- | --- | --- | --- |
| `re+_equal100` (ATE, EY1, EY0) | 1.00 | none | 1.00 |
| `re_lnorm1_J30` (ATE; EY1, EY0) | 0.00; 0.93, 0.88 | none | 0.95; 0.38 |
| `ct_geom_J50` (ATE; EY1, EY0) | 0.80; 0.70, 0.90 | chi-square | 0.93; 0.05 |
| `ctk12_equal40` (ATE; arm means) | 0.88 to 1.00 | chi-square | 1.00; 0.00 |
| `ctk36_equal40` (every estimand) | 0.57 to 1.00 | chi-square | 0.00 |
| `iid_mix30` (ATE, EY1, EY0) | 0.00 | chi-square | 1.00 |
| `ltmle_re+_ltmle5` (contrast) | 1.00 | none | 1.00 |
| `iid_giant0.1` (every estimand) | 0.00 | fallback (one cluster of two or more rows) | 1.00 |

`iid_giant0.1` and the other giant designs take Ktest's fallback, because their only cluster of
two or more rows is the giant: the lead's label count is then the arm count, as D1's `Ktest_css`
already read it. The shares match D1's (`re_lnorm1_J30` arm means 0.48, `ct_geom_J50` 0.066 and
0.929) within 40-replicate noise.

## 3. (D-b)'s assertions (`smoke.py att --reps 50 --jobs 4`)

17 cells that request `att`, 50 replicates each, fitted with and without `att` in the request
(1,700 fits, 59 s wall): in all 850 replicates the stored `lib_label` of `att` is `experimental`,
and the ATE, EY1 and EY0 estimates and influence curves are identical (to 1e-12 relative) with
and without `att`. The run may start.

## 4. Throughput and storage (`--reps 250 --unit 125`, 8 cells, 2,000 fits)

`iid_giant0.3`, `ct_lnorm1_J30`, `re_lnorm1_J30`, `ltmle_iid_lnorm1_J30`,
`jk1_iid_psu_giant0.5`, `ctk20_equal40`, `iid_mix6`, `re+_fewlarge`: 69 s wall on 4 jobs, 0
errors.

| kind | CPU a replicate (this smoke) | D1's run (all its replicates) |
| --- | --- | --- |
| point | 0.135 s | 0.145 s |
| LTMLE | 0.090 s | 0.101 s |
| JK1 | 0.146 s | 0.162 s |

D2 drops D1's 165 per-candidate readouts and adds `Tw`, so a point replicate costs slightly less
than D1's. Wall over 4 jobs: 0.138 core-seconds a replicate. Unit files: 490 to 1,150 bytes a
replicate (about 0.8 kB on average), so the 207,600 replicates write about 170 MB, about 85 MB a
runner, in units of about 200 kB.

## 5. Run guard and selection guard

- `d2.py run --out X --shard 1/2` without `--smoke` refuses on this tree ("plans or cleverly files
  changed"): it runs only from a clean checkout of the run commit.
- `d2_select.py DIR` without `--allow-partial` refuses while `decisions.json` does not record
  answers to decisions (a) and (b).
- `python -m pytest -q test_d2_select.py`: 5 passed ((D-a): a NaN outside the mask leaves the
  interval unchanged; candidates 5 to 7 equal D1's `family.readout` replicate by replicate; the
  lead's label is identical with `Tw` forced to reject and not, and the gate only widens; L3 moves
  only chi-square-branch replicates).

## 6. Cost

At D1's measured CPU (the larger of the two columns above): 187,600 point fits x 0.145 s +
16,000 LTMLE x 0.101 s + 4,000 JK1 x 0.162 s = 8.2 CPU core-hours, about 9 core-hours of wall
(1.11 wall over CPU). Two shards of 103,850 and 103,750 replicates (`d2.py plan`, cost loads
101,690 and 101,590 point-replicate equivalents): about 4.5 core-hours each, about 70 minutes on
4 cores (D1's shards of 84,000 took 41 and 59 minutes).
