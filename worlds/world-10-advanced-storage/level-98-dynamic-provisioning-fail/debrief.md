## Level 98: PVC Stuck Pending No Provisioner

PVCs stay Pending when:
1. No StorageClass with that name exists
2. The StorageClass provisioner pod isn't running
3. No matching static PV exists

Always check `kubectl get storageclass` to see what's available before creating PVCs.