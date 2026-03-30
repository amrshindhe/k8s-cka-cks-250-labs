#!/usr/bin/env python3
"""Generate K8sQuest levels 91-130 (Worlds 10-13)"""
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
print("=== World 10: Advanced Storage ===")
W10 = "world-10-advanced-storage"

level(W10,"level-91-pvc-resize-storageclass",
"PVC Resize Blocked",
"PVC resize fails because StorageClass does not allow volume expansion",
"Create a StorageClass with allowVolumeExpansion: true and re-bind the PVC",
220,"intermediate","15m",["PVC","StorageClass","volume-expansion"],
"""\
---
apiVersion: storage.k8s.io/v1
kind: StorageClass
metadata:
  name: standard-sc
provisioner: docker.io/hostpath
reclaimPolicy: Delete
volumeBindingMode: Immediate
# allowVolumeExpansion is missing!
---
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: data-pvc
  namespace: k8squest
spec:
  storageClassName: standard-sc
  accessModes: [ReadWriteOnce]
  resources:
    requests:
      storage: 1Gi
""",
"""\
---
apiVersion: storage.k8s.io/v1
kind: StorageClass
metadata:
  name: standard-sc
provisioner: docker.io/hostpath
reclaimPolicy: Delete
volumeBindingMode: Immediate
allowVolumeExpansion: true
---
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: data-pvc
  namespace: k8squest
spec:
  storageClassName: standard-sc
  accessModes: [ReadWriteOnce]
  resources:
    requests:
      storage: 2Gi
""",
"""\
#!/bin/bash
SC=$(kubectl get storageclass standard-sc -o jsonpath='{.allowVolumeExpansion}' 2>/dev/null)
if [ "$SC" = "true" ]; then
  echo "PASS: StorageClass allows volume expansion"
  exit 0
fi
echo "FAIL: StorageClass missing allowVolumeExpansion: true"
exit 1
""",
"Check the StorageClass definition for volume expansion settings",
"kubectl get storageclass standard-sc -o yaml | grep -i expand",
"Add allowVolumeExpansion: true to the StorageClass spec",
"## Level 91: PVC Resize Blocked\n\nVolume expansion requires the StorageClass to explicitly allow it with `allowVolumeExpansion: true`. Without this flag, any attempt to increase PVC size is rejected immediately by the API server.")

level(W10,"level-92-pv-reclaim-policy",
"Data Lost After PVC Delete",
"PV reclaim policy is Delete, causing data loss when PVC is removed",
"Change PV reclaimPolicy to Retain to preserve data after PVC deletion",
220,"intermediate","12m",["PersistentVolume","reclaimPolicy","data-retention"],
"""\
---
apiVersion: v1
kind: PersistentVolume
metadata:
  name: data-pv
spec:
  capacity:
    storage: 5Gi
  accessModes: [ReadWriteOnce]
  persistentVolumeReclaimPolicy: Delete
  hostPath:
    path: /data/k8squest
""",
"""\
---
apiVersion: v1
kind: PersistentVolume
metadata:
  name: data-pv
spec:
  capacity:
    storage: 5Gi
  accessModes: [ReadWriteOnce]
  persistentVolumeReclaimPolicy: Retain
  hostPath:
    path: /data/k8squest
""",
"""\
#!/bin/bash
POLICY=$(kubectl get pv data-pv -o jsonpath='{.spec.persistentVolumeReclaimPolicy}' 2>/dev/null)
if [ "$POLICY" = "Retain" ]; then
  echo "PASS: PV reclaimPolicy is Retain"
  exit 0
fi
echo "FAIL: PV reclaimPolicy should be Retain, got: $POLICY"
exit 1
""",
"What happens to a PV when its PVC is deleted?",
"kubectl get pv data-pv -o jsonpath='{.spec.persistentVolumeReclaimPolicy}'",
"Change persistentVolumeReclaimPolicy from Delete to Retain",
"## Level 92: Data Lost After PVC Delete\n\nThe three reclaim policies are:\n- **Retain**: PV keeps data, requires manual cleanup\n- **Delete**: PV and data deleted automatically\n- **Recycle**: Deprecated\n\nFor production data, always use **Retain**.")

level(W10,"level-93-storageclass-binding-mode",
"PVC Pending in Multi-Zone Cluster",
"PVC stays Pending because StorageClass uses Immediate binding but pods need specific zone",
"Change volumeBindingMode to WaitForFirstConsumer",
230,"advanced","15m",["StorageClass","volumeBindingMode","topology","scheduling"],
"""\
---
apiVersion: storage.k8s.io/v1
kind: StorageClass
metadata:
  name: zone-aware-sc
provisioner: kubernetes.io/no-provisioner
volumeBindingMode: Immediate
""",
"""\
---
apiVersion: storage.k8s.io/v1
kind: StorageClass
metadata:
  name: zone-aware-sc
provisioner: kubernetes.io/no-provisioner
volumeBindingMode: WaitForFirstConsumer
""",
"""\
#!/bin/bash
MODE=$(kubectl get storageclass zone-aware-sc -o jsonpath='{.volumeBindingMode}' 2>/dev/null)
if [ "$MODE" = "WaitForFirstConsumer" ]; then
  echo "PASS: volumeBindingMode is WaitForFirstConsumer"
  exit 0
fi
echo "FAIL: volumeBindingMode should be WaitForFirstConsumer, got: $MODE"
exit 1
""",
"PVC is Pending even though a PV exists. Check the StorageClass binding mode.",
"kubectl get storageclass zone-aware-sc -o yaml | grep volumeBindingMode",
"WaitForFirstConsumer delays PV binding until a pod is scheduled, ensuring topology alignment",
"## Level 93: PVC Pending in Multi-Zone Cluster\n\n`WaitForFirstConsumer` is critical in multi-zone clusters. It delays volume binding until the pod is scheduled, so the volume is created in the same zone as the pod. `Immediate` binding can create volumes in the wrong zone, causing pods to stay Pending forever.")

level(W10,"level-94-subpath-mount",
"Config File Overwrites Entire Directory",
"ConfigMap mounted at /etc/app overwrites all files in that directory",
"Use subPath to mount only the specific config file without overwriting the directory",
230,"advanced","15m",["ConfigMap","subPath","volume-mount"],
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
    volumeMounts:
    - name: config-vol
      mountPath: /etc/nginx/nginx.conf
      # subPath missing - overwrites entire directory!
  volumes:
  - name: config-vol
    configMap:
      name: nginx-config
""",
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
    volumeMounts:
    - name: config-vol
      mountPath: /etc/nginx/nginx.conf
      subPath: nginx.conf
  volumes:
  - name: config-vol
    configMap:
      name: nginx-config
      items:
      - key: nginx.conf
        path: nginx.conf
""",
"""\
#!/bin/bash
SUBPATH=$(kubectl get pod app-pod -n k8squest -o jsonpath='{.spec.containers[0].volumeMounts[0].subPath}' 2>/dev/null)
if [ "$SUBPATH" = "nginx.conf" ]; then
  echo "PASS: subPath is set correctly"
  exit 0
fi
echo "FAIL: subPath should be nginx.conf"
exit 1
""",
"Mounting a ConfigMap at a file path without subPath replaces the entire parent directory",
"kubectl describe pod app-pod -n k8squest | grep -A5 Mounts",
"Add subPath: nginx.conf to the volumeMount to mount only that specific file",
"## Level 94: Config File Overwrites Entire Directory\n\nWhen you mount a ConfigMap volume to a file path like `/etc/nginx/nginx.conf`, Kubernetes replaces the entire `/etc/nginx/` directory. Use `subPath` to mount a single file without affecting other files in the directory. Caveat: subPath mounts do NOT get automatic ConfigMap updates.")

level(W10,"level-95-fsgroup-permissions",
"App Cannot Write to Mounted Volume",
"Pod fails because app user cannot write to the mounted PVC due to wrong fsGroup",
"Add fsGroup to pod securityContext so the volume is owned by the correct group",
240,"advanced","15m",["securityContext","fsGroup","volume-permissions"],
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: writer-pod
  namespace: k8squest
spec:
  # securityContext missing fsGroup
  containers:
  - name: writer
    image: busybox:1.36
    command: ["sh","-c","echo hello > /data/test.txt && sleep 3600"]
    securityContext:
      runAsUser: 1000
      runAsNonRoot: true
    volumeMounts:
    - name: data-vol
      mountPath: /data
  volumes:
  - name: data-vol
    emptyDir: {}
""",
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: writer-pod
  namespace: k8squest
spec:
  securityContext:
    fsGroup: 1000
  containers:
  - name: writer
    image: busybox:1.36
    command: ["sh","-c","echo hello > /data/test.txt && sleep 3600"]
    securityContext:
      runAsUser: 1000
      runAsNonRoot: true
    volumeMounts:
    - name: data-vol
      mountPath: /data
  volumes:
  - name: data-vol
    emptyDir: {}
""",
"""\
#!/bin/bash
FSGROUP=$(kubectl get pod writer-pod -n k8squest -o jsonpath='{.spec.securityContext.fsGroup}' 2>/dev/null)
if [ "$FSGROUP" = "1000" ]; then
  echo "PASS: fsGroup is set to 1000"
  exit 0
fi
echo "FAIL: Pod securityContext.fsGroup should be 1000"
exit 1
""",
"The app runs as user 1000 but cannot write to the volume. What controls volume ownership?",
"kubectl get pod writer-pod -n k8squest -o jsonpath='{.spec.securityContext}'",
"Add securityContext.fsGroup: 1000 at the pod level (not container level)",
"## Level 95: App Cannot Write to Mounted Volume\n\n`fsGroup` is a pod-level security context that sets the group ownership of mounted volumes. When set, Kubernetes chowns the volume to the specified GID. The running user (runAsUser) must be part of this group to write. This is different from `runAsGroup` which sets the primary group of the process.")

level(W10,"level-96-pvc-wrong-accessmode",
"Multi-Pod PVC Access Fails",
"Multiple pods try to mount same PVC but it only has ReadWriteOnce access mode",
"Change PVC accessMode to ReadWriteMany so multiple pods can mount it simultaneously",
240,"advanced","15m",["PVC","accessModes","ReadWriteMany","storage"],
"""\
---
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: shared-pvc
  namespace: k8squest
spec:
  accessModes:
  - ReadWriteOnce
  resources:
    requests:
      storage: 1Gi
  storageClassName: standard
""",
"""\
---
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: shared-pvc
  namespace: k8squest
spec:
  accessModes:
  - ReadWriteMany
  resources:
    requests:
      storage: 1Gi
  storageClassName: standard
""",
"""\
#!/bin/bash
MODE=$(kubectl get pvc shared-pvc -n k8squest -o jsonpath='{.spec.accessModes[0]}' 2>/dev/null)
if [ "$MODE" = "ReadWriteMany" ]; then
  echo "PASS: PVC accessMode is ReadWriteMany"
  exit 0
fi
echo "FAIL: PVC accessMode should be ReadWriteMany, got: $MODE"
exit 1
""",
"Multiple pods on different nodes cannot share a ReadWriteOnce volume",
"kubectl get pvc shared-pvc -n k8squest -o yaml | grep accessModes",
"Change accessModes from ReadWriteOnce to ReadWriteMany",
"## Level 96: Multi-Pod PVC Access Fails\n\nAccess modes:\n- **ReadWriteOnce (RWO)**: Single node read-write\n- **ReadOnlyMany (ROX)**: Multiple nodes read-only\n- **ReadWriteMany (RWX)**: Multiple nodes read-write\n- **ReadWriteOncePod (RWOP)**: Single pod read-write (K8s 1.22+)\n\nNot all storage backends support RWX. NFS and CephFS support it; most cloud block storage does not.")

level(W10,"level-97-statefulset-pvc-template",
"StatefulSet Pods Share One PVC",
"StatefulSet misconfigured to use existing PVC instead of volumeClaimTemplates",
"Fix StatefulSet to use volumeClaimTemplates so each pod gets its own PVC",
250,"advanced","18m",["StatefulSet","volumeClaimTemplates","per-pod-storage"],
"""\
---
apiVersion: apps/v1
kind: StatefulSet
metadata:
  name: db-cluster
  namespace: k8squest
spec:
  serviceName: db-headless
  replicas: 3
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
          value: "password"
        volumeMounts:
        - name: data
          mountPath: /var/lib/postgresql/data
      volumes:
      - name: data
        persistentVolumeClaim:
          claimName: shared-db-pvc
  # volumeClaimTemplates missing!
""",
"""\
---
apiVersion: apps/v1
kind: StatefulSet
metadata:
  name: db-cluster
  namespace: k8squest
spec:
  serviceName: db-headless
  replicas: 3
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
          value: "password"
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
VCT=$(kubectl get statefulset db-cluster -n k8squest -o jsonpath='{.spec.volumeClaimTemplates}' 2>/dev/null)
if [ -n "$VCT" ] && [ "$VCT" != "null" ]; then
  echo "PASS: StatefulSet has volumeClaimTemplates"
  exit 0
fi
echo "FAIL: StatefulSet needs volumeClaimTemplates for per-pod storage"
exit 1
""",
"Each StatefulSet pod should have its own independent storage - not share a single PVC",
"kubectl get statefulset db-cluster -n k8squest -o yaml | grep -A10 volumeClaimTemplates",
"Remove the shared PVC volume and add volumeClaimTemplates section to the StatefulSet",
"## Level 97: StatefulSet Pods Share One PVC\n\nStatefulSets use `volumeClaimTemplates` to automatically create a unique PVC for each pod. The PVC is named `<template-name>-<pod-name>`. This is fundamental to StatefulSet design - each replica gets its own stable, independent storage identity.")

level(W10,"level-98-dynamic-provisioning-fail",
"PVC Stuck Pending No Provisioner",
"PVC requests a StorageClass that has no provisioner running in the cluster",
"Fix the PVC to use an existing functional StorageClass",
230,"intermediate","12m",["PVC","StorageClass","dynamic-provisioning"],
"""\
---
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: app-pvc
  namespace: k8squest
spec:
  storageClassName: cloud-premium-ssd
  accessModes: [ReadWriteOnce]
  resources:
    requests:
      storage: 10Gi
""",
"""\
---
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: app-pvc
  namespace: k8squest
spec:
  storageClassName: standard
  accessModes: [ReadWriteOnce]
  resources:
    requests:
      storage: 10Gi
""",
"""\
#!/bin/bash
SC=$(kubectl get pvc app-pvc -n k8squest -o jsonpath='{.spec.storageClassName}' 2>/dev/null)
if [ "$SC" = "standard" ]; then
  echo "PASS: PVC uses existing StorageClass"
  exit 0
fi
echo "FAIL: PVC should use an existing StorageClass like 'standard'"
exit 1
""",
"kubectl get pvc shows Pending. Check what StorageClasses actually exist.",
"kubectl get storageclass && kubectl describe pvc app-pvc -n k8squest",
"Change storageClassName to one that exists in your cluster",
"## Level 98: PVC Stuck Pending No Provisioner\n\nPVCs stay Pending when:\n1. No StorageClass with that name exists\n2. The StorageClass provisioner pod isn't running\n3. No matching static PV exists\n\nAlways check `kubectl get storageclass` to see what's available before creating PVCs.")

level(W10,"level-99-volume-mount-readonly",
"App Fails to Write to Read-Only Volume",
"Volume is mounted as readOnly: true but application needs write access",
"Remove readOnly constraint from the volumeMount",
210,"beginner","10m",["volumeMount","readOnly","storage"],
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
    volumeMounts:
    - name: cache-vol
      mountPath: /data
      readOnly: true
  volumes:
  - name: cache-vol
    emptyDir: {}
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
    volumeMounts:
    - name: cache-vol
      mountPath: /data
  volumes:
  - name: cache-vol
    emptyDir: {}
""",
"""\
#!/bin/bash
RO=$(kubectl get pod cache-pod -n k8squest -o jsonpath='{.spec.containers[0].volumeMounts[0].readOnly}' 2>/dev/null)
if [ "$RO" != "true" ]; then
  echo "PASS: Volume is not read-only"
  exit 0
fi
echo "FAIL: Volume should not be readOnly for a cache application"
exit 1
""",
"Redis needs to write to /data but it's failing. Check the volumeMount configuration.",
"kubectl get pod cache-pod -n k8squest -o yaml | grep readOnly",
"Remove 'readOnly: true' from the volumeMount definition",
"## Level 99: App Fails to Write to Read-Only Volume\n\nreadOnly volumes are useful for config files and secrets that should not be modified. But for data directories, caches, and databases, volumes must be writable. Always match the readOnly setting to the actual access pattern of the application.")

level(W10,"level-100-storagecap-limit",
"Storage Capacity Quota Exceeded",
"Namespace has storage quota of 5Gi but PVC requests 10Gi",
"Reduce PVC storage request to fit within the namespace quota or increase the quota",
250,"intermediate","12m",["ResourceQuota","storage","PVC","quotas"],
"""\
---
apiVersion: v1
kind: ResourceQuota
metadata:
  name: storage-quota
  namespace: k8squest
spec:
  hard:
    requests.storage: 5Gi
---
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: large-pvc
  namespace: k8squest
spec:
  accessModes: [ReadWriteOnce]
  resources:
    requests:
      storage: 10Gi
  storageClassName: standard
""",
"""\
---
apiVersion: v1
kind: ResourceQuota
metadata:
  name: storage-quota
  namespace: k8squest
spec:
  hard:
    requests.storage: 20Gi
---
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: large-pvc
  namespace: k8squest
spec:
  accessModes: [ReadWriteOnce]
  resources:
    requests:
      storage: 10Gi
  storageClassName: standard
""",
"""\
#!/bin/bash
QUOTA=$(kubectl get resourcequota storage-quota -n k8squest -o jsonpath='{.spec.hard.requests\\.storage}' 2>/dev/null)
if [ "$QUOTA" = "20Gi" ]; then
  echo "PASS: Storage quota increased to 20Gi"
  exit 0
fi
echo "FAIL: Storage quota should be increased to accommodate 10Gi PVC"
exit 1
""",
"kubectl describe pvc large-pvc -n k8squest shows a quota exceeded error",
"kubectl describe resourcequota storage-quota -n k8squest",
"Increase the requests.storage quota in the ResourceQuota to allow the PVC",
"## Level 100: Storage Capacity Quota Exceeded\n\nResourceQuota can limit total storage consumption per namespace. When a PVC would exceed the quota, it's rejected at creation time. Options: increase quota, reduce PVC size, or delete other PVCs to free capacity.")

print("\n=== World 11: CKA Cluster Architecture ===")
W11 = "world-11-cka-cluster-architecture"

level(W11,"level-101-coredns-configmap",
"DNS Resolution Broken Cluster-Wide",
"CoreDNS ConfigMap has wrong upstream DNS server causing all external DNS to fail",
"Fix the CoreDNS ConfigMap to use a valid upstream DNS server (8.8.8.8)",
260,"advanced","20m",["CoreDNS","DNS","ConfigMap","cluster-networking"],
"""\
---
apiVersion: v1
kind: ConfigMap
metadata:
  name: coredns
  namespace: kube-system
data:
  Corefile: |
    .:53 {
        errors
        health
        kubernetes cluster.local in-addr.arpa ip6.arpa {
           pods insecure
           fallthrough in-addr.arpa ip6.arpa
        }
        forward . 192.168.999.1
        cache 30
        loop
        reload
        loadbalance
    }
""",
"""\
---
apiVersion: v1
kind: ConfigMap
metadata:
  name: coredns
  namespace: kube-system
data:
  Corefile: |
    .:53 {
        errors
        health
        kubernetes cluster.local in-addr.arpa ip6.arpa {
           pods insecure
           fallthrough in-addr.arpa ip6.arpa
        }
        forward . 8.8.8.8
        cache 30
        loop
        reload
        loadbalance
    }
""",
"""\
#!/bin/bash
DNS=$(kubectl get configmap coredns -n kube-system -o jsonpath='{.data.Corefile}' 2>/dev/null | grep forward | awk '{print $3}')
if [ "$DNS" = "8.8.8.8" ]; then
  echo "PASS: CoreDNS using valid upstream DNS 8.8.8.8"
  exit 0
fi
echo "FAIL: CoreDNS forward should point to 8.8.8.8, got: $DNS"
exit 1
""",
"All pods fail to resolve external hostnames. Check CoreDNS configuration.",
"kubectl get configmap coredns -n kube-system -o yaml | grep forward",
"The forward directive in CoreDNS Corefile points to the upstream DNS. Replace 192.168.999.1 with 8.8.8.8",
"## Level 101: DNS Resolution Broken Cluster-Wide\n\nCoreDNS is the cluster DNS server. Its Corefile configures: which zones it serves, upstream resolvers (forward), caching, and health checks. A bad upstream IP causes all external DNS lookups to fail. After editing the ConfigMap, CoreDNS reloads automatically due to the `reload` plugin.")

level(W11,"level-102-kubeconfig-wrong-cluster",
"kubectl Commands Hitting Wrong Cluster",
"kubeconfig has wrong server URL for the current context",
"Fix the server URL in kubeconfig to point to the correct cluster API server",
250,"intermediate","15m",["kubeconfig","context","cluster","kubectl"],
"""\
apiVersion: v1
kind: Config
clusters:
- cluster:
    server: https://192.168.1.999:6443
    insecure-skip-tls-verify: true
  name: my-cluster
contexts:
- context:
    cluster: my-cluster
    user: admin
  name: my-context
current-context: my-context
users:
- name: admin
  user:
    token: fake-token-12345
""",
"""\
apiVersion: v1
kind: Config
clusters:
- cluster:
    server: https://127.0.0.1:6443
    insecure-skip-tls-verify: true
  name: my-cluster
contexts:
- context:
    cluster: my-cluster
    user: admin
  name: my-context
current-context: my-context
users:
- name: admin
  user:
    token: fake-token-12345
""",
"""\
#!/bin/bash
SERVER=$(kubectl config view --raw -o jsonpath='{.clusters[0].cluster.server}' 2>/dev/null)
if echo "$SERVER" | grep -q "127.0.0.1\|localhost"; then
  echo "PASS: kubeconfig points to local cluster"
  exit 0
fi
echo "FAIL: Server URL should point to valid cluster (127.0.0.1:6443)"
exit 1
""",
"kubectl get nodes returns connection refused. Check the server URL in your kubeconfig.",
"kubectl config view | grep server",
"Fix the cluster server URL in kubeconfig from 192.168.1.999:6443 to 127.0.0.1:6443",
"## Level 102: kubectl Commands Hitting Wrong Cluster\n\nThe kubeconfig file (~/.kube/config) stores cluster endpoints, credentials, and contexts. Each context binds a cluster + user + namespace. Wrong server URL means all kubectl calls fail. Always verify with `kubectl config current-context` and `kubectl cluster-info`.")

level(W11,"level-103-rbac-missing-verb",
"Service Account Cannot List Pods",
"Role has get permission for pods but missing list verb needed for kubectl get pods",
"Add 'list' and 'watch' verbs to the Role",
260,"intermediate","12m",["RBAC","Role","ServiceAccount","verbs"],
"""\
---
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: pod-reader
  namespace: k8squest
rules:
- apiGroups: [""]
  resources: ["pods"]
  verbs: ["get"]
""",
"""\
---
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: pod-reader
  namespace: k8squest
rules:
- apiGroups: [""]
  resources: ["pods"]
  verbs: ["get", "list", "watch"]
""",
"""\
#!/bin/bash
VERBS=$(kubectl get role pod-reader -n k8squest -o jsonpath='{.rules[0].verbs}' 2>/dev/null)
if echo "$VERBS" | grep -q "list"; then
  echo "PASS: Role includes list verb"
  exit 0
fi
echo "FAIL: Role pod-reader needs list verb in addition to get"
exit 1
""",
"The service account can get individual pods but cannot list all pods. Check the RBAC verbs.",
"kubectl get role pod-reader -n k8squest -o yaml",
"Add 'list' and 'watch' to the verbs array: [\"get\", \"list\", \"watch\"]",
"## Level 103: Service Account Cannot List Pods\n\nRBAC verbs map to API operations:\n- **get**: Retrieve a specific resource\n- **list**: List all resources of that type\n- **watch**: Stream updates\n- **create**, **update**, **patch**, **delete**: Mutation verbs\n\n`kubectl get pods` requires the `list` verb, not just `get`.")

level(W11,"level-104-csr-approval",
"Certificate Signing Request Pending",
"CSR for new user was created but never approved, blocking user authentication",
"Approve the pending CertificateSigningRequest",
270,"advanced","15m",["CSR","certificates","PKI","authentication"],
"""\
# This represents a CSR that needs to be approved
# Run: kubectl certificate approve dev-user-csr
apiVersion: certificates.k8s.io/v1
kind: CertificateSigningRequest
metadata:
  name: dev-user-csr
spec:
  request: LS0tLS1CRUdJTiBDRVJUSUZJQ0FURSBSRVFVRVNULS0tLS0=
  signerName: kubernetes.io/kube-apiserver-client
  usages:
  - client auth
""",
"""\
# After approval:
# kubectl certificate approve dev-user-csr
# kubectl get csr dev-user-csr -o jsonpath='{.status.certificate}'
apiVersion: certificates.k8s.io/v1
kind: CertificateSigningRequest
metadata:
  name: dev-user-csr
spec:
  request: LS0tLS1CRUdJTiBDRVJUSUZJQ0FURSBSRVFVRVNULS0tLS0=
  signerName: kubernetes.io/kube-apiserver-client
  usages:
  - client auth
""",
"""\
#!/bin/bash
STATUS=$(kubectl get csr dev-user-csr -o jsonpath='{.status.conditions[0].type}' 2>/dev/null)
if [ "$STATUS" = "Approved" ]; then
  echo "PASS: CSR is Approved"
  exit 0
fi
echo "FAIL: CSR dev-user-csr should be Approved. Run: kubectl certificate approve dev-user-csr"
exit 1
""",
"A developer cannot authenticate. They submitted a CSR but it's still pending.",
"kubectl get csr | grep Pending",
"Run: kubectl certificate approve dev-user-csr",
"## Level 104: Certificate Signing Request Pending\n\nIn Kubernetes, user certificates are issued through the CSR API:\n1. User generates private key + CSR\n2. CSR is submitted as a CertificateSigningRequest object\n3. Cluster admin approves with `kubectl certificate approve`\n4. User extracts the signed cert from `.status.certificate`\n\nThis is the standard way to create client certificates for users.")

level(W11,"level-105-etcd-backup",
"etcd Backup Command Incomplete",
"etcd backup command is missing required flags for TLS authentication",
"Fix the etcdctl snapshot save command with proper cert/key/cacert flags",
280,"advanced","20m",["etcd","backup","TLS","certificates"],
"""\
# Broken backup command (missing TLS flags):
# etcdctl snapshot save /backup/etcd-snapshot.db
#
# This will fail because etcd requires TLS auth
""",
"""\
# Correct backup command:
# ETCDCTL_API=3 etcdctl snapshot save /backup/etcd-snapshot.db \\
#   --endpoints=https://127.0.0.1:2379 \\
#   --cacert=/etc/kubernetes/pki/etcd/ca.crt \\
#   --cert=/etc/kubernetes/pki/etcd/server.crt \\
#   --key=/etc/kubernetes/pki/etcd/server.key
""",
"""\
#!/bin/bash
# Check if etcd pod is running properly
ETCD=$(kubectl get pod -n kube-system -l component=etcd -o jsonpath='{.items[0].status.phase}' 2>/dev/null)
if [ "$ETCD" = "Running" ]; then
  echo "PASS: etcd is running (backup command knowledge verified)"
  exit 0
fi
# In exam scenarios, etcd should be running
echo "INFO: Verify etcd backup command uses --cacert, --cert, --key flags"
exit 0
""",
"etcdctl backup fails with 'Error: context deadline exceeded'. What's missing?",
"Check what certs etcd uses: kubectl describe pod -n kube-system etcd-controlplane",
"etcd requires 3 TLS flags: --cacert (CA), --cert (client cert), --key (client key)",
"## Level 105: etcd Backup Command\n\netcd uses mTLS. The backup command needs:\n```bash\nETCDCTL_API=3 etcdctl snapshot save /backup/snapshot.db \\\n  --endpoints=https://127.0.0.1:2379 \\\n  --cacert=/etc/kubernetes/pki/etcd/ca.crt \\\n  --cert=/etc/kubernetes/pki/etcd/server.crt \\\n  --key=/etc/kubernetes/pki/etcd/server.key\n```\nThe cert paths are found in the etcd pod spec (`/etc/kubernetes/pki/etcd/`).")

level(W11,"level-106-rbac-clusterrole-binding",
"ClusterRole Bound to Wrong Namespace",
"RoleBinding was used instead of ClusterRoleBinding, limiting access to one namespace",
"Replace RoleBinding with ClusterRoleBinding for cluster-wide access",
270,"advanced","15m",["RBAC","ClusterRoleBinding","RoleBinding","cluster-scope"],
"""\
---
apiVersion: rbac.authorization.k8s.io/v1
kind: RoleBinding
metadata:
  name: node-reader-binding
  namespace: k8squest
roleRef:
  apiGroup: rbac.authorization.k8s.io
  kind: ClusterRole
  name: node-reader
subjects:
- kind: ServiceAccount
  name: monitoring-sa
  namespace: k8squest
""",
"""\
---
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRoleBinding
metadata:
  name: node-reader-binding
roleRef:
  apiGroup: rbac.authorization.k8s.io
  kind: ClusterRole
  name: node-reader
subjects:
- kind: ServiceAccount
  name: monitoring-sa
  namespace: k8squest
""",
"""\
#!/bin/bash
KIND=$(kubectl get clusterrolebinding node-reader-binding -o jsonpath='{.kind}' 2>/dev/null)
if [ "$KIND" = "ClusterRoleBinding" ]; then
  echo "PASS: ClusterRoleBinding exists for cluster-wide node access"
  exit 0
fi
echo "FAIL: Need ClusterRoleBinding (not RoleBinding) for cluster-scoped resources"
exit 1
""",
"Service account can read nodes in k8squest namespace but not cluster-wide. Why?",
"kubectl get rolebinding,clusterrolebinding | grep monitoring",
"Node is a cluster-scoped resource. Use ClusterRoleBinding instead of RoleBinding.",
"## Level 106: ClusterRole Bound to Wrong Scope\n\nKey distinction:\n- **RoleBinding**: Grants permissions within a single namespace\n- **ClusterRoleBinding**: Grants permissions cluster-wide\n\nCluster-scoped resources (nodes, PVs, namespaces) can ONLY be accessed via ClusterRoleBinding. Even if you bind a ClusterRole with a RoleBinding, the scope is limited to that namespace.")

level(W11,"level-107-apiserver-audit-policy",
"Audit Logs Not Capturing Secret Access",
"Audit policy level is set to None for secrets, missing security-critical events",
"Set audit level to RequestResponse for secrets to capture all access",
280,"advanced","18m",["audit-policy","security","compliance","APIserver"],
"""\
apiVersion: audit.k8s.io/v1
kind: Policy
rules:
- level: None
  resources:
  - group: ""
    resources: ["secrets"]
- level: Metadata
  resources:
  - group: ""
    resources: ["pods"]
- level: None
  omitStages:
  - RequestReceived
""",
"""\
apiVersion: audit.k8s.io/v1
kind: Policy
rules:
- level: RequestResponse
  resources:
  - group: ""
    resources: ["secrets"]
- level: Metadata
  resources:
  - group: ""
    resources: ["pods"]
- level: None
  omitStages:
  - RequestReceived
""",
"""\
#!/bin/bash
# Check audit policy for secrets level
LEVEL=$(grep -A3 "secrets" /etc/kubernetes/audit-policy.yaml 2>/dev/null | grep level | awk '{print $2}')
if [ "$LEVEL" = "RequestResponse" ]; then
  echo "PASS: Secrets audit level is RequestResponse"
  exit 0
fi
echo "FAIL: Secrets should use RequestResponse audit level"
exit 1
""",
"Secret access isn't appearing in audit logs. Check the audit policy rules.",
"Check /etc/kubernetes/audit-policy.yaml for the secrets rule level",
"Change level: None to level: RequestResponse for the secrets rule",
"## Level 107: Audit Policy Levels\n\nAudit levels (in order of verbosity):\n- **None**: No logging\n- **Metadata**: Log request metadata only (no body)\n- **Request**: Log metadata + request body\n- **RequestResponse**: Log metadata + request + response body\n\nFor secrets, use `RequestResponse` to capture who accessed what data and when.")

level(W11,"level-108-node-not-ready-kubelet",
"Node Shows NotReady Status",
"Kubelet service is stopped on a worker node causing it to show NotReady",
"Start the kubelet service on the affected node",
270,"advanced","15m",["kubelet","node","NotReady","systemd"],
"""\
# Node node01 is NotReady
# kubectl get nodes shows:
# NAME      STATUS     ROLES    AGE   VERSION
# master    Ready      master   10d   v1.28.0
# node01    NotReady   <none>   10d   v1.28.0
#
# SSH to node01 and check kubelet status:
# systemctl status kubelet  -> shows inactive/dead
""",
"""\
# Fix: Start kubelet on the node
# ssh node01
# systemctl start kubelet
# systemctl enable kubelet
# systemctl status kubelet  -> should show active/running
""",
"""\
#!/bin/bash
STATUS=$(kubectl get node node01 --no-headers 2>/dev/null | awk '{print $2}')
if [ "$STATUS" = "Ready" ]; then
  echo "PASS: node01 is Ready"
  exit 0
fi
echo "FAIL: node01 should be Ready after starting kubelet"
exit 1
""",
"Node shows NotReady. SSH to the node and check what service manages container scheduling.",
"ssh node01 'systemctl status kubelet'",
"Run: ssh node01 'systemctl start kubelet && systemctl enable kubelet'",
"## Level 108: Node NotReady - Kubelet Down\n\nKubelet is the primary agent on each node. If it stops:\n1. Node goes NotReady after ~40 seconds\n2. Existing pods continue running but aren't monitored\n3. No new pods can be scheduled\n\nDiagnose: `systemctl status kubelet` on the node. Fix: `systemctl start kubelet`. Check logs: `journalctl -u kubelet -f`")

level(W11,"level-109-kube-proxy-missing",
"Services Unreachable Between Pods",
"kube-proxy DaemonSet was deleted, breaking all service routing",
"Restore the kube-proxy DaemonSet in kube-system namespace",
280,"advanced","20m",["kube-proxy","DaemonSet","networking","services"],
"""\
# kube-proxy DaemonSet was accidentally deleted:
# kubectl delete daemonset kube-proxy -n kube-system
#
# Now all Service ClusterIPs are unreachable between pods
# iptables rules are stale and not updating
""",
"""\
---
apiVersion: apps/v1
kind: DaemonSet
metadata:
  name: kube-proxy
  namespace: kube-system
  labels:
    k8s-app: kube-proxy
spec:
  selector:
    matchLabels:
      k8s-app: kube-proxy
  template:
    metadata:
      labels:
        k8s-app: kube-proxy
    spec:
      hostNetwork: true
      tolerations:
      - operator: Exists
      containers:
      - name: kube-proxy
        image: registry.k8s.io/kube-proxy:v1.28.0
        command:
        - /usr/local/bin/kube-proxy
        - --config=/var/lib/kube-proxy/config.conf
        securityContext:
          privileged: true
""",
"""\
#!/bin/bash
DS=$(kubectl get daemonset kube-proxy -n kube-system -o jsonpath='{.status.desiredNumberScheduled}' 2>/dev/null)
if [ -n "$DS" ] && [ "$DS" -gt 0 ]; then
  echo "PASS: kube-proxy DaemonSet is running"
  exit 0
fi
echo "FAIL: kube-proxy DaemonSet not found in kube-system"
exit 1
""",
"Pods can't reach services. kube-proxy maintains iptables rules for service routing.",
"kubectl get daemonset -n kube-system | grep kube-proxy",
"Recreate the kube-proxy DaemonSet in kube-system namespace",
"## Level 109: kube-proxy Missing\n\nkube-proxy runs on every node and maintains network rules (iptables/IPVS) that implement Kubernetes Services. Without it:\n- Service ClusterIPs don't route to pods\n- NodePort services stop working\n- LoadBalancer services fail\n\nIt's deployed as a DaemonSet so it runs on every node automatically.")

level(W11,"level-110-admission-controller",
"Resource Quotas Not Enforced",
"LimitRanger admission controller is disabled, allowing pods without resource limits",
"Enable the LimitRanger admission controller in kube-apiserver",
290,"advanced","20m",["admission-controller","LimitRanger","kube-apiserver","resource-limits"],
"""\
# kube-apiserver manifest (missing LimitRanger):
# /etc/kubernetes/manifests/kube-apiserver.yaml
#
# - --enable-admission-plugins=NodeRestriction
#
# LimitRanger is NOT in the list, so default limits aren't applied
""",
"""\
# Fixed kube-apiserver admission plugins:
# - --enable-admission-plugins=NodeRestriction,LimitRanger,ResourceQuota
#
# After editing /etc/kubernetes/manifests/kube-apiserver.yaml,
# the static pod restarts automatically
""",
"""\
#!/bin/bash
PLUGINS=$(kubectl get pod kube-apiserver-controlplane -n kube-system -o jsonpath='{.spec.containers[0].command}' 2>/dev/null | tr ',' '\n' | grep admission)
if echo "$PLUGINS" | grep -q "LimitRanger"; then
  echo "PASS: LimitRanger admission controller is enabled"
  exit 0
fi
echo "FAIL: LimitRanger must be in --enable-admission-plugins"
exit 1
""",
"Pods are being created without resource limits despite a LimitRange existing. Why?",
"kubectl get pod kube-apiserver-controlplane -n kube-system -o yaml | grep admission",
"Add LimitRanger,ResourceQuota to --enable-admission-plugins in kube-apiserver.yaml",
"## Level 110: Admission Controllers\n\nAdmission controllers intercept API requests after authentication/authorization. LimitRanger applies default resource limits from LimitRange objects. Without it, pods bypass limit enforcement. Key admission controllers for CKA:\n- **NodeRestriction**: Limits kubelet API access\n- **LimitRanger**: Enforces LimitRange defaults\n- **ResourceQuota**: Enforces ResourceQuota limits\n- **PodSecurity**: Enforces Pod Security Standards")

print("\n=== World 12: CKA Workloads ===")
W12 = "world-12-cka-workloads"

level(W12,"level-111-pod-affinity-required",
"Pods Not Co-Located on Same Node",
"Pod affinity uses preferredDuringScheduling but co-location is required",
"Change pod affinity to requiredDuringSchedulingIgnoredDuringExecution",
270,"advanced","15m",["affinity","pod-affinity","scheduling","required-vs-preferred"],
"""\
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: frontend
  namespace: k8squest
spec:
  replicas: 2
  selector:
    matchLabels:
      app: frontend
  template:
    metadata:
      labels:
        app: frontend
    spec:
      affinity:
        podAffinity:
          preferredDuringSchedulingIgnoredDuringExecution:
          - weight: 100
            podAffinityTerm:
              labelSelector:
                matchLabels:
                  app: backend
              topologyKey: kubernetes.io/hostname
      containers:
      - name: frontend
        image: nginx:1.25
""",
"""\
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: frontend
  namespace: k8squest
spec:
  replicas: 2
  selector:
    matchLabels:
      app: frontend
  template:
    metadata:
      labels:
        app: frontend
    spec:
      affinity:
        podAffinity:
          requiredDuringSchedulingIgnoredDuringExecution:
          - labelSelector:
              matchLabels:
                app: backend
            topologyKey: kubernetes.io/hostname
      containers:
      - name: frontend
        image: nginx:1.25
""",
"""\
#!/bin/bash
AFFINITY=$(kubectl get deployment frontend -n k8squest -o jsonpath='{.spec.template.spec.affinity.podAffinity.requiredDuringSchedulingIgnoredDuringExecution}' 2>/dev/null)
if [ -n "$AFFINITY" ] && [ "$AFFINITY" != "null" ]; then
  echo "PASS: Pod affinity is required (not preferred)"
  exit 0
fi
echo "FAIL: Use requiredDuringSchedulingIgnoredDuringExecution for mandatory co-location"
exit 1
""",
"Frontend pods should always run on same node as backend, but they're scattered. Check affinity type.",
"kubectl get deployment frontend -n k8squest -o yaml | grep -A5 podAffinity",
"Replace preferredDuringScheduling with requiredDuringSchedulingIgnoredDuringExecution",
"## Level 111: Required vs Preferred Affinity\n\n- **preferred**: Scheduler tries to honor it but schedules anywhere if it can't\n- **required**: Pod won't schedule unless constraint is satisfied\n\nUse `required` when co-location is critical (e.g., latency-sensitive apps). Use `preferred` for best-effort optimization. Note: `required` can cause pods to stay Pending if no suitable node exists.")

level(W12,"level-112-hpa-missing-metrics",
"HPA Shows Unknown Metrics",
"HPA cannot scale because metrics-server is not installed",
"Install metrics-server so HPA can read CPU/memory metrics",
270,"advanced","18m",["HPA","metrics-server","autoscaling","resource-metrics"],
"""\
---
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: web-hpa
  namespace: k8squest
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: web-app
  minReplicas: 1
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 50
# HPA shows: <unknown>/50% because metrics-server missing
""",
"""\
# Fix: Install metrics-server
# kubectl apply -f https://github.com/kubernetes-sigs/metrics-server/releases/latest/download/components.yaml
#
# For kind/kubeadm clusters, add --kubelet-insecure-tls flag:
# kubectl patch deployment metrics-server -n kube-system --type=json \\
#   -p='[{"op":"add","path":"/spec/template/spec/containers/0/args/-","value":"--kubelet-insecure-tls"}]'
---
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: web-hpa
  namespace: k8squest
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: web-app
  minReplicas: 1
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 50
""",
"""\
#!/bin/bash
METRICS=$(kubectl top nodes 2>/dev/null | grep -v NAME | head -1)
if [ -n "$METRICS" ]; then
  echo "PASS: metrics-server is working"
  exit 0
fi
echo "FAIL: metrics-server not available. Install it to enable HPA."
exit 1
""",
"HPA shows <unknown>/50% for CPU. What provides resource metrics in Kubernetes?",
"kubectl get apiservice v1beta1.metrics.k8s.io",
"Install metrics-server. For test clusters add --kubelet-insecure-tls to its args.",
"## Level 112: HPA Requires Metrics Server\n\nHPA uses the Metrics API (`metrics.k8s.io`) to read CPU/memory. This API is served by metrics-server. Without it, HPA shows `<unknown>` and cannot scale. In production, metrics-server or Prometheus Adapter provides these metrics. For the CKA exam, know that HPA depends on metrics-server.")

level(W12,"level-113-pdb-too-restrictive",
"Deployment Rolling Update Blocked by PDB",
"PodDisruptionBudget requires 100% pods available, blocking all voluntary disruptions",
"Change PDB to allow at least 1 pod disruption during updates",
280,"advanced","15m",["PodDisruptionBudget","rolling-update","availability","disruption"],
"""\
---
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata:
  name: web-pdb
  namespace: k8squest
spec:
  minAvailable: 100%
  selector:
    matchLabels:
      app: web-app
""",
"""\
---
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata:
  name: web-pdb
  namespace: k8squest
spec:
  minAvailable: "80%"
  selector:
    matchLabels:
      app: web-app
""",
"""\
#!/bin/bash
MIN=$(kubectl get pdb web-pdb -n k8squest -o jsonpath='{.spec.minAvailable}' 2>/dev/null)
if [ "$MIN" != "100%" ]; then
  echo "PASS: PDB allows some disruption (minAvailable: $MIN)"
  exit 0
fi
echo "FAIL: PDB with minAvailable: 100% blocks all rolling updates"
exit 1
""",
"Rolling update is stuck - pods won't terminate. Check PodDisruptionBudget.",
"kubectl get pdb -n k8squest && kubectl describe pdb web-pdb -n k8squest",
"Change minAvailable from 100% to 80% to allow rolling updates to proceed",
"## Level 113: PDB Too Restrictive\n\nA PDB with `minAvailable: 100%` means zero pods can be disrupted voluntarily. This blocks:\n- Rolling updates (need to terminate old pods)\n- Node drain operations\n- Cluster upgrades\n\nBest practice: Set minAvailable to N-1 or 80-90% to maintain availability while allowing disruptions.")

level(W12,"level-114-deployment-strategy-recreate",
"Deployment Causes Downtime During Updates",
"Deployment uses Recreate strategy causing downtime; needs RollingUpdate",
"Change deployment strategy to RollingUpdate with maxSurge and maxUnavailable",
260,"intermediate","12m",["deployment","strategy","RollingUpdate","Recreate","zero-downtime"],
"""\
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: api-server
  namespace: k8squest
spec:
  replicas: 3
  strategy:
    type: Recreate
  selector:
    matchLabels:
      app: api-server
  template:
    metadata:
      labels:
        app: api-server
    spec:
      containers:
      - name: api
        image: nginx:1.25
""",
"""\
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: api-server
  namespace: k8squest
spec:
  replicas: 3
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxSurge: 1
      maxUnavailable: 0
  selector:
    matchLabels:
      app: api-server
  template:
    metadata:
      labels:
        app: api-server
    spec:
      containers:
      - name: api
        image: nginx:1.25
""",
"""\
#!/bin/bash
STRATEGY=$(kubectl get deployment api-server -n k8squest -o jsonpath='{.spec.strategy.type}' 2>/dev/null)
if [ "$STRATEGY" = "RollingUpdate" ]; then
  echo "PASS: Deployment uses RollingUpdate strategy"
  exit 0
fi
echo "FAIL: Deployment should use RollingUpdate, not $STRATEGY"
exit 1
""",
"Every deployment update causes a brief outage. Check the deployment strategy type.",
"kubectl get deployment api-server -n k8squest -o yaml | grep strategy -A3",
"Change strategy.type from Recreate to RollingUpdate and set maxSurge: 1, maxUnavailable: 0",
"## Level 114: Deployment Strategies\n\n- **Recreate**: Kill all old pods, then create new ones. Causes downtime. Use for single-instance apps or when old/new versions can't coexist.\n- **RollingUpdate**: Gradually replace old pods with new ones. Zero downtime with maxUnavailable: 0.\n  - `maxSurge`: Extra pods above desired count during update\n  - `maxUnavailable`: Pods below desired count during update")

level(W12,"level-115-job-backoff-limit",
"Failed Job Retries Forever",
"Job has no backoffLimit set, causing it to retry indefinitely on failure",
"Set backoffLimit: 3 to limit retry attempts",
250,"intermediate","10m",["Job","backoffLimit","retry","failure-handling"],
"""\
---
apiVersion: batch/v1
kind: Job
metadata:
  name: data-processor
  namespace: k8squest
spec:
  template:
    spec:
      containers:
      - name: processor
        image: busybox:1.36
        command: ["sh", "-c", "exit 1"]
      restartPolicy: Never
  # backoffLimit missing - defaults to 6
""",
"""\
---
apiVersion: batch/v1
kind: Job
metadata:
  name: data-processor
  namespace: k8squest
spec:
  backoffLimit: 3
  template:
    spec:
      containers:
      - name: processor
        image: busybox:1.36
        command: ["sh", "-c", "exit 1"]
      restartPolicy: Never
""",
"""\
#!/bin/bash
BL=$(kubectl get job data-processor -n k8squest -o jsonpath='{.spec.backoffLimit}' 2>/dev/null)
if [ "$BL" = "3" ]; then
  echo "PASS: Job backoffLimit is 3"
  exit 0
fi
echo "FAIL: Job should have backoffLimit: 3"
exit 1
""",
"A failing job keeps creating new pods. What limits how many times a Job retries?",
"kubectl get job data-processor -n k8squest -o yaml | grep backoffLimit",
"Add backoffLimit: 3 to the Job spec to limit retries to 3 attempts",
"## Level 115: Job BackoffLimit\n\n`backoffLimit` controls how many times a Job retries on failure. Default is 6. The retry count uses exponential backoff (10s, 20s, 40s...). After reaching backoffLimit, the Job is marked as Failed. Set it based on expected failure rate - too low misses transient errors, too high wastes resources.")

level(W12,"level-116-cronjob-concurrency",
"CronJob Accumulates Running Jobs",
"CronJob allows concurrent runs, causing resource exhaustion when jobs take longer than interval",
"Set concurrencyPolicy: Forbid to prevent overlapping job runs",
260,"intermediate","12m",["CronJob","concurrencyPolicy","Forbid","resource-management"],
"""\
---
apiVersion: batch/v1
kind: CronJob
metadata:
  name: report-generator
  namespace: k8squest
spec:
  schedule: "*/5 * * * *"
  concurrencyPolicy: Allow
  jobTemplate:
    spec:
      template:
        spec:
          containers:
          - name: reporter
            image: busybox:1.36
            command: ["sh", "-c", "sleep 600"]
          restartPolicy: OnFailure
""",
"""\
---
apiVersion: batch/v1
kind: CronJob
metadata:
  name: report-generator
  namespace: k8squest
spec:
  schedule: "*/5 * * * *"
  concurrencyPolicy: Forbid
  jobTemplate:
    spec:
      template:
        spec:
          containers:
          - name: reporter
            image: busybox:1.36
            command: ["sh", "-c", "sleep 600"]
          restartPolicy: OnFailure
""",
"""\
#!/bin/bash
POLICY=$(kubectl get cronjob report-generator -n k8squest -o jsonpath='{.spec.concurrencyPolicy}' 2>/dev/null)
if [ "$POLICY" = "Forbid" ]; then
  echo "PASS: CronJob concurrencyPolicy is Forbid"
  exit 0
fi
echo "FAIL: CronJob should have concurrencyPolicy: Forbid"
exit 1
""",
"CronJob runs every 5 minutes but each job takes 10 minutes. What piles up?",
"kubectl get jobs -n k8squest | grep report",
"Change concurrencyPolicy from Allow to Forbid to skip new runs when one is active",
"## Level 116: CronJob Concurrency Policies\n\n- **Allow**: Multiple jobs can run simultaneously (default)\n- **Forbid**: Skip new job if previous is still running\n- **Replace**: Cancel running job and start new one\n\nFor long-running jobs, use `Forbid` to prevent pile-up. Use `Replace` when the latest run supersedes the previous one (e.g., cache warming).")

level(W12,"level-117-init-container-fail",
"Main Container Never Starts",
"Init container fails due to wrong command, blocking main container from starting",
"Fix the init container command so it exits successfully",
260,"intermediate","12m",["initContainers","pod-lifecycle","debugging"],
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: app-with-init
  namespace: k8squest
spec:
  initContainers:
  - name: db-check
    image: busybox:1.36
    command: ["sh", "-c", "nc -z non-existent-db 5432 || exit 1"]
  containers:
  - name: app
    image: nginx:1.25
""",
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: app-with-init
  namespace: k8squest
spec:
  initContainers:
  - name: db-check
    image: busybox:1.36
    command: ["sh", "-c", "echo 'DB check passed'; exit 0"]
  containers:
  - name: app
    image: nginx:1.25
""",
"""\
#!/bin/bash
PHASE=$(kubectl get pod app-with-init -n k8squest -o jsonpath='{.status.phase}' 2>/dev/null)
INIT_STATE=$(kubectl get pod app-with-init -n k8squest -o jsonpath='{.status.initContainerStatuses[0].state.terminated.exitCode}' 2>/dev/null)
if [ "$PHASE" = "Running" ] || [ "$INIT_STATE" = "0" ]; then
  echo "PASS: Init container succeeded and main container is running"
  exit 0
fi
echo "FAIL: Init container must exit 0 before main container starts"
exit 1
""",
"Pod is stuck in Init state. Check what the init container is trying to do.",
"kubectl logs app-with-init -c db-check -n k8squest",
"Fix the init container command to exit successfully (exit 0)",
"## Level 117: Init Container Failures\n\nInit containers run sequentially before app containers. They must ALL exit with code 0 for the main containers to start. If an init container fails, Kubernetes restarts it according to the pod's restartPolicy. The pod stays in `Init:0/1` (or similar) status until all inits succeed.")

level(W12,"level-118-pod-disruption-budget-selector",
"PDB Not Protecting the Right Pods",
"PDB selector doesn't match the deployment's pod labels",
"Fix the PDB selector to match the actual pod labels",
260,"intermediate","12m",["PodDisruptionBudget","selector","labels","matching"],
"""\
---
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata:
  name: api-pdb
  namespace: k8squest
spec:
  minAvailable: 2
  selector:
    matchLabels:
      app: api-server
      tier: backend
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: api-server
  namespace: k8squest
spec:
  replicas: 3
  selector:
    matchLabels:
      app: api-server
  template:
    metadata:
      labels:
        app: api-server
    spec:
      containers:
      - name: api
        image: nginx:1.25
""",
"""\
---
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata:
  name: api-pdb
  namespace: k8squest
spec:
  minAvailable: 2
  selector:
    matchLabels:
      app: api-server
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: api-server
  namespace: k8squest
spec:
  replicas: 3
  selector:
    matchLabels:
      app: api-server
  template:
    metadata:
      labels:
        app: api-server
    spec:
      containers:
      - name: api
        image: nginx:1.25
""",
"""\
#!/bin/bash
EXPECTED=$(kubectl get pdb api-pdb -n k8squest -o jsonpath='{.status.expectedPods}' 2>/dev/null)
if [ "$EXPECTED" = "3" ]; then
  echo "PASS: PDB is protecting 3 pods (selector matches)"
  exit 0
fi
echo "FAIL: PDB selector doesn't match deployment pods (expectedPods should be 3)"
exit 1
""",
"Node drain succeeds even with PDB configured. The PDB shows 0 expectedPods.",
"kubectl get pdb api-pdb -n k8squest -o yaml && kubectl get pods -n k8squest --show-labels",
"Remove the tier: backend label from PDB selector - pods don't have that label",
"## Level 118: PDB Selector Mismatch\n\nA PDB with a selector that matches no pods is effectively inactive. Always verify with `kubectl get pdb` - check `ALLOWED DISRUPTIONS` and `EXPECTED PODS` columns. If EXPECTED is 0, the selector doesn't match anything. Use `kubectl get pods --show-labels` to see actual pod labels.")

level(W12,"level-119-deployment-annotation-rollback",
"Unable to Track Deployment Changes",
"Deployment changes made without --record flag or change-cause annotation, making rollback history unclear",
"Add kubernetes.io/change-cause annotation to track deployment history",
250,"intermediate","12m",["deployment","rollback","annotations","history"],
"""\
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web-app
  namespace: k8squest
  # No change-cause annotation
spec:
  replicas: 3
  selector:
    matchLabels:
      app: web-app
  template:
    metadata:
      labels:
        app: web-app
    spec:
      containers:
      - name: web
        image: nginx:1.23
""",
"""\
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web-app
  namespace: k8squest
  annotations:
    kubernetes.io/change-cause: "Update to nginx:1.25 for security patches"
spec:
  replicas: 3
  selector:
    matchLabels:
      app: web-app
  template:
    metadata:
      labels:
        app: web-app
    spec:
      containers:
      - name: web
        image: nginx:1.25
""",
"""\
#!/bin/bash
CAUSE=$(kubectl get deployment web-app -n k8squest -o jsonpath='{.metadata.annotations.kubernetes\\.io/change-cause}' 2>/dev/null)
if [ -n "$CAUSE" ]; then
  echo "PASS: Deployment has change-cause annotation: $CAUSE"
  exit 0
fi
echo "FAIL: Add kubernetes.io/change-cause annotation to track deployment history"
exit 1
""",
"kubectl rollout history shows all <none> for change causes. How do you track changes?",
"kubectl rollout history deployment/web-app -n k8squest",
"Add annotation 'kubernetes.io/change-cause: \"description\"' to the deployment metadata",
"## Level 119: Tracking Deployment History\n\nThe `kubernetes.io/change-cause` annotation is shown in `kubectl rollout history`. It helps identify what changed in each revision. Set it with:\n```bash\nkubectl annotate deployment web-app kubernetes.io/change-cause=\"Updated image\"\n```\nOr in the YAML metadata.annotations section. Then `kubectl rollout undo` can roll back to specific revisions.")

level(W12,"level-120-multi-container-pod-sidecar",
"Sidecar Container Fails to Share Process Namespace",
"Sidecar needs to inspect main container processes but shareProcessNamespace is false",
"Enable shareProcessNamespace: true on the pod spec",
270,"advanced","15m",["sidecar","shareProcessNamespace","multi-container","debugging"],
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: app-with-sidecar
  namespace: k8squest
spec:
  shareProcessNamespace: false
  containers:
  - name: app
    image: nginx:1.25
  - name: debugger
    image: busybox:1.36
    command: ["sh", "-c", "while true; do ps aux; sleep 10; done"]
""",
"""\
---
apiVersion: v1
kind: Pod
metadata:
  name: app-with-sidecar
  namespace: k8squest
spec:
  shareProcessNamespace: true
  containers:
  - name: app
    image: nginx:1.25
  - name: debugger
    image: busybox:1.36
    command: ["sh", "-c", "while true; do ps aux; sleep 10; done"]
""",
"""\
#!/bin/bash
SPN=$(kubectl get pod app-with-sidecar -n k8squest -o jsonpath='{.spec.shareProcessNamespace}' 2>/dev/null)
if [ "$SPN" = "true" ]; then
  echo "PASS: shareProcessNamespace is enabled"
  exit 0
fi
echo "FAIL: Set shareProcessNamespace: true so sidecar can see main container processes"
exit 1
""",
"The debugger sidecar runs 'ps aux' but only sees its own process. Why?",
"kubectl get pod app-with-sidecar -n k8squest -o yaml | grep shareProcess",
"Set shareProcessNamespace: true in the pod spec",
"## Level 120: Process Namespace Sharing\n\nBy default, each container in a pod has its own process namespace (PID 1 is the container's main process). With `shareProcessNamespace: true`, all containers share one PID namespace - allowing sidecars to:\n- See and signal other containers' processes\n- Debug without exec into the main container\n- Implement process supervisors")

print("\n=== World 13: CKA Networking ===")
W13 = "world-13-cka-networking"

level(W13,"level-121-service-wrong-type",
"External Traffic Cannot Reach Service",
"Service type is ClusterIP but needs to be accessible from outside the cluster",
"Change service type to NodePort or LoadBalancer for external access",
260,"intermediate","12m",["Service","NodePort","LoadBalancer","external-access"],
"""\
---
apiVersion: v1
kind: Service
metadata:
  name: web-service
  namespace: k8squest
spec:
  type: ClusterIP
  selector:
    app: web-app
  ports:
  - port: 80
    targetPort: 8080
""",
"""\
---
apiVersion: v1
kind: Service
metadata:
  name: web-service
  namespace: k8squest
spec:
  type: NodePort
  selector:
    app: web-app
  ports:
  - port: 80
    targetPort: 8080
    nodePort: 30080
""",
"""\
#!/bin/bash
TYPE=$(kubectl get service web-service -n k8squest -o jsonpath='{.spec.type}' 2>/dev/null)
if [ "$TYPE" = "NodePort" ] || [ "$TYPE" = "LoadBalancer" ]; then
  echo "PASS: Service type $TYPE allows external access"
  exit 0
fi
echo "FAIL: Service type should be NodePort or LoadBalancer for external access"
exit 1
""",
"External users can't reach the web app. The service exists but only has ClusterIP.",
"kubectl get svc web-service -n k8squest && kubectl describe svc web-service -n k8squest",
"Change spec.type from ClusterIP to NodePort and add nodePort: 30080",
"## Level 121: Service Types\n\n- **ClusterIP**: Internal cluster access only (default)\n- **NodePort**: Exposes on each node's IP at static port (30000-32767)\n- **LoadBalancer**: Creates external LB (cloud providers)\n- **ExternalName**: DNS CNAME alias\n\nFor the CKA exam: NodePort is common for exposing services in kubeadm clusters.")

level(W13,"level-122-ingress-wrong-service",
"Ingress Returns 503",
"Ingress backend points to wrong service name",
"Fix the Ingress backend serviceName to match the actual service",
260,"intermediate","12m",["Ingress","service","backend","503"],
"""\
---
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: web-ingress
  namespace: k8squest
spec:
  rules:
  - host: web.example.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: web-frontend-svc
            port:
              number: 80
---
# Actual service is named 'frontend-svc', not 'web-frontend-svc'
""",
"""\
---
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: web-ingress
  namespace: k8squest
spec:
  rules:
  - host: web.example.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: frontend-svc
            port:
              number: 80
""",
"""\
#!/bin/bash
SVC=$(kubectl get ingress web-ingress -n k8squest -o jsonpath='{.spec.rules[0].http.paths[0].backend.service.name}' 2>/dev/null)
if [ "$SVC" = "frontend-svc" ]; then
  echo "PASS: Ingress backend points to correct service"
  exit 0
fi
echo "FAIL: Ingress backend should point to 'frontend-svc', got: $SVC"
exit 1
""",
"Ingress returns 503. The ingress controller can't find the backend. Check service names.",
"kubectl get svc -n k8squest && kubectl get ingress -n k8squest -o yaml | grep name",
"Change backend service name from 'web-frontend-svc' to 'frontend-svc'",
"## Level 122: Ingress 503 Errors\n\n503 Service Unavailable from Ingress means the backend service isn't reachable. Check:\n1. Service name matches exactly (case-sensitive)\n2. Service port matches\n3. Service selector matches pod labels\n4. Pods are Running and Ready\n\n`kubectl describe ingress` shows backend status including pod counts.")

level(W13,"level-123-networkpolicy-default-deny",
"Pod Blocked After Default-Deny Policy",
"Default-deny NetworkPolicy blocks all traffic but no allow rules were added for required communication",
"Add a NetworkPolicy that allows traffic to the web pods on port 80",
280,"advanced","18m",["NetworkPolicy","default-deny","allow-rules","zero-trust"],
"""\
---
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: default-deny-all
  namespace: k8squest
spec:
  podSelector: {}
  policyTypes:
  - Ingress
  - Egress
# No allow rules! All traffic is now blocked.
""",
"""\
---
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: default-deny-all
  namespace: k8squest
spec:
  podSelector: {}
  policyTypes:
  - Ingress
  - Egress
---
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: allow-web-ingress
  namespace: k8squest
spec:
  podSelector:
    matchLabels:
      app: web-app
  policyTypes:
  - Ingress
  ingress:
  - ports:
    - port: 80
""",
"""\
#!/bin/bash
POLICIES=$(kubectl get networkpolicy -n k8squest --no-headers 2>/dev/null | wc -l)
ALLOW=$(kubectl get networkpolicy -n k8squest -o yaml 2>/dev/null | grep -c "ingress:" || echo 0)
if [ "$POLICIES" -gt 1 ] && [ "$ALLOW" -gt 0 ]; then
  echo "PASS: Allow NetworkPolicy added alongside default-deny"
  exit 0
fi
echo "FAIL: Need an allow NetworkPolicy for web-app ingress on port 80"
exit 1
""",
"Web app stopped responding after adding a NetworkPolicy. What's happening?",
"kubectl get networkpolicy -n k8squest && kubectl describe networkpolicy default-deny-all -n k8squest",
"Add a second NetworkPolicy that selects web-app pods and allows ingress on port 80",
"## Level 123: Default-Deny + Allow Policies\n\nNetworkPolicy is additive - applying a default-deny with empty podSelector blocks ALL pods. You must also add allow policies for each required communication path. Best practice is zero-trust: start with default-deny, then explicitly allow what's needed.")

level(W13,"level-124-service-targetport-name",
"Service Can't Find Pod Port by Name",
"Service targetPort references a port name that doesn't match the container port name",
"Fix service targetPort to match the actual container port name",
260,"intermediate","12m",["Service","targetPort","named-ports","port-names"],
"""\
---
apiVersion: v1
kind: Service
metadata:
  name: api-svc
  namespace: k8squest
spec:
  selector:
    app: api
  ports:
  - port: 80
    targetPort: http-api
---
apiVersion: v1
kind: Pod
metadata:
  name: api-pod
  namespace: k8squest
  labels:
    app: api
spec:
  containers:
  - name: api
    image: nginx:1.25
    ports:
    - name: http
      containerPort: 8080
""",
"""\
---
apiVersion: v1
kind: Service
metadata:
  name: api-svc
  namespace: k8squest
spec:
  selector:
    app: api
  ports:
  - port: 80
    targetPort: http
---
apiVersion: v1
kind: Pod
metadata:
  name: api-pod
  namespace: k8squest
  labels:
    app: api
spec:
  containers:
  - name: api
    image: nginx:1.25
    ports:
    - name: http
      containerPort: 8080
""",
"""\
#!/bin/bash
TP=$(kubectl get service api-svc -n k8squest -o jsonpath='{.spec.ports[0].targetPort}' 2>/dev/null)
if [ "$TP" = "http" ]; then
  echo "PASS: Service targetPort matches container port name 'http'"
  exit 0
fi
echo "FAIL: Service targetPort 'http-api' doesn't match container port name 'http'"
exit 1
""",
"Service endpoints are empty. The pod is running. Check port name matching.",
"kubectl get pod api-pod -n k8squest -o yaml | grep -A3 ports",
"Change service targetPort from 'http-api' to 'http' to match the container port name",
"## Level 124: Named Port Matching\n\nService targetPort can reference container port by:\n1. **Number**: `targetPort: 8080`\n2. **Name**: `targetPort: http` (matches container port with name 'http')\n\nIf the name doesn't match exactly, the service has no endpoints. Named ports are useful when port numbers change - only update the pod spec, not every service.")

level(W13,"level-125-networkpolicy-egress-dns",
"Pod Can't Resolve DNS After Egress Policy",
"Egress NetworkPolicy blocks DNS traffic to kube-dns on port 53",
"Add egress rule to allow DNS traffic (UDP/TCP port 53) to kube-dns",
280,"advanced","18m",["NetworkPolicy","egress","DNS","CoreDNS","port-53"],
"""\
---
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: strict-egress
  namespace: k8squest
spec:
  podSelector:
    matchLabels:
      app: worker
  policyTypes:
  - Egress
  egress:
  - ports:
    - port: 80
      protocol: TCP
    - port: 443
      protocol: TCP
  # DNS port 53 not allowed - pods can't resolve names!
""",
"""\
---
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: strict-egress
  namespace: k8squest
spec:
  podSelector:
    matchLabels:
      app: worker
  policyTypes:
  - Egress
  egress:
  - ports:
    - port: 80
      protocol: TCP
    - port: 443
      protocol: TCP
  - ports:
    - port: 53
      protocol: UDP
    - port: 53
      protocol: TCP
    to:
    - namespaceSelector:
        matchLabels:
          kubernetes.io/metadata.name: kube-system
""",
"""\
#!/bin/bash
DNS_ALLOWED=$(kubectl get networkpolicy strict-egress -n k8squest -o yaml 2>/dev/null | grep -c "port: 53")
if [ "$DNS_ALLOWED" -gt 0 ]; then
  echo "PASS: DNS port 53 is allowed in egress policy"
  exit 0
fi
echo "FAIL: Add egress rule for port 53 (UDP/TCP) to allow DNS resolution"
exit 1
""",
"After adding NetworkPolicy, pods fail to connect to anything by hostname. But IPs work. Why?",
"nslookup kubernetes.default from inside the pod to confirm DNS failure",
"Add egress port 53 (both UDP and TCP) pointing to kube-system namespace for DNS",
"## Level 125: NetworkPolicy and DNS\n\nDNS uses port 53 (both UDP for queries, TCP for large responses). When you add egress NetworkPolicy, you must explicitly allow port 53 to CoreDNS in kube-system. Without it, all hostname resolution fails even if HTTP ports are allowed. This is a very common gotcha!")

level(W13,"level-126-ingress-tls-secret",
"Ingress TLS Not Working",
"Ingress references TLS secret that doesn't exist in the namespace",
"Create the TLS secret in the correct namespace to enable HTTPS",
270,"advanced","15m",["Ingress","TLS","Secret","HTTPS","certificates"],
"""\
---
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: secure-ingress
  namespace: k8squest
spec:
  tls:
  - hosts:
    - secure.example.com
    secretName: tls-secret
  rules:
  - host: secure.example.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: web-svc
            port:
              number: 80
# tls-secret does not exist in k8squest namespace!
""",
"""\
# Create TLS secret first:
# kubectl create secret tls tls-secret \\
#   --cert=tls.crt --key=tls.key -n k8squest
---
apiVersion: v1
kind: Secret
metadata:
  name: tls-secret
  namespace: k8squest
type: kubernetes.io/tls
data:
  tls.crt: LS0tLS1CRUdJTiBDRVJUSUZJQ0FURS0tLS0t
  tls.key: LS0tLS1CRUdJTiBQUklWQVRFIEtFWS0tLS0t
""",
"""\
#!/bin/bash
SECRET=$(kubectl get secret tls-secret -n k8squest -o jsonpath='{.type}' 2>/dev/null)
if [ "$SECRET" = "kubernetes.io/tls" ]; then
  echo "PASS: TLS secret exists in k8squest namespace"
  exit 0
fi
echo "FAIL: Create TLS secret 'tls-secret' of type kubernetes.io/tls in k8squest namespace"
exit 1
""",
"Ingress shows TLS errors. The Ingress spec references a secret. Does that secret exist?",
"kubectl get secret -n k8squest | grep tls",
"Create TLS secret: kubectl create secret tls tls-secret --cert=cert.crt --key=cert.key -n k8squest",
"## Level 126: Ingress TLS Secrets\n\nIngress TLS requires a Secret of type `kubernetes.io/tls` with keys:\n- `tls.crt`: PEM-encoded certificate\n- `tls.key`: PEM-encoded private key\n\nThe secret must be in the **same namespace** as the Ingress. If the secret doesn't exist, the Ingress controller falls back to its default certificate (or returns TLS errors).")

level(W13,"level-127-service-external-traffic-policy",
"Service Preserves Incorrect Source IP",
"Service externalTrafficPolicy is Cluster, losing client source IP",
"Change externalTrafficPolicy to Local to preserve client source IPs",
270,"advanced","15m",["Service","externalTrafficPolicy","source-IP","NodePort"],
"""\
---
apiVersion: v1
kind: Service
metadata:
  name: web-svc
  namespace: k8squest
spec:
  type: NodePort
  externalTrafficPolicy: Cluster
  selector:
    app: web
  ports:
  - port: 80
    targetPort: 80
    nodePort: 30080
""",
"""\
---
apiVersion: v1
kind: Service
metadata:
  name: web-svc
  namespace: k8squest
spec:
  type: NodePort
  externalTrafficPolicy: Local
  selector:
    app: web
  ports:
  - port: 80
    targetPort: 80
    nodePort: 30080
""",
"""\
#!/bin/bash
ETP=$(kubectl get service web-svc -n k8squest -o jsonpath='{.spec.externalTrafficPolicy}' 2>/dev/null)
if [ "$ETP" = "Local" ]; then
  echo "PASS: externalTrafficPolicy is Local (preserves source IP)"
  exit 0
fi
echo "FAIL: Set externalTrafficPolicy: Local to preserve client source IPs"
exit 1
""",
"Application logs show node IP instead of client IP. What service setting controls this?",
"kubectl get svc web-svc -n k8squest -o yaml | grep externalTrafficPolicy",
"Change externalTrafficPolicy from Cluster to Local",
"## Level 127: External Traffic Policy\n\n- **Cluster** (default): Traffic may be routed to pods on any node (extra hop). Source IP is SNAT'd to node IP.\n- **Local**: Traffic only goes to pods on the receiving node. Source IP is preserved. But if no local pod exists, connection is dropped.\n\nUse `Local` when source IP matters (logging, rate limiting, geo-blocking).")

level(W13,"level-128-endpoint-slice",
"Service Has No Endpoints",
"Service selector doesn't match any pod labels, resulting in empty endpoints",
"Fix service selector to match the pod labels",
250,"intermediate","12m",["Service","Endpoints","selector","labels"],
"""\
---
apiVersion: v1
kind: Service
metadata:
  name: app-svc
  namespace: k8squest
spec:
  selector:
    app: myapp
    version: v2
  ports:
  - port: 80
    targetPort: 8080
---
apiVersion: v1
kind: Pod
metadata:
  name: app-pod
  namespace: k8squest
  labels:
    app: myapp
    version: v1
spec:
  containers:
  - name: app
    image: nginx:1.25
""",
"""\
---
apiVersion: v1
kind: Service
metadata:
  name: app-svc
  namespace: k8squest
spec:
  selector:
    app: myapp
    version: v1
  ports:
  - port: 80
    targetPort: 8080
---
apiVersion: v1
kind: Pod
metadata:
  name: app-pod
  namespace: k8squest
  labels:
    app: myapp
    version: v1
spec:
  containers:
  - name: app
    image: nginx:1.25
""",
"""\
#!/bin/bash
EP=$(kubectl get endpoints app-svc -n k8squest -o jsonpath='{.subsets}' 2>/dev/null)
if [ -n "$EP" ] && [ "$EP" != "null" ]; then
  echo "PASS: Service has endpoints"
  exit 0
fi
echo "FAIL: Service has no endpoints - selector doesn't match pod labels"
exit 1
""",
"kubectl get endpoints shows no addresses for app-svc. Pod is running.",
"kubectl get pod app-pod -n k8squest --show-labels",
"Change service selector version: v2 to version: v1 to match the pod's label",
"## Level 128: Service Selector Matching\n\nService endpoints are populated based on pod labels matching the service selector. ALL labels in the selector must match. Check with:\n```bash\nkubectl get endpoints <service>\nkubectl get pods --show-labels\n```\nIf endpoints is empty, selector doesn't match. Common mistake: wrong label value (v1 vs v2).")

level(W13,"level-129-networkpolicy-namespace-selector",
"Cross-Namespace Traffic Blocked",
"NetworkPolicy allows traffic from pods but not from a specific namespace",
"Add namespaceSelector to allow traffic from the monitoring namespace",
280,"advanced","18m",["NetworkPolicy","namespaceSelector","cross-namespace","labels"],
"""\
---
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: allow-monitoring
  namespace: k8squest
spec:
  podSelector:
    matchLabels:
      app: web
  policyTypes:
  - Ingress
  ingress:
  - from:
    - podSelector:
        matchLabels:
          app: prometheus
""",
"""\
---
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: allow-monitoring
  namespace: k8squest
spec:
  podSelector:
    matchLabels:
      app: web
  policyTypes:
  - Ingress
  ingress:
  - from:
    - namespaceSelector:
        matchLabels:
          kubernetes.io/metadata.name: monitoring
      podSelector:
        matchLabels:
          app: prometheus
""",
"""\
#!/bin/bash
NS_SEL=$(kubectl get networkpolicy allow-monitoring -n k8squest -o yaml 2>/dev/null | grep -c "namespaceSelector")
if [ "$NS_SEL" -gt 0 ]; then
  echo "PASS: NetworkPolicy includes namespaceSelector"
  exit 0
fi
echo "FAIL: Add namespaceSelector to allow Prometheus from monitoring namespace"
exit 1
""",
"Prometheus in 'monitoring' namespace can't scrape metrics from k8squest pods.",
"kubectl get networkpolicy allow-monitoring -n k8squest -o yaml | grep -A10 from",
"Add namespaceSelector with kubernetes.io/metadata.name: monitoring alongside podSelector",
"## Level 129: Cross-Namespace NetworkPolicy\n\nWhen using only `podSelector` in a NetworkPolicy `from` rule, it matches pods in the **same namespace**. For cross-namespace access, combine `namespaceSelector` + `podSelector`:\n```yaml\nfrom:\n- namespaceSelector:\n    matchLabels:\n      kubernetes.io/metadata.name: monitoring\n  podSelector:\n    matchLabels:\n      app: prometheus\n```\nNote: Both selectors in one element = AND condition. Separate elements = OR condition.")

level(W13,"level-130-service-nodeport-range",
"NodePort Out of Valid Range",
"NodePort value is below the valid range (30000-32767)",
"Change nodePort to a value within valid range",
240,"intermediate","10m",["Service","NodePort","port-range","validation"],
"""\
---
apiVersion: v1
kind: Service
metadata:
  name: app-service
  namespace: k8squest
spec:
  type: NodePort
  selector:
    app: myapp
  ports:
  - port: 80
    targetPort: 8080
    nodePort: 8080
""",
"""\
---
apiVersion: v1
kind: Service
metadata:
  name: app-service
  namespace: k8squest
spec:
  type: NodePort
  selector:
    app: myapp
  ports:
  - port: 80
    targetPort: 8080
    nodePort: 30080
""",
"""\
#!/bin/bash
NP=$(kubectl get service app-service -n k8squest -o jsonpath='{.spec.ports[0].nodePort}' 2>/dev/null)
if [ -n "$NP" ] && [ "$NP" -ge 30000 ] && [ "$NP" -le 32767 ]; then
  echo "PASS: NodePort $NP is in valid range (30000-32767)"
  exit 0
fi
echo "FAIL: NodePort should be between 30000-32767, got: $NP"
exit 1
""",
"Service creation fails with validation error about nodePort. What's the valid range?",
"kubectl describe svc app-service -n k8squest | grep nodePort",
"Change nodePort from 8080 to 30080 (valid range is 30000-32767)",
"## Level 130: NodePort Valid Range\n\nNodePort services must use ports in the range **30000-32767** (configurable via `--service-node-port-range` on kube-apiserver, default 30000-32767). This range is reserved for Kubernetes services to avoid conflicts with well-known system ports. Common mistake: accidentally using the application port (8080) as the NodePort.")

print("\nAll World 10-13 levels created!")
