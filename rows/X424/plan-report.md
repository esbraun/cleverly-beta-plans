**Ready for review. Google clearance is pending** under `runner-brief-paf.md`. No registered draws ran.

For each qualifying prefix, move both means together and recompute the PAF. Keep the larger of the old reach and the absolute change, then subtract credit once. Skip a direction with a nonpositive moved denominator and retain the other safeguards.

Users keep their estimate and interval. On the treated witness the lower limit fell from .3494 to −.2652, crossing truth .2537. The truth-aware version reached .1357. Review replay confirmed .909 coverage on BASE and .990 with the prototype in different-sized supported samples. Reference-arm coverage went from .928 to .996 among experimental fits. Priority is S2. No label change.

The hardest cases were a denominator crossing zero, unequal fold effects and a clustered miss outside the repair. Keep the finite fallback and investigate clustered PAF and log ratios separately. All 72 pole cases screened covered, without a general guarantee. Thirteen candidate studies stand. The new four-cell study projects .276 CPU-hours. The lean checkout lacks individual study rows. I checked fold arithmetic separately, not an implemented fold repair. The review prototype also uses numerical floors the plan removes.

**Shell record**

Start `date -u` Fri Jan 1 19:48:16 UTC 2027. The first shell ended during setup. I resumed in a replacement shell at 19:48:58 UTC and kept it open. Network destinations were GitHub for both public repositories and the Python package index and its file service for locked dependencies. No other service used.

    git clone --filter=blob:none --no-checkout (both repositories)
    git sparse-checkout set --no-cone (requested patterns), git checkout (pinned revisions)
    HEAD is now at 215583aca (plans), ab7b9df6a (library)
    uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project
    + wcwidth==0.9.4
    python -c 'import cleverly;print(cleverly.__file__)'
    tmle/src/cleverly/__init__.py
    export PYTHONPATH=tmle/src:tmle:plans/rows/X399/independent-plan-review
    P=plans/rows/X424/probes
    python "$P/repro.py" 3000
    par 0 1 399.084574851
    REPAIR=1 python "$P/repro.py" 1200
    par 0 0 215.37995908
    python "$P/screen.py" 100
    ref_p2 [0.1 0.92 1. 4.02768072 4.12939027]
    python "$P/oracle.py"
    0.03141361256544495 (-0.6782544826955036, -0.06589656399850397) (-0.9023958057622286, 0.15818329193149705)
    python "$P/attack.py"
    few_m2 12 12
    python "$P/routes.py"
    [0.5] 0.0
    python "$P/count.py"
    13 154600
    python "$P/study.py" smoke
    2.483764841000001

End date -u Fri Jan  1 20:02:32 UTC 2027.

