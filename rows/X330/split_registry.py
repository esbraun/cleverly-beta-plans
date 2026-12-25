"""Split ``cleverly/_support_rows.py`` into one module per estimator family (X330).

    python split_registry.py <old _support_rows.py> <src/cleverly of the target tree>

The old file must be importable as ``cleverly._support_rows`` in the running interpreter, because
the ids that a table entry or a builder statement names are read from its values. Statements,
entries and comments move as text. Run ``ruff check --fix`` and ``ruff format`` on the result.
"""

from __future__ import annotations

import ast
import builtins
import re
import sys
import textwrap
from collections import defaultdict
from pathlib import Path

import cleverly._support_rows as old_module

OLD = Path(sys.argv[1])
PACKAGE = Path(sys.argv[2])
SOURCE = OLD.read_text(encoding="utf-8")
LINES = SOURCE.splitlines(keepends=True)
TREE = ast.parse(SOURCE)
VALUES = vars(old_module)

G = {
    "_ltmle": "1-8 11-13 19-21 27 43 44 47 55-57 64 67 68",
    "_sdr": "23-26 38",
    "_mtp": "10 35 36 39-41",
    "_ipsi": "33 34 37",
    "_survival": "14-18 30-32 45 48-51",
    "_hazard": "60-63 65",
    "_gformula": "28 29",
    "_structural": "42 66",
    "_long_horizon": "46",
}
G_NUMBER = {}
for _module, _spec in G.items():
    for _part in _spec.split():
        _lo, _, _hi = _part.partition("-")
        for _n in range(int(_lo), int(_hi or _lo) + 1):
            G_NUMBER[_n] = _module


def family(row_id: str) -> str:
    if row_id.startswith("RZ"):
        return "_riesz"
    if row_id.startswith("AI."):
        return "_adaptive_iptw"
    if re.match(r"T(49|50)\b", row_id):
        return "_projection"
    if re.match(r"T(56|59|-two-phase-tmle|-case-control)\b", row_id):
        return "_sampling"
    if row_id[0] in "TDC":
        return {"T": "_tmle", "D": "_drtmle", "C": "_ctmle"}[row_id[0]]
    return G_NUMBER[int(re.match(r"G(\d+)", row_id)[1])]


ORDER = ["_tmle", "_drtmle", "_ctmle", "_adaptive_iptw", "_projection", "_sampling", "_riesz", *G]

#: Tables keyed by row id: each family holds its own entries.
TABLES = [
    "SHORTFALLS", "MEASURED_LIMITS", "BAND_OPTION_DRAWS", "T_BAND_CELLS", "BAND_CELLS",
    "POLICY_CELLS", "POLICY_NOTES", "TAIL_NOTES", "ADAPTIVE_LEARNER_NOTES", "STUDIED_POLICY_MAPS",
    "STUDIED_TUNERS", "CLUSTER_LIMITS", "CLUSTER_COUNTS", "STUDIED_G_BOUNDS", "STUDIED_DESIGNS",
    "STUDIED_PLANS", "RESTRICTED_CALIBRATIONS", "POINT_RATIOS", "PROJECTION_BAND_CELLS",
]
#: Functions that return a dict keyed by row id, and the family table each one feeds.
DICT_FUNCTIONS = {
    "_measured_targets": "TARGETS",
    "_end_of_study_targets": "TARGETS",
    "_long_horizon_targets": "TARGETS",
    "_measured_bands": "MEASURED_BANDS",
}
STAY = {
    "__all__", "point_ratio_study", "DEFAULT_BAND_DRAWS", "T_BAND_STUDY", "_cluster_limit_text",
    "_reads_events_in_sample", "_with_shortfalls", "_with_targets", "POINT_ROWS",
    "LONGITUDINAL_ROWS", "_POLICY_MAP_LIMITS",
}
PINNED = {
    "EXEMPT_STUDIES": "_exempt", "UNMAPPED_BAND_CELLS": "_exempt",
    "FAMILY_THEORY": "_theory", "TheoryAnchor": "_theory", "_anchor": "_theory",
    "OPTION_ALLOWLIST": "_limits", "DESIGN_WIDTH_LIMIT": "_limits",
    "CLUSTER_WIDTH_CAP": "_limits", "LEARNED_RULE_DESIGN": "_limits",
    "STUDIED_SHIFT_PAIRS": "_tmle", "_SHIFT_PAIR_LIMITS": "_tmle", "measured_shifts": "_tmle",
    "shift_description": "_tmle", "T21_PRIMARY_BINS": "_tmle", "T21_PROPERTY_BINS": "_tmle",
    "T21_PROPERTY_SHIFT": "_tmle", "PROJECTION_BAND_OPTION": "_projection",
    "PROJECTION_BAND_DRAWS": "_projection", "_with_projection_band": "_projection",
    "_long_horizon_targets": "_long_horizon", "_OUTCOME_KINDS": "_build",
    "point_row": "_build", "long_row": "_build", "rows_over": "_build", "merge_rows": "_build",
    "default_options": "_build", "RatioCell": "_build", "declares_point_ratio": "_build",
    "_RestrictedCalibration": "_build", "_levels": "_build", "_differences": "_build",
    "_curves": "_build", "_band_over": "_build", "_band": "_build", "_t_band": "_build",
}


def text(first: int, last: int) -> str:
    return "".join(LINES[first - 1 : last])


def names_of(node: ast.stmt) -> list[str]:
    if isinstance(node, ast.FunctionDef | ast.ClassDef):
        return [node.name]
    if isinstance(node, ast.AnnAssign):
        return [node.target.id]
    if isinstance(node, ast.Assign):
        return [t.id for target in node.targets for t in ast.walk(target) if isinstance(t, ast.Name)]
    return []


def start_of(node: ast.stmt, floor: int) -> int:
    """The first line of the node with its decorators and the comments directly above it."""
    first = min([node.lineno, *(d.lineno for d in getattr(node, "decorator_list", []))])
    while first - 1 > floor and LINES[first - 2].lstrip().startswith("#"):
        first -= 1
    return first


def loads(node_or_text) -> set[str]:
    node = ast.parse(node_or_text) if isinstance(node_or_text, str) else node_or_text
    return {n.id for n in ast.walk(node) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}


BANNER = re.compile(r"^# -{10,}.*\n", re.M)
IMPORTS: dict[str, tuple[str, str]] = {}
DEFS: dict[str, tuple[ast.stmt, str]] = {}
floor = 0
for node in TREE.body:
    if isinstance(node, ast.ImportFrom):
        for alias in node.names:
            IMPORTS[alias.name] = ("." * node.level + (node.module or ""), alias.name)
    for name in names_of(node):
        first = start_of(node, floor)
        # A comment block that stands alone above the definition goes with it.
        loose = [i for i in range(floor + 1, first) if LINES[i - 1].startswith("#")]
        first = loose[0] if loose else first
        chunk = re.sub(r"\n{3,}", "\n\n", BANNER.sub("", text(first, node.end_lineno))).lstrip("\n")
        DEFS[name] = (node, chunk)
    floor = node.end_lineno

BODIES: dict[str, list[str]] = defaultdict(list)  # module -> chunks in the old file's order


# ---- tables, split by entry
def mapping_literal(node: ast.expr) -> ast.Dict | ast.Call:
    while isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
        assert node.func.id == "MappingProxyType", ast.dump(node)[:200]
        node = node.args[0]
    return node


def evaluate(node: ast.expr, scope: dict) -> object:
    return eval(compile(ast.Expression(node), "<entry>", "eval"), VALUES | scope)


def row_of(key: object) -> str:
    return key if isinstance(key, str) else key[0]


def fromkeys_split(call: ast.Call, scope: dict) -> dict[str, str] | None:
    """``dict.fromkeys((ids), value)`` cut to the ids of each family."""
    if not (isinstance(call, ast.Call) and ast.unparse(call.func) == "dict.fromkeys"):
        return None
    ids, value = call.args
    held = defaultdict(list)
    for element in ids.elts:
        held[family(ast.literal_eval(element))].append(ast.unparse(element).replace("'", '"'))
    value_text = segment(value)
    return {
        module: (
            f"{keys[0]}: {value_text},\n"
            if len(keys) == 1
            else f"**dict.fromkeys(({', '.join(keys)}), {value_text}),\n"
        )
        for module, keys in held.items()
    }


def segment(node: ast.expr) -> str:
    """The node's text, in parentheses when it spans lines."""
    found = ast.get_source_segment(SOURCE, node)
    return f"({found})" if "\n" in found and not found.startswith(("(", "{", "[", "_")) else found


def split_dict(node: ast.Dict | ast.Call, scope: dict) -> dict[str, list[str]]:
    out: dict[str, list[str]] = defaultdict(list)
    if isinstance(node, ast.Call):
        for module, piece in fromkeys_split(node, scope).items():
            out[module].append(piece)
        return out
    floor = node.lineno
    for index, (key, value) in enumerate(zip(node.keys, node.values, strict=True)):
        first = key.lineno if key is not None else value.lineno
        nxt = node.keys[index + 1] or node.values[index + 1] if index + 1 < len(node.keys) else None
        last = value.end_lineno
        while nxt is not None and LINES[last].strip() in {"),", "}),"}:
            last += 1  # the closing parenthesis of a parenthesised value
        if nxt is None:
            while last < node.end_lineno - 1 and LINES[last].strip().startswith((")", "}")):
                last += 1
        lead = first
        while lead - 1 > floor and LINES[lead - 2].lstrip().startswith("#"):
            lead -= 1
        comment = text(lead, first - 1)
        floor = last
        entry = text(first, last)
        if key is None:
            called = ast.unparse(value).rstrip("()")
            if called in {"_end_of_study_targets", "_long_horizon_targets"}:
                continue
            if called == "LONGITUDINAL_DESIGNS":
                continue  # joined in the assembly
            split = fromkeys_split(value, scope)
            if split is not None and len(split) > 1:
                for module, piece in split.items():
                    out[module].append(comment + piece)
                continue
            keys = {row_of(k) for k in evaluate(value, scope)}
        else:
            keys = {row_of(evaluate(key, scope))}
        homes = {family(k) for k in keys}
        assert len(homes) == 1, (keys, homes)
        assert entry.rstrip().endswith(","), entry[-200:]
        out[homes.pop()].append(comment + entry)
    return out


TABLE_NOTES: dict[str, tuple[str, str]] = {}
for name in TABLES:
    node, chunk = DEFS[name]
    note = "".join(line for line in chunk.splitlines(True)[: chunk.splitlines().index(
        next(s for s in chunk.splitlines() if not s.startswith("#")))])
    annotation = ast.get_source_segment(SOURCE, node.annotation)
    TABLE_NOTES[name] = (note, annotation)
    for module, entries in split_dict(mapping_literal(node.value), {}).items():
        BODIES[module].append(f"{name}: {annotation} = {{\n{''.join(entries)}}}\n")


# ---- functions that return a dict
def run_locals(body: list[ast.stmt]) -> dict:
    scope: dict = {}
    for statement in body:
        if isinstance(statement, ast.Assign | ast.AnnAssign | ast.FunctionDef):
            exec(compile(ast.Module([statement], []), "<locals>", "exec"), VALUES | scope, scope)
    return scope


def needed(body: list[ast.stmt], code: str) -> list[ast.stmt]:
    """The local assignments that ``code`` reads, directly or through another."""
    wanted, kept = loads(code), []
    for statement in reversed(body):
        if set(names_of(statement)) & wanted:
            kept.append(statement)
            wanted |= loads(statement)
    return kept[::-1]


def local_text(statement: ast.stmt, floor: int, scope: dict, reader: str) -> str:
    """A local assignment; one that unpacks several names keeps only those the family reads."""
    target = statement.targets[0] if isinstance(statement, ast.Assign) else None
    if not isinstance(target, ast.Tuple):
        return text(start_of(statement, floor), statement.end_lineno)
    return "".join(
        f"    {t.id} = {repr(scope[t.id]).replace(chr(39), chr(34))}\n" for t in target.elts
    )


FEEDS: dict[str, dict[str, list[str]]] = defaultdict(lambda: defaultdict(list))
for name, table in DICT_FUNCTIONS.items():
    node, chunk = DEFS[name]
    if name in PINNED:
        FEEDS[PINNED[name]][table].append(name)
        continue
    *body, last = node.body
    scope = run_locals(body)
    head = f"def {name}() -> {ast.get_source_segment(SOURCE, node.returns)}:\n"
    doc = text(node.body[0].lineno, node.body[0].end_lineno)
    for module, entries in split_dict(last.value, scope).items():
        returned = "    return {\n" + "".join(entries) + "    }\n"
        setup = "".join(
            local_text(s, node.lineno + 1, scope, returned)
            for s in needed(body[1:], returned.replace("    return", "x =", 1))
        )
        BODIES[module].append(head + doc + setup + returned)
        FEEDS[module][table].append(name)
for module, tables in FEEDS.items():
    for table, functions in tables.items():
        BODIES[module].append(
            f"{table}: Final = {' | '.join(f'{function}()' for function in functions)}\n"
        )


# ---- the long builder, cut between statements
BUILDERS: dict[str, list[str]] = {"POINT_ROWS": [], "LONGITUDINAL_ROWS": []}


def cut_long_rows() -> list[str]:
    node, _ = DEFS["_long_rows"]
    body = node.body[1:-1]
    assert ast.unparse(node.body[-1]) == "return tuple(rows)"
    scope = dict(VALUES)
    pieces: list[tuple[str, list[ast.stmt], list[str]]] = []
    pending: list[ast.stmt] = []
    seen = 0
    for statement in body:
        exec(compile(ast.Module([statement], []), "<rows>", "exec"), scope)
        rows = scope.get("rows", [])
        if len(rows) == seen:
            pending.append(statement)
            continue
        ids = [row.id for row in rows[seen:]]
        seen = len(rows)
        homes = {family(i) for i in ids}
        assert len(homes) == 1, (ids, homes)
        home = homes.pop()
        called = re.fullmatch(r"rows \+= (_\w+)\(\)", ast.unparse(statement))
        if called:
            pieces.append((home, called[1], ids))
        elif pieces and pieces[-1][0] == home and isinstance(pieces[-1][1], list):
            pieces[-1][1].append(statement)
            pieces[-1][2].extend(ids)
        else:
            pieces.append((home, [statement], ids))
    out = []
    for home, statements, ids in pieces:
        if isinstance(statements, str):
            out.append((home, statements))
            continue
        stems = [re.match(r"[A-Z]+\d+", i)[0].lower() for i in ids]
        name = f"_{stems[0]}_rows" if stems[0] == stems[-1] else f"_{stems[0]}_to_{stems[-1]}_rows"
        code = ""
        previous = {s.end_lineno for s in body}
        for statement in statements:
            floor = max((e for e in previous if e < statement.lineno), default=node.lineno)
            code += text(start_of(statement, floor), statement.end_lineno)
        locals_ = [s for s in body if s not in statements and names_of(s) and names_of(s) != ["rows"]]
        setup = "".join(
            text(start_of(s, node.lineno + 2), s.end_lineno)
            for s in needed(locals_, "def _f():\n" + code)
        )
        opening = "" if "rows: list[SupportRow]" in code else "    rows: list[SupportRow] = []\n"
        BODIES[home].append(
            f"def {name}() -> tuple[SupportRow, ...]:\n{setup}{opening}{code}    return tuple(rows)\n"
        )
        out.append((home, name))
    return out


LONG_PIECES = cut_long_rows()

# ---- every other definition: to the module of its rows, else of its only user
WHERE: dict[str, str] = dict(PINNED)
GONE = {*TABLES, "_long_rows", *(set(DICT_FUNCTIONS) - set(PINNED))}
for name in DEFS:
    if name.endswith("_rows") and name not in GONE and name not in WHERE and name.startswith("_"):
        value = VALUES[name]
        if value.__code__.co_argcount == 0:
            homes = {family(row.id) for row in value()}
            assert len(homes) == 1, (name, homes)
            WHERE[name] = homes.pop()
rest = [n for n in DEFS if n not in WHERE and n not in GONE and n not in STAY]
code_of = {name: chunk for name, (_, chunk) in DEFS.items() if name not in GONE}
moved_loads = {module: set().union(*(loads(c) for c in chunks)) for module, chunks in BODIES.items()}
for _ in range(20):
    changed = False
    for name in rest:
        users = {module for module, found in moved_loads.items() if name in found}
        users |= {WHERE.get(n, "stay" if n in STAY else None) for n, c in code_of.items()
                  if n != name and name in loads(c)}
        users.discard(None)
        home = users.pop() if len(users) == 1 else "_build"
        if home == "stay":
            home = "_build"
        if WHERE.get(name) != home:
            WHERE[name], changed = home, True
    if not changed:
        break
else:
    raise RuntimeError("no fixed point")

# ---- write
POSITION = {name: index for index, name in enumerate(DEFS)}
MODULES: dict[str, list[tuple[float, str]]] = defaultdict(list)
for name, module in WHERE.items():
    MODULES[module].append((POSITION[name], code_of[name]))
for module, chunks in BODIES.items():
    for chunk in chunks:
        name = re.match(r"(?:#.*\n)*(?:def )?(\w+)", chunk)[1]
        at = POSITION.get(name)
        if at is None:
            at = POSITION["_long_rows"] if chunk.startswith("def") else POSITION["_measured_bands"] + 0.5
        MODULES[module].append((at, chunk))

TITLES = {
    "_build": "The builders of the support rows, and what two families or more share.",
    "_exempt": "The registered studies and band cells that license no support row, each with a reason.",
    "_limits": "The width limits of an outcome regression and the options that stay out of a key.",
    "_theory": "The theory anchor of each target family that a support key can hold.",
    "_tmle": "The support rows ``T`` of ordinary TMLE and CV-TMLE.",
    "_drtmle": "The support rows ``D`` of DR-TMLE.",
    "_ctmle": "The support rows ``C`` of C-TMLE.",
    "_adaptive_iptw": "The support rows ``AI`` of the adaptive-propensity IPTW.",
    "_projection": "The support rows ``T49`` and ``T50`` of the effect-curve projections.",
    "_sampling": "The support rows of weighted, replicate-weight, two-phase and case-control designs.",
    "_riesz": "The support rows ``RZ`` of the direct Riesz regressions.",
    "_ltmle": "The support rows of longitudinal TMLE with static, rule and known policies.",
    "_sdr": "The support rows of sequentially doubly robust estimation.",
    "_mtp": "The support rows of longitudinal modified treatment policies and ratio tilts.",
    "_ipsi": "The support rows of longitudinal incremental propensity-score interventions.",
    "_survival": "The support rows of a treatment held from baseline and of the survival estimators.",
    "_hazard": "The support rows of the pooled-hazard estimators with several treatment nodes.",
    "_gformula": "The support rows of the sequential baselines and the parametric g-formula.",
    "_structural": "The support rows of the structural nested mean models.",
    "_long_horizon": "The support rows ``G46`` of three to five treatment nodes.",
}


def imports(used: set[str], module: str, dots: str) -> str:
    found: dict[str, set[str]] = defaultdict(set)
    for name in used:
        if name in WHERE and WHERE[name] != module:
            source = f".{WHERE[name]}" if dots == ".." else f"._support_families.{WHERE[name]}"
            found[source].add(name)
        elif name in IMPORTS:
            source = IMPORTS[name][0]
            found[("." + source) if dots == ".." and source.startswith(".") else source].add(name)
    return "from __future__ import annotations\n\n" + "".join(
        f"from {source} import {', '.join(sorted(names))}\n" for source, names in sorted(found.items())
    )


TARGET = PACKAGE / "_support_families"
TARGET.mkdir(exist_ok=True)
for module, chunks in MODULES.items():
    code = "\n\n".join(chunk for _, chunk in sorted(chunks, key=lambda item: item[0]))
    tree = ast.parse(code)
    used = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
    head = f'"""{TITLES[module]}"""\n\n{imports(used, module, "..")}\n\n'
    (TARGET / f"{module}.py").write_text(head + code, encoding="utf-8")

# ---- the assembly
RENAMED = dict(BUILDERS)
parts = []
template = (Path(__file__).parent / "assembly_parts.py.txt").read_text(encoding="utf-8")
long_builders = ",\n".join(f"        {home}.{name}" for home, name in LONG_PIECES)


def builder_list(name: str) -> str:
    listed = re.findall(r"\*(_\w+_rows)\(\)", DEFS[name][1])
    pieces = []
    for builder in listed:
        if builder == "_long_rows":
            pieces += [f"*{home}.{piece}()," for home, piece in LONG_PIECES]
        else:
            pieces.append(f"*{WHERE[builder]}.{builder}(),")
    return "\n".join(pieces)


code = {name: DEFS[name][1] for name in STAY - {"__all__"}}
for name in ("POINT_ROWS", "LONGITUDINAL_ROWS"):
    chunk = code[name]
    pattern = r"(\*(_\w+_rows)\(\),)"
    def swap(match: re.Match) -> str:
        builder = match[2]
        if builder == "_long_rows":
            return "\n".join(f"*{home}.{piece}()," for home, piece in LONG_PIECES)
        return f"*{WHERE[builder]}.{builder}(),"
    chunk = re.sub(pattern, swap, chunk)
    chunk = re.sub(r"_with_projection_band\(\((.*?)\)\)",
                   lambda m: "_projection._with_projection_band((" + re.sub(
                       r"\*(_projection\w*_rows)\(\)", r"*_projection.\1()", m[1]) + "))", chunk)
    code[name] = chunk
for call, table in (("_measured_targets()", "TARGETS"), ("_measured_bands()", "MEASURED_BANDS")):
    assert call in code["_with_targets"]
    code["_with_targets"] = code["_with_targets"].replace(call, f'_joined("{table}")')
joined = {}
for name in TABLES:
    note, annotation = TABLE_NOTES[name]
    value = f'_joined("{name}")'
    if name == "STUDIED_DESIGNS":
        value = "MappingProxyType({**" + value + ", **LONGITUDINAL_DESIGNS})"
    elif "MappingProxyType" in DEFS[name][1]:
        value = f"MappingProxyType({value})"
    joined[name] = f"{note}{name}: {annotation} = {value}\n"
body = template
for name, chunk in {**code, **joined}.items():
    body = body.replace(f"@@{name}@@\n", chunk)
paragraph = re.search(r"#: The designs past those limits.*?\n(?!#:)", body, re.S)[0]
words = " ".join(line[2:].strip() for line in paragraph.splitlines()).replace(
    "past those limits", "past :data:`DESIGN_WIDTH_LIMIT` and :data:`CLUSTER_WIDTH_CAP`"
)
body = body.replace(
    paragraph,
    textwrap.fill(words, 99, initial_indent="#: ", subsequent_indent="#: ",
                  break_long_words=False, break_on_hyphens=False) + "\n",
)
assert "@@" not in body, re.findall(r"@@\w+@@", body)
body = body.replace("$FAMILIES", ", ".join(ORDER))


def edited(where: str, found: str, *pairs: tuple[str, str]) -> str:
    """Comments that name a place by where they stood in the old file."""
    for before, after in pairs:
        assert found.count(before) == 1, (where, before, found.count(before))
        found = found.replace(before, after)
    return found


body = edited(
    "_support_rows", body,
    (":func:`_t_band`", "``_t_band``"),
    ("as ``_lh_note`` does", "as ``_lh_note`` of ``G46`` does"),
    (":func:`_band`.", "``_band``."),
)
facade = sorted(
    (set(old_module.__all__) | set(PINNED) & {n for n in PINNED if not n.startswith("_")} | set(TABLES)
     | {"DEFAULT_BAND_DRAWS"}),
)
used = {n.id for n in ast.walk(ast.parse(body.replace("$IMPORTS", ""))) if isinstance(n, ast.Name)} | set(facade)
used -= set(TABLES) | STAY | set(ORDER)
IMPORTS["ModuleType"] = ("types", "ModuleType")
head_doc, _, tail = body.partition("$IMPORTS\n")
exports = "__all__ = [\n" + "".join(f'    "{name}",\n' for name in facade) + "]\n"
(PACKAGE / "_support_rows.py").write_text(
    head_doc + imports(used, "", ".") + f"from ._support_families import {', '.join([*ORDER, '_build', '_exempt', '_limits', '_theory'])}\n\n"
    + exports + tail, encoding="utf-8")
for module in sorted(MODULES):
    print(module, len((TARGET / f"{module}.py").read_text().splitlines()))


def edit(module: str, *pairs: tuple[str, str]) -> None:
    path = TARGET / f"{module}.py"
    path.write_text(edited(module, path.read_text(encoding="utf-8"), *pairs), encoding="utf-8")


def block(module: str, first: str) -> tuple[str, str]:
    """The comment block that starts with ``first``, to delete."""
    found = (TARGET / f"{module}.py").read_text(encoding="utf-8")
    return re.search(re.escape(first) + r".*\n(?:#.*\n)*", found)[0], ""


edit("_ltmle", block("_ltmle", "#: The longitudinal rows: ``LTMLE``"))
edit("_projection", block("_projection", "#: The point-treatment rows: ordinary TMLE"))
edit("_build", (
    "# The point rows of the X76 option studies, one function per part, each registered from its\n"
    "# committed run: a declared stopping rule (T52), outcome_by_arm=True (T53), patience= on the\n"
    "# greedy path (C12) and treatment_adjustment= (T54).\n", ""),
    )
edit("_sdr", (
    "    ``G23.cross_fitted`` has no check of the plan that treats once and then stops, and some\n"
    "    members of the two long-horizon bands gate a BCa interval only.\n",
    "    ``G23.cross_fitted`` has no check of the plan that treats once and then stops.\n"))
edit("_long_horizon", (
    "    ``G23.cross_fitted`` has no check of the plan that treats once and then stops, and some\n"
    "    members of the two long-horizon bands gate a BCa interval only.\n",
    "    Some members of the two bands gate a BCa interval only.\n"))
