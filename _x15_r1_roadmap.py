from pathlib import Path

path = Path("C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x15/docs/roadmap.md")
text = path.read_bytes().decode("utf-8")
assert "\r\n" not in text


def sub(old: str, new: str) -> None:
    global text
    assert text.count(old) == 1, old[:60]
    text = text.replace(old, new)


sub(
    "| 2 | Replicate-weight designs | source audit | weighted-law variance construction | [X2](#x2-replicate-weight-designs) |\n",
    "| 2.1 | Replicate-weight designs | source audit | weighted-law variance construction | [X2](#x2-replicate-weight-designs) |\n"
    "| 2.2 | Efficient known-score ATT and ATC | published support; pending source read | X15 | [X35](#x35-efficient-known-score-att-and-atc) |\n",
)
sub(
    """### X5. Natural and interventional mediation effects
""",
    """### X35. Efficient known-score ATT and ATC

On data that declares its treatment mechanism, the shipped ATT divides by $g_0$ and reports the
treated mean of $\\bar Q^*_1-\\bar Q^*_0$. That curve is not the efficient one when the propensity
score is known. Hahn (1998) gives a smaller ATT bound for a known score than for an unknown one. By
the remainder algebra of the
[known treatment mechanism](technical-reference/point-treatment-tmle.md#known-treatment-mechanism)
section, the g-weighted plug-in $P_n\\{g_0(\\bar Q^*_1-\\bar Q^*_0)\\}/P_n g_0$ has the smaller curve.
The ATC is the mirror image. No pinned comparator implements it. R `tmle` and the `tmle3`
`Param_ATT` both fluctuate $g$, so their ATT has the unknown-score curve. The item therefore follows
the beta.

| item | contract |
| --- | --- |
| base result | Hahn (1998), *Econometrica* 66(2):315–331, Theorems 1 and 2. [References](references.md) records that only the abstract was read. Read Theorem 2 first-hand before the row starts |
| step | the g-weighted plug-in at $g_n=g_0$, with the remainder algebra of the shipped known-mechanism ATT |
| estimator choice | an option on the known-mechanism ATT and ATC. The shipped treated-mean form stays the default |
| comparator | none. The study cells compare with the truth only |

Acceptance:

- an exact-law test of the curve of the g-weighted plug-in;
- a variance witness: on a law where the score carries information, the reported standard error is
  below the standard error of the shipped form;
- truth-only registered study cells.

### X5. Natural and interventional mediation effects
""",
)
path.write_bytes(text.encode("utf-8"))
print("ok")
