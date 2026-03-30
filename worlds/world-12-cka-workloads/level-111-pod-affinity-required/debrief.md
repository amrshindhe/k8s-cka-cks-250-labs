## Level 111: Required vs Preferred Affinity

- **preferred**: Scheduler tries to honor it but schedules anywhere if it can't
- **required**: Pod won't schedule unless constraint is satisfied

Use `required` when co-location is critical (e.g., latency-sensitive apps). Use `preferred` for best-effort optimization. Note: `required` can cause pods to stay Pending if no suitable node exists.