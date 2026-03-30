## Level 114: Deployment Strategies

- **Recreate**: Kill all old pods, then create new ones. Causes downtime. Use for single-instance apps or when old/new versions can't coexist.
- **RollingUpdate**: Gradually replace old pods with new ones. Zero downtime with maxUnavailable: 0.
  - `maxSurge`: Extra pods above desired count during update
  - `maxUnavailable`: Pods below desired count during update