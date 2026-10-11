from pathlib import Path
root = Path("C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x15/tests/studies")
CAP = (
    "    if budget is not None:\n"
    "        # A capped smoke run requests what it runs, so the summary reads it as complete.\n"
    "        rows[\"requested_replicates\"] = rows[\"requested_replicates\"].clip(upper=budget)\n"
)
for name in ["known_mechanism_properties.py", "known_mechanism_drtmle_properties.py", "known_node_mechanisms_properties.py"]:
    p = root / name
    s = p.read_text(encoding="utf-8")
    old = "    rows = pd.DataFrame([row for outcome in outcomes for row in outcome])\n"
    assert s.count(old) == 1, name
    s = s.replace(old, old + CAP)
    p.write_text(s, encoding="utf-8", newline="\n")
print("ok")
