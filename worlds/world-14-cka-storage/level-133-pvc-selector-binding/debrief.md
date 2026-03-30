## Level 133: PVC Selectors

PVCs can use label selectors to bind to specific PVs:
```yaml
spec:
  selector:
    matchLabels:
      type: fast-ssd
```
This ensures the PVC binds to a PV with that label, not just any compatible PV. Useful when you have multiple PVs and need to control which one is used.