from pathlib import Path

p = Path("C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x20/docs/technical-reference/inference.md")
s = p.read_text(encoding="utf-8")


def sub(old: str, new: str) -> None:
    global s
    assert s.count(old) == 1, old[:80]
    s = s.replace(old, new)


sub(
    """The bootstrap spread is the sample standard deviation of the replicate estimates. A standard error
is an inference claim, so a non-inferential status publishes that number as `bootstrap sd`.""",
    """The bootstrap spread is the sample standard deviation of the replicate estimates. A standard error
is an inference claim, so a non-inferential status publishes that number as `bootstrap sd`.
`BootstrapSummary.inferential` records whether a registered study licenses the percentile interval
for the fit that produced it. When it is `False`, the bootstrap columns take the diagnostic names
at every status. `bootstrap_column` in `inference/influence.py` applies both conditions.""",
)
sub(
    """Risk ratios, odds ratios, and user contrasts propagate the joint influence curve by the delta
method. A ratio's curve is the delta-method transform of the levels' curves, and the technical
reference records that as an exact identity rather than as an approximation. Ratio intervals are
built on the log scale and exponentiated.
""",
    r"""Risk ratios, odds ratios, and user contrasts propagate the joint influence curve by the delta
method. A ratio's curve is the delta-method transform of the levels' curves, and the technical
reference records that as an exact identity rather than as an approximation. Ratio intervals are
built on the log scale and exponentiated.

Let $h$ be a smooth function of the estimates $\hat\psi$, with gradient $\nabla h$ and joint curve
$IC$. Let $f$ be a monotone transform with derivative $f'$. The table gives each construction.

| construction | estimate | curve on the inference scale | interval |
| --- | --- | --- | --- |
| `contrast(h, names)` | $h(\hat\psi)$ | $\nabla h^\top IC$ | $h \pm z\,se$ |
| `contrast(h, names, scale="ratio")` | $v = h(\hat\psi) > 0$ | $\nabla h^\top IC / v$, the chain rule for $\log$ | $\exp(\log v \pm z\,se)$ |
| `contrast(h, names, transform=f)` | $h(\hat\psi)$ | $f'(h)\,\nabla h^\top IC$ | the sorted pair $f^{-1}(f(h) \pm z\,se)$ |
| `ratio(a, b)` | $\psi_a / \psi_b$ | $IC_a/\psi_a - IC_b/\psi_b$ | $\exp(\log\psi \pm z\,se)$ |

The transform row is `ci(contrast = list(f, f_inv, h, fh_grad))` of R `drtmle` 1.1.2
(`R/confint.R`, lines 146 to 167). `drtmle` takes the gradient of $f \circ h$. This package takes
$\nabla h$ and $f'$ and applies the chain rule. The limits are sorted after the inverse map, so a
decreasing $f$ gives an ordered interval. `drtmle` does not sort them. `Transform.log()` and
`scale="ratio"` give the same standard error, interval and p-value bit for bit. A `Transform` built
from lambdas does not pickle. A fit never stores a transformed estimate.

`estimate.wald_test(null=c)` reports $z = (\tilde\psi - \tilde c)/se$ and $p = 2\Phi(-|z|)$, with
both values on the inference scale. For a ratio $\tilde c = \log c$, so $c$ must be positive. For a
transformed estimate $\tilde c = f(c)$. This is `wald_test(null = )` of R `drtmle` 1.1.2
(`R/test.R`, lines 85 to 183). `pvalue` is `wald_test().pvalue` at the default null: 0 for a level,
difference or fraction, and 1 for a ratio. A non-inferential estimate refuses `wald_test` as it
refuses `pvalue`.

`tests/unit/test_contrast_conveniences.py` checks each row against a longhand statement. It also
runs one mutation control for each transform and gradient.
""",
)
sub(
    """Bootstrap configuration is refused for engines that cannot implement it. An engine does not
accept and then discard this configuration.""",
    """Bootstrap configuration is refused for engines that cannot implement it. An engine does not
accept and then discard this configuration. `TMLE` and `LTMLE` both take `n_bootstrap=`, and each
replicate refits the whole estimator. The
[longitudinal bootstrap contract](longitudinal-tmle.md#the-full-refit-bootstrap) states what a
replicate resamples and refits. The
[full-refit bootstrap study](method-evidence/full-refit-bootstrap-and-derived-contrasts.md)
measures the percentile interval with correctly specified GLM nuisances at $n = 1000$. No result
covers a data-adaptive nuisance.""",
)
p.write_text(s, encoding="utf-8", newline="\n")
print("ok")
