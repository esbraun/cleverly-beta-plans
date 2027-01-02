must change before the merge: 4

1. **`tests/diagnostics/x385_constant_level/samples.csv:90`** — `non_exceptional__declared` reports 6,762 marked samples in the extension but has an empty `marked_samples` field. Supply those IDs. The first 400 are listed separately, so 7,162 is arithmetically consistent but cannot be independently counted.
2. **`samples.csv:97`, `learned-rule-intermediate.md:10–12`, `tests/canonical/recorded-before.md:105`** — The extension contains IDs 645 and 690, both valid. The initial 400 and the other settings have no screen rows. Add their zero-count rows to substantiate the complete 1,200-sample reading and the claim about other settings.
3. **`samples.csv:5,8,74–87`, `tests/canonical/recorded-before.md:57–58,280`** — The bands records establish affected samples but do not identify the two affected members. The fold-covariance records contain the final withheld sets, without the first-screen list of 65 and its 22 previously withheld IDs. Add those distinctions or qualify the claim that the CSV supplies every count.
4. **`tests/canonical/recorded-before.md:71`** — “The lost samples were not known” contradicts the newly supplied projection IDs. Say that the bounds use the least favorable allocation of losses regardless of which samples actually lost intervals.

### Smaller findings

- `samples.csv:9–10` — The clustered rows say `all samples` but do not distinguish the full screen from the subsequent 17 marked-sample refits. Record both stages explicitly.
- `learned-rule-fold-covariance.md:16–23` — The repaired explanation distinguishes screening from refitting and acknowledges all six failed floors. The withholding exception supplies the justification for standing. The absence of a support label alone would not suffice for a `gated` study.
- `projection-thin-cells.md:16–17` and `recorded-before.md:267` — The unsupported “wider or narrower” statement is gone.
- Across 202 CSV records, no duplicate record keys or duplicate IDs within populated lists. Every populated ID checked against the relevant committed rows existed.

### Recomputed counts

| Study and setting | Distinct samples / denominator | Check |
|---|---:|---|
| Bands, `survival_crossfit` | 2/2,400 | 1082, 1778 |
| Bands, `competing_crossfit` | 1/2,400 | 1213 |
| Cluster arm means | 16/1,000 | 7 means and 14 contrasts previously covered |
| Cluster `few_equal_j20` | 1/1,000 | 667 |
| Intermediate `cde_z1` | 2/800 extension | 645, 690. Full denominator 1,200 confirmed |
| Intermediate coverage | 1,116/1,200 or 1,116/1,198 | 99% lower bounds .908848 and .910570 |
| In-sample control | 400/400 + claimed 6,762/6,800 | Extension IDs absent |
| Strata `binary_moderate` | 24/400 | Matches |
| Strata `binary_weak` | 33/400 | Matches |
| Strata calibration | 261, 169, 198, 181 / 14,800 each | Remaining maximum 11. Screen unions match refit unions |
| `regimen_gap` | 151 marked, 146 replaced / 400 | All replacements among marks. Five excluded IDs 104, 122, 259, 264, 352 |
| `rows_sdr` | 2 marked, 2 replaced / 400 | 47, 180 |
| `rows_ltmle` | 17/60,000 | Exact match to one-follower records |
| `packed_ltmle` | 3/200,000 | Exact match to one-follower records |
| Regimen U6, R1 | 5, 8 / 400 each | All previously shown |
| Regimen S5, S7 | 15, 13 / 400 each | Matches |
| Regimen O1, U4, U5, U7, P1 | 0, 1, 1, 0, 0 / 400 each | Matches |
| Remaining screened gated settings | ≤1/400 | Matches |
| Regimen U1, U2, U3 | 76, 54, 98 / 8,000 each | Screen prefixes match |
| Regimen O2, O3, N2 | 147/12,000, 93/11,000, 20/2,000 | Screen prefixes match |
| Regimen U8 | 178/8,000 | 169 previously covered |
| Fold covariance | 174,000 property + 2,000 primary | Eight settings, 16 property gates |
| Fold first-screen overlap | 22/65 | Previously verified, unavailable from this CSV |
| Fold withholding range | 0.3375%–2.4625% | Prints 0.3%–2.5% |
| Fold `500_rows__none`, `__all` | .917621, .915950 | Miss-based lower bounds |
| Fold `strata__value_w2_0`, `__value_w2_1` | .910132, .905994 | Miss-based lower bounds |
| Fold `levels__value_z0`, `five_splits__value` | .912785, .918927 | Miss-based lower bounds |
| Fold verdicts | 10/16 as misses, 16/16 shown | Six failures confirmed |

### Commands

```text
git -C tmle fetch origin claude/project-thread-5upmvk
git -C tmle rev-parse HEAD → e500628002a7854258e77800c3dee9e63885f79b
git -C tmle diff ea485a09a..e50062800 -- tests/canonical tests/diagnostics docs/technical-reference/method-evidence
git -C tmle show HEAD:tests/canonical/<study>/<replicate-file> → scratch Parquet copies
python scan.py → 202 unique records, one missing ID list
python audit.py → matched committed IDs, recomputed coverage and exact binomial bounds
git -C tmle status --short → clean
```

No registered draw, refit or study run.