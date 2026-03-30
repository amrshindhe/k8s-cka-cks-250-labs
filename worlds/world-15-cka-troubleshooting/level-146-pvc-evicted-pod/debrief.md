## Level 146: Disk Pressure and Eviction

Kubernetes evicts pods when nodes have resource pressure (memory, disk, PID). For disk:
- Set `resources.limits.ephemeral-storage` to limit container's disk usage
- Large log files are a common culprit - use log rotation
- PVC data doesn't count toward ephemeral storage limits
- Node Pressure Eviction: threshold configurable in kubelet config