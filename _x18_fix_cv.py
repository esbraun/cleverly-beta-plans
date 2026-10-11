p = "C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x18_dependent_apply.py"
s = open(p, encoding="utf-8").read()
start = s.index('        (\n            "baseline stratum. A cross-fitted fit outside')
end = s.index("        ),\n", start) + len("        ),\n")
new = '''        (
            "`plugin_interval` keep the diagnostic.\n\nNo source read here supports a normal reference interval",
            "`plugin_interval` keep the diagnostic.\n\n"
            f"[X24](../roadmap.md#{X24}) holds the ratio-of-cluster-sums curve that relaxes the\n"
            "equal-size condition.\n\nNo source read here supports a normal reference interval",
        ),
'''
s = s[:start] + new + s[end:]
open(p, "w", encoding="utf-8", newline="\n").write(s)
