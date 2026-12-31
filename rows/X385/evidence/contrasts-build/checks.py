"""Check paired outputs and summarize the small, path-free parts of test logs."""

from pathlib import Path
import re
import sys

root = Path(__file__).parent
logs = Path(sys.argv[1])


def lines(name):
    return (logs / (name + ".log")).read_text(encoding="utf-8-sig").splitlines()


def tail(prefix):
    return [x for x in lines(prefix) if x.startswith("FAILED tests/")]


def diagnostics(prefix):
    return sorted(re.sub(r":\d+:", ":", x).replace(chr(92), "/") for x in lines(prefix))


def prose(name):
    return set(re.sub(r":\d+ ", " ", x) for x in lines(name) if x.startswith("docs/"))


for name in (
    "bunit",
    "tunit",
    "more",
    "bstat",
    "tstat3",
    "regset0",
    "regset1",
    "regset2",
    "blint",
    "tlint",
    "bfmt",
    "tfmt",
    "bmypy",
    "tfinalmypy",
):
    print(name, lines(name)[-1])
assert len(tail("bunit")) == 4 and not tail("tunit")
print(*tail("bunit"), sep="\n")
assert tail("bstat") == tail("tstat3")
print("static failures identical", len(tail("bstat")))
print(*tail("bstat"), sep="\n")
assert diagnostics("bmypy") == diagnostics("tfinalmypy")
print("reduced mypy diagnostics identical after excluding line numbers")
assert not prose("finalprose") - prose("baseprose")
print("prose findings", len(prose("baseprose")), len(prose("finalprose")), "no new rule findings")
for a, b in [("base-controls.out", "now-controls.out"), ("now.tsv", "verify.tsv")]:
    assert (root / a).read_bytes() == (root / b).read_bytes()
    print(a, b, "identical")


def results(label):
    return dict(x.split("\t", 1) for x in (root / (label + ".tsv")).read_text().splitlines())


before, after = results("off"), results("now")
assert before.keys() == after.keys() and len(after) == 1953
assert [k for k in before if before[k] != after[k]] == ["policy_pair/1955"]
valid = [v for v in after.values() if not v.startswith("lost")]
print(
    len(after),
    "paired keys",
    len(valid),
    "restored",
    sum(int(x.split()[1]) for x in valid),
    "covered",
)
assert (root / "mutations.out").read_text().splitlines().count("restored pass") == 16
print("16 mutations removed and tests green")
