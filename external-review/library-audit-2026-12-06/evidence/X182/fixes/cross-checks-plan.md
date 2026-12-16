# X182 cross-checks plan: refusal table, A7 horizons, strict p03

Rev 2, 2026-12-09 (review 1 remediated, see "Review 1" below). Probes, not code fixes: each writes a probe under `external-review/library-audit-2026-12-06/evidence/X182/probes/`, a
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
- Reverse check: every refusal code raised in `src/cleverly` (grep the error constructors and
  their `code=`) appears in the table; a code the table never lists is a finding.
- Output: `probes/out/p16_refusals.csv`; coverage line with counts. A wrong code or a missing
  refusal is a finding (X182-F15 onward). A3 closes as pass when every reachable row passes and
  the "not reachable" rows are each tied to a unit test or listed with the reason they cannot be
  built; it stays pending only for rows with neither.
- Cost: cloud, minutes per section; no study compute.

## 2. A7 horizons (capabilities page)

Horizons are keyed by `len(key.treatment)`. End-of-study rows stop at five nodes
(`G46.tmle.binary_k3/4/5`, in-sample with censoring; only `categorical_k5_crossfit` is
cross-fitted), while about 28 survival rows are supported at six nodes (`G14.survival`, `G15`,
`G17.survival`, `G32.survival`, ...). So `docs/user-guide/capabilities.md:102`'s "three to five times" may itself
be wrong for survival. `make_longitudinal` has a fixed horizon, so p17 writes its own wide-format
generator (binary treatment and censoring at each of K nodes, logistic in the previous node's
covariate, binary end-of-study outcome; a discrete survival variant) and fits LTMLE in-sample
with censoring and GLM nuisances:

- end of study at K = 3, 4, 5: each lands on `G46.tmle.binary_k{K}` `supported`;
- end of study at K = 6 and 8: record the label and the reason as read, not assumed;
- survival at K = 6 (and 7): record the row it reads.

Then compare with the capabilities page claim and file a doc finding if the page understates or
overstates; also check the page's other open A7 claims (survival C-TMLE points only;
continuous-time survival refusing other methods).

## 3. Strict p03 (C5): `wald_t` on cells `kinds_of` does not count

21 rows (T37.clustered, T37.few_cluster, G26.clusters_20, 14 T59, 4 G67) license `wald_t` from
`interval_calibration`, `replicate_variance` or `clustered_calibration` cells. First an exact
check of the reference each reports, by fitting a witness per row and reading `reference_df`:

- T37.clustered: 190 (its row comment, `_support_rows.py:812` on main: J - V degrees of freedom at every
  cluster count, t_190 at 200 clusters in 10 folds), though the generic `cluster_reference_df`
  returns the normal reference at 40 clusters and above: a normal reference here is a finding;
- G26.clusters_20: 18 (J - 2); T37.few_cluster: 20 (its stated J - V);
- the 14 T59 and 4 G67 rows: the df their limits text states (replicate design df for T59).

Then extend the ledger's `kinds_of` and `T_REFERENCE_SLUGS` so those cells count as `wald_t`,
with a test that a red cell there demotes `wald_t`. Code change in the minors batch, after
X182-F13 (both touch `_support_rows.py`).

## Review 1 (Opus medium, 2026-12-09, Rev 1 at 67f31f5)

Findings 5 (major, A7 premise holds only for end-of-study; survival goes to six nodes), 6 (major,
T37.clustered should report t_190; check all 21 rows exactly) and 7 (minor, when A3 closes; add
the reverse check) adopted above.

## 4. X156-F6 repros: done

Both repros (`X156-F6/f6_classifier_bounded_outcome.py`, `f6_dead_ratio.py`) now raise
`CapabilityError` from `refuse_classifier_outcome` on main (#1042), checked 2026-12-09. Nothing
left.
