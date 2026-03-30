## Level 229: Vertical Pod Autoscaler

VPA components:
- **Recommender**: Analyzes usage and suggests resources
- **Updater**: Evicts pods to apply new sizes
- **Admission Controller**: Sets resources on new pods

updateMode:
- `Off`: Only recommendations, no changes
- `Initial`: Set on pod creation only
- `Auto`: Evict and recreate with new resources
- `Recreate`: Same as Auto

VPA conflicts with HPA on same metric - use HPA for CPU, VPA for memory.