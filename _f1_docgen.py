from pathlib import Path


def edit(path, pairs):
    p = Path(path)
    s = p.read_text(encoding="utf-8")
    for old, new in pairs:
        assert s.count(old) == 1, (path, old[:70])
        s = s.replace(old, new)
    p.write_text(s, encoding="utf-8", newline="\n")


edit(
    "tests/studies/evidence/document.py",
    [
        (
            '        "mar_robustness",\n        "missingness_necessity",\n        "robustness_contract",\n        "projection_necessity",\n        "ratio_necessity",',
            '        "mar_robustness",\n        "missingness_necessity",\n        "robustness_contract",\n        "policy_necessity",\n        "projection_necessity",\n        "randomizer_projection",\n        "ratio_necessity",',
        ),
        (
            '        if family == "selector_necessity" and pd.notna(getattr(row, "rmse_ratio", None)):\n            measured += f", RMSE ratio {render(float(row.rmse_ratio))}"\n',
            '        if family == "selector_necessity" and pd.notna(getattr(row, "rmse_ratio", None)):\n            measured += f", RMSE ratio {render(float(row.rmse_ratio))}"\n'
            "        # The randomizer projection's joint clause reads the spread ratio of its two arms.\n"
            '        if family == "randomizer_projection" and pd.notna(\n'
            '            getattr(row, "projection_sd_ratio", None)\n'
            "        ):\n"
            "            measured += (\n"
            '                f", sd ratio {render(float(row.projection_sd_ratio))}, 99% upper "\n'
            '                f"{render(float(row.projection_sd_ratio_ci_upper))}"\n'
            "            )\n",
        ),
    ],
)
edit(
    "tests/unit/test_method_evidence.py",
    [
        (
            '        "weight_necessity",\n        "projection_necessity",\n        "ratio_necessity",\n        "rule_necessity",\n    }\n)',
            '        "weight_necessity",\n        "policy_necessity",\n        "projection_necessity",\n        "randomizer_projection",\n        "ratio_necessity",\n        "rule_necessity",\n    }\n)',
        )
    ],
)
print("ok")
