"""Check the pending heading as an integration fixture without editing the guide."""
from tests.unit import test_documentation_links as links
from pathlib import Path
guide = links.ROOT / "docs/user-guide/reading-output.md"
targets = [(p, links.links(links.readable(p))) for p in links.LINKED]
def failures():
    return [(p.relative_to(links.ROOT), f) for p, refs in targets
            for f in links.unresolved(p,refs)]
print("Actual broken links", len(failures()))
original = links.ANCHORS[guide]
try:
    links.ANCHORS[guide] = set(original) | {"cautions"}
    wrong = failures()
    print("With planned heading",len(wrong))
    for p,f in wrong:
        print(p,f)
    assert not wrong
    links.ANCHORS[guide] = set(original) - {"cautions"}
    missing = failures()
    assert missing and all("reading-output.md#cautions" in f for _,f in missing)
    print("Heading removed", len(missing), "detected")
finally:
    links.ANCHORS[guide] = original
print("Fixture restored")
