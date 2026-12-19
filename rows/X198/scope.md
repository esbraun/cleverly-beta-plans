# X198 Align quickstart confidence limit rounding

Priority audit row · S4 · [EFA-013, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/d6416dc457dedf7e17c39f58b7917540b1c7bae6/external-review/external-follow-up-audit-findings.md#L683) · docs

## Evidence

The README and `reading-output.md` show an upper limit of 1.603. The audited source and wheel
produce 1.6035318140544506, displayed as 1.604. This rounding difference leaves the conclusion
unchanged.

The [audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) is pinned to `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.
- [`probes/A/pages.py`](https://github.com/esbraun/cleverly-beta-plans/blob/d6416dc457dedf7e17c39f58b7917540b1c7bae6/external-review/external-follow-up-audit/probes/A/pages.py)
- [`probes/A/reading.py`](https://github.com/esbraun/cleverly-beta-plans/blob/d6416dc457dedf7e17c39f58b7917540b1c7bae6/external-review/external-follow-up-audit/probes/A/reading.py)

## First step

Compare the README and reading guide with the seeded summary. Run the seeded example and compare
the README prose, table and guide at their stated precision. Coordinate the README with X188.

## Acceptance criteria

- Align the displayed endpoints with the example’s rounding, or use fewer decimals consistently. The
  audited ATE is 1.513 with interval [1.422, 1.604] at three decimals.
- Verify the source and wheel output at display precision. Allow harmless numerical variation without
  pinning dependencies or changing the estimator.
