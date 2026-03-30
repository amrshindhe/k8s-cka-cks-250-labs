# 🎓 Mission Debrief: Pods Bunching on One Node

## What Happened
`TopologySpreadConstraints` with `DoNotSchedule` and `minDomains: 5` demanded 5 nodes before scheduling any pods. If you have fewer nodes, ALL pods are blocked.

## TopologySpreadConstraints Explained

```yaml
topologySpreadConstraints:
- maxSkew: 1             # Max difference in pod count between topology domains
  topologyKey: kubernetes.io/hostname   # What's a "topology domain"?
  whenUnsatisfiable: DoNotSchedule  # Hard constraint
  labelSelector:
    matchLabels:
      app: my-app
```

**maxSkew: 1** means the difference between the most-loaded and least-loaded node cannot exceed 1.

## whenUnsatisfiable Values

| Value | Behavior |
|-------|---------|
| `DoNotSchedule` | Hard constraint — pod blocked if constraint can't be met |
| `ScheduleAnyway` | Best-effort — scheduler tries to spread but won't block |

## When to Use Each

- **DoNotSchedule**: Critical HA requirements where uneven spread is unacceptable
- **ScheduleAnyway**: Development, or when spreading is desired but not mandatory

## Practical HA Pattern

```yaml
topologySpreadConstraints:
# Spread across zones (hard)
- maxSkew: 1
  topologyKey: topology.kubernetes.io/zone
  whenUnsatisfiable: DoNotSchedule
  labelSelector: {matchLabels: {app: web}}
# Spread across nodes within zone (soft)
- maxSkew: 2
  topologyKey: kubernetes.io/hostname
  whenUnsatisfiable: ScheduleAnyway
  labelSelector: {matchLabels: {app: web}}
```

## Interview Questions

**Q: "How do you ensure pods are spread across availability zones?"**
**A:** Use `topologySpreadConstraints` with `topologyKey: topology.kubernetes.io/zone`. Nodes must be labeled with their zone.

**Q: "How does this differ from podAntiAffinity?"**
**A:** podAntiAffinity (required) is binary — either all pods spread or none scheduled. TopologySpreadConstraints allows finer control via `maxSkew` and `whenUnsatisfiable`.

## Commands

```bash
# Check node labels
kubectl get nodes --show-labels

# See current pod spread
kubectl get pods -n k8squest -l app=ha-app -o wide

# Debug pending pods
kubectl describe pod <pending-pod> -n k8squest | grep -A10 Events
```
