from pathlib import Path

ROOT = Path("C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x15/docs")
EDITS = {
    "references.md": [
        (
            "10.1002/sim.3113, was read in its author manuscript and is not cited for the efficiency claim. Its\n",
            "10.1002/sim.3113, was read in its author manuscript. This page does not cite it for the\nefficiency claim. Its\n",
        )
    ],
    "technical-reference/evidence.md": [
        (
            "A fit on data that declares its treatment mechanism estimates the registered targets with the\n"
            "declaration in place of a fitted mechanism, so it adds no registry stem.",
            "A fit on data with a declared treatment mechanism estimates the registered targets. The\n"
            "declaration replaces the fitted mechanism, so the fit adds no registry stem.",
        ),
        (
            "A declared known mechanism\n"
            "is carried on the data, so the bootstrap reads each replicate's own rows of it, and\n"
            "`tests/unit/test_drtmle_missing.py` checks that no replicate fits the treatment learner.",
            "The data carry a declared\n"
            "known mechanism, so the bootstrap reads the declared values of each replicate's own rows.\n"
            "`tests/unit/test_drtmle_missing.py` checks that no replicate fits the treatment learner.",
        ),
    ],
    "technical-reference/longitudinal-tmle.md": [
        (
            "The clever covariate\n"
            "is nonzero only where the plan's history equals the observed one, so the declaration, which\n"
            "describes the observed history, is read where the two agree.",
            "The clever covariate\n"
            "is nonzero only where the plan's history equals the observed one. The declaration describes the\n"
            "observed history, so the fit reads it only where the two agree.",
        )
    ],
    "technical-reference/point-treatment-tmle.md": [
        (
            "The estimate is then\n"
            "consistent for any limit $\\bar Q_\\infty$ of the outcome regression, and its influence curve is\n"
            "exactly $D^*(\\bar Q_\\infty,g_0)$.",
            "The estimate is then\n"
            "consistent for any limit $\\bar Q_\\infty$ of the outcome regression. Its influence curve is\n"
            "exactly $D^*(\\bar Q_\\infty,g_0)$.",
        ),
        (
            "So the ATT score equation and the shipped plug-in, the treated mean of\n"
            "$\\bar Q^*_1-\\bar Q^*_0$, give $\\hat\\psi-\\psi_0=(P_n-P_0)D^*_{\\text{ATT}}(\\bar Q_\\infty,g_0)$ up to\n"
            "the empirical-process term.",
            "The shipped plug-in is the treated mean of $\\bar Q^*_1-\\bar Q^*_0$. With the ATT score\n"
            "equation, it gives $\\hat\\psi-\\psi_0=(P_n-P_0)D^*_{\\text{ATT}}(\\bar Q_\\infty,g_0)$ up to\n"
            "the empirical-process term.",
        ),
    ],
}
for name, edits in EDITS.items():
    path = ROOT / name
    text = path.read_bytes().decode("utf-8")
    assert "\r\n" not in text, name
    for old, new in edits:
        assert text.count(old) == 1, (name, old[:60])
        text = text.replace(old, new)
    path.write_bytes(text.encode("utf-8"))
print("ok")
