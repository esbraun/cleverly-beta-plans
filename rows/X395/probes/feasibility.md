# Early challenge 2a.1, before design of the implementation

First apply the X352 log skew t to every shown ratio (full.txt), then keep it
only if |acceleration| > log SE (select.txt). Use today's leverage t as a cap
on df. compare.py verifies the old log endpoints to 1e-11 before comparing.

Can the latter rule recover nominal .95 on the primary failure laws, keeping
today's losses? The oracle knows the risks and allocation and substitutes the
population second through fourth curve moments in the selection and reference.
It floors the reported SE at the true first-order SE inside that branch.
No shrinkage, same point, losses, leverage cap and residual widening.

| law | today, all attempts | gain needed | oracle gain | selective gain | unconditional gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| rare | .902 | .048 | .0873 | .071 | .071 |
| rare_r | .90875 | .04125 | .085 | .065 | .065 |
| trial_15 | .85871 | .09129 | .10710 | .10613 | .10677 |

Pass. Not an upper bound. At tiny the population switch stays off (.940)
but the sample switch catches high estimates on short curves (.986).
The ordinary panel pays 7.91% more log length and loses 4.26 percentage
points of rejection under blanket widening. At low, 23.4% becomes 0.
Select changes 31/2396, log length +.46%, rejection -0.33 points, all
on the small .8/.8 arm. Proceed with selective widening.
