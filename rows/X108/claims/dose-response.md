# Claim ledger: dose-response

Main-path words: 2,076 before, 1,937 after (budget 2,000).

Structural change only: the `method-evidence` cell now opens with `## Go deeper` and its heading
"How we know the method works" is level three; `deeper-heading` drops its `## Go deeper` line. This is
the arrangement [example notebooks](docs/development/example-notebooks.md) allows ("It may open Go deeper
when the main path needs its words") and that `collaborative-tmle` and others already use. No cell
moved, no code cell changed, and no prose was cut, so the margin (63 words) is larger than 25: the
one moved section is 140 words, and cutting the 105 words otherwise needed would have meant dropping
claims.

| cell | claim (short) | fate |
| --- | --- | --- |
| method-evidence | fast tests check the formulas exactly on small populations: correction targets the averaged curve, remaining error vanishes when either model is right, broken versions fail | moved after Go deeper (section "How we know the method works"), unchanged |
| method-evidence | simulation study: 4,000 datasets per setting at 1,000 to 8,000 rows, passed bias, interval and band coverage; own population and spline models; does not show the floor of 50 is right | moved after Go deeper (same section), unchanged |
| method-evidence | npcausal comparison has not reported yet | moved after Go deeper (same section), unchanged |
| deeper-heading | (heading only) | `## Go deeper` line removed; the lesson "Why doses near the end of the range are harder" stays level three under Go deeper, text unchanged |
