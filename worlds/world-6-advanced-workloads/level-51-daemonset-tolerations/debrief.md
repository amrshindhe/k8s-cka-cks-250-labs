# 🎓 Mission Debrief: DaemonSet Tainted Out

## What Happened
Your log-collector DaemonSet was deployed but couldn't run on the control-plane node. The control-plane node carries a taint `node-role.kubernetes.io/control-plane:NoSchedule` that repels pods by default — protecting the node for Kubernetes system components.

## How Kubernetes Handles Taints & Tolerations

```
Node Taint:     node-role.kubernetes.io/control-plane:NoSchedule
                        ↓
                 "I repel all pods..."
                        ↓
         ...unless they have a matching toleration
```

Taints have three effects:
- **NoSchedule** — Don't place new pods here
- **PreferNoSchedule** — Try not to place pods here
- **NoExecute** — Evict existing pods and don't schedule new ones

## Why DaemonSets Need This

DaemonSets are designed to run one pod per node (e.g., log collectors, monitoring agents, CNI plugins). However, control-plane nodes are tainted by default. If your DaemonSet needs to run everywhere — including control-plane — you must explicitly tolerate the taint.

### Common DaemonSets that need this toleration:
- Log collectors (Fluentd, Filebeat)
- Node metrics exporters (Node Exporter)
- Security agents (Falco)
- CNI plugins (Calico, Cilium)

## The Fix

```yaml
tolerations:
- key: node-role.kubernetes.io/control-plane
  operator: Exists
  effect: NoSchedule
# Also for older clusters:
- key: node-role.kubernetes.io/master
  operator: Exists
  effect: NoSchedule
```

## Real-World Incident Example

### Scenario: Missing Security Agent at TechCorp
A security team deployed Falco (runtime threat detection) as a DaemonSet. In production their cluster had 3 worker nodes and 1 control-plane node. Falco was missing from the control-plane node.

**Impact:** An attacker who gained access to the control-plane node wasn't detected by Falco for 4 hours.

**Root cause:** Missing toleration for control-plane taint.

**Fix:** Added toleration, Falco began running on all 4 nodes.

**Lesson:** Always check DaemonSet pod count matches your total node count.

## Interview Questions

**Q: "When would you use a DaemonSet over a Deployment?"**
**A:** DaemonSets ensure exactly one pod per node, useful for node-level concerns: log collection, monitoring agents, network plugins, storage daemons. Deployments manage a desired replica count spread across nodes.

**Q: "How do you check if a DaemonSet is running everywhere?"**
**A:** `kubectl get ds <name> -n <ns>` — compare DESIRED vs READY. `kubectl get pods -o wide` shows which nodes each pod landed on.

**Q: "What's the difference between NoSchedule and NoExecute taints?"**
**A:** NoSchedule prevents new pods from being scheduled. NoExecute additionally evicts any existing pods that don't tolerate the taint.

## Commands You Mastered

```bash
# Check DaemonSet status
kubectl get ds log-collector -n k8squest

# See which nodes pods are on
kubectl get pods -n k8squest -l app=log-collector -o wide

# Check node taints
kubectl describe node <node-name> | grep -A5 Taints

# Add toleration by editing
kubectl edit ds log-collector -n k8squest
```

## Next Steps
You now understand how DaemonSets interact with node taints. Next challenge: Job parallelism and completion tracking.
