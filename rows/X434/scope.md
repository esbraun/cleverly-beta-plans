# X434: the t factor only on the estimated variance

Found on 2027-01-02 by the [build review of X426](../X426/independent-build-review.md).

**What happens.** When few clusters decide an estimate, its interval uses a t quantile. The quantile multiplies the whole variance, the allowance for groups with few outcomes included. In the grouped `extrap` law of `mar_hidden`, three of six fits had 1 degree of freedom, and the interval of a risk read -3.1 to 3.2 (main: -.06 to .11). Without clusters such an allowance gives about 0 to .9.

**Why.** The allowance is a bound on a move, turned into a variance by dividing by the normal quantile z. It is not estimated, so it has no degrees of freedom.

**Severity.** S3. No interval is too short. Some are so wide that they say nothing.

**The work.** Use half-length `sqrt(t^2 V + z^2 A)`, with V the estimated variance and A the allowance, in every reader: limits, tests, MOVER differences, grids of levels. It concerns the allowances of X399, X424, X426 and X428 and the older ones. Show that coverage with few clusters holds in the grouped cells of their studies.
