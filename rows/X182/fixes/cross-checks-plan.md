# X182 cross-checks plan: refusal table, A7 horizons, strict p03

Rev 1, 2026-12-09. Probes, not code fixes: each writes a probe under `rows/X182/probes/`, a
result line in `coverage.md`, and a finding file for every miss (fixed in this row, per the
project rule).

## 1. Refusal table against the code (coverage C4, A3)

X145's composition fuzzer has not landed (no `rows/X145/` on plans main, no branch), so X182
does the full cross-check itself rather than wait.

- p16 parses every row of `docs/technical-reference/scope-and-refusals.md` (about 650) into
  (section, composition, stated code). For each row it builds the minimal trigger through the
  public study API, extending p07's builders (point, clustered, longitudinal, survival,
  mediation, replicate, Riesz, refute/sensitivity calls), and records: raises the stated code /
  raises another code / no refusal / not reachable (needs data the probe cannot build).
- Rows already tied to code by `test_refusals.py`, `test_refusal_codes.py` and
  `test_riesz_refusals.py` are read from those tests, not re-probed; dose-response fits are
  exempt (they write no record by design, `DOSE_RESPONSE_MEASURED`).
- Output: `probes/out/p16_refusals.csv`; coverage line with counts. A wrong code or a missing
  refusal is a finding (X182-F15 onward); a "not reachable" row is listed for X145.
- Cost: cloud, minutes per section; no study compute.

## 2. A7 horizons past 5 read experimental

`make_longitudinal` has a fixed horizon, so p17 writes its own wide-format generator (binary
treatment and censoring at each of K nodes, logistic in the previous node's covariate, binary
end-of-study outcome) and fits LTMLE at K = 3, 5, 6 and 8 with GLM nuisances. Expect
`supported` through the studied horizons and `experimental` past them with the horizon named in
the reason; also check the capabilities page's other open A7 claims (survival C-TMLE points
only; continuous-time survival refusing other methods) with the same generator or
`make_survival`.

## 3. Strict p03 (C5): `wald_t` on cells `kinds_of` does not count

21 rows (T37.clustered, T37.few_cluster, G26.clusters_20, 14 T59, 4 G67) license `wald_t` from
`interval_calibration`, `replicate_variance` or `clustered_calibration` cells. First the open
check: do G26 at 20 clusters and T37.clustered report a t-reference interval (fit each and read
`reference_df`)? Then extend the ledger's `kinds_of` and `T_REFERENCE_SLUGS` so those cells count
as `wald_t`, with a test that a red cell there demotes `wald_t`. If T37.clustered (J = 200)
reads the normal reference, its `wald_t` claim is wrong and is a finding. This is a code change
in the minors batch, after X182-F13 (both touch `_support_rows.py`).

## 4. X156-F6 repros: done

Both repros (`X156-F6/f6_classifier_bounded_outcome.py`, `f6_dead_ratio.py`) now raise
`CapabilityError` from `refuse_classifier_outcome` on main (#1042), checked 2026-12-09. Nothing
left.
