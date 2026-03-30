## Level 93: PVC Pending in Multi-Zone Cluster

`WaitForFirstConsumer` is critical in multi-zone clusters. It delays volume binding until the pod is scheduled, so the volume is created in the same zone as the pod. `Immediate` binding can create volumes in the wrong zone, causing pods to stay Pending forever.