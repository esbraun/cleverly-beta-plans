# Carry a branch over the split of the support registry

For a cleverly-tmle branch that edits `src/cleverly/_support_rows.py` and was cut before X330 part A. `SPLIT` is the merge commit
of part A on main: `1cc77dbac7d8075b1ac4386e1c419ca537dc165c`. A branch with no edit to that file merges main as usual.

1. Merge the commit before the split, and write down what the registry says with your edits:

   ```bash
   git fetch origin main && git merge SPLIT^1
   python <plans>/tools/registry_dump.py . > /tmp/before.txt
   git diff SPLIT^1 -- src/cleverly/_support_rows.py > /tmp/mine.diff
   ```

2. Merge the split, and take its version of the file:

   ```bash
   git merge SPLIT            # conflicts in _support_rows.py
   git checkout --theirs src/cleverly/_support_rows.py
   ```

3. Make each edit of `/tmp/mine.diff` again in its new place. `git grep -n '"<row id>"' src/cleverly/_support_families` finds it.

   | the edit | its place in `_support_families/` |
   | --- | --- |
   | a row, or its entry in a table such as `MEASURED_LIMITS` or `CLUSTER_COUNTS` | the module of the row's family. Add the table there, under the same name, if the module has none |
   | a target in `_measured_targets` or `_end_of_study_targets` | the same functions in the family's module |
   | a study in `EXEMPT_STUDIES` | `_exempt.py` |
   | a new builder function | the family's module, and its call in the ordered list of `_support_rows.py` |
   | a target for a family that has no such function | a new `_measured_targets` there, and `TARGETS: Final = _measured_targets()` |
   | `DESIGN_WIDTH_LIMIT`, `CLUSTER_WIDTH_CAP`, `LEARNED_RULE_DESIGN`, `OPTION_ALLOWLIST` | `_limits.py` |
   | `FAMILY_THEORY` | `_theory.py` |
   | `_with_shortfalls`, `_with_targets`, `point_ratio_study`, or the comment above a table | stays in `_support_rows.py` |
   | `point_row`, `long_row` or a constant that several families use | `_build.py` |

4. Compare, then commit the merge and merge the current main:

   ```bash
   python <plans>/tools/registry_dump.py . | diff /tmp/before.txt - && git add -A && git commit
   git merge origin/main
   pytest -q tests/unit/test_support_registry_layout.py
   ```

An empty diff means that the branch changes the registry exactly as it did before. The dump prints comments on stderr, which
the comparison leaves out: read your diff once for a comment you still need to move.
