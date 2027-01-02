from tests.unit.test_documentation_links import (
    LINKED,
    ROOT,
    links,
    readable,
    unresolved,
)

expected = "../user-guide/reading-output.md#cautions -- no heading anchors at #cautions"
for p in LINKED:
    if ROOT / "docs/examples" in p.parents or p.name == "example-notebooks.md":
        broken = unresolved(p, links(readable(p)))
        if broken:
            print(p.relative_to(ROOT), *broken)
        assert set(broken) <= {expected}, broken
