# Attack and amended feasibility

06:14:28–06:18:09, longer than the interval prototype (06:13:19–06:14:28).
grid.py, grid.txt compare conditional exact sums without leverage on a wider grid.
The sharper cutoff |a| > s leaves .908 at 25 vs 475, risks .70 and .98.
Use 2|a| > s, the .80 boundary of a single binomial arm, as the final rule
(three.txt, oracle3.txt). Min .9351 in the high grid, .9401 ordinary.
Feasibility still passes. Gains .071/.065/.10645, oracle .08733/.085/.10710
on rare/rare_r/trial_15, versus needs .048/.04125/.09129. Confirmation stream
trial_15b .84594 to .95719 all, .88431 to .99837 shown supported.
Ordinary +1.26% mean log length, no change at low. 99/2301 supported move.
routes.py tests the threshold and mirror, repeats, weights, bootstrap, saves,
one-value and failed cases. A singleton cluster slipped through the count
check (.946619 vs .966612 lower). Exclude on declared cluster as well.
The custom ratio row only compares identical local curves. Its function
is unknown and stays on its own rule.
