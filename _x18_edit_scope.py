p = "docs/technical-reference/scope-and-refusals.md"
s = open(p, encoding="utf-8").read()

old = (
    "| stochastic categorical policies at a longitudinal node | a different question | a policy that "
    "assigns a distribution changes the intervention *density* rather than which label is assigned. "
    "It is not the parameter that the sequential regression identifies. "
    "[X18](../roadmap.md#x18-natural-extension-reviews) part (c) reviews it |"
)
new = (
    "| stochastic categorical policies at a longitudinal node | not written yet | Díaz, Williams, "
    "Hoffman and Schenck (2023), Section 2, journal page 849, admit a regime with a randomizer of "
    "known law, and Theorem 3, page 853, covers it. `LTMLE` has no node that holds a known policy "
    "density, because a `DynamicRegimen` node returns one label per row. "
    "[F1](../roadmap.md#f1-stochastic-categorical-policies-at-a-longitudinal-node) holds the work, "
    "and the [natural-extension verdicts](natural-extension-verdicts.md) record the review |"
)
assert old in s
s = s.replace(old, new)

start = s.index("| `DRTMLE` with `delta=` at more than two arms | waiting on published theory |")
end = s.index("\n", start)
s = s[:start] + (
    "| `DRTMLE` with `delta=` at more than two arms | not written yet | Díaz and van der Laan "
    "(2017), Theorem 2, applies to each arm through the indicator $1\\{A = a\\}$, and the arms "
    "stack on the same rows. The package has not written that armwise assembly. "
    "[F4](../roadmap.md#f4-multi-arm-missing-outcome-dr-tmle) holds the work, and the "
    "[natural-extension verdicts](natural-extension-verdicts.md) record the review |"
) + s[end:]

old = (
    "A source could close two entries as they stand. The first is the multi-arm part of the simulated\n"
    "common-cause row. The second is the `DRTMLE` with `delta=` row. Neither `a different question` row\n"
    "would be closed by a source. Each would be answered by a different estimand, with its own\n"
    "derivation, oracle law, and evidence.\n"
)
new = (
    "A source could close one entry as it stands. It is the multi-arm part of the simulated\n"
    "common-cause row. A source would not close the `a different question` row. A different estimand\n"
    "would answer it, with its own derivation, oracle law, and evidence.\n"
)
assert old in s
s = s.replace(old, new)

old = (
    "The continuous-dose row needs no new source. It needs the implementation that\n"
    "[X12](../roadmap.md#x12-modified-treatment-policies-beyond-the-additive-point-shift) part (b) holds.\n"
)
new = (
    "The continuous-dose row needs no new source. It needs the implementation that\n"
    "[X12](../roadmap.md#x12-modified-treatment-policies-beyond-the-additive-point-shift) part (b) holds.\n"
    "The stochastic-policy row and the `DRTMLE` row need no new source either. Each one needs the\n"
    "implementation that its roadmap row holds.\n"
)
assert old in s
s = s.replace(old, new)
open(p, "w", encoding="utf-8", newline="\n").write(s)
