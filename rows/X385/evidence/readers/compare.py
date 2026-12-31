"""Compare the two shell runs, store concise output and check page bytes."""
from hashlib import sha256
from pathlib import Path
import re

root = Path.cwd()
out = Path(__file__).parent
results = []


def lines(tree, job):
    return (root / "tmp" / f"{tree}-{job}.txt").read_text(encoding="utf-8-sig").splitlines()


def write(name, content):
    text = "\n".join(content) + "\n"
    assert not re.search(r"(?i)[a-z]:[\\/]",text)
    assert len(text.encode()) < 1_000_000
    (out / name).write_text(text, encoding="utf-8", newline="\n")


def failed(tree, job):
    return [s for s in lines(tree, job) if s.startswith("FAILED ")]


for job in ("red","studies","prov","band","static","check","format","mypy","verdicts"):
    for tree in ("base","tmle"):
        results.extend([tree+" "+job,lines(tree,job)[-1]])
        results.extend(failed(tree,job))
for job in ("static","band"):
    assert sorted(failed("base",job)) == sorted(failed("tmle",job))
for job in ("fast","adjacent","mutations","inventory","diagnostics","bands","prose1","prose2"):
    results.extend([job,lines("tmle",job)[-1]])
    if job == "bands":
        output = lines("tmle",job)
        results.extend(output[next(i for i,line in enumerate(output) if line.startswith("bands 2400")):])
    if job in ("inventory","diagnostics"):
        results.extend(lines("tmle",job)[:-1])
    if job == "mutations":
        results.extend(failed("tmle",job))
        results.extend(s[:155] for s in lines("tmle",job) if s.startswith("E   ") and not s.startswith("E    "))
        assert not any("TypeError:" in s for s in lines("tmle",job))
        assert len(failed("tmle",job)) == 23
for tree in ("base","tmle"):
    data = lines(tree,"verdicts")
    assert sum(s.startswith("page ") and s.endswith("moved []") for s in data) == 6
    write("second-"+tree+"-verdicts.txt",data)
assert [s for s in lines("tmle","verdicts") if not s.startswith("page ")] == [
    s for s in lines("base","verdicts") if not s.startswith("page ")]
for slug in ("learned-rule-in-sample","learned-rule-optimal-value","learned-rule-ovb-limits",
             "learned-rule-strata","repeated-outcome-sdr","thin-node-supplement"):
    path = Path("docs/technical-reference/method-evidence") / (slug+".md")
    pages = [(root / tree / path).read_bytes() for tree in ("base","tmle")]
    sections = [re.findall(rb"<!-- generated:.*?<!-- /generated -->", p, re.S) for p in pages]
    assert sections[0] and sections[0] == sections[1]
    assert (pages[0] != pages[1]) == (slug in ("thin-node-supplement","learned-rule-in-sample"))
    results.append(f"{slug} {len(sections[0])} identical generated blocks "+sha256(b"".join(sections[0])).hexdigest())
write("second-checks.txt",results)
print("All verdict digests and generated sections match. Same static and band failures.")
