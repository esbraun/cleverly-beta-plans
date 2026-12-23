Merge after fixes

Blockers 0, majors 0, minors 0, nits 0.

X288 repeat implementation review, cleverly-tmle 55c38b040a5..43f07b70b4e. Static review of the CI remediation only.

## Verified, no finding

- For the 21-column, 500-row fixture, the point summary now passes its fit notes to the band formatter. With a width note present, the experimental joint note drops the matching member width passage through its advice. The fit advice, full settings explanation and separate bootstrap wording remain. The joint coverage target, level and row count still print even when width was the only reason.
- The helper matches the generated wide and unread openings and both outcome bounds variants. The formatter works on a copy and only uses members supplying inference. Distinct reasons before and after that passage survive. Standalone bands and the longitudinal caller retain their own explanations.
- The original short and full count checks remain intact. The added regression would fail if the formatter discarded either surrounding reason, retained the duplicated explanation, changed the saved reason or suppressed the standalone width opening. No shared check was weakened and no exemption was added.

## Findings

None. GCP verification pending. No tests or studies run in this review.
