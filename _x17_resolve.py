import re

WT = "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x17/"


def blocks(text):
    pattern = re.compile(r"<<<<<<< HEAD\n(.*?)=======\n(.*?)>>>>>>> origin/main\n", re.S)
    return pattern


# index.md: main's survival row, HEAD's collaborative row
p = WT + "docs/technical-reference/index.md"
s = open(p, encoding="utf-8").read()
m = blocks(s).search(s)
head_lines = m.group(1).splitlines(keepends=True)
main_lines = m.group(2).splitlines(keepends=True)
merged = main_lines[0] + head_lines[1]
s = s[: m.start()] + merged + s[m.end():]
open(p, "w", encoding="utf-8", newline="\n").write(s)

# roadmap.md grid: main's 1.18 X31 and 1.19 X26, then 2.1 X2 and 2.2 X35 from HEAD
p = WT + "docs/roadmap.md"
s = open(p, encoding="utf-8").read()
m = blocks(s).search(s)
head_lines = m.group(1).splitlines(keepends=True)
main_lines = m.group(2).splitlines(keepends=True)
merged = main_lines[0] + main_lines[1] + head_lines[1] + head_lines[2]
s = s[: m.start()] + merged + s[m.end():]
assert "<<<<<<<" not in s and ">>>>>>>" not in s
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
