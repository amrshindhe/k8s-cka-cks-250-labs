## Level 226: Readiness Probe for Safe Rollouts

Without readiness probe:
- Container starts = pod considered ready
- Rolling update replaces old pods immediately
- Broken version replaces healthy one

With readiness probe:
- Pod only receives traffic when probe passes
- Rolling update won't proceed past maxUnavailable
- Broken new pods stay in non-Ready state
- Rollout blocks, alerting you to rollback

`kubectl rollout undo` to revert.