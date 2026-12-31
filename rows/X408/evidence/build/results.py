"""Summarize pytest reports without local file names. Run in the workspace root."""

from pathlib import Path
from collections import Counter
import re, sys, xml.etree.ElementTree as XML

folder = Path(__file__).resolve().parent


def results(tag):
    tree = XML.parse(Path("tmp", tag + ".xml"))
    counts = Counter()
    fails = {}
    for case in tree.iter("testcase"):
        result = next(
            (k for k in ("failure", "error", "skipped") if case.find(k) is not None),
            "pass",
        )
        counts[result] += 1
        if result in ("failure", "error"):
            node = case.attrib["classname"].split(".")
            i = next(
                (j for j, v in enumerate(node) if v.startswith("test_")), len(node) - 1
            )
            path = "/".join(node[: i + 1]) + ".py"
            key = "::".join(
                [
                    path,
                    *node[i + 1 :],
                    case.attrib["name"].split("@working_model_few_events_design")[0],
                ]
            )
            msg = case.find(result).get("message", "")
            msg = re.sub(r"[A-Za-z]:[\\/].*?[\\/](?:base|tmle)[\\/]", "", msg)
            msg = msg.replace(str(Path.cwd()), ".").replace("\\", "/")
            fails[key] = msg.splitlines()[0][:250] if msg else "error"
    print(tag, dict(counts), len(fails), "distinct failures")
    return fails


all_build = {}
all_base = {}
for tag in sys.argv[1:]:
    failed = results(tag)
    print(Counter(k.split("::")[0] for k in failed))
    target = all_base if tag.startswith("base") else all_build
    target.update(failed)
if not all_base:
    (folder / "failed.txt").write_text(
        "".join(k + "\n" for k in sorted(all_build)), newline="\n", encoding="utf-8"
    )
else:
    print("build only", sorted(set(all_build) - set(all_base))[:15])
    print("base only", sorted(set(all_base) - set(all_build))[:15])
    for k in sorted(all_build.keys() & all_base.keys()):
        if all_build[k] != all_base[k]:
            print("inspect", k, all_build[k], all_base[k])
