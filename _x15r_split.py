"""Split the three over-long paragraphs."""

from pathlib import Path


def ed(path, a, b):
    p = Path(path)
    s = p.read_bytes().decode("utf-8")
    assert s.count(a) == 1, (path, a[:60], s.count(a))
    p.write_bytes(s.replace(a, b).encode("utf-8"))


ed(
    "docs/technical-reference/inference.md",
    "The\ninterval is therefore not conservative. A fit that still estimates",
    "The\ninterval is therefore not conservative.\n\nA fit that still estimates",
)
ed(
    "docs/technical-reference/method-evidence/known-node-mechanisms-ltmle.md",
    "each replication, and these draws differ from the primary draws. The first cell declares every\nfactor.",
    "each replication, and these draws differ from the primary draws.\n\nThe first cell declares every\nfactor.",
)
ed(
    "docs/technical-reference/point-treatment-tmle.md",
    "point treatment, that is complete data with no `intermediate=`. With $g=g_0$",
    "point treatment, that is complete data with no `intermediate=`.\n\nWith $g=g_0$",
)
print("ok")
