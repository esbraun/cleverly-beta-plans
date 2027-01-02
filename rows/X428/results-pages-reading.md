# X428: reading of the results pages

2027-01-02. Independent reading of cleverly-tmle 8a0e9d8a on d820b84b. Every number was recomputed from the committed rows.

**Not clear for merge.**

(a) Recomputed 152,000 rows, zero missing intervals, 31/31 gates clear. Published X428 numbers agree with the rows, including rounding.  
(b) Both release changes appear once, but the exploratory width figures and sampling-noise explanation are lost.  
(c) Mutation tests expose false passes. The genuine lean checkout skips correctly.  
(d) Sample-size, control and outcome qualifications need tightening.

**Blocker**
- `test_x428_design.py:180–187,199–212` — 0.92→0.91, truth 0.0051→0.0052 and an always-true verdict pass. Add `assert hashlib.sha256(Path(x428.__file__).read_bytes()).hexdigest() == record["study_module_sha256"]["tests/studies/x428.py"]` and independently pin the manifest digest.
- `test_x428_design.py:190–205` — rehashed duplicate indices, inverted hits and altered cell-14 truths pass. Add `assert np.array_equal(rows.i, np.concatenate([np.repeat(np.arange(n), 2) for n in x428.SIZES]))`, check stored hits before overwriting, and include `cost` with B=.05, O≈.06455823869.

**Major**
- `evidence.md:135–141` — missing required 99% intervals. Add “With both outcomes, PAR and PAF covered 67.7% (63.9–71.3%) and 68.0% (64.2–71.7%). Without the allowance, coverage was 21.5% (19.8–23.2%) and 28.4% (26.6–30.2%) overall, and 71.0% (67.3–74.4%) and 70.2% (66.6–73.7%) among 1,112 with both outcomes.”
- `evidence.md:119–130` — 12,000 versus 4,000 in control 16. Use “Only cell 15 has 12,000 samples. Poor overlap uses 200 clusters of ten. In `small12`, 1.2% have W=1 and 2% of treated members respond.”
- `evidence.md:143–147` — add “Extrapolation PAR covered 17/24. Small12 PAF covered 11,245/12,000 (99% interval 93.1–94.3%, MCSE 0.22 percentage points), with 666 misses below and 89 above. Cautions were unavailable.”
- `releases.md:48–54,69–76` — restore “Empty groups now include sampling noise. Earlier exploratory median width factors were 2.92 for treated risk and 1.26/1.43 for clustered PAF at 200/50 clusters.” Keep these separate from registered results.

**Minor**
- `rows/X428/study-reading.md:25,28` — replace “68.1%” with “68.0%” (722/1,061), and “does not touch those fits” with “One of 24 extrapolation PAF intervals widened.”
