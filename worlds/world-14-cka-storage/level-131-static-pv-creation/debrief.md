## Level 131: Static PV Provisioning

Static provisioning: admin manually creates PVs. When PVC has `storageClassName: ""` (empty string), Kubernetes only binds it to PVs that also have empty storageClassName. Matching criteria:
- Capacity >= requested
- AccessModes match
- StorageClassName matches
- VolumeMode matches