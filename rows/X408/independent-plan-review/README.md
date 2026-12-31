# Scripts of the independent plan review

Put these files beside `probes/*.py`, `evidence/common.py` and `evidence/pilot.py` in one scratch folder, and drop the path assertion in `repro.py`. One numerical thread, bytecode off. Library: cleverly-tmle `65054849`, numpy 2.6.0. Seeds 408991 to 409000. Seed 40827031 was not drawn.

`fix.py` holds the two repairs that were tried on the prototype, and `fix_sum.py` the summed width.

Second reading (rev 2, library `65054849`): `r_link.py`, `r_leaf.py`, `r_table.py` and `mask2.py` also need `probes/amend.py`, and `final_library.py` in the folder `evidence` beside the scratch folder (`r_table.py` reads `/tmp/evidence`). Seeds 408991, 408999 and 409001.
