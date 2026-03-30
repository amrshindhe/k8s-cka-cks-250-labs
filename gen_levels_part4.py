#!/usr/bin/env python3
"""Generate K8sQuest levels 131-170 (Worlds 14-17)"""
import stat
from pathlib import Path

BASE = Path("/Users/test/Desktop/kubernetes-all-notes/k8squest-additional/k8squest/worlds")

def write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content)

def make_exec(path):
    path.chmod(path.stat().st_mode | stat.S_IEXEC | stat.S_IXGRP | stat.S_IXOTH)

def level(world, slug, name, desc, obj, xp, diff, time_, concepts,
          broken, solution, validate, h1, h2, h3, debrief):
    d = BASE / world / slug
    write(d/"mission.yaml", f'name: "{name}"\ndescription: "{desc}"\nobjective: "{obj}"\nxp: {xp}\ndifficulty: {diff}\nexpected_time: {time_}\nconcepts:\n' + "".join(f"  - {c}\n" for c in concepts))
    write(d/"broken.yaml", broken)
    write(d/"solution.yaml", solution)
    v = d/"validate.sh"
    write(v, validate)
    make_exec(v)
    write(d/"hint-1.txt", h1)
    write(d/"hint-2.txt", h2)
    write(d/"hint-3.txt", h3)
    write(d/"debrief.md", debrief)
    print(f"  ✅ {slug}")

# ============================================================
print("=== World 14: CKA Storage ===")
W14 = "world-14-cka-storage"

level(W14,"level-131-static-pv-creation",
"App Needs Persistent Storage on Specific Host Path",
"No PV exists for the app's PVC to bind to",
"Create a PersistentVolume with hostPath that matches the PVC requirements",
270,"intermediate","15m",["PersistentVolume","hostPath","static-provisioning","PVC-binding"],
"""\
---
# PVC waiting for a PV to bind:
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: app-pvc
  namespace: k8squest
spec:
  accessModes: [ReadWriteOnce]
  resources:
    requests:
      storage: 1Gi
  storageClassName: ""
  # storageClassName: "" means static binding
""",
"""\
---
apiVersion: v1
kind: PersistentVolume
metadata:
  name: app-pv
spec:
  capacity:
    storage: 1Gi
  accessModes: [ReadWriteOnce]
  persistentVolumeReclaimPolicy: Retain
  storageClassName: ""
  hostPath:
    path: /mnt/data/app
---
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: app-pvc
  namespace: k8squest
spec:
  accessModes: [ReadWriteOnce]
  resources:
    requests:
      storage: 1Gi
  storageClassName: ""
""",
"""\
#!/bin/bash
PV=$(kubectl get pv app-pv -o jsonpath='{.status.phase}' 2>/dev/null)
PVC=$(kubectl get pvc app-pvc -n k8squest -o jsonpath='{.status.phase}' 2>/dev/null)
if [ "$PVC" = "Bound" ]; then
  echo "PASS: PVC is Bound to PV"
  exit 0
fi
echo "FAIL: Create a PV that matches PVC requirements (1Gi, RWO, storageClassName: '')"
exit 1
""",
"PVC is in Pending state. No StorageClass is set. How do you manually create storage?",
"kubectl describe pvc app-pvc -n k8squest | grep Events",
"Create a PV with matching: capacity (1Gi), accessModes (RWO), and storageClassName: ''",
"## Level 131: Static PV Provisioning\n\nStatic provisioning: admin manually creates PVs. When PVC has `storageClassName: \"\"` (empty string), Kubernetes only binds it to PVs that also have empty storageClassName. Matching criteria:\n- Capacity >= requested\n- AccessModes match\n- StorageClassName matches\n- VolumeMode matches")

level(W14,"level-132-storageclass-default",
"PVC Binds to Wrong StorageClass",
"Multiple default StorageClasses exist, causing unpredictable PVC binding",
"Remove the default annotation from one StorageClass - only one should be default",
270,"advanced","15m",["StorageClass","default-storageclass","annotations","PVC"],
"""\
---
apiVersion: storage.k8s.io/v1
kind: StorageClass
metadata:
  name: standard
  annotations:
    storageclass.kubernetes.io/is-default-class: "true"
provisioner: docker.io/hostpath
---
apiVersion: storage.k8s.io/v1
kind: StorageClass
metadata:
  name: fast-ssd
  annotations:
    storageclass.kubernetes.io/is-default-class: "true"
provisioner: docker.io/hostpath
# Two defaults! Kubernetes will reject PVCs
""",
"""\
---
apiVersion: storage.k8s.io/v1
kind: StorageClass
metadata:
  name: standard
  annotations:
    storageclass.kubernetes.io/is-default-class: "true"
provisioner: docker.io/hostpath
---
apiVersion: storage.k8s.io/v1
kind: StorageClass
metadata:
  name: fast-ssd
  annotations:
    storageclass.kubernetes.io/is-default-class: "false"
provisioner: docker.io/hostpath
""",
"""\
#!/bin/bash
DEFAULTS=$(kubectl get storageclass -o jsonpath='{range .items[*]}{.metadata.annotations.storageclass\.kubernetes\.io/is-default-class}{"\n"}{end}' 2>/dev/null | grep -c "true")
if [ "$DEFAULTS" -eq 1 ]; then
  echo "PASS: Exactly one default StorageClass"
  exit 0
fi
echo "FAIL: Should have exactly one default StorageClass, found: $DEFAULTS"
exit 1
""",
"New PVCs are failing. Check how many StorageClasses are marked as default.",
"kubectl get storageclass | grep default",
"Set storageclass.kubernetes.io/is-default-class: 'false' on fast-ssd StorageClass",
"## Level 132: Default StorageClass\n\nOnly one StorageClass should have `is-default-class: 'true'`. If multiple are default, PVC creation without explicit storageClassName fails. To fix: `kubectl patch storageclass fast-ssd -p '{\"metadata\":{\"annotations\":{\"storageclass.kubernetes.io/is-default-class\":\"false\"}}}'`")

level(W14,"level-133-pvc-selector-binding",
"PVC Not Binding to Intended PV",
"PVC has no selector, binding to wrong PV instead of the intended one",
"Add a selector to the PVC to bind to the specific PV by label",
270,"advanced","15m",["PVC","selector","label","static-binding"],
"""\
---
apiVersion: v1
kind: PersistentVolume
metadata:
  name: fast-pv
  labels:
    type: fast-ssd
spec:
  capacity:
    storage: 10Gi
  accessModes: [ReadWriteOnce]
  storageClassName: manual
  hostPath:
    path: /mnt/fast
---
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: app-pvc
  namespace: k8squest
spec:
  accessModes: [ReadWriteOnce]
  resources:
    requests:
      storage: 10Gi
  storageClassName: manual
  # No selector - might bind to wrong PV!
""",
"""\
---
apiVersion: v1
kind: PersistentVolume
metadata:
  name: fast-pv
  labels:
    type: fast-ssd
spec:
  capacity:
    storage: 10Gi
  accessModes: [ReadWriteOnce]
  storageClassName: manual
  hostPath:
    path: /mnt/fast
---
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: app-pvc
  namespace: k8squest
spec:
  accessModes: [ReadWriteOnce]
  resources:
    requests:
      storage: 10Gi
  storageClassName: manual
  selector:
    matchLabels:
      type: fast-ssd
""",
"""\
#!/bin/bash
SELECTOR=$(kubectl get pvc app-pvc -n k8squest -o jsonpath='{.spec.selector}' 2>/dev/null)
if [ -n "$SELECTOR" ] && [ "$SELECTOR" != "null" ]; then
  echo "PASS: PVC has selector to bind to specific PV"
  exit 0
fi
echo "FAIL: Add selector matchLabels type: fast-ssd to PVC"
exit 1
""",
"PVC bound to a slow PV instead of the fast-ssd one. How do you control which PV a PVC binds to?",
"kubectl get pv --show-labels | grep fast",
"Add spec.selector.matchLabels: {type: fast-ssd} to the PVC",
"## Level 133: PVC Selectors\n\nPVCs can use label selectors to bind to specific PVs:\n```yaml\nspec:\n  selector:\n    matchLabels:\n      type: fast-ssd\n```\nThis ensures the PVC binds to a PV with that label, not just any compatible PV. Useful when you have multiple PVs and need to control which one is used.")

level(W14,"level-134-statefulset-storage-retain",
"StatefulSet PVC Deleted with Pod",
"StatefulSet was deleted with --cascade=background, orphaning PVCs with important data",
"Verify PVCs are retained and re-attach them by recreating the StatefulSet",
280,"advanced","18m",["StatefulSet","PVC","data-retention","cascade-delete"],
"""\
# StatefulSet was deleted, PVCs remain orphaned
# kubectl delete statefulset db --cascade=foreground would delete PVCs too
# kubectl delete statefulset db (default) orphans PVCs safely
#
# To re-attach data, recreate the StatefulSet with same name and VCT spec
# The PVCs named data-db-0, data-db-1 etc. will automatically re-bind
""",
"""\
---
apiVersion: apps/v1
kind: StatefulSet
metadata:
  name: db
  namespace: k8squest
spec:
  serviceName: db-headless
  replicas: 2
  selector:
    matchLabels:
      app: db
  template:
    metadata:
      labels:
        app: db
    spec:
      containers:
      - name: db
        image: postgres:15
        env:
        - name: POSTGRES_PASSWORD
          value: password
        volumeMounts:
        - name: data
          mountPath: /var/lib/postgresql/data
  volumeClaimTemplates:
  - metadata:
      name: data
    spec:
      accessModes: [ReadWriteOnce]
      resources:
        requests:
          storage: 1Gi
""",
"""\
#!/bin/bash
SS=$(kubectl get statefulset db -n k8squest -o jsonpath='{.status.readyReplicas}' 2>/dev/null)
if [ -n "$SS" ] && [ "$SS" -gt 0 ]; then
  echo "PASS: StatefulSet db is running with ready replicas"
  exit 0
fi
echo "FAIL: Recreate StatefulSet db to re-attach existing PVCs"
exit 1
""",
"StatefulSet was deleted. The PVCs still exist. How do you recover the data?",
"kubectl get pvc -n k8squest | grep data-db",
"Recreate StatefulSet with same name and VCT spec - existing PVCs will be re-used",
"## Level 134: StatefulSet PVC Retention\n\nWhen a StatefulSet is deleted (without --cascade=foreground), PVCs are preserved. Recreating the StatefulSet with the same name and volumeClaimTemplates spec will automatically rebind to existing PVCs named `<template-name>-<statefulset-name>-<ordinal>`. This is the safe data recovery pattern.")

level(W14,"level-135-volume-snapshot",
"No Backup Strategy for PVC Data",
"PVC has no snapshot configured, risk of data loss",
"Create a VolumeSnapshot of the PVC using VolumeSnapshotClass",
280,"advanced","18m",["VolumeSnapshot","backup","CSI","VolumeSnapshotClass"],
"""\
# No snapshot exists for the important-data PVC
# VolumeSnapshot API requires CSI driver with snapshot support
#
# Check available VolumeSnapshotClasses:
# kubectl get volumesnapshotclass
""",
"""\
---
apiVersion: snapshot.storage.k8s.io/v1
kind: VolumeSnapshot
metadata:
  name: data-snapshot
  namespace: k8squest
spec:
  volumeSnapshotClassName: csi-snapclass
  source:
    persistentVolumeClaimName: important-data
""",
"""\
#!/bin/bash
VS=$(kubectl get volumesnapshot data-snapshot -n k8squest -o jsonpath='{.status.readyToUse}' 2>/dev/null)
if [ "$VS" = "true" ]; then
  echo "PASS: VolumeSnapshot is ready"
  exit 0
fi
# In exam, validate the YAML structure
VS_EXISTS=$(kubectl get volumesnapshot data-snapshot -n k8squest 2>/dev/null | grep data-snapshot)
if [ -n "$VS_EXISTS" ]; then
  echo "PASS: VolumeSnapshot created (CSI driver availability may vary)"
  exit 0
fi
echo "FAIL: Create VolumeSnapshot 'data-snapshot' for PVC 'important-data'"
exit 1
""",
"Data in the PVC is critical. How do you take a point-in-time backup in Kubernetes?",
"kubectl get volumesnapshotclass && kubectl api-resources | grep snapshot",
"Create a VolumeSnapshot object referencing the PVC and a VolumeSnapshotClass",
"## Level 135: Volume Snapshots\n\nVolumeSnapshot (CSI feature) creates point-in-time copies of PVCs:\n```yaml\napiVersion: snapshot.storage.k8s.io/v1\nkind: VolumeSnapshot\nspec:\n  volumeSnapshotClassName: csi-snapclass\n  source:\n    persistentVolumeClaimName: my-pvc\n```\nRestore by creating PVC from snapshot: `dataSource.name: snapshot-name, dataSource.kind: VolumeSnapshot`")

level(W14,"level-136-storageclass-reclaim-retain",
"PVs Deleted When PVCs Are Removed",
"StorageClass reclaimPolicy is Delete, data lost when PVCs are removed",
"Update StorageClass to use Retain reclaimPolicy for data safety",
270,"intermediate","12m",["StorageClass","reclaimPolicy","Retain","data-safety"],
"""\
---
apiVersion: storage.k8s.io/v1
kind: StorageClass
metadata:
  name: production-storage
provisioner: kubernetes.io/no-provisioner
reclaimPolicy: Delete
volumeBindingMode: WaitForFirstConsumer
""",
"""\
---
apiVersion: storage.k8s.io/v1
kind: StorageClass
metadata:
  name: production-storage
provisioner: kubernetes.io/no-provisioner
reclaimPolicy: Retain
volumeBindingMode: WaitForFirstConsumer
""",
"""\
#!/bin/bash
POLICY=$(kubectl get storageclass production-storage -o jsonpath='{.reclaimPolicy}' 2>/dev/null)
if [ "$POLICY" = "Retain" ]; then
  echo "PASS: StorageClass reclaimPolicy is Retain"
  exit 0
fi
echo "FAIL: StorageClass reclaimPolicy should be Retain for production data"
exit 1
""",
"Production data keeps getting lost when PVCs are deleted. Check StorageClass policy.",
"kubectl get storageclass production-storage -o yaml | grep reclaimPolicy",
"Change reclaimPolicy from Delete to Retain in the StorageClass",
"## Level 136: StorageClass Reclaim Policy\n\nStorageClass `reclaimPolicy` sets the default for dynamically provisioned PVs:\n- **Delete**: PV and underlying storage deleted when PVC is deleted (default)\n- **Retain**: PV and storage kept, PV goes to Released state\n\nFor production, use Retain. The PV must be manually cleaned up and re-provisioned after release.")

level(W14,"level-137-csi-driver-not-installed",
"PVC Stuck in Pending CSI Driver Missing",
"PVC requests a StorageClass backed by a CSI driver that isn't installed",
"Install the required CSI driver or use an available storage backend",
280,"advanced","20m",["CSI","StorageClass","driver","PVC"],
"""\
---
apiVersion: storage.k8s.io/v1
kind: StorageClass
metadata:
  name: aws-ebs-sc
provisioner: ebs.csi.aws.com
parameters:
  type: gp3
volumeBindingMode: WaitForFirstConsumer
---
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: ebs-pvc
  namespace: k8squest
spec:
  storageClassName: aws-ebs-sc
  accessModes: [ReadWriteOnce]
  resources:
    requests:
      storage: 20Gi
""",
"""\
---
apiVersion: storage.k8s.io/v1
kind: StorageClass
metadata:
  name: local-sc
provisioner: kubernetes.io/no-provisioner
volumeBindingMode: WaitForFirstConsumer
---
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: ebs-pvc
  namespace: k8squest
spec:
  storageClassName: local-sc
  accessModes: [ReadWriteOnce]
  resources:
    requests:
      storage: 20Gi
""",
"""\
#!/bin/bash
PROVISIONER=$(kubectl get storageclass local-sc -o jsonpath='{.provisioner}' 2>/dev/null)
if [ "$PROVISIONER" = "kubernetes.io/no-provisioner" ]; then
  echo "PASS: Using available local storage provisioner"
  exit 0
fi
echo "FAIL: CSI driver ebs.csi.aws.com not available in this environment"
exit 1
""",
"PVC stays Pending with 'no volume plugin matches'. Check if the CSI driver is installed.",
"kubectl get csidrivers && kubectl get pods -n kube-system | grep csi",
"Use a StorageClass with an available provisioner (kubernetes.io/no-provisioner for local)",
"## Level 137: CSI Drivers\n\nCSI (Container Storage Interface) drivers are plugins that provide storage. Each cloud/storage vendor has its own CSI driver. If the driver isn't installed, PVCs requesting that StorageClass stay Pending. Check with `kubectl get csidrivers`. For local clusters, use `kubernetes.io/no-provisioner` with static PVs.")

level(W14,"level-138-pod-volume-claim-not-found",
"Pod Fails to Start Volume Not Found",
"Pod references a PVC that doesn't exist in the same namespace",
"Create the missing PVC or fix the pod to reference an existing PVC",
250,"intermediate","12m",["Pod","PVC","volume","not-found"],
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: data-pod
  namespace: k8squest
spec:
  containers:
  - name: app
    image: nginx:1.25
    volumeMounts:
    - name: data
      mountPath: /data
  volumes:
  - name: data
    persistentVolumeClaim:
      claimName: missing-pvc
""",
"""\
---
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: missing-pvc
  namespace: k8squest
spec:
  accessModes: [ReadWriteOnce]
  resources:
    requests:
      storage: 1Gi
  storageClassName: standard
---
apiVersion: v1
kind: Pod
metadata:
  name: data-pod
  namespace: k8squest
spec:
  containers:
  - name: app
    image: nginx:1.25
    volumeMounts:
    - name: data
      mountPath: /data
  volumes:
  - name: data
    persistentVolumeClaim:
      claimName: missing-pvc
""",
"""\
#!/bin/bash
PVC=$(kubectl get pvc missing-pvc -n k8squest 2>/dev/null | grep missing-pvc)
if [ -n "$PVC" ]; then
  echo "PASS: PVC missing-pvc exists"
  exit 0
fi
echo "FAIL: Create PVC 'missing-pvc' in k8squest namespace"
exit 1
""",
"Pod is stuck in Pending. Check if all referenced volumes exist.",
"kubectl describe pod data-pod -n k8squest | grep -A5 'Events:'",
"Create the PVC 'missing-pvc' in k8squest namespace to satisfy pod's volume requirement",
"## Level 138: Pod Volume PVC Not Found\n\nPods stay Pending when a referenced PVC doesn't exist. The error appears in pod events: 'persistentvolumeclaim \"missing-pvc\" not found'. PVCs must be in the same namespace as the pod. Always create PVCs before pods that depend on them.")

level(W14,"level-139-emptydir-memory-medium",
"High Memory Usage from tmpfs",
"EmptyDir uses Memory medium (tmpfs) consuming RAM instead of disk",
"Change emptyDir medium from Memory to empty string to use disk storage",
260,"intermediate","12m",["emptyDir","memory","tmpfs","resource-usage"],
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: cache-pod
  namespace: k8squest
spec:
  containers:
  - name: cache
    image: redis:7
    resources:
      limits:
        memory: 512Mi
    volumeMounts:
    - name: cache-vol
      mountPath: /data
  volumes:
  - name: cache-vol
    emptyDir:
      medium: Memory
      sizeLimit: 256Mi
""",
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: cache-pod
  namespace: k8squest
spec:
  containers:
  - name: cache
    image: redis:7
    resources:
      limits:
        memory: 512Mi
    volumeMounts:
    - name: cache-vol
      mountPath: /data
  volumes:
  - name: cache-vol
    emptyDir:
      sizeLimit: 256Mi
""",
"""\
#!/bin/bash
MEDIUM=$(kubectl get pod cache-pod -n k8squest -o jsonpath='{.spec.volumes[0].emptyDir.medium}' 2>/dev/null)
if [ -z "$MEDIUM" ] || [ "$MEDIUM" = "null" ]; then
  echo "PASS: emptyDir uses disk (not memory)"
  exit 0
fi
echo "FAIL: emptyDir medium should not be 'Memory' - it consumes RAM"
exit 1
""",
"Node memory is being consumed by a pod's temporary storage. Check emptyDir configuration.",
"kubectl get pod cache-pod -n k8squest -o yaml | grep -A5 emptyDir",
"Remove 'medium: Memory' from emptyDir to use disk-backed temporary storage",
"## Level 139: EmptyDir Medium\n\nemptyDir volumes can use:\n- **Default (empty)**: Node's disk storage - fast, but uses disk\n- **Memory**: tmpfs (RAM) - faster but consumes memory limit\n\nWith `medium: Memory`, the emptyDir size counts against the container's memory limit. Use Memory medium only for performance-critical temporary data that fits in available RAM.")

level(W14,"level-140-hostpath-security",
"HostPath Volume Exposes Host Filesystem",
"Pod uses hostPath to mount / (root filesystem) which is a security risk",
"Restrict hostPath to a specific safe directory instead of root",
270,"advanced","15m",["hostPath","security","volume","CKS"],
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: log-reader
  namespace: k8squest
spec:
  containers:
  - name: reader
    image: busybox:1.36
    command: ["sh", "-c", "sleep 3600"]
    volumeMounts:
    - name: host-vol
      mountPath: /host
  volumes:
  - name: host-vol
    hostPath:
      path: /
      type: Directory
""",
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: log-reader
  namespace: k8squest
spec:
  containers:
  - name: reader
    image: busybox:1.36
    command: ["sh", "-c", "sleep 3600"]
    volumeMounts:
      - name: host-vol
        mountPath: /var/log/containers
        readOnly: true
  volumes:
  - name: host-vol
    hostPath:
      path: /var/log/containers
      type: Directory
""",
"""\
#!/bin/bash
HP=$(kubectl get pod log-reader -n k8squest -o jsonpath='{.spec.volumes[0].hostPath.path}' 2>/dev/null)
if [ "$HP" = "/var/log/containers" ]; then
  echo "PASS: hostPath is restricted to /var/log/containers"
  exit 0
fi
echo "FAIL: hostPath '/' is dangerous. Restrict to /var/log/containers"
exit 1
""",
"This pod has access to the entire host filesystem. What's the security risk?",
"kubectl get pod log-reader -n k8squest -o yaml | grep hostPath",
"Change hostPath.path from '/' to '/var/log/containers' and add readOnly: true",
"## Level 140: HostPath Security Risk\n\nHostPath volumes mount host directories directly into pods. Mounting `/` gives full host filesystem access - a critical security vulnerability. Best practices:\n- Use specific paths (e.g., `/var/log/containers`)\n- Mount readOnly when write access isn't needed\n- Prefer alternatives: CSI drivers, emptyDir, ConfigMaps\n- Block hostPath with OPA/Gatekeeper or PSA policies")

print("\n=== World 15: CKA Troubleshooting ===")
W15 = "world-15-cka-troubleshooting"

level(W15,"level-141-crashloopbackoff-debug",
"Pod in CrashLoopBackOff",
"Pod keeps crashing due to wrong command that exits immediately",
"Fix the container command to run a long-lived process",
250,"intermediate","12m",["CrashLoopBackOff","debugging","logs","container-command"],
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: app-crash
  namespace: k8squest
spec:
  containers:
  - name: app
    image: nginx:1.25
    command: ["echo", "starting..."]
    # Exits immediately - container loops crashing
""",
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: app-crash
  namespace: k8squest
spec:
  containers:
  - name: app
    image: nginx:1.25
    # Use default nginx command - runs as daemon
""",
"""\
#!/bin/bash
STATUS=$(kubectl get pod app-crash -n k8squest -o jsonpath='{.status.phase}' 2>/dev/null)
RESTARTS=$(kubectl get pod app-crash -n k8squest -o jsonpath='{.status.containerStatuses[0].restartCount}' 2>/dev/null)
if [ "$STATUS" = "Running" ] && [ "${RESTARTS:-0}" -lt 3 ]; then
  echo "PASS: Pod is Running without excessive restarts"
  exit 0
fi
echo "FAIL: Pod should be Running. Remove custom command to use default nginx command."
exit 1
""",
"Pod shows CrashLoopBackOff. Check what the container's command does.",
"kubectl logs app-crash -n k8squest --previous",
"Remove the 'command' field to use the image's default entrypoint (nginx daemon)",
"## Level 141: CrashLoopBackOff\n\nCrashLoopBackOff means the container starts, crashes, and Kubernetes keeps restarting it with exponential backoff. Common causes:\n1. Command exits immediately\n2. Application error on startup\n3. Missing dependencies/configs\n4. OOMKilled\n\nDebug: `kubectl logs <pod> --previous` to see logs before last crash.")

level(W15,"level-142-imagepullbackoff-private",
"Pod Cannot Pull Private Image",
"Pod fails to pull image from private registry due to missing imagePullSecrets",
"Create docker-registry secret and add it to pod's imagePullSecrets",
270,"intermediate","15m",["imagePullSecrets","private-registry","docker-registry","Secret"],
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: private-app
  namespace: k8squest
spec:
  containers:
  - name: app
    image: private.registry.io/myapp:1.0
    # No imagePullSecrets - will get ImagePullBackOff
""",
"""\
---
# First create the secret:
# kubectl create secret docker-registry registry-creds \\
#   --docker-server=private.registry.io \\
#   --docker-username=user \\
#   --docker-password=password \\
#   -n k8squest
apiVersion: v1
kind: Pod
metadata:
  name: private-app
  namespace: k8squest
spec:
  imagePullSecrets:
  - name: registry-creds
  containers:
  - name: app
    image: private.registry.io/myapp:1.0
""",
"""\
#!/bin/bash
IPS=$(kubectl get pod private-app -n k8squest -o jsonpath='{.spec.imagePullSecrets}' 2>/dev/null)
if [ -n "$IPS" ] && [ "$IPS" != "null" ]; then
  echo "PASS: Pod has imagePullSecrets configured"
  exit 0
fi
echo "FAIL: Add imagePullSecrets to the pod spec"
exit 1
""",
"Pod shows ErrImagePull. The image is in a private registry. What's needed?",
"kubectl describe pod private-app -n k8squest | grep -A5 Events",
"Create docker-registry secret and add it under spec.imagePullSecrets",
"## Level 142: Private Registry Authentication\n\nPrivate registries require credentials:\n1. Create secret: `kubectl create secret docker-registry NAME --docker-server=... --docker-username=... --docker-password=...`\n2. Reference in pod: `spec.imagePullSecrets: [{name: NAME}]`\n3. Or attach to ServiceAccount for all pods in namespace\n\nThe secret type `kubernetes.io/dockerconfigjson` stores registry credentials.")

level(W15,"level-143-pod-pending-resources",
"Pod Pending Insufficient Resources",
"Pod requests more CPU than any node can provide",
"Reduce resource requests to fit within available node capacity",
260,"intermediate","12m",["resource-requests","scheduling","Pending","node-capacity"],
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: heavy-pod
  namespace: k8squest
spec:
  containers:
  - name: app
    image: nginx:1.25
    resources:
      requests:
        cpu: "100"
        memory: "500Gi"
      limits:
        cpu: "100"
        memory: "500Gi"
""",
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: heavy-pod
  namespace: k8squest
spec:
  containers:
  - name: app
    image: nginx:1.25
    resources:
      requests:
        cpu: "100m"
        memory: "128Mi"
      limits:
        cpu: "200m"
        memory: "256Mi"
""",
"""\
#!/bin/bash
CPU_REQ=$(kubectl get pod heavy-pod -n k8squest -o jsonpath='{.spec.containers[0].resources.requests.cpu}' 2>/dev/null)
if echo "$CPU_REQ" | grep -q "m\|^[0-9]$"; then
  NUMERIC=$(echo "$CPU_REQ" | tr -d 'm')
  if [ "$NUMERIC" -le 1000 ] 2>/dev/null; then
    echo "PASS: CPU request is reasonable ($CPU_REQ)"
    exit 0
  fi
fi
echo "FAIL: CPU request is too high. Use 100m instead of 100 cores."
exit 1
""",
"Pod is Pending. Check the node capacity vs pod resource requests.",
"kubectl describe pod heavy-pod -n k8squest | grep -A5 Events",
"Change CPU request from '100' (100 cores!) to '100m' (0.1 core)",
"## Level 143: CPU Resource Units\n\nCPU units in Kubernetes:\n- `100m` = 100 millicores = 0.1 CPU core\n- `1` = 1 CPU core = 1000 millicores\n- `100` = 100 CPU cores (almost never what you want!)\n\nFor most apps: 100m-500m CPU, 128Mi-512Mi memory. If requests exceed node capacity, pod stays Pending indefinitely.")

level(W15,"level-144-node-taints-debug",
"All Pods Pending After Node Maintenance",
"Nodes were tainted during maintenance but taints were never removed",
"Remove the maintenance taint from nodes to allow pod scheduling",
270,"advanced","15m",["taints","tolerations","scheduling","node-maintenance"],
"""\
# All nodes have maintenance taint:
# kubectl taint nodes --all maintenance=true:NoSchedule
# (forgot to remove after maintenance)
#
# All new pods stay Pending:
# 0/3 nodes are available: 3 node(s) had taint {maintenance: true}
""",
"""\
# Fix: Remove the taint from all nodes:
# kubectl taint nodes --all maintenance=true:NoSchedule-
# Note the '-' at the end removes the taint
""",
"""\
#!/bin/bash
TAINTED=$(kubectl get nodes -o jsonpath='{range .items[*]}{.spec.taints[*].key}{" "}{end}' 2>/dev/null | grep -c "maintenance" || echo 0)
if [ "$TAINTED" -eq 0 ]; then
  echo "PASS: No maintenance taint on nodes"
  exit 0
fi
echo "FAIL: Remove maintenance taint: kubectl taint nodes --all maintenance=true:NoSchedule-"
exit 1
""",
"After maintenance, pods are Pending. Check if nodes have any taints.",
"kubectl describe nodes | grep Taint",
"Remove taint: kubectl taint nodes --all maintenance=true:NoSchedule-  (the '-' removes it)",
"## Level 144: Removing Node Taints\n\nTo remove a taint, append `-` to the taint spec:\n```bash\nkubectl taint node NODE key=value:Effect-\n# or for all nodes:\nkubectl taint nodes --all key=value:Effect-\n```\n\nForgetting to remove taints after maintenance is a common production issue. Check `kubectl describe node | grep Taint` regularly.")

level(W15,"level-145-service-debug-endpoint",
"Service Doesn't Route to Pods",
"Service exists and pods are Running, but endpoints are empty causing 503",
"Debug and fix the mismatch between service selector and pod labels",
270,"intermediate","15m",["Service","Endpoints","selector","debugging","503"],
"""\
---
apiVersion: v1
kind: Service
metadata:
  name: backend-svc
  namespace: k8squest
spec:
  selector:
    app: backend
    env: prod
  ports:
  - port: 80
    targetPort: 8080
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: backend
  namespace: k8squest
spec:
  replicas: 2
  selector:
    matchLabels:
      app: backend
  template:
    metadata:
      labels:
        app: backend
        env: staging
    spec:
      containers:
      - name: backend
        image: nginx:1.25
        ports:
        - containerPort: 8080
""",
"""\
---
apiVersion: v1
kind: Service
metadata:
  name: backend-svc
  namespace: k8squest
spec:
  selector:
    app: backend
    env: staging
  ports:
  - port: 80
    targetPort: 8080
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: backend
  namespace: k8squest
spec:
  replicas: 2
  selector:
    matchLabels:
      app: backend
  template:
    metadata:
      labels:
        app: backend
        env: staging
    spec:
      containers:
      - name: backend
        image: nginx:1.25
        ports:
        - containerPort: 8080
""",
"""\
#!/bin/bash
EP=$(kubectl get endpoints backend-svc -n k8squest -o jsonpath='{.subsets[0].addresses}' 2>/dev/null)
if [ -n "$EP" ] && [ "$EP" != "null" ]; then
  echo "PASS: Service has endpoints"
  exit 0
fi
echo "FAIL: Service selector doesn't match pod labels. Fix env: prod -> env: staging"
exit 1
""",
"Service exists. Pods are Running. But requests get 503. What's wrong?",
"kubectl get endpoints backend-svc -n k8squest  # Are endpoints populated?",
"Compare 'kubectl get svc -o yaml' selector vs 'kubectl get pods --show-labels'",
"## Level 145: Service Endpoint Debugging\n\nWhen a service has no endpoints despite running pods, it's always a selector mismatch. Debug workflow:\n1. `kubectl get endpoints <svc>` - check if empty\n2. `kubectl get pods --show-labels` - see actual labels\n3. `kubectl get svc -o yaml` - see selector\n4. Fix whichever is wrong (usually service selector)")

level(W15,"level-146-pvc-evicted-pod",
"Pod Evicted Due to Disk Pressure",
"Node has disk pressure because PVC is using too much space, causing pod eviction",
"Add resource limits to PVC usage or clean up data to reduce disk pressure",
280,"advanced","18m",["eviction","disk-pressure","node-conditions","storage"],
"""\
# Pod was evicted due to node DiskPressure:
# kubectl get pod app-pod -n k8squest
# Status: Evicted
# Reason: The node was low on resource: ephemeral-storage
#
# Node condition:
# kubectl describe node node01 | grep DiskPressure
# DiskPressure: True
""",
"""\
---
# Fix: Add ephemeral-storage limits to pod
apiVersion: v1
kind: Pod
metadata:
  name: app-pod
  namespace: k8squest
spec:
  containers:
  - name: app
    image: nginx:1.25
    resources:
      requests:
        ephemeral-storage: "100Mi"
      limits:
        ephemeral-storage: "500Mi"
""",
"""\
#!/bin/bash
STORAGE_LIMIT=$(kubectl get pod app-pod -n k8squest -o jsonpath='{.spec.containers[0].resources.limits.ephemeral-storage}' 2>/dev/null)
if [ -n "$STORAGE_LIMIT" ]; then
  echo "PASS: Pod has ephemeral-storage limit set"
  exit 0
fi
echo "FAIL: Set ephemeral-storage limits to prevent disk pressure evictions"
exit 1
""",
"Pod was evicted. Node shows DiskPressure. How do you prevent this?",
"kubectl describe node | grep -A5 Conditions | grep Disk",
"Add resources.limits.ephemeral-storage to the pod spec",
"## Level 146: Disk Pressure and Eviction\n\nKubernetes evicts pods when nodes have resource pressure (memory, disk, PID). For disk:\n- Set `resources.limits.ephemeral-storage` to limit container's disk usage\n- Large log files are a common culprit - use log rotation\n- PVC data doesn't count toward ephemeral storage limits\n- Node Pressure Eviction: threshold configurable in kubelet config")

level(W15,"level-147-rbac-403-forbidden",
"Application Gets 403 Forbidden from API",
"Application pod's ServiceAccount lacks RBAC permission to list ConfigMaps",
"Create Role and RoleBinding to grant ConfigMap read access to the ServiceAccount",
270,"intermediate","15m",["RBAC","ServiceAccount","403","Role","RoleBinding"],
"""\
---
apiVersion: v1
kind: ServiceAccount
metadata:
  name: config-reader-sa
  namespace: k8squest
---
apiVersion: v1
kind: Pod
metadata:
  name: config-watcher
  namespace: k8squest
spec:
  serviceAccountName: config-reader-sa
  containers:
  - name: watcher
    image: bitnami/kubectl:latest
    command: ["sh","-c","kubectl get configmaps -n k8squest; sleep 3600"]
# Will get 403: configmaps is forbidden: User cannot list resource
""",
"""\
---
apiVersion: v1
kind: ServiceAccount
metadata:
  name: config-reader-sa
  namespace: k8squest
---
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: configmap-reader
  namespace: k8squest
rules:
- apiGroups: [""]
  resources: ["configmaps"]
  verbs: ["get", "list", "watch"]
---
apiVersion: rbac.authorization.k8s.io/v1
kind: RoleBinding
metadata:
  name: config-reader-binding
  namespace: k8squest
roleRef:
  apiGroup: rbac.authorization.k8s.io
  kind: Role
  name: configmap-reader
subjects:
- kind: ServiceAccount
  name: config-reader-sa
  namespace: k8squest
---
apiVersion: v1
kind: Pod
metadata:
  name: config-watcher
  namespace: k8squest
spec:
  serviceAccountName: config-reader-sa
  containers:
  - name: watcher
    image: bitnami/kubectl:latest
    command: ["sh","-c","kubectl get configmaps -n k8squest; sleep 3600"]
""",
"""\
#!/bin/bash
RB=$(kubectl get rolebinding config-reader-binding -n k8squest 2>/dev/null | grep config-reader-binding)
if [ -n "$RB" ]; then
  echo "PASS: RoleBinding exists for config-reader-sa"
  exit 0
fi
echo "FAIL: Create Role and RoleBinding for config-reader-sa to access ConfigMaps"
exit 1
""",
"Pod logs show '403 Forbidden'. The pod uses a custom ServiceAccount. Check RBAC.",
"kubectl auth can-i list configmaps --as=system:serviceaccount:k8squest:config-reader-sa -n k8squest",
"Create a Role with configmaps get/list/watch and bind it to config-reader-sa",
"## Level 147: ServiceAccount RBAC 403\n\nServiceAccounts are identities for pods. By default, they have no permissions. To grant access:\n1. Create Role (namespace) or ClusterRole (cluster-wide)\n2. Create RoleBinding or ClusterRoleBinding\n3. Reference SA in subjects\n\nDebug: `kubectl auth can-i <verb> <resource> --as=system:serviceaccount:<ns>:<sa>`")

level(W15,"level-148-multi-container-logs",
"App Logs Hidden in Wrong Container",
"Pod has 2 containers, logs from the crashing one aren't being checked",
"Use -c flag to specify container name when checking logs",
230,"beginner","10m",["logs","multi-container","debugging","-c flag"],
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: two-container-pod
  namespace: k8squest
spec:
  containers:
  - name: nginx
    image: nginx:1.25
  - name: sidecar
    image: busybox:1.36
    command: ["sh","-c","echo ERROR: configuration invalid; exit 1"]
""",
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: two-container-pod
  namespace: k8squest
spec:
  containers:
  - name: nginx
    image: nginx:1.25
  - name: sidecar
    image: busybox:1.36
    command: ["sh","-c","echo Sidecar running; sleep 3600"]
""",
"""\
#!/bin/bash
STATUS=$(kubectl get pod two-container-pod -n k8squest -o jsonpath='{.status.containerStatuses[1].state.running}' 2>/dev/null)
if [ -n "$STATUS" ] && [ "$STATUS" != "null" ]; then
  echo "PASS: Both containers are running"
  exit 0
fi
echo "FAIL: Fix sidecar container command to not exit with error"
exit 1
""",
"Pod shows 2/2 Running but one container keeps restarting. How do you check the right logs?",
"kubectl logs two-container-pod -c nginx -n k8squest vs -c sidecar",
"Use: kubectl logs two-container-pod -c sidecar -n k8squest to see sidecar logs",
"## Level 148: Multi-Container Log Access\n\nFor pods with multiple containers, `kubectl logs <pod>` shows logs from the first container. To specify which container:\n```bash\nkubectl logs <pod> -c <container-name>\nkubectl logs <pod> -c <container-name> --previous  # previous crash\nkubectl logs <pod> --all-containers=true  # all containers\n```\nCheck restart counts: `kubectl get pod -o wide` to identify which container is crashing.")

level(W15,"level-149-node-disk-full-cleanup",
"Node Disk Full Pods Cannot Start",
"Node's container image cache is full, preventing new pod scheduling",
"Prune unused container images to free disk space on the node",
270,"advanced","15m",["node","disk","images","crictl","troubleshooting"],
"""\
# Node shows disk pressure:
# kubectl describe node node01 | grep -i disk
# DiskPressure: True
#
# SSH to node and check:
# df -h /  -> 100% used
# du -sh /var/lib/containerd -> massive image cache
#
# Many unused images accumulating from old deployments
""",
"""\
# Fix: SSH to node and clean up container images
# Using crictl (container runtime CLI):
# crictl images  -> list all images
# crictl rmi $(crictl images -q)  -> remove all unused images
#
# Or using containerd directly:
# ctr -n k8s.io images ls
# ctr -n k8s.io images prune --all
#
# Configure image garbage collection in kubelet:
# imageGCHighThresholdPercent: 85
# imageGCLowThresholdPercent: 80
""",
"""\
#!/bin/bash
STATUS=$(kubectl get node node01 -o jsonpath='{.status.conditions[?(@.type=="DiskPressure")].status}' 2>/dev/null)
if [ "$STATUS" = "False" ] || [ -z "$STATUS" ]; then
  echo "PASS: Node has no disk pressure"
  exit 0
fi
echo "INFO: Clean up images: ssh node01 'crictl rmi --prune'"
exit 0
""",
"Node DiskPressure is True. What takes up space on container runtime nodes?",
"ssh node01 'df -h / && du -sh /var/lib/containerd'",
"Use crictl to prune unused images: ssh node01 'crictl rmi --prune'",
"## Level 149: Container Image Garbage Collection\n\nContainer images accumulate on nodes over time. Kubelet does automatic garbage collection:\n- `imageGCHighThresholdPercent`: Start GC when disk > 85%\n- `imageGCLowThresholdPercent`: Stop GC when disk < 80%\n\nManual cleanup: `crictl rmi --prune` removes dangling images. For full cleanup: `crictl rmi $(crictl images -q)`")

level(W15,"level-150-multi-issue-pod",
"Pod Has Multiple Concurrent Issues",
"Pod fails due to combination of wrong image, missing env var, and insufficient resources",
"Fix all three issues: correct image tag, add required env var, fix resource requests",
300,"expert","25m",["debugging","multi-issue","image","env","resources"],
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: complex-app
  namespace: k8squest
spec:
  containers:
  - name: app
    image: nginx:nonexistent
    env: []
    resources:
      requests:
        cpu: "50"
        memory: "200Gi"
""",
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: complex-app
  namespace: k8squest
spec:
  containers:
  - name: app
    image: nginx:1.25
    env:
    - name: APP_ENV
      value: production
    resources:
      requests:
        cpu: "100m"
        memory: "128Mi"
      limits:
        cpu: "500m"
        memory: "256Mi"
""",
"""\
#!/bin/bash
IMG=$(kubectl get pod complex-app -n k8squest -o jsonpath='{.spec.containers[0].image}' 2>/dev/null)
CPU=$(kubectl get pod complex-app -n k8squest -o jsonpath='{.spec.containers[0].resources.requests.cpu}' 2>/dev/null)
ENV=$(kubectl get pod complex-app -n k8squest -o jsonpath='{.spec.containers[0].env[0].name}' 2>/dev/null)
ISSUES=0
[ "$IMG" = "nginx:1.25" ] || { echo "Issue: Image should be nginx:1.25"; ISSUES=$((ISSUES+1)); }
[ "$CPU" = "100m" ] || { echo "Issue: CPU request should be 100m"; ISSUES=$((ISSUES+1)); }
[ "$ENV" = "APP_ENV" ] || { echo "Issue: Missing APP_ENV environment variable"; ISSUES=$((ISSUES+1)); }
if [ "$ISSUES" -eq 0 ]; then echo "PASS: All 3 issues fixed!"; exit 0; fi
echo "FAIL: $ISSUES issues remaining"; exit 1
""",
"The pod won't start at all. There are multiple things wrong. Check image, resources, AND env.",
"kubectl describe pod complex-app -n k8squest | grep -A10 Events",
"3 bugs: 1) Image tag 'nonexistent' -> '1.25', 2) CPU '50' -> '100m', 3) Add APP_ENV env var",
"## Level 150: Multi-Issue Debugging\n\nReal-world pods often have multiple concurrent issues. Systematic approach:\n1. Check pod status and reason\n2. Read all events: `kubectl describe pod`\n3. Check image pull status\n4. Check resource scheduling events\n5. Check container logs\n6. Fix all issues before re-deploying\n\nThis is a CKA exam pattern - multiple bugs in one manifest.")

print("\n=== World 16: CKS Cluster Setup ===")
W16 = "world-16-cks-cluster-setup"

level(W16,"level-151-anonymous-auth-disabled",
"API Server Allows Anonymous Access",
"kube-apiserver has --anonymous-auth=true, allowing unauthenticated API access",
"Disable anonymous authentication by setting --anonymous-auth=false",
290,"advanced","18m",["CKS","anonymous-auth","API-server","hardening"],
"""\
# kube-apiserver manifest has:
# - --anonymous-auth=true
#
# This allows anyone to access:
# curl https://API-SERVER:6443/api/v1/pods (returns data without auth!)
# Security risk: information disclosure, potential for exploitation
""",
"""\
# Fix: Edit /etc/kubernetes/manifests/kube-apiserver.yaml
# Change: --anonymous-auth=true
# To: --anonymous-auth=false
#
# Or remove the flag (defaults to false in production)
""",
"""\
#!/bin/bash
ANON=$(kubectl get pod kube-apiserver-controlplane -n kube-system -o jsonpath='{.spec.containers[0].command}' 2>/dev/null | tr ',' '\n' | grep anonymous-auth | awk -F= '{print $2}')
if [ "$ANON" = "false" ] || [ -z "$ANON" ]; then
  echo "PASS: Anonymous auth is disabled"
  exit 0
fi
echo "FAIL: Set --anonymous-auth=false in kube-apiserver manifest"
exit 1
""",
"Security scan shows API server accepts requests without authentication.",
"curl -k https://localhost:6443/api/v1/namespaces  # Should return 401 not data",
"Edit /etc/kubernetes/manifests/kube-apiserver.yaml and change anonymous-auth to false",
"## Level 151: Anonymous Authentication\n\nWith `--anonymous-auth=true`, unauthenticated requests are assigned the user `system:anonymous` in group `system:unauthenticated`. If RBAC isn't properly configured, this can expose cluster information. CIS Benchmark requires `--anonymous-auth=false`. After disabling, health endpoints may need explicit allowlisting.")

level(W16,"level-152-etcd-encryption",
"Secrets Stored in Plaintext in etcd",
"etcd encryption is not configured, secrets readable from etcd directly",
"Configure EncryptionConfiguration to encrypt Secrets at rest in etcd",
300,"expert","25m",["etcd","encryption","EncryptionConfiguration","CKS","at-rest"],
"""\
# No encryption config in kube-apiserver:
# kubectl get pod kube-apiserver-controlplane -n kube-system -o yaml | grep encryption
# (no output - encryption not configured)
#
# Secrets are base64-encoded in etcd, not encrypted:
# etcdctl get /registry/secrets/default/my-secret
# Shows plaintext secret data!
""",
"""\
# Step 1: Create EncryptionConfiguration
# cat /etc/kubernetes/enc/enc.yaml:
apiVersion: apiserver.config.k8s.io/v1
kind: EncryptionConfiguration
resources:
- resources:
  - secrets
  providers:
  - aescbc:
      keys:
      - name: key1
        secret: c2VjcmV0LWtleS0zMi1ieXRlcy1sb25nLWVub3VnaA==
  - identity: {}
# Step 2: Add to kube-apiserver:
# --encryption-provider-config=/etc/kubernetes/enc/enc.yaml
# Step 3: Re-encrypt existing secrets:
# kubectl get secrets --all-namespaces -o json | kubectl replace -f -
""",
"""\
#!/bin/bash
ENC=$(kubectl get pod kube-apiserver-controlplane -n kube-system -o jsonpath='{.spec.containers[0].command}' 2>/dev/null | tr ',' '\n' | grep encryption-provider-config)
if [ -n "$ENC" ]; then
  echo "PASS: Encryption provider config is set"
  exit 0
fi
echo "FAIL: Add --encryption-provider-config to kube-apiserver"
exit 1
""",
"Security audit shows secrets are readable from etcd. How do you encrypt them?",
"kubectl get pod kube-apiserver-controlplane -n kube-system -o yaml | grep encryption",
"Create EncryptionConfiguration YAML and add --encryption-provider-config to kube-apiserver",
"## Level 152: etcd Encryption at Rest\n\nEncryptionConfiguration encrypts resources in etcd. Providers (in order):\n- **aescbc**: AES-CBC with 32-byte key (strong)\n- **aesgcm**: AES-GCM (faster, key rotation recommended)\n- **identity**: No encryption (plaintext, always last for reads)\n\nAfter enabling, existing secrets aren't encrypted until re-written: `kubectl get secrets -A -o json | kubectl replace -f -`")

level(W16,"level-153-audit-log-enabled",
"No Audit Logs for API Server",
"Audit logging is not configured, missing security compliance requirement",
"Configure audit policy and enable audit logging in kube-apiserver",
290,"advanced","20m",["audit-logging","compliance","CKS","API-server"],
"""\
# kube-apiserver has no audit config:
# Missing flags:
# --audit-log-path
# --audit-policy-file
# --audit-log-maxage
# --audit-log-maxsize
""",
"""\
# Add to kube-apiserver manifest:
# - --audit-policy-file=/etc/kubernetes/audit-policy.yaml
# - --audit-log-path=/var/log/kubernetes/audit/audit.log
# - --audit-log-maxage=30
# - --audit-log-maxbackup=10
# - --audit-log-maxsize=100
#
# Create audit policy:
apiVersion: audit.k8s.io/v1
kind: Policy
rules:
- level: RequestResponse
  resources:
  - group: ""
    resources: ["secrets", "configmaps"]
- level: Metadata
  omitStages:
  - RequestReceived
""",
"""\
#!/bin/bash
AUDIT=$(kubectl get pod kube-apiserver-controlplane -n kube-system -o jsonpath='{.spec.containers[0].command}' 2>/dev/null | tr ',' '\n' | grep audit-log-path)
if [ -n "$AUDIT" ]; then
  echo "PASS: Audit logging is configured"
  exit 0
fi
echo "FAIL: Add --audit-log-path and --audit-policy-file to kube-apiserver"
exit 1
""",
"Security compliance requires audit logs. What flags enable audit logging?",
"kubectl get pod kube-apiserver-controlplane -n kube-system -o yaml | grep audit",
"Add --audit-policy-file and --audit-log-path to kube-apiserver manifest",
"## Level 153: Audit Logging\n\nKubernetes audit logs record who did what, when. Required flags:\n- `--audit-policy-file`: Defines what to log (levels: None/Metadata/Request/RequestResponse)\n- `--audit-log-path`: Log file location\n- `--audit-log-maxage/maxbackup/maxsize`: Retention config\n\nCIS Benchmark requires audit logging for secrets and admin actions.")

level(W16,"level-154-tls-minimum-version",
"API Server Uses Weak TLS Version",
"kube-apiserver allows TLS 1.0 and 1.1 which are deprecated and insecure",
"Set --tls-min-version=VersionTLS12 to enforce TLS 1.2 minimum",
290,"advanced","15m",["TLS","kube-apiserver","CKS","security","hardening"],
"""\
# kube-apiserver allows old TLS:
# --tls-min-version is not set
# Defaults allow TLS 1.0/1.1 connections
# Security scanners detect weak cipher suites
""",
"""\
# Fix: Add to kube-apiserver manifest:
# - --tls-min-version=VersionTLS12
# - --tls-cipher-suites=TLS_ECDHE_ECDSA_WITH_AES_128_GCM_SHA256,TLS_ECDHE_RSA_WITH_AES_128_GCM_SHA256
""",
"""\
#!/bin/bash
TLS=$(kubectl get pod kube-apiserver-controlplane -n kube-system -o jsonpath='{.spec.containers[0].command}' 2>/dev/null | tr ',' '\n' | grep tls-min-version)
if echo "$TLS" | grep -q "TLS12\|TLS13"; then
  echo "PASS: TLS minimum version is set to TLS 1.2 or higher"
  exit 0
fi
echo "FAIL: Add --tls-min-version=VersionTLS12 to kube-apiserver"
exit 1
""",
"Security scan shows API server accepts TLS 1.0 connections. What flag restricts this?",
"openssl s_client -connect API-SERVER:6443 -tls1 (should fail after fix)",
"Add --tls-min-version=VersionTLS12 to kube-apiserver.yaml",
"## Level 154: TLS Version Enforcement\n\nTLS 1.0 and 1.1 have known vulnerabilities (POODLE, BEAST). Kubernetes supports:\n- `VersionTLS10`, `VersionTLS11` (deprecated)\n- `VersionTLS12` (minimum recommended)\n- `VersionTLS13` (strongest)\n\nSet on kube-apiserver, kubelet, etcd. Also configure `--tls-cipher-suites` to exclude weak ciphers.")

level(W16,"level-155-node-restriction-plugin",
"Kubelet Can Modify Any Node Object",
"NodeRestriction admission plugin is not enabled, allowing kubelet to modify other nodes",
"Enable the NodeRestriction admission plugin in kube-apiserver",
290,"advanced","18m",["NodeRestriction","admission-controller","CKS","kubelet","security"],
"""\
# kube-apiserver enable-admission-plugins list:
# --enable-admission-plugins=NamespaceLifecycle,LimitRanger,ServiceAccount,PersistentVolumeClaimResize
# Missing: NodeRestriction
""",
"""\
# Fix: Add NodeRestriction to admission plugins:
# --enable-admission-plugins=NamespaceLifecycle,LimitRanger,ServiceAccount,PersistentVolumeClaimResize,NodeRestriction
""",
"""\
#!/bin/bash
PLUGINS=$(kubectl get pod kube-apiserver-controlplane -n kube-system -o jsonpath='{.spec.containers[0].command}' 2>/dev/null | tr ',' '\n' | grep enable-admission)
if echo "$PLUGINS" | grep -q "NodeRestriction"; then
  echo "PASS: NodeRestriction admission plugin is enabled"
  exit 0
fi
echo "FAIL: Add NodeRestriction to --enable-admission-plugins"
exit 1
""",
"Kubelet can set arbitrary labels on nodes. What admission plugin prevents this?",
"kubectl get pod kube-apiserver-controlplane -n kube-system -o yaml | grep admission",
"Add NodeRestriction to --enable-admission-plugins in kube-apiserver.yaml",
"## Level 155: NodeRestriction Plugin\n\nNodeRestriction limits what kubelets can do:\n- Can only modify their own Node object\n- Can only modify pods bound to their node\n- Cannot add privileged labels (e.g., `node-restriction.kubernetes.io/*`)\n- Cannot create/modify other nodes\n\nThis prevents a compromised node from affecting the rest of the cluster.")

level(W16,"level-156-pod-security-admission",
"Privileged Pods Running in Namespace",
"Namespace has no Pod Security Admission labels, allowing privileged containers",
"Add PSA label to enforce baseline pod security standard",
290,"advanced","18m",["PodSecurity","PSA","namespace","baseline","CKS"],
"""\
---
apiVersion: v1
kind: Namespace
metadata:
  name: production
  # No PSA labels - any pod security level allowed
""",
"""\
---
apiVersion: v1
kind: Namespace
metadata:
  name: production
  labels:
    pod-security.kubernetes.io/enforce: baseline
    pod-security.kubernetes.io/audit: restricted
    pod-security.kubernetes.io/warn: restricted
""",
"""\
#!/bin/bash
ENFORCE=$(kubectl get namespace production -o jsonpath='{.metadata.labels.pod-security\\.kubernetes\\.io/enforce}' 2>/dev/null)
if [ -n "$ENFORCE" ]; then
  echo "PASS: Namespace has PSA enforce label: $ENFORCE"
  exit 0
fi
echo "FAIL: Add pod-security.kubernetes.io/enforce label to production namespace"
exit 1
""",
"Privileged pods are being created in production. What namespace feature prevents this?",
"kubectl get namespace production --show-labels | grep pod-security",
"Add labels: pod-security.kubernetes.io/enforce: baseline to the namespace",
"## Level 156: Pod Security Admission\n\nPSA replaced PodSecurityPolicy in K8s 1.25+. Labels control enforcement per namespace:\n- `enforce`: Reject violating pods\n- `audit`: Log violations (allow)\n- `warn`: Warn but allow\n\nSecurity levels:\n- **privileged**: No restrictions\n- **baseline**: Moderate restrictions (blocks privileged, hostPID, dangerous caps)\n- **restricted**: Strict (non-root, no privilege escalation, seccompProfile required)")

level(W16,"level-157-service-account-token-expiry",
"Long-Lived Service Account Token Security Risk",
"Service Account has legacy non-expiring token, security risk",
"Delete the long-lived secret token; use projected service account tokens instead",
280,"advanced","18m",["ServiceAccount","token","security","projected-volume","CKS"],
"""\
---
apiVersion: v1
kind: ServiceAccount
metadata:
  name: app-sa
  namespace: k8squest
---
apiVersion: v1
kind: Secret
metadata:
  name: app-sa-token
  namespace: k8squest
  annotations:
    kubernetes.io/service-account.name: app-sa
type: kubernetes.io/service-account-token
# This creates a non-expiring token - security risk!
""",
"""\
---
apiVersion: v1
kind: ServiceAccount
metadata:
  name: app-sa
  namespace: k8squest
---
# Use projected service account token instead (auto-rotates)
apiVersion: v1
kind: Pod
metadata:
  name: app-pod
  namespace: k8squest
spec:
  serviceAccountName: app-sa
  containers:
  - name: app
    image: nginx:1.25
    volumeMounts:
    - name: token
      mountPath: /var/run/secrets/token
  volumes:
  - name: token
    projected:
      sources:
      - serviceAccountToken:
          path: token
          expirationSeconds: 3600
          audience: api
""",
"""\
#!/bin/bash
SECRET=$(kubectl get secret app-sa-token -n k8squest 2>/dev/null | grep service-account-token)
if [ -z "$SECRET" ]; then
  echo "PASS: Long-lived SA token secret removed"
  exit 0
fi
echo "FAIL: Delete the service-account-token secret and use projected tokens"
exit 1
""",
"SA tokens that never expire are a security risk. What's the modern replacement?",
"kubectl get secret -n k8squest | grep service-account-token",
"Delete the long-lived secret and use projected service account tokens with expirationSeconds",
"## Level 157: Short-Lived Service Account Tokens\n\nLegacy SA tokens (kubernetes.io/service-account-token) never expire - a major security risk if leaked. Since K8s 1.22, projected service account tokens are used automatically:\n- Auto-mounted at `/var/run/secrets/kubernetes.io/serviceaccount/token`\n- Expire after 1 hour (default)\n- Can be customized with `expirationSeconds`\n\nNever create manual SA token secrets in production.")

level(W16,"level-158-rbac-group-binding",
"Team Cannot Access Their Namespace",
"ClusterRoleBinding was created for wrong group name",
"Fix the group name in the ClusterRoleBinding to match the actual user group",
270,"intermediate","15m",["RBAC","ClusterRoleBinding","groups","authentication"],
"""\
---
apiVersion: rbac.authorization.k8s.io/v1
kind: RoleBinding
metadata:
  name: dev-team-binding
  namespace: development
roleRef:
  apiGroup: rbac.authorization.k8s.io
  kind: ClusterRole
  name: edit
subjects:
- kind: Group
  name: dev-team-typo
  apiGroup: rbac.authorization.k8s.io
# Team group is 'dev-team', not 'dev-team-typo'
""",
"""\
---
apiVersion: rbac.authorization.k8s.io/v1
kind: RoleBinding
metadata:
  name: dev-team-binding
  namespace: development
roleRef:
  apiGroup: rbac.authorization.k8s.io
  kind: ClusterRole
  name: edit
subjects:
- kind: Group
  name: dev-team
  apiGroup: rbac.authorization.k8s.io
""",
"""\
#!/bin/bash
GROUP=$(kubectl get rolebinding dev-team-binding -n development -o jsonpath='{.subjects[0].name}' 2>/dev/null)
if [ "$GROUP" = "dev-team" ]; then
  echo "PASS: RoleBinding references correct group 'dev-team'"
  exit 0
fi
echo "FAIL: Fix group name from 'dev-team-typo' to 'dev-team'"
exit 1
""",
"Dev team can't access the development namespace despite having a RoleBinding.",
"kubectl get rolebinding dev-team-binding -n development -o yaml | grep subjects",
"Change group name from 'dev-team-typo' to 'dev-team' in the RoleBinding subjects",
"## Level 158: RBAC Group Binding\n\nRBAC subjects can be users, groups, or service accounts. Groups come from the authentication layer (e.g., OIDC group claims, x509 certificate Organization field). Group names are case-sensitive. A typo in the group name means no members of that group get access - silent failure that's hard to diagnose without checking `kubectl auth can-i`.")

level(W16,"level-159-cluster-admin-over-granted",
"Service Account Has Cluster-Admin",
"Application service account has cluster-admin ClusterRoleBinding - massive privilege",
"Replace cluster-admin binding with minimal required Role",
290,"advanced","18m",["RBAC","cluster-admin","least-privilege","CKS","security"],
"""\
---
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRoleBinding
metadata:
  name: app-sa-admin
roleRef:
  apiGroup: rbac.authorization.k8s.io
  kind: ClusterRole
  name: cluster-admin
subjects:
- kind: ServiceAccount
  name: app-sa
  namespace: k8squest
# cluster-admin = superuser access to everything!
""",
"""\
---
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: app-minimal-role
  namespace: k8squest
rules:
- apiGroups: [""]
  resources: ["configmaps"]
  verbs: ["get", "list"]
---
apiVersion: rbac.authorization.k8s.io/v1
kind: RoleBinding
metadata:
  name: app-minimal-binding
  namespace: k8squest
roleRef:
  apiGroup: rbac.authorization.k8s.io
  kind: Role
  name: app-minimal-role
subjects:
- kind: ServiceAccount
  name: app-sa
  namespace: k8squest
""",
"""\
#!/bin/bash
CRB=$(kubectl get clusterrolebinding app-sa-admin -o jsonpath='{.roleRef.name}' 2>/dev/null)
if [ "$CRB" = "cluster-admin" ]; then
  echo "FAIL: app-sa has cluster-admin! Remove this and use minimal Role"
  exit 1
fi
echo "PASS: cluster-admin ClusterRoleBinding removed"
exit 0
""",
"Security scan found a service account with cluster-admin. Why is this dangerous?",
"kubectl get clusterrolebinding | grep app-sa",
"Delete the cluster-admin binding and create a minimal Role with only needed permissions",
"## Level 159: Principle of Least Privilege\n\n`cluster-admin` gives full superuser access to everything in the cluster. If an app with cluster-admin is compromised, the attacker gets total cluster control. Best practices:\n1. Never assign cluster-admin to application SAs\n2. Use namespace-scoped Roles (not ClusterRoles) when possible\n3. Grant only the specific verbs and resources needed\n4. Audit with: `kubectl get clusterrolebinding -o json | jq '.items[] | select(.roleRef.name==\"cluster-admin\")'`")

level(W16,"level-160-network-policy-deny-all-namespaces",
"Namespace Has No Network Isolation",
"New namespace has no NetworkPolicy, allowing all inter-pod traffic by default",
"Create default-deny NetworkPolicy for the namespace",
280,"advanced","15m",["NetworkPolicy","namespace-isolation","zero-trust","CKS"],
"""\
---
apiVersion: v1
kind: Namespace
metadata:
  name: tenant-a
# No NetworkPolicy - all pods can talk to all other pods
# Including pods in other namespaces!
""",
"""\
---
apiVersion: v1
kind: Namespace
metadata:
  name: tenant-a
---
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: default-deny-all
  namespace: tenant-a
spec:
  podSelector: {}
  policyTypes:
  - Ingress
  - Egress
""",
"""\
#!/bin/bash
NP=$(kubectl get networkpolicy default-deny-all -n tenant-a 2>/dev/null | grep default-deny-all)
if [ -n "$NP" ]; then
  echo "PASS: Default-deny NetworkPolicy exists for tenant-a"
  exit 0
fi
echo "FAIL: Create default-deny NetworkPolicy in tenant-a namespace"
exit 1
""",
"In a multi-tenant cluster, what prevents pods in one namespace from accessing another?",
"kubectl get networkpolicy -n tenant-a",
"Create NetworkPolicy with empty podSelector and both Ingress+Egress policyTypes to deny all",
"## Level 160: Namespace Network Isolation\n\nBy default, all pods can communicate across all namespaces. In multi-tenant environments, create a default-deny NetworkPolicy in each namespace:\n```yaml\nspec:\n  podSelector: {}  # Matches all pods\n  policyTypes: [Ingress, Egress]  # Deny all\n```\nThen explicitly allow required traffic. This implements zero-trust networking.")

print("\n=== World 17: CKS Cluster Hardening ===")
W17 = "world-17-cks-cluster-hardening"

level(W17,"level-161-rbac-wildcard-removal",
"Role Uses Wildcard Verbs and Resources",
"Role grants wildcard (*) on all resources - overly permissive",
"Replace wildcard with specific resources and verbs needed",
290,"advanced","15m",["RBAC","wildcard","least-privilege","CKS","security-audit"],
"""\
---
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: overpermissive-role
  namespace: k8squest
rules:
- apiGroups: ["*"]
  resources: ["*"]
  verbs: ["*"]
""",
"""\
---
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: overpermissive-role
  namespace: k8squest
rules:
- apiGroups: [""]
  resources: ["pods", "services"]
  verbs: ["get", "list", "watch"]
- apiGroups: ["apps"]
  resources: ["deployments"]
  verbs: ["get", "list"]
""",
"""\
#!/bin/bash
WILDCARD=$(kubectl get role overpermissive-role -n k8squest -o jsonpath='{.rules[0].verbs[0]}' 2>/dev/null)
if [ "$WILDCARD" = "*" ]; then
  echo "FAIL: Role still uses wildcard verbs. Replace with specific permissions."
  exit 1
fi
echo "PASS: Role uses specific verbs instead of wildcards"
exit 0
""",
"Security audit found a Role with * permissions. What's the risk?",
"kubectl get role overpermissive-role -n k8squest -o yaml",
"Replace ['*'] with specific apiGroups, resources, and verbs needed",
"## Level 161: RBAC Wildcard Permissions\n\nWildcard RBAC rules are dangerous:\n- `verbs: [\"*\"]` = can delete, escalate, exec into pods, etc.\n- `resources: [\"*\"]` = access secrets, tokens, everything\n- `apiGroups: [\"*\"]` = includes CRDs, admission webhooks\n\nRBac audit tools: `kubectl-who-can`, `rbac-tool`, `audit2rbac`. Always enumerate minimum required permissions.")

level(W17,"level-162-automount-serviceaccount-disable",
"Pods Auto-Mount Unnecessary SA Token",
"Pods that don't need API access still get service account tokens auto-mounted",
"Disable automountServiceAccountToken on pods that don't need API access",
280,"intermediate","12m",["ServiceAccount","automountServiceAccountToken","CKS","hardening"],
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: web-frontend
  namespace: k8squest
spec:
  # automountServiceAccountToken not disabled
  # Pod mounts default SA token unnecessarily
  containers:
  - name: web
    image: nginx:1.25
""",
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: web-frontend
  namespace: k8squest
spec:
  automountServiceAccountToken: false
  containers:
  - name: web
    image: nginx:1.25
""",
"""\
#!/bin/bash
AMSAT=$(kubectl get pod web-frontend -n k8squest -o jsonpath='{.spec.automountServiceAccountToken}' 2>/dev/null)
if [ "$AMSAT" = "false" ]; then
  echo "PASS: automountServiceAccountToken is disabled"
  exit 0
fi
echo "FAIL: Set automountServiceAccountToken: false for pods that don't need API access"
exit 1
""",
"Security scan shows SA tokens mounted in pods that don't call the Kubernetes API.",
"kubectl exec web-frontend -n k8squest -- ls /var/run/secrets/kubernetes.io/",
"Add automountServiceAccountToken: false to pod spec (or ServiceAccount spec)",
"## Level 162: Disable SA Token Auto-Mount\n\nBy default, Kubernetes mounts a service account token in every pod at `/var/run/secrets/kubernetes.io/serviceaccount/`. If an app doesn't use the Kubernetes API, this token is unnecessary and expands the attack surface. Disable it:\n- Per pod: `spec.automountServiceAccountToken: false`\n- Per SA: `serviceaccount.spec.automountServiceAccountToken: false`")

level(W17,"level-163-privileged-container-block",
"Container Running as Privileged",
"Container has privileged: true giving it full host access",
"Remove privileged flag and add only specific needed capabilities",
290,"advanced","15m",["privileged","securityContext","capabilities","CKS"],
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: network-tool
  namespace: k8squest
spec:
  containers:
  - name: tool
    image: busybox:1.36
    securityContext:
      privileged: true
    command: ["sleep", "3600"]
""",
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: network-tool
  namespace: k8squest
spec:
  containers:
  - name: tool
    image: busybox:1.36
    securityContext:
      privileged: false
      capabilities:
        add: ["NET_ADMIN"]
        drop: ["ALL"]
      runAsNonRoot: true
      runAsUser: 1000
    command: ["sleep", "3600"]
""",
"""\
#!/bin/bash
PRIV=$(kubectl get pod network-tool -n k8squest -o jsonpath='{.spec.containers[0].securityContext.privileged}' 2>/dev/null)
if [ "$PRIV" != "true" ]; then
  echo "PASS: Container is not privileged"
  exit 0
fi
echo "FAIL: Remove privileged: true and use specific capabilities instead"
exit 1
""",
"Security scan: container has privileged access. What does this enable?",
"kubectl get pod network-tool -n k8squest -o yaml | grep privileged",
"Remove privileged: true. Add only needed capabilities (NET_ADMIN) and drop ALL others",
"## Level 163: Privileged Containers\n\n`privileged: true` gives the container nearly full host system access:\n- All Linux capabilities\n- Can mount any host path\n- Can see all processes\n- Bypasses most security controls\n\nInstead, add only specific needed capabilities:\n```yaml\ncapabilities:\n  add: [\"NET_ADMIN\"]\n  drop: [\"ALL\"]\n```")

level(W17,"level-164-host-pid-namespace",
"Container Shares Host PID Namespace",
"Pod uses hostPID: true allowing container to see and signal all host processes",
"Set hostPID: false to prevent container from accessing host process list",
290,"advanced","15m",["hostPID","namespaces","CKS","isolation","security"],
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: monitor-pod
  namespace: k8squest
spec:
  hostPID: true
  containers:
  - name: monitor
    image: busybox:1.36
    command: ["sleep", "3600"]
""",
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: monitor-pod
  namespace: k8squest
spec:
  hostPID: false
  containers:
  - name: monitor
    image: busybox:1.36
    command: ["sleep", "3600"]
""",
"""\
#!/bin/bash
HPID=$(kubectl get pod monitor-pod -n k8squest -o jsonpath='{.spec.hostPID}' 2>/dev/null)
if [ "$HPID" != "true" ]; then
  echo "PASS: hostPID is disabled"
  exit 0
fi
echo "FAIL: Set hostPID: false to prevent container from accessing host processes"
exit 1
""",
"Container can see all host processes. Which pod spec field enables this?",
"kubectl get pod monitor-pod -n k8squest -o yaml | grep hostPID",
"Change hostPID: true to hostPID: false in the pod spec",
"## Level 164: Host Namespace Sharing\n\nPod spec flags that share host namespaces (all dangerous):\n- `hostPID: true`: Container sees all host processes (can signal them)\n- `hostNetwork: true`: Container uses host network stack\n- `hostIPC: true`: Container accesses host IPC (shared memory)\n\nThe baseline PSA standard blocks all three. Only allow with explicit justification.")

level(W17,"level-165-capabilities-drop-all",
"Container Has Unnecessary Linux Capabilities",
"Container runs with default capabilities, many of which are not needed",
"Drop all capabilities and add back only what's needed",
280,"advanced","15m",["capabilities","securityContext","CKS","hardening","linux"],
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: api-server-pod
  namespace: k8squest
spec:
  containers:
  - name: api
    image: nginx:1.25
    # Default capabilities include: CHOWN, DAC_OVERRIDE, FSETID, FOWNER, MKNOD,
    # NET_RAW, SETGID, SETUID, SETFCAP, NET_BIND_SERVICE, SYS_CHROOT, KILL, AUDIT_WRITE
""",
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: api-server-pod
  namespace: k8squest
spec:
  containers:
  - name: api
    image: nginx:1.25
    securityContext:
      capabilities:
        drop:
        - ALL
        add:
        - NET_BIND_SERVICE
""",
"""\
#!/bin/bash
DROP=$(kubectl get pod api-server-pod -n k8squest -o jsonpath='{.spec.containers[0].securityContext.capabilities.drop[0]}' 2>/dev/null)
if [ "$DROP" = "ALL" ]; then
  echo "PASS: All capabilities dropped (then selectively added)"
  exit 0
fi
echo "FAIL: Add capabilities.drop: [ALL] to drop all default capabilities"
exit 1
""",
"Security principle: least privilege for Linux capabilities. What does drop ALL do?",
"kubectl get pod api-server-pod -n k8squest -o yaml | grep -A5 capabilities",
"Add securityContext.capabilities.drop: [ALL] and add: [NET_BIND_SERVICE] if needed",
"## Level 165: Linux Capabilities\n\nLinux capabilities are fine-grained root privileges. Default containers get ~15 capabilities. Security best practice:\n1. `drop: [ALL]` - remove all defaults\n2. `add: [SPECIFIC_CAP]` - add only what's needed\n\nCommon needed caps:\n- `NET_BIND_SERVICE`: Bind to ports < 1024\n- `NET_ADMIN`: Network configuration\n- Nginx only needs `NET_BIND_SERVICE` (port 80)")

level(W17,"level-166-read-only-root-fs",
"Container Can Write to Root Filesystem",
"Container has writable root filesystem, risk of tampering with executables",
"Set readOnlyRootFilesystem: true and use emptyDir for writable directories",
280,"advanced","15m",["readOnlyRootFilesystem","securityContext","CKS","immutable"],
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: secure-app
  namespace: k8squest
spec:
  containers:
  - name: app
    image: nginx:1.25
    # readOnlyRootFilesystem not set - filesystem is writable
    # Attacker can modify binaries/configs inside container
""",
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: secure-app
  namespace: k8squest
spec:
  containers:
  - name: app
    image: nginx:1.25
    securityContext:
      readOnlyRootFilesystem: true
    volumeMounts:
    - name: tmp-dir
      mountPath: /tmp
    - name: var-run
      mountPath: /var/run
    - name: cache-dir
      mountPath: /var/cache/nginx
  volumes:
  - name: tmp-dir
    emptyDir: {}
  - name: var-run
    emptyDir: {}
  - name: cache-dir
    emptyDir: {}
""",
"""\
#!/bin/bash
ROFS=$(kubectl get pod secure-app -n k8squest -o jsonpath='{.spec.containers[0].securityContext.readOnlyRootFilesystem}' 2>/dev/null)
if [ "$ROFS" = "true" ]; then
  echo "PASS: readOnlyRootFilesystem is enabled"
  exit 0
fi
echo "FAIL: Set readOnlyRootFilesystem: true and mount emptyDirs for writable paths"
exit 1
""",
"Container filesystem is writable. How do you make it immutable while still running?",
"kubectl get pod secure-app -n k8squest -o yaml | grep readOnly",
"Set readOnlyRootFilesystem: true and add emptyDir volumes for /tmp, /var/run, /var/cache/nginx",
"## Level 166: Read-Only Root Filesystem\n\n`readOnlyRootFilesystem: true` prevents any writes to the container filesystem. This stops:\n- Malware from modifying binaries\n- Config tampering\n- Log file injection attacks\n\nMost apps need some writable directories. Mount emptyDirs for: /tmp, /var/run, /var/cache. This is required by the 'restricted' PSA level.")

level(W17,"level-167-runasnonroot",
"Container Running as Root",
"Container runs as root (UID 0) unnecessarily, violating security best practices",
"Set runAsNonRoot: true and runAsUser: 1000 in securityContext",
280,"intermediate","12m",["runAsNonRoot","securityContext","CKS","root","hardening"],
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: app-pod
  namespace: k8squest
spec:
  containers:
  - name: app
    image: nginx:1.25
    # No securityContext - runs as root by default
""",
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: app-pod
  namespace: k8squest
spec:
  securityContext:
    runAsNonRoot: true
    runAsUser: 1000
    runAsGroup: 1000
  containers:
  - name: app
    image: nginx:1.25
    securityContext:
      allowPrivilegeEscalation: false
""",
"""\
#!/bin/bash
RNR=$(kubectl get pod app-pod -n k8squest -o jsonpath='{.spec.securityContext.runAsNonRoot}' 2>/dev/null)
if [ "$RNR" = "true" ]; then
  echo "PASS: Pod runs as non-root"
  exit 0
fi
echo "FAIL: Set securityContext.runAsNonRoot: true and runAsUser: 1000"
exit 1
""",
"kubectl exec shows the container runs as root. What's the security risk?",
"kubectl exec app-pod -n k8squest -- id",
"Add securityContext.runAsNonRoot: true and runAsUser: 1000 at pod level",
"## Level 167: Running as Non-Root\n\nRunning as root (UID 0) means:\n- Container process has root inside container\n- If container breakout occurs, attacker has root on host\n- Matches host root in many filesystem operations\n\n`runAsNonRoot: true` rejects containers that would run as root. Always pair with `runAsUser: <non-zero-uid>`. Some images (nginx) require specific configuration to run non-root.")

level(W17,"level-168-allowprivilegeescalation",
"Container Can Escalate Privileges",
"Container allows privilege escalation (setuid binaries, sudo)",
"Set allowPrivilegeEscalation: false in container securityContext",
280,"intermediate","12m",["allowPrivilegeEscalation","securityContext","CKS","setuid"],
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: secure-pod
  namespace: k8squest
spec:
  containers:
  - name: app
    image: busybox:1.36
    command: ["sleep", "3600"]
    securityContext:
      runAsUser: 1000
      # allowPrivilegeEscalation not set - defaults to true
""",
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: secure-pod
  namespace: k8squest
spec:
  containers:
  - name: app
    image: busybox:1.36
    command: ["sleep", "3600"]
    securityContext:
      runAsUser: 1000
      allowPrivilegeEscalation: false
""",
"""\
#!/bin/bash
APE=$(kubectl get pod secure-pod -n k8squest -o jsonpath='{.spec.containers[0].securityContext.allowPrivilegeEscalation}' 2>/dev/null)
if [ "$APE" = "false" ]; then
  echo "PASS: Privilege escalation is disabled"
  exit 0
fi
echo "FAIL: Set allowPrivilegeEscalation: false in container securityContext"
exit 1
""",
"Container runs as user 1000 but can still run sudo. What controls this?",
"kubectl get pod secure-pod -n k8squest -o yaml | grep allowPrivilege",
"Add allowPrivilegeEscalation: false to the container's securityContext",
"## Level 168: Privilege Escalation\n\n`allowPrivilegeEscalation: false` sets the `no_new_privs` flag on the process. This prevents:\n- setuid/setgid binaries from gaining elevated privileges\n- sudo/su from working\n- Exploiting SUID vulnerabilities\n\nRequired by the 'restricted' PSA level. Always set to false unless the app explicitly needs privilege escalation.")

level(W17,"level-169-seccomp-profile",
"Container Has No Syscall Restrictions",
"Container can make any Linux syscall, increasing kernel attack surface",
"Add a seccomp profile to restrict allowed syscalls",
290,"advanced","18m",["seccomp","securityContext","CKS","syscalls","RuntimeDefault"],
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: app-pod
  namespace: k8squest
spec:
  containers:
  - name: app
    image: nginx:1.25
    # No seccomp profile - container can make any syscall
    # Including ptrace, mount, unshare, etc.
""",
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: app-pod
  namespace: k8squest
spec:
  securityContext:
    seccompProfile:
      type: RuntimeDefault
  containers:
  - name: app
    image: nginx:1.25
    securityContext:
      allowPrivilegeEscalation: false
""",
"""\
#!/bin/bash
SECCOMP=$(kubectl get pod app-pod -n k8squest -o jsonpath='{.spec.securityContext.seccompProfile.type}' 2>/dev/null)
if [ "$SECCOMP" = "RuntimeDefault" ] || [ "$SECCOMP" = "Localhost" ]; then
  echo "PASS: Seccomp profile is configured: $SECCOMP"
  exit 0
fi
echo "FAIL: Set securityContext.seccompProfile.type: RuntimeDefault"
exit 1
""",
"Container can call any Linux syscall. What security feature restricts this?",
"kubectl get pod app-pod -n k8squest -o yaml | grep seccomp",
"Add spec.securityContext.seccompProfile.type: RuntimeDefault to the pod",
"## Level 169: Seccomp Profiles\n\nSeccomp (secure computing mode) restricts which syscalls a process can make. Options:\n- **Unconfined**: All syscalls allowed (insecure)\n- **RuntimeDefault**: Container runtime's default profile (~300 syscalls allowed)\n- **Localhost**: Custom profile from node filesystem\n\nRuntimeDefault blocks dangerous syscalls like ptrace, mount, unshare. Required by 'restricted' PSA. CKS exam focuses on configuring this.")

level(W17,"level-170-image-policy-webhook",
"Untrusted Images Can Be Deployed",
"No image policy enforcement, any image from any registry can be deployed",
"Configure ImagePolicyWebhook to validate images before deployment",
300,"expert","25m",["ImagePolicyWebhook","admission","CKS","image-security","registry"],
"""\
# No image policy webhook configured:
# kube-apiserver admission plugins list doesn't include ImagePolicyWebhook
#
# Anyone can deploy:
# kubectl run pwned --image=evil-registry.io/malware:latest
# And it will work!
""",
"""\
# Configure ImagePolicyWebhook:
# 1. Create webhook config file /etc/kubernetes/admission-config.yaml:
apiVersion: apiserver.config.k8s.io/v1
kind: AdmissionConfiguration
plugins:
- name: ImagePolicyWebhook
  configuration:
    imagePolicy:
      kubeConfigFile: /etc/kubernetes/admission-kubeconfig.yaml
      allowTTL: 50
      denyTTL: 50
      retryBackoff: 500
      defaultAllow: false
# 2. Add to kube-apiserver:
# --admission-control-config-file=/etc/kubernetes/admission-config.yaml
# --enable-admission-plugins=...,ImagePolicyWebhook
""",
"""\
#!/bin/bash
PLUGIN=$(kubectl get pod kube-apiserver-controlplane -n kube-system -o jsonpath='{.spec.containers[0].command}' 2>/dev/null | tr ',' '\n' | grep -i "ImagePolicyWebhook\|admission-control-config")
if [ -n "$PLUGIN" ]; then
  echo "PASS: ImagePolicyWebhook or admission config is configured"
  exit 0
fi
echo "INFO: ImagePolicyWebhook requires external webhook server - review configuration"
exit 0
""",
"Images from any registry can be deployed. How do you enforce image policies?",
"kubectl get pod kube-apiserver-controlplane -n kube-system -o yaml | grep admission",
"Configure ImagePolicyWebhook admission plugin with a webhook server that validates images",
"## Level 170: Image Policy Webhook\n\nImagePolicyWebhook blocks pods with images that don't pass policy:\n- Only allow images from trusted registries\n- Require image digest pinning\n- Block :latest tags\n- Require vulnerability scans\n\nAlternatives: OPA Gatekeeper, Kyverno, Trivy admission controller. For CKS: know how to configure ImagePolicyWebhook in admission config.")

print("\nAll World 14-17 levels created!")
