from tests.studies import mtp_boundaries_common as c
for lab in ("p1","p2","p3","p4","p5"):
    print(lab, repr(c.contrast_sd(lab)), flush=True)
