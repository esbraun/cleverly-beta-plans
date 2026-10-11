from pathlib import Path

p = Path("C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x15/docs/technical-reference/evidence.md")
s = p.read_bytes().decode("utf-8")
bad = [c for c in s if ord(c) < 32 and c not in "\n\t\r"]
print("control chars:", [hex(ord(c)) for c in bad])
s2 = s.replace("D^*(\x08ar Q", "D^*(\\bar Q")
s2 = s2.replace("D^*(\x08\x08ar Q", "D^*(\\bar Q")
print("changed:", s2 != s)
p.write_bytes(s2.encode("utf-8"))
print([hex(ord(c)) for c in s2 if ord(c) < 32 and c not in "\n\t\r"])
