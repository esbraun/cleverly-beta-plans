"""Run in the library checkout. List calls, absent inputs and module hashes."""
import ast
from pathlib import Path
import hashlib
import json
import subprocess
import sys
import cleverly
from tests.studies.evidence.registry import registered, property_record_files

root = Path.cwd()
assert Path(cleverly.__file__).is_relative_to(root / "src")
out = Path(__file__).parent

def write(name, lines):
    (out / name).write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")

targets = {"reported_inference", "reported_pvalue", "regimen_rows", "joint_coverage_rows",
           "replicate_row"}
calls = []
for relative in subprocess.check_output(["git","ls-files","--","*.py"],text=True).splitlines():
    p = root / relative
    if not p.exists():
        continue
    source = p.read_text(encoding="utf-8-sig")
    if not any(name in source for name in targets):
        continue
    tree = ast.parse(source)
    names = {item.asname or item.name: item.name for item in ast.walk(tree)
             if isinstance(item, ast.alias) and item.name in targets}
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        name = ast.unparse(node.func).split(".")[-1]
        name = names.get(name, name)
        if name == "regimen_rows" and p.stem == "canonical_survival_node_bounds":
            continue
        if name not in targets:
            continue
        scope = [f for f in ast.walk(tree) if isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef))
                 and f.lineno <= node.lineno <= f.end_lineno]
        func = max(scope, key=lambda f:f.lineno).name if scope else "<module>"
        calls.append((name, p.relative_to(root).as_posix(), node.lineno, func))
write("calls.txt", [f"{name} {path}:{line} {func}" for name,path,line,func in sorted(calls)])
for name in sorted(targets):
    print(name, sum(item[0] == name for item in calls))
def git(*args):
    return subprocess.check_output(["git", *args], text=True).splitlines()
missing = [s[2:] for s in git("ls-files","-t","--","tests/canonical") if s.startswith("S ")]
changed = set(git("diff","--name-only","--","tests/studies"))
ledger = Path("tests/canonical/provenance-revisions.md")
text = ledger.read_text(encoding="utf-8")
old = [line for line in text.splitlines() if "result-neutral for the X385 reading" in line or "| X385 readers." in line]
prior = {(line.split(" | ")[0][3:-1],line.split(" | ")[1].strip("`")):line for line in old}
absent, complete, entries, shared = [], [], [], []
for study in sorted(registered(), key=lambda s:s.slug):
    directory = study.artifacts.relative_to(root).as_posix()
    files = [s for s in missing if s.startswith(directory+"/")]
    if files:
        needed = [f for f in ("replicates.parquet",*property_record_files(study))
                  if directory+"/"+f in files]
        absent.append(f"{study.slug} {directory} {len(files)} absent "+(", ".join(needed[:3]) or files[0]))
    else:
        complete.append(study.slug)
    manifest = study.artifact("manifest.json")
    if not manifest.exists():
        continue
    hashes = json.loads(manifest.read_bytes()).get("study_module_sha256",{})
    for source in sorted(hashes):
        if source not in changed:
            if (study.slug,source) in prior:
                line = prior[study.slug,source]
                assert hashes[source] in line and hashlib.sha256(Path(source).read_bytes()).hexdigest() in line
                entries.append(line)
            continue
        recorded = hashes[source]
        current = hashlib.sha256(Path(source).read_bytes()).hexdigest()
        if recorded == current:
            continue
        if "/evidence/" in source:
            shared.append(f"{study.slug} {source} {recorded} {current}")
            continue
        if source.endswith("canonical_ltmle.py"):
            why = "Regimen rows now use the shared limits. Constant levels can change coverage on a new fit."
        elif "thin_node" in source:
            why = "Constant levels retain arm-specific spreads and miss coverage. A new draw can change width or coverage."
        elif source.endswith(("adaptive_iptw_properties.py","fold_evaluated_strata_properties.py")):
            why = "The declared diagnostic explicitly reads the same plug-in quantities."
        else:
            why = "The shared reader keeps constant levels as misses with their spread. New fits can change counts or coverage."
        entries.append(f"| `{study.slug}` | `{source}` | `{recorded}` | `{current}` | X385 readers. {why} No recorded draw is rewritten. |")
write("absent.txt",absent)
print(len(absent), "incomplete",len(missing),"skipped files")
print("complete",*complete)
write("framework.txt",shared)
print(len(shared),"shared framework hash pairs")
for line in old:
    assert any(line.split(" | ")[0:3]==new.split(" | ")[0:3] for new in entries), line[:100]
block = "\n".join(entries)
if "--update" in sys.argv:
    assert "\n".join(old) in text
    ledger.write_text(text.replace("\n".join(old),block),encoding="utf-8",newline="\n")
assert block in ledger.read_text(encoding="utf-8")
print(len(entries),"verified module entries",len(changed),"changed study sources")
