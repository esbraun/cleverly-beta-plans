root = "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-rm40a/"
path = "docs/references.md"
s = open(root + path, encoding="utf8").read()
start = s.index("\n  **Source defect: the one-wrong inference claim.**")
end = s.index("  PMC5793673, formula images included.\n", start) + len("  PMC5793673, formula images included.\n")
block = s[start:end]
s = s[:start] + "\n" + s[end:]
anchor = "  $C_a = \\Delta_A \\Delta 1\\{A = a\\}$. The paper mentions no missing data and records no caveat\n  about coarsening.\n"
assert s.count(anchor) == 1
s = s.replace(anchor, anchor + block)
reps = [
    (
        """  356. Read first-hand by the RM19 review. RM40 did not read this version. §3.1 and equation (2) are p. 9; §3.2, Theorem 1 and the recursive algorithm
  are pp. 10–11;""",
        """  356. Read first-hand by the RM19 review. RM40 did not read this version. §3.1 and equation (2)
  are p. 9; §3.2, Theorem 1 and the recursive algorithm are pp. 10–11;""",
    ),
    (
        """Lemma 2
  bounds a different comparison, a kernel regression on $\\hat g$ against one on $g_1$, and is not
  affected.""",
        """Lemma 2
  bounds the fitted reductions against their limits, which is a different comparison, and is not
  affected.""",
    ),
]
for a, b in reps:
    assert s.count(a) == 1, a[:70]
    s = s.replace(a, b)
open(root + path, "w", encoding="utf8", newline="\n").write(s)
print("ok")
