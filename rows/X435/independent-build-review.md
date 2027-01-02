# X435: review of the build

2027-01-02, `codex/x435` at c5e4a971. **Clear, no findings.**

- The only change is one test file: two draws now use the fixed seed `2**96 + 435`. No assertion changed.
- The seed cannot equal a study's seed: those are 32-bit words, 64-bit words or the packed named keys, and this one is larger than every one of them for the registered counts.
- The change applies without conflict on the repaired X426 build (b97d6ed5), and all 70 tests of the file pass there. So the six tests still meet the cases they were written for with the new limits.
- It travels in X426's pull request, which saves a CI run.

**The other test files that draw from a study: a note is enough, no row.** They read a registered draw on purpose, or need any data of that law. Study results come from their own recorded rows and fixed thresholds, so a test that reuses one draw can't change a verdict. What matters is that no one tunes a rule on registered draws. New tests should take a seed of their own, as this one does.
