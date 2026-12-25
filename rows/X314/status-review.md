Merge after fixes for the status and translation slice only. 0 blockers, 0 majors, 1 minor, 0 nits.

## Scope

Reviewed the individual patches on `codex/x314-treatment` at `c9d4095755d`,
`99f9e185ac6` and `e7b77d857bc` against the legacy, adaptive and missing
safety plans. Static review only. The owner reports 33 passing status and
refusal cases. No runs, no hold change. Caller integration, including
partial-key returns, replay and end-to-end saved fits, remains separate.

## Verified, no finding

- A missing DR composite or joint product retains its machine component and
  DR code. A named incremental or projection failure carries its method,
  component and readable stage. AdaptiveIPTW uses the required sentence.
  Data errors pass through. The worker pickle fixture checks the original
  reason, rejected and safe diagnostics and outer draw identity. A distinct
  inner identity survives. The serializable cause is the record itself.
- For failed columns 1 and 4 the later DR failure wins over the shared code.
  Both indexed records remain on the replicate object, independently of the
  displayed status. A failed column prevents a finite refit variance. The
  warning reads the resulting statuses. A previously withheld estimate stays
  out of the refit matrix and keeps its restriction and the targeting records.
- The inference table row matches the new withheld parameter status. The
  shared registry test must pin the new position and the absence of a roadmap
  route for a sample failure. Both assertions check the actual record, and
  the new code participates in the withheld tests. No exemption from a
  validation gate, floor change or red-cell acceptance. List both shared
  test edits in the PR.

## Finding

**Minor M1.** `docs/technical-reference/inference.md:1925-1926` and
`src/cleverly/inference/replicate.py:32-34,1012,1101` still promise
`replicate_refit_plugin` for any raised refit. A structured targeting
exception in column 1 instead selects the applicable unsafe status as the
new test shows. Qualify those statements to describe the generic fallback
and the precedence of structured targeting failures. Keep the no-drop rule.

## Response

| Finding | Adoption |
| --- | --- |
| M1 | a6ba68fc361 qualifies fallback wording in both files. Structured targeting failure takes precedence. |
