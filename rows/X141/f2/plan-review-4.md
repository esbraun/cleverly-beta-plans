# Review 4 of `rows/X141/f2/plan-fable.md` rev 4 (commit `074633eb`) and X141-F1

Reviewed 2026-12-16. No repository was modified. Probes are in
`/tmp/claude-0/-home-user/f935d3b4-3588-519d-b6a5-621bd462ab68/scratchpad/f2review4/`.
`fix.py` prototypes both parts of the fix. `part2.py` measures part 2's effect on fuzz designs.

**Verdict: amend.** 0 blockers, 1 major, 2 minors, 1 nit.

## The X141-F1 fix is confirmed

The prototype is in `fix.py`:
- **Part 1:** `_lasso` starts Newton from whichever of feature-sign's input and output has the
  smaller residual.
- **Part 2:** `_feature_sign` returns its current point when `factor.follow` fails (a pivot below
  the rule) or when the target is not finite.

On `bad_fold4.pkl`, with the homotopy off and both parts in place, every penalty is certified.
Penalties 94-99 go through Newton with KKT/slack 0.93, 0.58, 0.02, 0.31, 0.23 and 0.40, and
`|x|` from 9.4 to 10.4. Today's code still fails at 94 (KKT/slack `1.2e21`, `|x| = 3.7e24`).

The previous review's major is closed. Minors 1-3 and the nits are closed, apart from the new
items below.

## M1. Test 7c's two mutation controls cannot fail, because each part of the fix repairs the probe alone

On the same probe:

| variant | result |
| --- | --- |
| both parts | certified, worst KKT/slack 0.928 |
| part 1 only (control 2: "feature-sign accepts the singular step") | **certified**, 0.925 |
| part 2 only (control 1: "Newton from feature-sign's output") | **certified**, 0.928 |
| neither (today) | fails at penalty 94 |

Each control removes one part, and the other part restores certification. So both controls
pass, and the test cannot show either part is load-bearing. This is the "a component that can
vanish needs a witness" rule in CLAUDE.md.

Fix, either:
- **(a) Keep only part 1.** It is sufficient, and it is the smaller change (see minor 1). Its
  single control, Newton from feature-sign's output, then fails at penalty 94.
- **(b) Keep both parts and test each at its own level.**
  - Part 2 as a `_feature_sign` unit test on the probe: the output stays bounded. Its mutation
    (accept the singular step) returns `|x| ~ 1e24`.
  - Part 1 as a `_lasso` unit test with `_feature_sign` patched to return a far, non-optimal
    point. Newton must start from the input and certify. Its mutation (start from the output)
    fails.
  - Keep the end-to-end probe as a regression test, with a "neither part" control.

## Minors

1. **"The change can move a result only where today's code refused or diverged" is false for
   part 2.**
   - Today, feature-sign's `_active_solve` handles degenerate blocks that it then solves
     successfully. Part 2 stops there and hands the penalty to Newton.
   - On 24 fuzz selections (binary, near-duplicate, sum and one-hot designs), part 2 changed no
     choice. But on 5 near-duplicate designs it moved fold risks by `1e-10` to `1.1e-9` relative
     where today succeeded (`part2.py`).

   Correct the sentence in X141-F1 and in 3.1: "results move at the certifier's precision on
   degenerate blocks; C1 covers the registered studies". Option (a) of M1 avoids this.
2. **The new sign rule can cycle and use up the path's knot cap.**
   - A just-entered column with `sign(w_j) != s_j` leaves at time 0. It then has
     `r_j = s_j lam`, so it gets entering time 0 again with the same `w`. That is a 0-length
     enter/leave loop that ends only at the knot cap.
   - The cap is per path (`8 q + 100`), so one such loop disables the homotopy for the rest of
     the path.
   - I proposed this rule in review 2, so the flaw is mine.

   Fix: a column that left by the sign rule may not enter again at the same `lam` (a narrow bar
   for this case only). Or go back to rev 3's bail for a mismatch on a just-entered column, and
   keep leave-at-0 for older active columns.

## Nit

The finding quotes `|x| = 1.6e24` and KKT `7.7e8`, but `repro.py` prints a feature-sign `|x|` of
`3.7e24`, a feature-sign KKT of `1.7e9`, and a `_lasso` KKT of `7.4e8` on this box. Quote what
the repro prints, or say that the figures vary by machine.

## Remediation (plan rev 5, 2026-12-16)

- Major: option (a). Only the Newton-start part of the X141-F1 fix is kept; test 7c has one mutation control, which fails at penalty 94.
- Minor 1: moot under (a); the finding's wording now says when a result can move.
- Minor 2: a just-entered column with the wrong direction sign bails again (restart from a certified point). Any other zero active column with the wrong sign leaves at time 0, with a narrow bar on re-entry at the same penalty.
- Nit: the finding quotes the order of magnitude and both observed values.
