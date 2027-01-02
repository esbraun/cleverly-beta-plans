from pathlib import Path
p=Path('tmle/docs/technical-reference/inference.md')
s=p.read_text()
a=s.index('For PAR take the largest')
b=s.index('Divide each arm',a)
s=s[:a]+r'''For both targets, keep the largest $q\sum_{cut}M/\sum w$ as a minimum
reach. With responders, PAR uses only this bound. PAF also considers the
absolute signed-average change in the fraction described above.

On a cut with no responders, replace risks at each endpoint, 0 and 1,
using the same endpoint across folds. Allow sampling error to act in the
same direction as the displacement. For each of $k$ folds, sum the
reference and natural curves within unit $j$ and divide by that fold's
row count to obtain $I_{jf},N_{jf}$. A pooled solve has one fold.
Use the normal quantile $z$ even under a $t$ reference.

For PAR, also consider squared reach $(d+zs)^2-(zs)^2$, where

$$
d=\left|\frac1k\sum_f [(O'_f-B'_f)-(O_f-B_f)]\right|,\qquad
s^2=\sum_j\left[\frac1k\sum_f(N_{jf}-I_{jf})\right]^2.
$$

Average signed changes before taking the absolute value. The difference
has the same slopes at either endpoint, including at zero natural risk.

For PAF use the fraction's change $d$ and also consider squared reach
$(d+zs')^2-(zs)^2$, where

$$
s^2=\sum_j\left[\frac1k\sum_f
(-I_{jf}/O_f+B_f N_{jf}/O_f^2)\right]^2.
$$

Use the moved means with the same curves for $s'$. A nonfinite extra
reach contributes nothing.

'''+s[b:]
p.write_text(s)
p=Path('tmle/docs/technical-reference/policy-ratio-interval.md')
s=p.read_text().replace('''treatment and covariate group. A small group with no responses can widen
PAF limits severalfold because moving the risks can also increase sampling
error.''','''treatment and covariate group. When nobody in a group responds,
both intervals allow for sampling error beyond the change in fitted risk.
PAF intervals can widen severalfold because moving the risks can also
increase the sampling error.''')
s=s.replace('A second study measures the revised interval.', '''In the independent review's exploratory fits with 500 clusters of four,
the median PAR interval was 1.31 times as wide as before the clustered
allowance on `small12` (300 fits), 1.70 times on `small20` (250 fits)
and 1.14 times on `small8` (300 fits). With 200 clusters of ten and 5%
reference risk, the median ratio was 1.00 under good overlap and 1.30
under poor overlap (100 fits each).

A second study measures the revised interval.''')
p.write_text(s)
