Merge after green gates. No further implementation review required.

0 blockers, 0 majors, 0 minors, 0 nits.

X210 repeat on cleverly-tmle codex/x210-coverage, 2167189dc89..f83a8ad0519, checked after the X318 sync at 016e63cc159a4e22e1f668caf10b109662ee2f9b. Plans 7c0760baeb65, rev 2. Scope limited to remediation and affected checks.

## Verified, no finding

- The renamed control Series keeps replicate alignment and one-to-one validation. Shuffled controls preserve the counts. Swapping the triples gives a signed count of -1,996. The three focused tests in test_method_evidence.py passed with warnings treated as errors, including corruptions and opposite discordances. This lean checkout result covers the edits only.
- The stacked table follows the 10,000-draw default and the arm-indexed test's adjusted level (0.94991), 0.005 tolerance, offset margin over four standard errors and strict mutation gap above 0.07. The L3 exception agrees with the earlier recorded-maxima check. Restoring either 0.94910 or the old 0.08 wording in memory failed the documentation test.
- The shared assertions need the corrected figures to describe the existing test. No X210 statistical floor, red owner, exemption, nuisance or verdict changed. X318 additions in shared files are separate from these edits. Relied on the reported post-sync docs-impact pass.
- The draft PR distinguishes the absence of a difference test from the different transformations that prevent attributing the difference to the cutoff alone.

## Findings

None.
