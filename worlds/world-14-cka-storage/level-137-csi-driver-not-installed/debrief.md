## Level 137: CSI Drivers

CSI (Container Storage Interface) drivers are plugins that provide storage. Each cloud/storage vendor has its own CSI driver. If the driver isn't installed, PVCs requesting that StorageClass stay Pending. Check with `kubectl get csidrivers`. For local clusters, use `kubernetes.io/no-provisioner` with static PVs.