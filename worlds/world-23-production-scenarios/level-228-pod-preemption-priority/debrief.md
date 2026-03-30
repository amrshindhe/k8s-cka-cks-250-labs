## Level 228: PriorityClass

PriorityClass controls pod scheduling priority:
- Higher priority pods are scheduled first
- Can preempt (evict) lower priority pods

Built-in system priorities:
- `system-node-critical`: 2000001000 (kubelet, etcd)
- `system-cluster-critical`: 2000000000 (coredns, kube-proxy)

For production: set critical workloads to ~1000000. Use QoS classes (Guaranteed/Burstable/BestEffort) for eviction ordering.