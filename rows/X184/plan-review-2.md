implement

X184 revision 2 at plans main 15fd623fcbdd, library e42b72ba6b.
Blocker 0, major 0, minor 0, nit 0.

I checked the remediation table in plan-review.md and the plan changes from
bfa472c872e7 to 15fd623fcbdd. This review covers only the fixes and affected sections.

| Claim checked | Verdict |
| --- | --- |
| Finding 1, pair support ("3.3"4) | Resolved. In survival/result.py:1242"1254,1453"1519 the index retains both arm identities, cause and time. Both builders emit a difference for every reference pair even if they omit its RR (result.py:1090"1119 and longitudinal_result.py:1109"1136). The difference and RR share the same inner spelling (result.py:882"904), so checking differences protects even a missing forward key. Looking up only the actual non-reference arm over the reference preserves the pair's follower and cap reasons in either direction (longitudinal_result.py:354"362,1060"1077). The fallback uses both actual inputs. |
| Finding 1, derived labels ("3.5) | Resolved. The ordinary RR for "a vs b" over "a" keeps its key. The reverse of "b vs a" over "a" sees that candidate even when the forward RR is omitted. With "z" as reference each derived pair sees the other. The prefixed tuple preserves distinct ordered fields. Including levels and all applicable causes covers the shared restricted head (result.py:907"927,1149"1196,1946"1972). Explicit labels cannot mask another stored value. |
| Finding 2, normalized labels ("3.2) | Resolved. String conversion precedes reference choice (longitudinal.py:571"592,805"812). Checking there catches either reference choice before ordering can drop an entry. With unique labels the record at longitudinal.py:2376 gives the inverse of the permutation used for targeted levels (longitudinal_result.py:481"493,1040"1044,1094"1108). |
| Acceptance ("4) | No finding. Unequal original slots expose an incorrect initial permutation. Distinct support reasons expose wrong-pair retrieval independently of the quotient or custom name. The non-reference case also catches accidental reuse of a stored RR. Nonzero reversed restricted contrasts test orientation independently of name uniqueness. The punctuation control catches over-rejection. |
| Documentation ("7) | No finding. Both technical references and result docstrings cover the changed contract, including which labels support direct lookup. Library command git grep -n X184 -- docs tests returned no matches. |

## Findings

None. No study or test suite ran.
