## Level 149: Container Image Garbage Collection

Container images accumulate on nodes over time. Kubelet does automatic garbage collection:
- `imageGCHighThresholdPercent`: Start GC when disk > 85%
- `imageGCLowThresholdPercent`: Stop GC when disk < 80%

Manual cleanup: `crictl rmi --prune` removes dangling images. For full cleanup: `crictl rmi $(crictl images -q)`