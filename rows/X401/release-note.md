## Fixes

- SDR and IPSI survival working models now withhold a coefficient's interval when it uses a visit whose regression target was all zero or all one on positive-weight training rows. The estimate stays available. Check `event_free_visits` for the plan and visit.
