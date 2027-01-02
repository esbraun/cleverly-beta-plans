## Fixed

- For independent rows at zero tilt, intervals of the binary population attributable
  fraction now widen when a group has no observed outcomes, or when all its observed
  outcomes agree. Limits can become several times wider. The point estimate stays the
  same. Refit saved analyses to obtain the revised limits. A small group with both
  outcomes among very few responders still gets no extra width, so its interval can
  be far too short
  ([#1414](https://github.com/esbraun/cleverly-tmle/pull/1414)).
