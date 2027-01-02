# X434: reading of the stopped plan

2027-01-02, [plan report](plan-report.md). **Agreed: close the row without a change to the library.**

My scope was wrong in one point. I took the allowance for a bound without sampling error. Only the move is one. The noise on top of it and the credit are estimated from the same few clusters, and the cross term `2Dz s` needs the t quantile too. I reran the exact enumeration for three and four clusters: with four it gives .998 for today's interval, .911 for the split I proposed and .919 for a split by parts, as reported.

A rule that puts t on the noise alone, `D + t s`, would be right when the bound is reached. It would shorten a few very wide intervals of fits with 1 or 2 degrees of freedom, and it changes ordinary fits by less than a tenth. That is not worth a rule of its own. What remains is one sentence in the docs: with very few deciding clusters a widened interval can reach far beyond the possible range, and it is then no information. It goes into X426's pull request.
