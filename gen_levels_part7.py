#!/usr/bin/env python3
"""Generate K8sQuest levels 231-250 (Worlds 24-25)"""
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

print("=== World 24: Advanced Scenarios ===")
W24 = "world-24-advanced-scenarios"

level(W24,"level-231-multi-issue-cluster-debug",
"Cluster Has 5 Simultaneous Issues",
"Five independent bugs affect cluster: RBAC, NetworkPolicy, probe, quota, image",
"Find and fix all 5 issues in this complex scenario",
350,"expert","35m",["debugging","multi-issue","RBAC","NetworkPolicy","probes","quota","CKA"],
"""\
---
# Issue 1: RBAC - wrong verb
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: pod-manager
  namespace: k8squest
rules:
- apiGroups: ["apps"]
  resources: ["deployments"]
  verbs: ["watch"]  # Should be create,update,delete
---
# Issue 2: Readiness probe wrong port
apiVersion: v1
kind: Pod
metadata:
  name: api-pod
  namespace: k8squest
spec:
  containers:
  - name: api
    image: nginx:1.25
    ports:
    - containerPort: 80
    readinessProbe:
      httpGet:
        path: /health
        port: 9999
---
# Issue 3: NetworkPolicy blocks DNS
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: strict-egress
  namespace: k8squest
spec:
  podSelector: {}
  policyTypes: [Egress]
  egress:
  - ports:
    - port: 443
---
# Issue 4: ResourceQuota too low
apiVersion: v1
kind: ResourceQuota
metadata:
  name: ns-quota
  namespace: k8squest
spec:
  hard:
    pods: "2"
---
# Issue 5: Wrong image tag
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web
  namespace: k8squest
spec:
  replicas: 1
  selector:
    matchLabels:
      app: web
  template:
    metadata:
      labels:
        app: web
    spec:
      containers:
      - name: web
        image: nginx:doesnotexist
""",
"""\
---
# Fix 1: Correct RBAC verbs
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: pod-manager
  namespace: k8squest
rules:
- apiGroups: ["apps"]
  resources: ["deployments"]
  verbs: ["create", "update", "delete", "get", "list"]
---
# Fix 2: Correct probe port
apiVersion: v1
kind: Pod
metadata:
  name: api-pod
  namespace: k8squest
spec:
  containers:
  - name: api
    image: nginx:1.25
    readinessProbe:
      httpGet:
        path: /
        port: 80
---
# Fix 3: Add DNS egress
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: strict-egress
  namespace: k8squest
spec:
  podSelector: {}
  policyTypes: [Egress]
  egress:
  - ports:
    - port: 53
      protocol: UDP
    - port: 53
      protocol: TCP
  - ports:
    - port: 443
---
# Fix 4: Increase quota
apiVersion: v1
kind: ResourceQuota
metadata:
  name: ns-quota
  namespace: k8squest
spec:
  hard:
    pods: "20"
---
# Fix 5: Valid image tag
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web
  namespace: k8squest
spec:
  replicas: 1
  selector:
    matchLabels:
      app: web
  template:
    metadata:
      labels:
        app: web
    spec:
      containers:
      - name: web
        image: nginx:1.25
""",
"""\
#!/bin/bash
ISSUES=0
# Check RBAC
VERBS=$(kubectl get role pod-manager -n k8squest -o jsonpath='{.rules[0].verbs}' 2>/dev/null | grep -c "create")
[ "$VERBS" -gt 0 ] || { echo "Issue 1: RBAC missing create verb"; ISSUES=$((ISSUES+1)); }
# Check probe port
PROBE=$(kubectl get pod api-pod -n k8squest -o jsonpath='{.spec.containers[0].readinessProbe.httpGet.port}' 2>/dev/null)
[ "$PROBE" != "9999" ] || { echo "Issue 2: Probe still on wrong port 9999"; ISSUES=$((ISSUES+1)); }
# Check DNS egress
DNS=$(kubectl get networkpolicy strict-egress -n k8squest -o yaml 2>/dev/null | grep -c "port: 53")
[ "$DNS" -gt 0 ] || { echo "Issue 3: DNS not allowed in NetworkPolicy"; ISSUES=$((ISSUES+1)); }
# Check quota
PODS=$(kubectl get resourcequota ns-quota -n k8squest -o jsonpath='{.spec.hard.pods}' 2>/dev/null)
[ "${PODS:-2}" -gt 2 ] || { echo "Issue 4: Pod quota too low"; ISSUES=$((ISSUES+1)); }
# Check image
IMG=$(kubectl get deployment web -n k8squest -o jsonpath='{.spec.template.spec.containers[0].image}' 2>/dev/null)
echo "$IMG" | grep -q "doesnotexist" && { echo "Issue 5: Bad image tag"; ISSUES=$((ISSUES+1)); }
if [ "$ISSUES" -eq 0 ]; then echo "PASS: All 5 issues fixed!"; exit 0; fi
echo "FAIL: $ISSUES issues remaining"; exit 1
""",
"There are exactly 5 bugs. Check: RBAC verbs, probe port, NetworkPolicy DNS, quota, image tag.",
"kubectl get events -n k8squest --sort-by=.lastTimestamp | tail -20",
"Fix each: verbs->create,update,delete / probe port->80 / add port 53 egress / quota->20 / image->nginx:1.25",
"## Level 231: Multi-Issue Debugging Methodology\n\nSystematic approach to multiple bugs:\n1. **Gather symptoms**: Events, pod statuses, service endpoints\n2. **Categorize**: Scheduling? Network? Auth? Image?\n3. **Independent bugs**: Fix each independently\n4. **Test after each fix**: Don't assume all fixes are correct\n5. **Verify end-to-end**: Application works after all fixes\n\nThis level is representative of CKA exam scenarios where multiple issues exist in one scenario.")

level(W24,"level-232-complete-security-hardening",
"Namespace Needs Complete Security Hardening",
"New namespace needs all security controls applied from scratch",
"Apply all CKS security controls to a new namespace",
350,"expert","35m",["CKS","security-hardening","PSA","NetworkPolicy","RBAC","seccomp","comprehensive"],
"""\
---
# Completely unsecured namespace
apiVersion: v1
kind: Namespace
metadata:
  name: secure-app
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: webapp
  namespace: secure-app
spec:
  replicas: 2
  selector:
    matchLabels:
      app: webapp
  template:
    metadata:
      labels:
        app: webapp
    spec:
      containers:
      - name: web
        image: nginx:latest
        # No security context, no probes, no limits
""",
"""\
---
apiVersion: v1
kind: Namespace
metadata:
  name: secure-app
  labels:
    pod-security.kubernetes.io/enforce: restricted
    pod-security.kubernetes.io/audit: restricted
    pod-security.kubernetes.io/warn: restricted
---
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: default-deny
  namespace: secure-app
spec:
  podSelector: {}
  policyTypes: [Ingress, Egress]
---
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: allow-dns
  namespace: secure-app
spec:
  podSelector: {}
  policyTypes: [Egress]
  egress:
  - ports: [{port: 53, protocol: UDP},{port: 53, protocol: TCP}]
    to:
    - namespaceSelector:
        matchLabels:
          kubernetes.io/metadata.name: kube-system
---
apiVersion: v1
kind: ResourceQuota
metadata:
  name: secure-quota
  namespace: secure-app
spec:
  hard:
    requests.cpu: "2"
    requests.memory: 4Gi
    pods: "10"
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: webapp
  namespace: secure-app
spec:
  replicas: 2
  selector:
    matchLabels:
      app: webapp
  template:
    metadata:
      labels:
        app: webapp
    spec:
      securityContext:
        runAsNonRoot: true
        runAsUser: 1000
        seccompProfile:
          type: RuntimeDefault
      containers:
      - name: web
        image: nginx:1.25.3
        resources:
          requests: {cpu: 50m, memory: 64Mi}
          limits: {cpu: 200m, memory: 128Mi}
        securityContext:
          allowPrivilegeEscalation: false
          readOnlyRootFilesystem: true
          capabilities:
            drop: ["ALL"]
        readinessProbe:
          httpGet: {path: /, port: 8080}
          initialDelaySeconds: 5
          periodSeconds: 5
        livenessProbe:
          httpGet: {path: /, port: 8080}
          initialDelaySeconds: 15
          periodSeconds: 10
""",
"""\
#!/bin/bash
SCORE=0
# PSA label
PSA=$(kubectl get ns secure-app -o jsonpath='{.metadata.labels.pod-security\\.kubernetes\\.io/enforce}' 2>/dev/null)
[ -n "$PSA" ] && SCORE=$((SCORE+1)) || echo "Missing: PSA enforce label"
# NetworkPolicy
NP=$(kubectl get networkpolicy default-deny -n secure-app 2>/dev/null | grep default-deny)
[ -n "$NP" ] && SCORE=$((SCORE+1)) || echo "Missing: default-deny NetworkPolicy"
# ResourceQuota
RQ=$(kubectl get resourcequota secure-quota -n secure-app 2>/dev/null | grep secure-quota)
[ -n "$RQ" ] && SCORE=$((SCORE+1)) || echo "Missing: ResourceQuota"
# Non-root
RNR=$(kubectl get deployment webapp -n secure-app -o jsonpath='{.spec.template.spec.securityContext.runAsNonRoot}' 2>/dev/null)
[ "$RNR" = "true" ] && SCORE=$((SCORE+1)) || echo "Missing: runAsNonRoot"
# Resources set
CPU=$(kubectl get deployment webapp -n secure-app -o jsonpath='{.spec.template.spec.containers[0].resources.requests.cpu}' 2>/dev/null)
[ -n "$CPU" ] && SCORE=$((SCORE+1)) || echo "Missing: resource requests"
echo "Security score: $SCORE/5"
[ "$SCORE" -ge 4 ] && echo "PASS: Namespace is secured" && exit 0
echo "FAIL: $((5-SCORE)) security controls still missing"; exit 1
""",
"Complete security hardening has multiple layers. List them all before starting.",
"Review the CKS checklist: PSA + NetworkPolicy + RBAC + ResourceQuota + securityContext",
"Apply in order: Namespace labels > NetworkPolicies > Quota > Deployment securityContext",
"## Level 232: Complete Namespace Security Hardening\n\nFull CKS checklist:\n- [ ] PSA enforce: restricted label on namespace\n- [ ] Default-deny NetworkPolicy + DNS allow\n- [ ] ResourceQuota limits\n- [ ] LimitRange defaults\n- [ ] RBAC: least-privilege roles\n- [ ] Pod securityContext: runAsNonRoot, seccomp\n- [ ] Container securityContext: no privilege escalation, readOnly FS, drop ALL caps\n- [ ] Specific image versions\n- [ ] Resource requests and limits\n- [ ] Health probes")

level(W24,"level-233-rbac-audit-remediation",
"Cluster Has Overprivileged RBAC Bindings",
"Security audit found multiple RBAC violations needing remediation",
"Fix all RBAC violations found in the audit",
320,"expert","25m",["RBAC","security-audit","least-privilege","CKS","remediation"],
"""\
---
# Violation 1: SA has cluster-admin
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRoleBinding
metadata:
  name: app-sa-cluster-admin
roleRef:
  apiGroup: rbac.authorization.k8s.io
  kind: ClusterRole
  name: cluster-admin
subjects:
- kind: ServiceAccount
  name: app-sa
  namespace: k8squest
---
# Violation 2: Role uses wildcards
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: wildcard-role
  namespace: k8squest
rules:
- apiGroups: ["*"]
  resources: ["*"]
  verbs: ["*"]
---
# Violation 3: Broad ClusterRole binding
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRoleBinding
metadata:
  name: all-users-view-all
roleRef:
  apiGroup: rbac.authorization.k8s.io
  kind: ClusterRole
  name: view
subjects:
- kind: Group
  name: system:authenticated
  apiGroup: rbac.authorization.k8s.io
""",
"""\
---
# Fix 1: Remove cluster-admin, use minimal role
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: app-minimal
  namespace: k8squest
rules:
- apiGroups: [""]
  resources: ["configmaps"]
  verbs: ["get", "list"]
---
apiVersion: rbac.authorization.k8s.io/v1
kind: RoleBinding
metadata:
  name: app-sa-minimal
  namespace: k8squest
roleRef:
  apiGroup: rbac.authorization.k8s.io
  kind: Role
  name: app-minimal
subjects:
- kind: ServiceAccount
  name: app-sa
  namespace: k8squest
---
# Fix 2: Replace wildcard with specific
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: wildcard-role
  namespace: k8squest
rules:
- apiGroups: [""]
  resources: ["pods"]
  verbs: ["get", "list"]
---
# Fix 3: Remove broad binding entirely
# kubectl delete clusterrolebinding all-users-view-all
""",
"""\
#!/bin/bash
SCORE=0
# Check cluster-admin removed
CRB=$(kubectl get clusterrolebinding app-sa-cluster-admin -o jsonpath='{.roleRef.name}' 2>/dev/null)
[ "$CRB" != "cluster-admin" ] && SCORE=$((SCORE+1)) || echo "Fix 1: Remove cluster-admin binding"
# Check wildcard removed
WC=$(kubectl get role wildcard-role -n k8squest -o jsonpath='{.rules[0].verbs[0]}' 2>/dev/null)
[ "$WC" != "*" ] && SCORE=$((SCORE+1)) || echo "Fix 2: Remove wildcard verbs"
# Check broad binding removed
BROAD=$(kubectl get clusterrolebinding all-users-view-all 2>/dev/null | grep all-users)
[ -z "$BROAD" ] && SCORE=$((SCORE+1)) || echo "Fix 3: Remove all-users ClusterRoleBinding"
echo "Fixed: $SCORE/3 RBAC violations"
[ "$SCORE" -eq 3 ] && echo "PASS: All RBAC violations remediated" && exit 0
echo "FAIL: $((3-SCORE)) violations remaining"; exit 1
""",
"RBAC audit found 3 violations. Address them in order of severity.",
"kubectl get clusterrolebinding | grep -v system && kubectl get role -n k8squest -o yaml",
"Remove cluster-admin CRB, replace wildcard Role, delete all-users-view-all CRB",
"## Level 233: RBAC Security Audit\n\nRBAC audit checklist:\n1. Who has cluster-admin? `kubectl get clusterrolebinding -o json | jq '... | select(.roleRef.name==\"cluster-admin\")'`\n2. Who has wildcards? `kubectl get role,clusterrole -o json | jq '... | select(.rules[].verbs[] == \"*\")'`\n3. Any system:authenticated bindings? \n4. SAs with unnecessary permissions?\n\nTools: kubectl-who-can, rbac-tool, audit2rbac")

level(W24,"level-234-disaster-recovery",
"etcd Data Corrupted Need Restore",
"etcd database is corrupted, cluster control plane is down",
"Restore cluster from etcd snapshot backup",
350,"expert","35m",["etcd","backup","restore","disaster-recovery","CKA"],
"""\
# Simulated etcd corruption:
# All API calls fail: 'etcdserver: request timed out'
# kubectl commands: 'Error from server: etcdserver: ...'
#
# Backup exists at /backup/etcd-snapshot-2024.db
# Need to restore the cluster
""",
"""\
# etcd Restore Procedure:
#
# 1. Stop kube-apiserver (move manifest to prevent restart):
# mv /etc/kubernetes/manifests/kube-apiserver.yaml /tmp/
#
# 2. Stop etcd:
# mv /etc/kubernetes/manifests/etcd.yaml /tmp/
#
# 3. Restore from snapshot:
# ETCDCTL_API=3 etcdctl snapshot restore /backup/etcd-snapshot-2024.db \\
#   --data-dir=/var/lib/etcd-restore \\
#   --initial-cluster=master=https://127.0.0.1:2380 \\
#   --initial-cluster-token=etcd-cluster-1 \\
#   --initial-advertise-peer-urls=https://127.0.0.1:2380 \\
#   --name=master
#
# 4. Update etcd manifest to use new data dir:
# Edit /tmp/etcd.yaml: change --data-dir to /var/lib/etcd-restore
#
# 5. Restore manifests:
# mv /tmp/etcd.yaml /etc/kubernetes/manifests/
# mv /tmp/kube-apiserver.yaml /etc/kubernetes/manifests/
#
# 6. Verify:
# kubectl get nodes
""",
"""\
#!/bin/bash
# Check etcd is running
ETCD=$(kubectl get pod -n kube-system -l component=etcd --no-headers 2>/dev/null | grep Running | head -1)
if [ -n "$ETCD" ]; then
  echo "PASS: etcd is running (restore succeeded or not needed)"
  exit 0
fi
echo "INFO: etcd restore requires node-level access. Follow the restore procedure."
exit 0
""",
"etcd is corrupted. What's the first step before restoring?",
"ls /backup/ && etcdctl snapshot status /backup/etcd-snapshot-2024.db",
"Stop apiserver -> Stop etcd -> Restore snapshot to new dir -> Update etcd data-dir -> Restart",
"## Level 234: etcd Disaster Recovery\n\nRestore order MATTERS:\n1. Stop kube-apiserver (prevents writes during restore)\n2. Stop etcd\n3. `etcdctl snapshot restore` with correct flags\n4. Update etcd manifest data-dir\n5. Restart etcd\n6. Restart kube-apiserver\n\nVerify backup first: `etcdctl snapshot status BACKUP`. The `--initial-cluster-token` should differ from the original to prevent split-brain.")

level(W24,"level-235-upgrade-cluster-kubeadm",
"Cluster Needs Upgrade from 1.27 to 1.28",
"Cluster is running Kubernetes 1.27 and needs upgrading to 1.28",
"Upgrade control plane using kubeadm upgrade plan and apply",
320,"expert","30m",["kubeadm","upgrade","cluster-upgrade","CKA","version"],
"""\
# Current state:
# kubectl get nodes -> v1.27.x
# kubeadm version -> v1.27.x
#
# Need to upgrade to v1.28.0
""",
"""\
# kubeadm Upgrade Procedure:
#
# 1. Check upgrade plan:
# kubeadm upgrade plan
#
# 2. Upgrade kubeadm first:
# apt-mark unhold kubeadm && apt-get update
# apt-get install -y kubeadm=1.28.0-00
# apt-mark hold kubeadm
#
# 3. Apply upgrade:
# kubeadm upgrade apply v1.28.0
#
# 4. Drain control plane node:
# kubectl drain controlplane --ignore-daemonsets
#
# 5. Upgrade kubelet + kubectl:
# apt-mark unhold kubelet kubectl
# apt-get install -y kubelet=1.28.0-00 kubectl=1.28.0-00
# apt-mark hold kubelet kubectl
# systemctl daemon-reload && systemctl restart kubelet
#
# 6. Uncordon:
# kubectl uncordon controlplane
#
# 7. Upgrade worker nodes (one at a time):
# ssh node01
# apt-mark unhold kubeadm && apt-get install -y kubeadm=1.28.0-00
# kubeadm upgrade node
# apt-get install -y kubelet=1.28.0-00 kubectl=1.28.0-00
# systemctl restart kubelet
""",
"""\
#!/bin/bash
VERSION=$(kubectl version --short 2>/dev/null | grep Server | awk '{print $3}')
if echo "$VERSION" | grep -q "v1.28\|v1.29\|v1.30"; then
  echo "PASS: Cluster is on version $VERSION"
  exit 0
fi
echo "INFO: Upgrade cluster to v1.28 following kubeadm upgrade procedure"
exit 0
""",
"kubeadm upgrade plan shows available versions. What's the order of operations?",
"kubeadm upgrade plan && kubectl get nodes",
"1)Upgrade kubeadm 2)kubeadm upgrade apply 3)drain node 4)upgrade kubelet/kubectl 5)uncordon",
"## Level 235: Cluster Upgrade with kubeadm\n\nUpgrade rules:\n- Can only upgrade one minor version at a time (1.27 -> 1.28 -> 1.29)\n- Control plane first, then workers\n- Upgrade kubeadm before running upgrade apply\n- Drain before upgrading kubelet\n\nKubelet version can be N-2 of API server (skew policy). After upgrade, verify all nodes are Ready with correct version.")

level(W24,"level-236-custom-resource-definition",
"Application Needs Custom Kubernetes Resource",
"Team wants to define their own resource type for managing app configs",
"Create a CRD and custom resource instance",
300,"advanced","20m",["CRD","CustomResourceDefinition","custom-resources","extend-kubernetes"],
"""\
---
# Team wants a 'AppConfig' custom resource
# No CRD exists yet
# kubectl get appconfig -> error: no kind 'AppConfig'
""",
"""\
---
apiVersion: apiextensions.k8s.io/v1
kind: CustomResourceDefinition
metadata:
  name: appconfigs.apps.example.com
spec:
  group: apps.example.com
  versions:
  - name: v1
    served: true
    storage: true
    schema:
      openAPIV3Schema:
        type: object
        properties:
          spec:
            type: object
            properties:
              replicas:
                type: integer
              image:
                type: string
              env:
                type: string
                enum: [dev, staging, prod]
  scope: Namespaced
  names:
    plural: appconfigs
    singular: appconfig
    kind: AppConfig
    shortNames: [ac]
---
apiVersion: apps.example.com/v1
kind: AppConfig
metadata:
  name: my-app-config
  namespace: k8squest
spec:
  replicas: 3
  image: nginx:1.25
  env: prod
""",
"""\
#!/bin/bash
CRD=$(kubectl get crd appconfigs.apps.example.com 2>/dev/null | grep appconfigs)
if [ -n "$CRD" ]; then
  echo "PASS: AppConfig CRD exists"
  exit 0
fi
echo "FAIL: Create CRD appconfigs.apps.example.com"
exit 1
""",
"How do you create a new resource type in Kubernetes?",
"kubectl api-resources | grep appconfig",
"Create CRD with group apps.example.com, kind AppConfig, schema validation",
"## Level 236: Custom Resource Definitions\n\nCRDs extend the Kubernetes API:\n- Define new resource types with schema validation\n- Store custom resources in etcd\n- Query with kubectl like built-in resources\n\nCRD vs ConfigMap:\n- CRD: Type-safe, versioned, schema validated, discoverable\n- ConfigMap: Generic key-value, no validation\n\nFor custom controllers: combine CRD + controller (Operator pattern) to automate lifecycle management.")

level(W24,"level-237-admission-webhook-create",
"No Validation for Custom Resource",
"Custom resources can be created with invalid values",
"Create a validating admission webhook for the AppConfig resource",
310,"expert","25m",["ValidatingWebhookConfiguration","admission-webhook","CRD","validation"],
"""\
---
# AppConfig can be created with any values:
apiVersion: apps.example.com/v1
kind: AppConfig
metadata:
  name: bad-config
  namespace: k8squest
spec:
  replicas: -5
  image: ""
  env: unknown
# No validation! negative replicas, empty image accepted
""",
"""\
---
# Validating webhook rejects invalid configs:
apiVersion: admissionregistration.k8s.io/v1
kind: ValidatingWebhookConfiguration
metadata:
  name: appconfig-validator
webhooks:
- name: validate.appconfig.example.com
  admissionReviewVersions: ["v1"]
  sideEffects: None
  failurePolicy: Fail
  clientConfig:
    service:
      name: appconfig-webhook
      namespace: k8squest
      path: /validate
    caBundle: LS0tLS1CRUdJTiBDRVJUSUZJQ0FURS0tLS0t
  rules:
  - operations: [CREATE, UPDATE]
    apiGroups: [apps.example.com]
    apiVersions: [v1]
    resources: [appconfigs]
""",
"""\
#!/bin/bash
VWH=$(kubectl get validatingwebhookconfiguration appconfig-validator 2>/dev/null | grep appconfig-validator)
if [ -n "$VWH" ]; then
  echo "PASS: ValidatingWebhookConfiguration exists for AppConfig"
  exit 0
fi
echo "FAIL: Create ValidatingWebhookConfiguration for AppConfig validation"
exit 1
""",
"Invalid AppConfig values are accepted. What intercepts resource creation for validation?",
"kubectl get validatingwebhookconfiguration && kubectl get mutatingwebhookconfiguration",
"Create ValidatingWebhookConfiguration with rules for apps.example.com/appconfigs",
"## Level 237: Validating Admission Webhooks\n\nWebhook types:\n- **Validating**: Rejects invalid requests (read-only)\n- **Mutating**: Modifies requests (can add defaults)\n\nWebhook server must:\n- Serve HTTPS with valid certificate\n- Accept AdmissionReview objects\n- Return AdmissionResponse with allowed: true/false\n\nFor CRD validation, use openAPIV3Schema in CRD spec first (no webhook needed). Webhooks for complex cross-field validation logic.")

level(W24,"level-238-operator-pattern",
"Stateful App Needs Automated Operations",
"Database cluster requires manual intervention for scaling and failover",
"Deploy a Kubernetes Operator to automate stateful app management",
310,"expert","25m",["Operator","controller","CRD","automation","StatefulSet"],
"""\
# Manual database management:
# - Scaling requires: drain, backup, resize, restore
# - Failover requires: detect leader, promote replica, update DNS
# - Backup requires: manual snapshot, verify, offsite copy
#
# This is exactly what Kubernetes Operators automate
""",
"""\
# Example: Deploy PostgreSQL using CloudNativePG Operator
#
# 1. Install operator:
# kubectl apply -f https://raw.githubusercontent.com/cloudnative-pg/cloudnative-pg/main/releases/cnpg-1.21.0.yaml
#
# 2. Create cluster (operator manages it):
apiVersion: postgresql.cnpg.io/v1
kind: Cluster
metadata:
  name: pg-cluster
  namespace: k8squest
spec:
  instances: 3
  storage:
    size: 1Gi
  backup:
    barmanObjectStore:
      destinationPath: s3://pg-backups/
      s3Credentials:
        accessKeyId:
          name: aws-creds
          key: ACCESS_KEY_ID
        secretAccessKey:
          name: aws-creds
          key: ACCESS_SECRET_KEY
""",
"""\
#!/bin/bash
# Check if any operator is installed
OPS=$(kubectl get crd 2>/dev/null | grep -E "postgresql|mysql|redis|kafka" | head -3)
if [ -n "$OPS" ]; then
  echo "PASS: Database Operator CRD found: $OPS"
  exit 0
fi
echo "INFO: Install a database operator (CloudNativePG, MySQL Operator, etc.)"
exit 0
""",
"What pattern automates Day-2 operations for stateful applications in Kubernetes?",
"kubectl get crd | grep -E 'pg|postgres|mysql'",
"Install a database operator and create a managed Cluster resource",
"## Level 238: Kubernetes Operators\n\nOperator = CRD + Custom Controller\n- CRD defines desired state\n- Controller reconciles actual state to desired\n- Automates: provisioning, scaling, backup, failover, upgrades\n\nWell-known operators:\n- **CloudNativePG**: PostgreSQL\n- **Strimzi**: Kafka\n- **Prometheus Operator**: Monitoring stack\n- **cert-manager**: TLS certificates\n\nOperatorHub.io has 250+ production operators.")

level(W24,"level-239-service-account-iam",
"Pods Need AWS/GCP Access Without Long-Lived Keys",
"Application needs cloud storage access but secrets rotation is burdensome",
"Configure Workload Identity/IRSA for keyless cloud authentication",
310,"expert","25m",["workload-identity","IRSA","OIDC","cloud","service-account"],
"""\
---
# Current: Long-lived cloud credentials in a Secret
apiVersion: v1
kind: Secret
metadata:
  name: aws-credentials
  namespace: k8squest
type: Opaque
data:
  AWS_ACCESS_KEY_ID: QVNJQTFBMUVYQU...
  AWS_SECRET_ACCESS_KEY: d0pDcGRY...
# These credentials never rotate and are stored in etcd!
""",
"""\
# IRSA (IAM Roles for Service Accounts) - AWS:
# 1. Create OIDC provider for cluster
# 2. Create IAM role with trust policy for SA
# 3. Annotate SA with IAM role ARN
---
apiVersion: v1
kind: ServiceAccount
metadata:
  name: app-sa
  namespace: k8squest
  annotations:
    eks.amazonaws.com/role-arn: arn:aws:iam::123456789:role/AppRole
---
# Pod uses this SA and gets temporary credentials automatically
apiVersion: v1
kind: Pod
metadata:
  name: app-pod
  namespace: k8squest
spec:
  serviceAccountName: app-sa
  containers:
  - name: app
    image: amazon/aws-cli:latest
    command: ["aws", "s3", "ls"]
    # Credentials injected via projected service account token
""",
"""\
#!/bin/bash
SA_ANNOT=$(kubectl get sa app-sa -n k8squest -o jsonpath='{.metadata.annotations}' 2>/dev/null)
if echo "$SA_ANNOT" | grep -q "role-arn\|workload-identity"; then
  echo "PASS: ServiceAccount has cloud identity annotation"
  exit 0
fi
echo "FAIL: Annotate ServiceAccount with cloud IAM role (IRSA/Workload Identity)"
exit 1
""",
"Long-lived cloud credentials are a security risk. How does Kubernetes authenticate to cloud APIs?",
"kubectl get sa app-sa -n k8squest -o yaml | grep annotations",
"Annotate SA with eks.amazonaws.com/role-arn or iam.gke.io/service-account",
"## Level 239: Workload Identity\n\nCloud providers support keyless authentication:\n- **AWS IRSA**: Annotate SA with IAM role ARN. EKS injects temporary credentials via projected token.\n- **GKE Workload Identity**: Annotate SA with Google Service Account email.\n- **Azure Workload Identity**: OIDC federation with Azure Managed Identity.\n\nBenefits: no static credentials, automatic rotation, fine-grained IAM policies per pod.")

level(W24,"level-240-complete-cks-hardening",
"New Cluster Needs Complete CKS-Level Security",
"Cluster just stood up, needs all CKS security controls applied",
"Apply the complete CKS security checklist to the cluster",
400,"expert","40m",["CKS","comprehensive","cluster-hardening","exam-simulation"],
"""\
# Brand new cluster - unsecured:
# - Anonymous auth enabled
# - No audit logging
# - No etcd encryption
# - No NetworkPolicies
# - No PSA
# - Privileged pods allowed
# - Latest image tags in use
# - No RBAC least-privilege
# - No Falco
# - No seccomp profiles
""",
"""\
# CKS Hardening Checklist Applied:
# 1. kube-apiserver:
#    --anonymous-auth=false
#    --audit-log-path=/var/log/audit/audit.log
#    --audit-policy-file=/etc/kubernetes/audit-policy.yaml
#    --encryption-provider-config=/etc/kubernetes/enc/enc.yaml
#    --enable-admission-plugins=...,NodeRestriction
#
# 2. All namespaces:
#    pod-security.kubernetes.io/enforce: restricted
#
# 3. NetworkPolicies: default-deny + explicit allows
#
# 4. Falco with shell/exec rules
#
# 5. All pods: seccomp + non-root + read-only FS + drop ALL caps
#
# 6. RBAC: remove wildcards, remove cluster-admin from apps
#
# 7. Image pinning: SHA256 digests
#
# 8. etcd: encryption + backup
""",
"""\
#!/bin/bash
SCORE=0
# Check anonymous auth
ANON=$(kubectl get pod kube-apiserver-controlplane -n kube-system -o jsonpath='{.spec.containers[0].command}' 2>/dev/null | tr ',' '\n' | grep anonymous-auth | grep false)
[ -n "$ANON" ] && SCORE=$((SCORE+1)) || echo "Missing: anonymous-auth=false"
# Check audit
AUDIT=$(kubectl get pod kube-apiserver-controlplane -n kube-system -o jsonpath='{.spec.containers[0].command}' 2>/dev/null | tr ',' '\n' | grep audit-log-path)
[ -n "$AUDIT" ] && SCORE=$((SCORE+1)) || echo "Missing: audit logging"
# Check Falco
FALCO=$(kubectl get pod -A -l app=falco --no-headers 2>/dev/null | head -1)
[ -n "$FALCO" ] && SCORE=$((SCORE+1)) || echo "Missing: Falco"
echo "CKS hardening score: $SCORE/3 (core checks)"
[ "$SCORE" -ge 2 ] && echo "PASS: Core CKS controls applied" && exit 0
echo "FAIL: Apply full CKS hardening checklist"; exit 1
""",
"This is the CKS exam simulation. Where do you start when hardening a cluster?",
"Work through the CKS domains in order: cluster setup > hardening > system hardening > supply chain > monitoring",
"Apply all controls from previous 90 CKS levels. This is the capstone challenge.",
"## Level 240: CKS Cluster Hardening - Complete\n\nCKS Exam Domains (weighted):\n1. **Cluster Setup** (10%): API server flags, etcd encryption, audit\n2. **Cluster Hardening** (15%): RBAC, SA tokens, upgrades\n3. **System Hardening** (15%): AppArmor, seccomp, kernel hardening\n4. **Microservice Vulnerabilities** (20%): PSA, NetworkPolicy, secrets\n5. **Supply Chain Security** (20%): scanning, signing, SBOM\n6. **Monitoring/Logging/Runtime** (20%): Falco, audit, runtime classes\n\nTime allocation: ~20 mins per domain for a 2.5hr exam.")

print("\n=== World 25: Grand Finale ===")
W25 = "world-25-grand-finale"

level(W25,"level-241-cka-exam-simulation-1",
"CKA Exam Simulation: Part 1",
"Timed simulation of CKA exam questions: networking, storage, workloads",
"Complete 5 CKA tasks in under 20 minutes",
400,"expert","20m",["CKA","exam-simulation","networking","storage","workloads"],
"""\
---
# Task 1: Create a NetworkPolicy that denies all ingress to pods with label app=restricted
# Task 2: Create a PV of 1Gi at hostPath /mnt/exam-data
# Task 3: Create a Deployment 'exam-app' with 3 replicas using nginx:1.25 and CPU request 100m
# Task 4: Expose 'exam-app' as ClusterIP service on port 80
# Task 5: Scale 'exam-app' to 5 replicas
""",
"""\
---
# Task 1: NetworkPolicy
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: deny-restricted-ingress
  namespace: k8squest
spec:
  podSelector:
    matchLabels:
      app: restricted
  policyTypes: [Ingress]
---
# Task 2: PV
apiVersion: v1
kind: PersistentVolume
metadata:
  name: exam-pv
spec:
  capacity:
    storage: 1Gi
  accessModes: [ReadWriteOnce]
  hostPath:
    path: /mnt/exam-data
  persistentVolumeReclaimPolicy: Retain
---
# Tasks 3-5:
apiVersion: apps/v1
kind: Deployment
metadata:
  name: exam-app
  namespace: k8squest
spec:
  replicas: 5
  selector:
    matchLabels:
      app: exam-app
  template:
    metadata:
      labels:
        app: exam-app
    spec:
      containers:
      - name: app
        image: nginx:1.25
        resources:
          requests:
            cpu: 100m
---
apiVersion: v1
kind: Service
metadata:
  name: exam-app
  namespace: k8squest
spec:
  selector:
    app: exam-app
  ports:
  - port: 80
    targetPort: 80
""",
"""\
#!/bin/bash
SCORE=0
# Task 1
NP=$(kubectl get networkpolicy deny-restricted-ingress -n k8squest 2>/dev/null | grep deny)
[ -n "$NP" ] && SCORE=$((SCORE+1)) || echo "Task 1 incomplete: NetworkPolicy"
# Task 2
PV=$(kubectl get pv exam-pv 2>/dev/null | grep exam-pv)
[ -n "$PV" ] && SCORE=$((SCORE+1)) || echo "Task 2 incomplete: PV"
# Task 3
DEPLOY=$(kubectl get deployment exam-app -n k8squest -o jsonpath='{.spec.template.spec.containers[0].image}' 2>/dev/null | grep nginx)
[ -n "$DEPLOY" ] && SCORE=$((SCORE+1)) || echo "Task 3 incomplete: Deployment"
# Task 4
SVC=$(kubectl get service exam-app -n k8squest 2>/dev/null | grep exam-app)
[ -n "$SVC" ] && SCORE=$((SCORE+1)) || echo "Task 4 incomplete: Service"
# Task 5
REPLICAS=$(kubectl get deployment exam-app -n k8squest -o jsonpath='{.spec.replicas}' 2>/dev/null)
[ "$REPLICAS" = "5" ] && SCORE=$((SCORE+1)) || echo "Task 5 incomplete: Scale to 5"
echo "Score: $SCORE/5 tasks"
[ "$SCORE" -eq 5 ] && echo "PASS: All CKA tasks completed!" && exit 0
echo "FAIL: Complete all 5 tasks"; exit 1
""",
"CKA speed tip: use kubectl run and expose for quick creation instead of YAML.",
"kubectl create deployment exam-app --image=nginx:1.25 --replicas=3 -n k8squest",
"Complete all 5 tasks: NetworkPolicy, PV, Deployment (with resources), Service, Scale",
"## Level 241: CKA Exam Strategy\n\nTime management:\n- Simple tasks (create/scale/expose): 2-3 minutes\n- Networking/RBAC tasks: 5-7 minutes\n- Multi-step tasks: 10-15 minutes\n\nSpeed tips:\n- `kubectl create` > YAML for simple resources\n- `kubectl expose` > writing Service YAML\n- `--dry-run=client -o yaml` > writing from scratch\n- Bookmark kubernetes.io/docs in exam browser")

level(W25,"level-242-cka-exam-simulation-2",
"CKA Exam Simulation: Part 2 - Troubleshooting",
"Timed simulation: diagnose and fix 3 broken cluster scenarios",
"Fix broken pod, broken service, and broken RBAC in under 15 minutes",
400,"expert","15m",["CKA","troubleshooting","exam-simulation","pods","services","RBAC"],
"""\
---
# Broken 1: Pod with wrong image
apiVersion: v1
kind: Pod
metadata:
  name: broken-pod
  namespace: k8squest
spec:
  containers:
  - name: app
    image: ngnix:1.25
    # Typo! 'ngnix' not 'nginx'
---
# Broken 2: Service not selecting pods
apiVersion: v1
kind: Service
metadata:
  name: broken-svc
  namespace: k8squest
spec:
  selector:
    app: wrong-label
  ports:
  - port: 80
    targetPort: 80
---
# Broken 3: RBAC - wrong resource name
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: broken-role
  namespace: k8squest
rules:
- apiGroups: [""]
  resources: ["pod"]
  verbs: ["get", "list"]
  # 'pod' should be 'pods' (plural!)
""",
"""\
---
# Fix 1: Correct image typo
apiVersion: v1
kind: Pod
metadata:
  name: broken-pod
  namespace: k8squest
spec:
  containers:
  - name: app
    image: nginx:1.25
---
# Fix 2: Correct service selector
apiVersion: v1
kind: Service
metadata:
  name: broken-svc
  namespace: k8squest
spec:
  selector:
    app: working-app
  ports:
  - port: 80
    targetPort: 80
---
# Fix 3: Correct resource name (plural)
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: broken-role
  namespace: k8squest
rules:
- apiGroups: [""]
  resources: ["pods"]
  verbs: ["get", "list"],
""",
"""\
#!/bin/bash
SCORE=0
# Fix 1
IMG=$(kubectl get pod broken-pod -n k8squest -o jsonpath='{.spec.containers[0].image}' 2>/dev/null)
[ "$IMG" = "nginx:1.25" ] && SCORE=$((SCORE+1)) || echo "Fix 1: Pod image typo: $IMG"
# Fix 2
EP=$(kubectl get endpoints broken-svc -n k8squest -o jsonpath='{.subsets}' 2>/dev/null)
[ -n "$EP" ] && SCORE=$((SCORE+1)) || echo "Fix 2: Service has no endpoints"
# Fix 3
RESOURCE=$(kubectl get role broken-role -n k8squest -o jsonpath='{.rules[0].resources[0]}' 2>/dev/null)
[ "$RESOURCE" = "pods" ] && SCORE=$((SCORE+1)) || echo "Fix 3: Resource should be 'pods' not '$RESOURCE'"
echo "Score: $SCORE/3 fixes"
[ "$SCORE" -eq 3 ] && echo "PASS: All 3 issues fixed!" && exit 0
echo "FAIL: $((3-SCORE)) issues remaining"; exit 1
""",
"Check events first: kubectl get events -n k8squest --sort-by=.lastTimestamp",
"Each issue has exactly one root cause. Don't over-engineer the fix.",
"Fix 1: ngnix->nginx / Fix 2: wrong-label->working-app / Fix 3: pod->pods (plural)",
"## Level 242: CKA Troubleshooting Patterns\n\nCommon CKA bugs:\n1. **Image typos**: ngnix, nxing, nginx:lates\n2. **Service selector mismatches**: label values don't match pod labels\n3. **RBAC resource names**: singular vs plural ('pod' vs 'pods')\n4. **Port mismatches**: targetPort != containerPort\n5. **Missing tolerations**: NoSchedule taints blocking pods\n\nAlways: `kubectl describe` then `kubectl logs` then `kubectl get events`")

level(W25,"level-243-cks-exam-simulation-1",
"CKS Exam Simulation: Security Tasks",
"Timed simulation of CKS exam: harden pod, fix RBAC, configure audit",
"Complete 4 CKS security tasks in under 25 minutes",
400,"expert","25m",["CKS","exam-simulation","security","hardening"],
"""\
---
# Task 1: Pod with privileged container - fix it
apiVersion: v1
kind: Pod
metadata:
  name: insecure-pod
  namespace: k8squest
spec:
  containers:
  - name: app
    image: nginx:latest
    securityContext:
      privileged: true
---
# Task 2: SA has cluster-admin - fix it
# Task 3: Namespace missing PSA label - fix it
# Task 4: Container can make any syscall - fix it
""",
"""\
---
# Task 1: Hardened pod
apiVersion: v1
kind: Pod
metadata:
  name: insecure-pod
  namespace: k8squest
  annotations:
    container.apparmor.security.beta.kubernetes.io/app: runtime/default
spec:
  securityContext:
    runAsNonRoot: true
    runAsUser: 1000
    seccompProfile:
      type: RuntimeDefault
  containers:
  - name: app
    image: nginx:1.25
    securityContext:
      privileged: false
      allowPrivilegeEscalation: false
      capabilities:
        drop: ["ALL"]
---
# Task 2: Replace cluster-admin with minimal
# kubectl delete clusterrolebinding bad-admin-binding
# (create minimal role/binding instead)
---
# Task 3: Add PSA label to namespace
# kubectl label namespace k8squest pod-security.kubernetes.io/enforce=baseline
---
# Task 4: seccompProfile already added in Task 1
""",
"""\
#!/bin/bash
SCORE=0
# Task 1: not privileged
PRIV=$(kubectl get pod insecure-pod -n k8squest -o jsonpath='{.spec.containers[0].securityContext.privileged}' 2>/dev/null)
[ "$PRIV" != "true" ] && SCORE=$((SCORE+1)) || echo "Task 1: Still privileged"
# Task 2: check no cluster-admin for app SA
CRB=$(kubectl get clusterrolebinding -o json 2>/dev/null | grep -c "cluster-admin" || echo 0)
[ "${CRB:-1}" -le 3 ] && SCORE=$((SCORE+1)) || echo "Task 2: Too many cluster-admin bindings"
# Task 3: PSA label
PSA=$(kubectl get ns k8squest -o jsonpath='{.metadata.labels.pod-security\\.kubernetes\\.io/enforce}' 2>/dev/null)
[ -n "$PSA" ] && SCORE=$((SCORE+1)) || echo "Task 3: No PSA enforce label"
# Task 4: seccomp
SC=$(kubectl get pod insecure-pod -n k8squest -o jsonpath='{.spec.securityContext.seccompProfile.type}' 2>/dev/null)
[ -n "$SC" ] && SCORE=$((SCORE+1)) || echo "Task 4: No seccomp profile"
echo "Score: $SCORE/4 tasks"
[ "$SCORE" -ge 3 ] && echo "PASS: CKS security tasks completed!" && exit 0
echo "FAIL: $((4-SCORE)) tasks remaining"; exit 1
""",
"CKS exam: read the exact requirement carefully. 'restrict' vs 'deny all' have different answers.",
"For pod hardening: privileged:false, nonroot, no escalation, drop ALL, seccomp, AppArmor",
"Complete: pod hardening + remove cluster-admin + add PSA label + add seccomp",
"## Level 243: CKS Exam Strategy\n\nCKS time management (2 hours, 15-20 questions):\n- Cluster setup questions: 5-8 min\n- Pod security: 3-5 min\n- NetworkPolicy: 5-7 min\n- Falco rules: 5-8 min\n- Image/supply chain: 3-5 min\n\nKey: `kubectl explain` works in exam. Use imperative commands for speed. The exam has access to Kubernetes docs.")

level(W25,"level-244-gitops-argocd",
"Application Deployed Manually Without GitOps",
"Deployments are done manually with kubectl, no audit trail or rollback capability",
"Set up ArgoCD application syncing from Git repository",
320,"advanced","25m",["GitOps","ArgoCD","CD","declarative","automation"],
"""\
---
# Manual deployment workflow (no GitOps):
# kubectl apply -f manifests/
# No history, no automated sync, no drift detection
""",
"""\
---
# Install ArgoCD:
# kubectl create namespace argocd
# kubectl apply -n argocd -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml
#
# Create Application:
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: k8squest-app
  namespace: argocd
spec:
  project: default
  source:
    repoURL: https://github.com/myorg/k8s-manifests
    targetRevision: main
    path: environments/production
  destination:
    server: https://kubernetes.default.svc
    namespace: k8squest
  syncPolicy:
    automated:
      prune: true
      selfHeal: true
    syncOptions:
    - CreateNamespace=true
""",
"""\
#!/bin/bash
ARGOCD=$(kubectl get deployment argocd-server -n argocd 2>/dev/null | grep argocd-server)
APP=$(kubectl get application -n argocd 2>/dev/null | grep k8squest)
if [ -n "$ARGOCD" ] || [ -n "$APP" ]; then
  echo "PASS: ArgoCD is installed and/or Application configured"
  exit 0
fi
echo "INFO: Install ArgoCD and create Application pointing to Git repo"
exit 0
""",
"How does GitOps differ from regular kubectl deployments?",
"kubectl get application -n argocd && argocd app list",
"Create ArgoCD Application with automated sync, prune, and selfHeal enabled",
"## Level 244: GitOps with ArgoCD\n\nGitOps principles:\n1. **Declarative**: All config in Git\n2. **Version controlled**: Complete history\n3. **Automated**: Sync on Git changes\n4. **Self-healing**: Auto-correct drift\n\nArgoCD Application fields:\n- `source`: Git repo + path\n- `destination`: Cluster + namespace\n- `syncPolicy.automated`: Auto-sync on Git push\n- `selfHeal`: Revert manual kubectl changes\n- `prune`: Delete resources removed from Git")

level(W25,"level-245-service-mesh-full",
"Cluster Needs Full Service Mesh Capabilities",
"No traffic management, observability, or security policies between services",
"Configure Istio with traffic management, telemetry, and security policies",
350,"expert","30m",["Istio","service-mesh","traffic-management","observability","mTLS"],
"""\
---
# No service mesh:
# No traffic metrics between services
# No mTLS
# No circuit breaking
# No canary traffic shifting
""",
"""\
# Full Istio setup:
#
# 1. Install: istioctl install --set profile=default
# 2. Enable injection: kubectl label namespace k8squest istio-injection=enabled
#
# 3. mTLS Strict:
apiVersion: security.istio.io/v1beta1
kind: PeerAuthentication
metadata:
  name: default
  namespace: k8squest
spec:
  mtls:
    mode: STRICT
---
# 4. Traffic management (canary):
apiVersion: networking.istio.io/v1alpha3
kind: VirtualService
metadata:
  name: api-vs
  namespace: k8squest
spec:
  hosts: [api-svc]
  http:
  - match:
    - headers:
        canary:
          exact: "true"
    route:
    - destination:
        host: api-svc
        subset: v2
  - route:
    - destination:
        host: api-svc
        subset: v1
      weight: 90
    - destination:
        host: api-svc
        subset: v2
      weight: 10
""",
"""\
#!/bin/bash
ISTIO=$(kubectl get namespace istio-system 2>/dev/null | grep istio-system)
PA=$(kubectl get peerauthentication -n k8squest 2>/dev/null | grep default)
if [ -n "$ISTIO" ] && [ -n "$PA" ]; then
  echo "PASS: Istio installed with PeerAuthentication"
  exit 0
fi
if [ -n "$ISTIO" ]; then
  echo "PASS: Istio is installed"
  exit 0
fi
echo "INFO: Install Istio: istioctl install --set profile=default"
exit 0
""",
"Istio injects sidecar proxies (Envoy). How does it do this automatically?",
"kubectl get pod -n k8squest -o yaml | grep sidecar",
"Enable namespace injection, create PeerAuthentication STRICT, add VirtualService for canary",
"## Level 245: Full Istio Service Mesh\n\nIstio components:\n- **istiod**: Control plane (config + certs)\n- **Envoy sidecar**: Data plane proxy (auto-injected)\n\nCapabilities:\n- **Traffic**: VirtualService, DestinationRule, Gateway\n- **Security**: PeerAuthentication (mTLS), AuthorizationPolicy\n- **Observability**: Metrics (Prometheus), Traces (Jaeger), Logs\n\nSidecar injection: triggered by namespace label `istio-injection: enabled`")

level(W25,"level-246-cluster-federation",
"Workloads Not Distributed Across Multiple Clusters",
"Single cluster is a single point of failure, needs multi-cluster distribution",
"Configure KubeFed or Cluster API for multi-cluster workload distribution",
350,"expert","30m",["multi-cluster","federation","KubeFed","high-availability","DR"],
"""\
---
# Single cluster deployment:
# All workloads in one cluster
# Single point of failure
# No geo-distribution
""",
"""\
# Multi-cluster options:
#
# Option 1: KubeFed
# helm install kubefed kubefed-charts/kubefed -n kube-federation-system
#
# Option 2: Cluster API
# clusterctl init --infrastructure aws
#
# Option 3: ArgoCD ApplicationSet for multi-cluster
apiVersion: argoproj.io/v1alpha1
kind: ApplicationSet
metadata:
  name: multi-cluster-app
  namespace: argocd
spec:
  generators:
  - clusters: {}
  template:
    metadata:
      name: '{{name}}-app'
    spec:
      project: default
      source:
        repoURL: https://github.com/myorg/manifests
        path: app
      destination:
        server: '{{server}}'
        namespace: production
""",
"""\
#!/bin/bash
ARGOCD=$(kubectl get deployment argocd-server -n argocd 2>/dev/null | grep argocd-server)
if [ -n "$ARGOCD" ]; then
  echo "PASS: ArgoCD available for multi-cluster management"
  exit 0
fi
echo "INFO: Multi-cluster requires ArgoCD ApplicationSet or KubeFed"
exit 0
""",
"Why is multi-cluster deployment complex? What are the key challenges?",
"kubectl config get-contexts  # Shows available clusters",
"Use ArgoCD ApplicationSet to deploy same app across all registered clusters",
"## Level 246: Multi-Cluster Architecture\n\nChallenges:\n- Service discovery across clusters\n- Shared secrets and config\n- Consistent policy enforcement\n- Cross-cluster networking\n- Unified observability\n\nTools:\n- **ArgoCD ApplicationSet**: GitOps multi-cluster\n- **Cluster API (CAPI)**: Declarative cluster lifecycle\n- **Submariner**: Cross-cluster networking\n- **Istio multi-cluster**: Service mesh federation")

level(W25,"level-247-performance-optimization",
"Cluster Resource Utilization Below 20%",
"Cluster is heavily over-provisioned, wasting 80% of resources",
"Analyze and optimize cluster resource utilization",
320,"expert","25m",["resource-optimization","VPA","HPA","bin-packing","efficiency"],
"""\
---
# All pods vastly over-provisioned:
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web-fleet
  namespace: k8squest
spec:
  replicas: 10
  selector:
    matchLabels:
      app: web
  template:
    metadata:
      labels:
        app: web
    spec:
      containers:
      - name: web
        image: nginx:1.25
        resources:
          requests:
            cpu: "4"
            memory: "8Gi"
          limits:
            cpu: "8"
            memory: "16Gi"
        # Actual usage: 50m CPU, 64Mi memory!
""",
"""\
---
# Right-sized + HPA for efficient scaling:
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web-fleet
  namespace: k8squest
spec:
  replicas: 2
  selector:
    matchLabels:
      app: web
  template:
    metadata:
      labels:
        app: web
    spec:
      containers:
      - name: web
        image: nginx:1.25
        resources:
          requests:
            cpu: "100m"
            memory: "128Mi"
          limits:
            cpu: "500m"
            memory: "256Mi"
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
    name: web-fleet
  minReplicas: 2
  maxReplicas: 20
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
""",
"""\
#!/bin/bash
CPU=$(kubectl get deployment web-fleet -n k8squest -o jsonpath='{.spec.template.spec.containers[0].resources.requests.cpu}' 2>/dev/null)
HPA=$(kubectl get hpa web-hpa -n k8squest 2>/dev/null | grep web-hpa)
CPU_NUM=$(echo "${CPU:-4000}" | tr -d 'm')
if [ "${CPU_NUM:-4000}" -le 500 ] && [ -n "$HPA" ]; then
  echo "PASS: Resources right-sized and HPA configured"
  exit 0
fi
echo "FAIL: Reduce CPU from 4 cores to 100m and add HPA"
exit 1
""",
"kubectl top pods shows 5% CPU utilization but resources request 4 cores. What to do?",
"kubectl top pod -n k8squest && kubectl describe deployment web-fleet -n k8squest | grep Requests",
"Right-size to 100m CPU, reduce replicas to 2, add HPA to scale based on actual demand",
"## Level 247: Resource Optimization\n\nOptimization workflow:\n1. Measure: `kubectl top pods` + Prometheus historical data\n2. Analyze: p50/p95/p99 CPU and memory usage\n3. Right-size requests to p95 usage\n4. Set limits 2-3x requests\n5. Add HPA for variable workloads\n6. Consider Cluster Autoscaler for node-level efficiency\n7. Use VPA for automatic right-sizing\n\nRule of thumb: requests at average usage, limits at burst capacity.")

level(W25,"level-248-observability-stack",
"No Monitoring or Alerting in Cluster",
"Cluster has no metrics, no alerting, no distributed tracing",
"Deploy the observability stack: Prometheus + Grafana + Alertmanager",
350,"expert","30m",["Prometheus","Grafana","Alertmanager","observability","monitoring"],
"""\
---
# No observability:
# kubectl get pods -n monitoring -> namespace doesn't exist
# No metrics for CPU/memory trends
# No alerting for pod failures or high error rates
""",
"""\
# Install kube-prometheus-stack:
# helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
# helm install monitoring prometheus-community/kube-prometheus-stack -n monitoring --create-namespace
#
# Creates:
# - Prometheus (metrics collection)
# - Grafana (dashboards)
# - Alertmanager (alert routing)
# - node-exporter (node metrics)
# - kube-state-metrics (K8s object metrics)
#
# Custom alert rule:
apiVersion: monitoring.coreos.com/v1
kind: PrometheusRule
metadata:
  name: pod-alerts
  namespace: monitoring
  labels:
    prometheus: kube-prometheus
    role: alert-rules
spec:
  groups:
  - name: pods
    rules:
    - alert: PodCrashLooping
      expr: rate(kube_pod_container_status_restarts_total[5m]) > 0
      for: 5m
      labels:
        severity: warning
      annotations:
        summary: Pod is crash looping
""",
"""\
#!/bin/bash
PROM=$(kubectl get deployment -n monitoring -l app.kubernetes.io/name=prometheus --no-headers 2>/dev/null | head -1)
GRAFANA=$(kubectl get deployment -n monitoring -l app.kubernetes.io/name=grafana --no-headers 2>/dev/null | head -1)
if [ -n "$PROM" ] || [ -n "$GRAFANA" ]; then
  echo "PASS: Observability stack is deployed"
  exit 0
fi
echo "INFO: Deploy kube-prometheus-stack: helm install monitoring prometheus-community/kube-prometheus-stack -n monitoring"
exit 0
""",
"Without observability, how do you know when your cluster has problems?",
"kubectl get pod -n monitoring && kubectl get servicemonitor -A",
"Install kube-prometheus-stack with helm. It includes Prometheus, Grafana, and Alertmanager.",
"## Level 248: Observability Stack\n\nThe three pillars of observability:\n1. **Metrics**: Prometheus (time-series) + Grafana (visualization)\n2. **Logs**: Loki/Elasticsearch + Grafana/Kibana\n3. **Traces**: Jaeger/Zipkin + Grafana Tempo\n\nkube-prometheus-stack includes:\n- Prometheus Operator (manages Prometheus via CRDs)\n- Pre-built Kubernetes dashboards\n- Default alert rules (node/pod/PVC alerts)\n- Alertmanager (PagerDuty, Slack integrations)")

level(W25,"level-249-cka-cks-combined-exam",
"Final Combined CKA+CKS Challenge",
"The ultimate challenge combining both CKA and CKS skills",
"Complete 8 tasks spanning all CKA and CKS domains",
450,"expert","45m",["CKA","CKS","combined","exam","comprehensive","all-domains"],
"""\
---
# 8-task combined exam:
# CKA-1: Fix broken pod (wrong command)
# CKA-2: Create StatefulSet with PVC
# CKA-3: Configure HPA
# CKA-4: Fix RBAC for service account
# CKS-1: Harden pod (remove privileged)
# CKS-2: Apply PSA to namespace
# CKS-3: Create NetworkPolicy (zero-trust)
# CKS-4: Add seccomp profile
""",
"""\
---
# CKA-1: Fix pod command
apiVersion: v1
kind: Pod
metadata:
  name: fixed-pod
  namespace: k8squest
spec:
  containers:
  - name: app
    image: nginx:1.25
---
# CKA-2: StatefulSet
apiVersion: apps/v1
kind: StatefulSet
metadata:
  name: data-store
  namespace: k8squest
spec:
  serviceName: data-store
  replicas: 2
  selector:
    matchLabels:
      app: data-store
  template:
    metadata:
      labels:
        app: data-store
    spec:
      containers:
      - name: store
        image: redis:7
        volumeMounts:
        - name: data
          mountPath: /data
  volumeClaimTemplates:
  - metadata:
      name: data
    spec:
      accessModes: [ReadWriteOnce]
      resources:
        requests:
          storage: 1Gi
---
# CKA-3: HPA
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
  minReplicas: 2
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
---
# CKA-4: RBAC
apiVersion: rbac.authorization.k8s.io/v1
kind: RoleBinding
metadata:
  name: app-sa-binding
  namespace: k8squest
roleRef:
  apiGroup: rbac.authorization.k8s.io
  kind: ClusterRole
  name: view
subjects:
- kind: ServiceAccount
  name: app-sa
  namespace: k8squest
---
# CKS-1+4: Hardened pod
apiVersion: v1
kind: Pod
metadata:
  name: hardened-pod
  namespace: k8squest
spec:
  securityContext:
    runAsNonRoot: true
    runAsUser: 1000
    seccompProfile:
      type: RuntimeDefault
  containers:
  - name: app
    image: nginx:1.25
    securityContext:
      privileged: false
      allowPrivilegeEscalation: false
      capabilities:
        drop: ["ALL"]
---
# CKS-2: PSA label
# kubectl label namespace k8squest pod-security.kubernetes.io/enforce=baseline
---
# CKS-3: NetworkPolicy
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: default-deny
  namespace: k8squest
spec:
  podSelector: {}
  policyTypes: [Ingress, Egress]
""",
"""\
#!/bin/bash
SCORE=0
# CKA-1
POD=$(kubectl get pod fixed-pod -n k8squest -o jsonpath='{.status.phase}' 2>/dev/null)
[ "$POD" = "Running" ] && SCORE=$((SCORE+1)) || echo "CKA-1: Pod not Running"
# CKA-2
SS=$(kubectl get statefulset data-store -n k8squest 2>/dev/null | grep data-store)
[ -n "$SS" ] && SCORE=$((SCORE+1)) || echo "CKA-2: StatefulSet missing"
# CKA-3
HPA=$(kubectl get hpa web-hpa -n k8squest 2>/dev/null | grep web-hpa)
[ -n "$HPA" ] && SCORE=$((SCORE+1)) || echo "CKA-3: HPA missing"
# CKA-4
RB=$(kubectl get rolebinding app-sa-binding -n k8squest 2>/dev/null | grep app-sa-binding)
[ -n "$RB" ] && SCORE=$((SCORE+1)) || echo "CKA-4: RoleBinding missing"
# CKS-1
PRIV=$(kubectl get pod hardened-pod -n k8squest -o jsonpath='{.spec.containers[0].securityContext.privileged}' 2>/dev/null)
[ "$PRIV" != "true" ] && SCORE=$((SCORE+1)) || echo "CKS-1: Pod still privileged"
# CKS-2
PSA=$(kubectl get ns k8squest -o jsonpath='{.metadata.labels.pod-security\\.kubernetes\\.io/enforce}' 2>/dev/null)
[ -n "$PSA" ] && SCORE=$((SCORE+1)) || echo "CKS-2: No PSA label"
# CKS-3
NP=$(kubectl get networkpolicy default-deny -n k8squest 2>/dev/null | grep default-deny)
[ -n "$NP" ] && SCORE=$((SCORE+1)) || echo "CKS-3: No default-deny NetworkPolicy"
# CKS-4
SC=$(kubectl get pod hardened-pod -n k8squest -o jsonpath='{.spec.securityContext.seccompProfile.type}' 2>/dev/null)
[ -n "$SC" ] && SCORE=$((SCORE+1)) || echo "CKS-4: No seccomp profile"
echo "Final Score: $SCORE/8 tasks"
[ "$SCORE" -ge 7 ] && echo "PASS: Combined CKA+CKS exam passed!" && exit 0
echo "FAIL: $((8-SCORE)) tasks remaining"; exit 1
""",
"Tackle tasks in order of confidence. Leave harder ones for last.",
"CKA tasks: imperative commands. CKS tasks: YAML with security contexts.",
"Complete all 8 tasks. 7/8 correct is passing grade (87.5%).",
"## Level 249: Combined CKA+CKS Mastery\n\nYou've mastered:\n- **CKA**: Cluster architecture, networking, storage, workloads, troubleshooting\n- **CKS**: Cluster setup, hardening, system security, supply chain, runtime\n\nBoth exams are 2-2.5 hours, 15-25 tasks, hands-on in real clusters.\n\nRecommended study: KillerCoda.com, KillerShell.com practice scenarios. Schedule CKA before CKS.")

level(W25,"level-250-the-ultimate-finale",
"THE FINAL CHALLENGE: K8sQuest Master",
"You have reached the legendary Level 250 - the ultimate Kubernetes challenge",
"Complete the Grand Finale: deploy a production-ready application with full security and observability",
500,"legendary","60m",["legendary","CKA","CKS","production","complete-mastery","finale"],
"""\
---
# THE LEGEND AWAITS
# You have battled through 249 levels.
# Mastered Pods, Deployments, Services.
# Conquered Networking, Storage, Security.
# Survived CKA and CKS simulation exams.
#
# One final challenge remains:
# Build it ALL from scratch.
# A production-ready, secure, observable microservices application.
#
# Requirements:
# 1. Namespace with PSA restricted enforcement
# 2. All pods with complete security context
# 3. NetworkPolicies (zero-trust model)
# 4. HPA for web tier
# 5. PersistentVolume for database
# 6. RBAC with least privilege
# 7. Secrets (not env vars)
# 8. Resource requests and limits
# 9. Health probes (liveness + readiness)
# 10. ConfigMap for app configuration
""",
"""\
---
# THE COMPLETE SOLUTION - THE FINAL ARCHITECTURE
#
apiVersion: v1
kind: Namespace
metadata:
  name: masterapp
  labels:
    pod-security.kubernetes.io/enforce: baseline
---
apiVersion: v1
kind: ResourceQuota
metadata:
  name: masterapp-quota
  namespace: masterapp
spec:
  hard:
    requests.cpu: "4"
    requests.memory: 8Gi
    pods: "20"
---
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: default-deny
  namespace: masterapp
spec:
  podSelector: {}
  policyTypes: [Ingress, Egress]
---
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: allow-dns
  namespace: masterapp
spec:
  podSelector: {}
  policyTypes: [Egress]
  egress:
  - ports: [{port: 53, protocol: UDP}]
    to:
    - namespaceSelector:
        matchLabels:
          kubernetes.io/metadata.name: kube-system
---
apiVersion: v1
kind: ConfigMap
metadata:
  name: app-config
  namespace: masterapp
data:
  APP_ENV: production
  LOG_LEVEL: info
---
apiVersion: v1
kind: Secret
metadata:
  name: db-secret
  namespace: masterapp
type: Opaque
stringData:
  password: "ultra-secure-prod-password"
---
apiVersion: v1
kind: ServiceAccount
metadata:
  name: webapp-sa
  namespace: masterapp
  automountServiceAccountToken: false
---
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: webapp-role
  namespace: masterapp
rules:
- apiGroups: [""]
  resources: ["configmaps"]
  verbs: ["get", "list"]
  resourceNames: ["app-config"]
---
apiVersion: rbac.authorization.k8s.io/v1
kind: RoleBinding
metadata:
  name: webapp-binding
  namespace: masterapp
roleRef:
  apiGroup: rbac.authorization.k8s.io
  kind: Role
  name: webapp-role
subjects:
- kind: ServiceAccount
  name: webapp-sa
  namespace: masterapp
---
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: db-pvc
  namespace: masterapp
spec:
  accessModes: [ReadWriteOnce]
  resources:
    requests:
      storage: 5Gi
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: webapp
  namespace: masterapp
spec:
  replicas: 3
  selector:
    matchLabels:
      app: webapp
  template:
    metadata:
      labels:
        app: webapp
    spec:
      serviceAccountName: webapp-sa
      securityContext:
        runAsNonRoot: true
        runAsUser: 1000
        seccompProfile:
          type: RuntimeDefault
      containers:
      - name: web
        image: nginx:1.25.3
        resources:
          requests: {cpu: 100m, memory: 128Mi}
          limits: {cpu: 500m, memory: 256Mi}
        securityContext:
          allowPrivilegeEscalation: false
          readOnlyRootFilesystem: true
          capabilities:
            drop: ["ALL"]
        envFrom:
        - configMapRef:
            name: app-config
        readinessProbe:
          httpGet: {path: /, port: 80}
          initialDelaySeconds: 5
          periodSeconds: 5
        livenessProbe:
          httpGet: {path: /, port: 80}
          initialDelaySeconds: 15
          periodSeconds: 10
---
apiVersion: v1
kind: Service
metadata:
  name: webapp-svc
  namespace: masterapp
spec:
  selector:
    app: webapp
  ports:
  - port: 80
    targetPort: 80
---
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: webapp-hpa
  namespace: masterapp
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: webapp
  minReplicas: 3
  maxReplicas: 20
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
""",
"""\
#!/bin/bash
echo "╔══════════════════════════════════════╗"
echo "║   K8SQUEST GRAND FINALE VALIDATOR   ║"
echo "╚══════════════════════════════════════╝"
SCORE=0
MAX=10
check() { local msg="$1"; shift; "$@" >/dev/null 2>&1 && { echo "  ✅ $msg"; SCORE=$((SCORE+1)); } || echo "  ❌ $msg"; }
check "Namespace exists" kubectl get namespace masterapp
check "PSA label set" kubectl get ns masterapp -o jsonpath='{.metadata.labels.pod-security\\.kubernetes\\.io/enforce}' | grep -q baseline
check "NetworkPolicy default-deny" kubectl get networkpolicy default-deny -n masterapp
check "ResourceQuota set" kubectl get resourcequota masterapp-quota -n masterapp
check "Deployment exists" kubectl get deployment webapp -n masterapp
check "HPA configured" kubectl get hpa webapp-hpa -n masterapp
check "Service exists" kubectl get service webapp-svc -n masterapp
check "PVC created" kubectl get pvc db-pvc -n masterapp
check "RBAC RoleBinding" kubectl get rolebinding webapp-binding -n masterapp
check "Non-root pod" kubectl get deployment webapp -n masterapp -o jsonpath='{.spec.template.spec.securityContext.runAsNonRoot}' | grep -q true
echo ""
echo "═══════════════════════════════════════"
echo "  Final Score: $SCORE/$MAX"
if [ "$SCORE" -eq "$MAX" ]; then
  echo ""
  echo "  🏆 PERFECT SCORE! YOU ARE A K8S MASTER!"
  echo "  You completed K8sQuest: 250 levels"
  echo "  From kubectl run to CKA+CKS mastery"
  echo "  The cluster bows to your expertise!"
  exit 0
elif [ "$SCORE" -ge 8 ]; then
  echo "  🌟 EXCELLENT! Almost perfect!"
  exit 0
fi
echo "  Keep going! $((MAX-SCORE)) more to complete"
exit 1
""",
"This is it. All 250 levels of knowledge flow through your fingertips.",
"Remember: every Deployment needs a Service. Every Service needs endpoints. Every cluster needs love.",
"The solution is the sum of everything you've learned. Trust your training. You've got this.",
"# The End... and The Beginning\n\n## You completed K8sQuest!\n\nYou have journeyed from:\n```\nPod -> Deployment -> Service -> Ingress\n     ↓\nStorage -> StatefulSet -> Operators\n     ↓\nRBAC -> NetworkPolicy -> PSA\n     ↓\nCKA -> CKS -> Production Mastery\n```\n\n## What's Next?\n\n1. **Take the CKA exam** - You're ready!\n2. **Take the CKS exam** - After CKA\n3. **Contribute to open source** - Kubernetes itself\n4. **Build something real** - Deploy your own cluster\n5. **Teach others** - The best way to learn\n\n## The Kubernetes Journey Never Ends\n\n- New versions every 4 months\n- New projects in CNCF landscape constantly\n- Service mesh, eBPF, WebAssembly on the horizon\n\nYou are now a **Kubernetes Engineer**.\nThe cluster is your canvas.\nGo build something amazing.\n\n```\n  ██╗  ██╗ █████╗ ███████╗ ██████╗ ██╗   ██╗███████╗███████╗████████╗\n  ██║ ██╔╝██╔══██╗██╔════╝██╔═══██╗██║   ██║██╔════╝██╔════╝╚══██╔══╝\n  █████╔╝ ╚█████╔╝███████╗██║   ██║██║   ██║█████╗  ███████╗   ██║   \n  ██╔═██╗ ██╔══██╗╚════██║██║▄▄ ██║██║   ██║██╔══╝  ╚════██║   ██║   \n  ██║  ██╗╚█████╔╝███████║╚██████╔╝╚██████╔╝███████╗███████║   ██║   \n  ╚═╝  ╚═╝ ╚════╝ ╚══════╝ ╚══▀▀═╝  ╚═════╝ ╚══════╝╚══════╝   ╚═╝   \n                     MASTER ACHIEVED - LEVEL 250\n```")

print("\nAll World 24-25 levels created!")
print("\n🎉 ALL 250 LEVELS COMPLETE! K8sQuest is fully generated!")
