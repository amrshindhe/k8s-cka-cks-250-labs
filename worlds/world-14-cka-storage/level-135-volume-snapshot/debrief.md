## Level 135: Volume Snapshots

VolumeSnapshot (CSI feature) creates point-in-time copies of PVCs:
```yaml
apiVersion: snapshot.storage.k8s.io/v1
kind: VolumeSnapshot
spec:
  volumeSnapshotClassName: csi-snapclass
  source:
    persistentVolumeClaimName: my-pvc
```
Restore by creating PVC from snapshot: `dataSource.name: snapshot-name, dataSource.kind: VolumeSnapshot`