# Design reviews btilt-1 and btilt-2 (X5 PR 2 step 3, the b-tilt check)

Opus medium, 2026-12-02, on cleverly-tmle `claude/project-thread-6opwy9`.

## btilt-1 (16aaac17): 0 blockers, 2 majors, 4 minors, 3 nits
- Truth checked at three quadrature sizes; cell matches "IPSI truth cell with oracle h and r"; one-step arm is the right comparator; ~0.45 CPU-s a draw.
- Power of the 3-paired-SE rule at 2,000 draws: ~1 at a 0.035 gap, ~0.85 at 0.02; spurious fire ≤ ~0.008 over six effects.
- Major 1: blocks are gated rows but did not decide. Fixed: all 11 rows decide.
- Major 2: no control that the relative rule sees a static-size defect. Fixed: static M20 vs static one-step positive control.
- Minors: refused loops (one-step kept, second reading as misses); discordant counts; streams registered; decision JSON. Nits: duplicate lines, SE weights comment, shared contrasts helper. All fixed in 0aee44d8.

## btilt-2 (0aee44d8): 0 blockers, 1 major, 4 minors
- Control can fire: 400 control draws outside the run's range read M20 iie 0.8925 against one-step 0.940 (z about −6 expected at 1,000 draws); no refusals.
- Major: "control failed" overrode a firing check. Fixed: a firing check decides "weighted"; nothing firing with a missed control is "weighted" with no rerun.
- Minors: control raised to 2,000 draws; streams registered (plan 5.4); no-initial-fit draws documented; guard on an empty reading. Fixed in the following commit.
