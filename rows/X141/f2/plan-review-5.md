# Review 5 of `rows/X141/f2/plan-fable.md` rev 5 (commit `f6245f26`)

Reviewed 2026-12-16. No repository was modified. The probe is in
`/tmp/claude-0/-home-user/f935d3b4-3588-519d-b6a5-621bd462ab68/scratchpad/f2review5/p1.py`.

**Verdict: implement.** 0 blockers, 0 majors, 1 minor, 2 nits. The minor and the nits can be
fixed during implementation.

## Review 4's items

- **Major: closed.** Rev 5 keeps only part 1 of the fix, the Newton start. In review 4 that
  part alone certified penalties 94-99, and test 7c's one control (Newton started from
  feature-sign's output) fails at penalty 94.
- **Part 1 does not move results here.** On the 24 fuzz selections where part 2 had moved fold
  risks (binary, near-duplicate, sum and one-hot designs), part 1 alone changed no chosen penalty,
  no selected set and no risk beyond `1e-12` (`p1.py`).
- **Minor 1: closed.** It no longer applies under option (a).
- **Minor 2: closed.**
  - A just-entered column with the wrong sign bails. That cannot loop: the bail ends the segment,
    the penalty is certified by today's route, and the homotopy restarts from the certified point.
  - Any other zero-coefficient active column with the wrong sign leaves at time 0, behind a
    same-penalty bar.
  - Such columns arise only rarely: the homotopy's own steps give exact zeros only at entry, and
    a rebuild takes only the nonzero columns. The bar is still enough to prevent a 0-length loop.
- **Nit: closed in the finding.**

## New items

- **Minor.** X141-F1 now says the change "moves a result only where feature-sign's output was
  worse than its input, which on a certified path means it diverged". The first half is right.
  The second half is overstated. Feature-sign can stop at its 64-step cap at a point whose
  residual is above the input's, without diverging. Newton then starts from the input instead,
  and returns a different certified point at the certifier's precision. Say "where feature-sign
  ended worse than its input (diverged or stalled)". C1 covers it either way.
- **Nit.** Section 3.1 still says "returns `|x| = 1.6e24`". Use the finding's wording: of order
  `1e24`.
- **Nit.** Step 5 says "There is no re-entry bar" and then adds a narrow one. Say "no general
  re-entry bar".

## Remediation

The minor and both nits are fixed in place (finding wording, section 3.1 magnitude, "no general re-entry bar").
