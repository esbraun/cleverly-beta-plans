import json

root = "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-rm40a/"
# (file, text before the break, text after the break): turn the single newline or space
# between them into a paragraph break.
splits = [
    (
        "docs/references.md",
        "  of $\\hat g$ breaks the level sets of $g_0$. Lemma 1 and Theorem 2 inherit the step.",
        " Lemma 2\n",
    ),
    (
        "docs/technical-reference/dr-tmle/index.md",
        "term can remain. [The theorem](theorem.md#the-conditioning-terms-are-linear-in-one-error) lists when it vanishes.",
        " Both equations are solved by\n",
    ),
    (
        "docs/technical-reference/dr-tmle/nuisance-conditions.md",
        "term, which conditions on the true nuisance as well.",
        " Their consistency is **estimated,\n",
    ),
    (
        "docs/technical-reference/dr-tmle/theorem.md",
        "`R_{3,n}` is linear in `g_n − g_0`.",
        " The paper's own premise for `R_{4,n}` is that the fitted\n",
    ),
    (
        "docs/technical-reference/dr-tmle/theorem.md",
        "and solve conditions. With one nuisance inconsistent, the two extra equations remove the part of\nthe first-order remainder that is a function of the consistent nuisance. The rest, `R_{3,n}` or\n`R̃_{5,n}`, can stay first order.",
        " The one-wrong interval is valid for a declared known mechanism and\n",
    ),
    (
        "docs/technical-reference/dr-tmle/theorem.md",
        "Its SE ratio stayed between 0.88 and 1.10.",
        " The `ate` bias cancelled on\n",
    ),
    (
        "docs/technical-reference/evidence.md",
        "The cell measures the targeting, not one-wrong inference with an estimated mechanism.",
        " The study\n",
    ),
]
for path, before, after in splits:
    s = open(root + path, encoding="utf8").read()
    key = before + after
    assert s.count(key) == 1, (path, before[:50], s.count(key))
    s = s.replace(key, before + "\n\n" + after.lstrip(" "))
    open(root + path, "w", encoding="utf8", newline="\n").write(s)

# The notebook title cell: break before "The interval is then valid".
path = root + "docs/examples/dr-tmle.ipynb"
nb = json.loads(open(path, encoding="utf8", newline="").read())
cell = nb["cells"][0]
text = "".join(cell["source"])
key = "remainder. The interval is then valid for a known assignment mechanism"
assert text.count(key) == 1
text = text.replace(key, "remainder.\n\nThe interval is then valid for a known assignment mechanism")
lines = text.split("\n")
cell["source"] = [line + "\n" for line in lines[:-1]] + ([lines[-1]] if lines[-1] else [])
with open(path, "w", encoding="utf8", newline="") as handle:
    handle.write(json.dumps(nb, indent=1, ensure_ascii=False) + "\n")
print("ok")
