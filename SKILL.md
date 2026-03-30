# K8sQuest Skills Reference

What you will be able to do after completing each section of K8sQuest.

---

## Foundation (Levels 1–50)

### World 1 — Core Kubernetes Basics (Levels 1–10)

After completing World 1 you can:

- Read a pod's status and understand what CrashLoopBackOff, Pending, and ImagePullBackOff mean
- Use `kubectl describe pod` to find the root cause of a failure
- Fix a pod that exits immediately due to a wrong command
- Connect a Service to a pod by understanding label selectors
- Debug mismatched `port` vs `targetPort` in a Service definition
- Work with multi-container pods and identify which container is crashing
- Read pod logs including previous crash logs with `--previous`
- Understand how namespaces isolate resources and fix cross-namespace mistakes
- Use init containers correctly and diagnose when they block the main container

**kubectl commands mastered:**
`describe`, `logs`, `logs --previous`, `get pods -n`, `exec`, `get events`

---

### World 2 — Deployments & Scaling (Levels 11–20)

After completing World 2 you can:

- Perform and monitor rolling updates with `kubectl rollout status`
- Roll back a deployment to a previous revision with `kubectl rollout undo`
- Configure a HorizontalPodAutoscaler and understand why it shows `<unknown>`
- Write correct liveness and readiness probes and explain the difference
- Configure a PodDisruptionBudget and understand when it blocks operations
- Set up pod anti-affinity so replicas spread across nodes
- Use `topologySpreadConstraints` for even pod distribution
- Manage resource requests and limits and predict scheduling behavior
- Understand deployment strategies: RollingUpdate vs Recreate

**kubectl commands mastered:**
`rollout status`, `rollout history`, `rollout undo`, `scale`, `autoscale`

---

### World 3 — Networking & Services (Levels 21–30)

After completing World 3 you can:

- Explain the difference between ClusterIP, NodePort, and LoadBalancer services
- Diagnose why `kubectl get endpoints` is empty and fix the selector
- Debug DNS resolution failures inside pods
- Configure an Ingress resource with path-based routing
- Write a NetworkPolicy that blocks specific traffic
- Set up session affinity on a Service
- Configure cross-namespace DNS lookups (`service.namespace.svc.cluster.local`)
- Create a headless Service and explain when to use one

**kubectl commands mastered:**
`get endpoints`, `run` (debug pods), cross-namespace service DNS

---

### World 4 — Storage & Stateful Apps (Levels 31–40)

After completing World 4 you can:

- Create a PersistentVolume and PersistentVolumeClaim and bind them
- Explain access modes: ReadWriteOnce, ReadWriteMany, ReadOnlyMany
- Configure a StorageClass and understand dynamic vs static provisioning
- Debug a PVC stuck in Pending state
- Deploy a StatefulSet with `volumeClaimTemplates` for per-pod storage
- Mount a Secret as a volume and as environment variables
- Fix volume permission errors with `fsGroup` and `runAsUser`
- Use ConfigMaps with `subPath` to mount single files without overwriting directories

**kubectl commands mastered:**
`get pv`, `get pvc`, `describe pvc`, storage debugging workflow

---

### World 5 — Security & Production Ops (Levels 41–50)

After completing World 5 you can:

- Create a Role, ClusterRole, RoleBinding, and ClusterRoleBinding
- Bind a ServiceAccount to a Role and verify with `kubectl auth can-i`
- Apply a SecurityContext with `runAsNonRoot`, `runAsUser`, and `allowPrivilegeEscalation`
- Understand the three Pod Security Standards: privileged, baseline, restricted
- Apply PSA namespace labels and debug admission rejections
- Configure ResourceQuota and LimitRange in a namespace
- Use taints and tolerations to control scheduling
- Set up a PriorityClass to protect critical pods from eviction

**kubectl commands mastered:**
`auth can-i`, `create role`, `create rolebinding`, RBAC debugging workflow

---

## Intermediate (Levels 51–100)

### World 6 — Advanced Workloads (Levels 51–60)

- Configure DaemonSet tolerations to schedule on control-plane nodes
- Create Jobs with `parallelism`, `completions`, and `backoffLimit`
- Write CronJob schedules and set `concurrencyPolicy` correctly
- Use `preStop` lifecycle hooks to drain connections gracefully
- Configure `topologySpreadConstraints` with `whenUnsatisfiable: DoNotSchedule`

---

### World 7 — Advanced Networking (Levels 61–70)

- Configure Ingress TLS with a `kubernetes.io/tls` Secret
- Write NetworkPolicy rules that allow DNS while blocking other egress
- Create multi-port Services and target named container ports
- Distinguish between `ExternalName`, headless, and regular Services
- Set custom DNS config on pods with `dnsConfig`

---

### World 8 — Cluster Administration (Levels 71–80)

- Debug pods stuck Pending due to `nodeSelector` pointing to missing labels
- Diagnose ResourceQuota exceeded errors and increase or remove limits
- Configure LimitRange defaults so pods without explicit limits still get them
- Fix PSA violations that block namespace-scoped deployments
- Drain a node safely when a PDB would block it

---

### World 9 — Observability & Troubleshooting (Levels 81–90)

- Write startup probes to give slow applications time to initialise
- Identify the correct path and port for liveness and readiness probes
- Debug OOMKilled containers by reading memory limits and pod events
- Remove or patch stuck finalizers to unblock resource deletion
- Read `kubectl top pod` output and correlate with CPU throttling events

---

### World 10 — Advanced Storage (Levels 91–100)

- Enable volume expansion on a StorageClass with `allowVolumeExpansion`
- Understand PV reclaim policies: Delete vs Retain
- Use `WaitForFirstConsumer` binding mode for topology-aware PVC binding
- Mount a single ConfigMap key with `subPath` without replacing the directory
- Take a VolumeSnapshot and restore from it

---

## CKA Exam Track (Levels 101–150)

### World 11 — CKA Cluster Architecture (Levels 101–110)

- Edit the CoreDNS ConfigMap to fix broken upstream DNS
- Debug and fix kubeconfig server URLs
- Identify missing RBAC verbs and add them
- Approve a CertificateSigningRequest for a new user
- Run a complete `etcdctl snapshot save` with correct TLS flags
- Distinguish between RoleBinding and ClusterRoleBinding for cluster-scoped resources
- Write a Kubernetes audit policy with correct levels per resource type
- Restart a stopped kubelet on a NotReady node
- Understand what kube-proxy does and restore it when deleted
- Enable admission controllers in kube-apiserver manifest

---

### World 12 — CKA Workloads (Levels 111–120)

- Write `requiredDuringSchedulingIgnoredDuringExecution` pod affinity rules
- Install metrics-server and verify HPA can read CPU metrics
- Relax a PDB so rolling updates can proceed
- Switch a Deployment from Recreate to RollingUpdate with zero downtime
- Set `backoffLimit` on Jobs to prevent infinite retry loops
- Use `concurrencyPolicy: Forbid` on CronJobs to prevent pile-up
- Debug init container failures blocking the main container
- Verify a PDB's `expectedPods` count matches actual pod count

---

### World 13 — CKA Networking (Levels 121–130)

- Change a Service from ClusterIP to NodePort
- Fix an Ingress backend pointing to a nonexistent service name
- Add allow rules after a default-deny NetworkPolicy
- Match Service `targetPort` to named container ports
- Allow DNS in an egress NetworkPolicy (port 53 UDP and TCP)
- Create a TLS Secret and attach it to an Ingress
- Set `externalTrafficPolicy: Local` to preserve client source IPs
- Debug empty Service endpoints by comparing selector vs pod labels
- Write cross-namespace NetworkPolicy with `namespaceSelector`

---

### World 14 — CKA Storage (Levels 131–140)

- Create a static PV and PVC with matching storageClassName, capacity, and accessMode
- Fix multiple default StorageClasses causing PVC failures
- Use PVC label selectors to bind to a specific PV
- Recover a StatefulSet's data after deletion by recreating with same name
- Restrict `hostPath` volumes to safe directories

---

### World 15 — CKA Troubleshooting (Levels 141–150)

- Diagnose and fix CrashLoopBackOff from wrong container commands
- Create and reference docker-registry Secrets for private images
- Fix `Pending` pods caused by impossible resource requests
- Remove stuck maintenance taints from all nodes
- Diagnose empty Service endpoints and fix selector mismatches
- Set `ephemeral-storage` limits to prevent disk pressure evictions
- Create Role and RoleBinding to fix 403 Forbidden errors in pod logs
- Access specific container logs in multi-container pods with `-c`
- Clean up unused container images on nodes with `crictl rmi --prune`
- Fix multiple simultaneous bugs in one manifest

**CKA exam readiness:** After Level 150 you have covered all five CKA domains at exam depth.

---

## CKS Exam Track (Levels 151–210)

### World 16 — CKS Cluster Setup (Levels 151–160)

- Set `--anonymous-auth=false` in kube-apiserver manifest
- Create an EncryptionConfiguration for Secrets and enable it in kube-apiserver
- Configure audit logging with `--audit-log-path` and `--audit-policy-file`
- Set `--tls-min-version=VersionTLS12` to enforce modern TLS
- Enable the NodeRestriction admission plugin
- Apply PSA namespace labels for baseline and restricted enforcement
- Delete long-lived ServiceAccount token Secrets and use projected tokens
- Fix RBAC group name typos in RoleBindings
- Remove cluster-admin bindings from application ServiceAccounts
- Create default-deny NetworkPolicies for namespace isolation

---

### World 17 — CKS Cluster Hardening (Levels 161–170)

- Replace wildcard RBAC rules with explicit verbs and resources
- Set `automountServiceAccountToken: false` on pods that don't call the API
- Remove `privileged: true` and replace with specific capabilities
- Disable `hostPID` on pods that don't need host process visibility
- Drop ALL Linux capabilities and add back only what's needed
- Enable `readOnlyRootFilesystem` and mount emptyDirs for writable paths
- Set `runAsNonRoot: true` and a specific non-zero `runAsUser`
- Set `allowPrivilegeEscalation: false` to block setuid exploits
- Apply `seccompProfile.type: RuntimeDefault` to pods
- Understand ImagePolicyWebhook configuration

---

### World 18 — CKS System Hardening (Levels 171–180)

- Apply AppArmor profiles via pod annotations (`container.apparmor.security.beta.kubernetes.io/NAME`)
- Create a custom localhost seccomp profile and reference it in pods
- Override container user with `runAsUser` and use non-root image variants
- Identify safe (namespace-scoped) vs unsafe (node-level) sysctls
- Understand AppArmor profile syntax: `deny /etc/** w`
- Write Falco rules to detect shell spawning in containers
- Change seccomp from Unconfined to RuntimeDefault
- Harden SSH on worker nodes and restrict access to bastion hosts
- Remove SYS_MODULE and SYS_ADMIN capabilities
- Mount emptyDirs for all nginx writable paths to enable readOnly root FS

---

### World 19 — CKS Microservice Vulnerabilities (Levels 181–190)

- Fix all six PSA restricted requirements on a pod
- Create NetworkPolicies that enforce service-to-service boundaries
- Replace hardcoded env var passwords with `secretKeyRef` references
- Add `resourceNames` to RBAC rules to restrict access to a single Secret
- Pin all container images to specific semantic version tags
- Pin images to immutable SHA256 digests
- Create docker-registry Secrets for private registry authentication
- Configure Istio PeerAuthentication for mTLS between pods
- Create a RuntimeClass for gVisor (runsc) workload isolation
- Create OPA Gatekeeper ConstraintTemplates and Constraints

---

### World 20 — CKS Supply Chain (Levels 191–200)

- Use `trivy image` to scan for CVEs and identify severity levels
- Generate SBOMs with `syft` in SPDX and CycloneDX formats
- Sign container images with `cosign sign` and verify with `cosign verify`
- Create Kyverno ClusterPolicies to enforce trusted registry requirements
- Configure Falco to consume Kubernetes audit events via webhook
- Understand Trivy Operator for automated cluster-wide scanning
- Rotate and clean leaked secrets from Git history with BFG Repo Cleaner
- Update base images to reduce CVE exposure
- Renew expired admission webhook certificates and set failurePolicy
- Implement the four supply chain pillars: scan, sign, SBOM, policy

---

### World 21 — CKS Runtime Security (Levels 201–210)

- Follow a complete incident response runbook for compromised containers
- Write Falco rules that detect kubectl exec (terminal shell detection)
- Understand audit log integrity and configure remote forwarding
- Create a RuntimeClass for Kata Containers kernel isolation
- Remove dangerous hostPath mounts that enable container escape
- Write CKS-compliant audit policies with correct levels per resource
- Understand Cilium + Hubble for network flow visibility
- Migrate from deprecated PodSecurityPolicy to Pod Security Admission
- Detect sensitive file reads with Falco `fd.name` rules
- Apply all runtime security controls in one hardened pod spec

**CKS exam readiness:** After Level 210 you have covered all six CKS domains at exam depth.

---

## Production & Advanced (Levels 211–250)

### World 22 — CKS Network Security (Levels 211–220)

- Implement zero-trust networking: default-deny + explicit allow + DNS
- Force HTTP to HTTPS with nginx ingress `force-ssl-redirect` annotation
- Switch Istio mTLS from PERMISSIVE to STRICT mode
- Restrict egress to specific destinations only (database, DNS, internal CIDR)
- Block access to the cloud metadata API (169.254.169.254) with NetworkPolicy
- Create Istio AuthorizationPolicy for service-level authorization
- Identify which CNI plugins support NetworkPolicy and which don't
- Configure nginx ingress rate limiting to protect APIs from DoS
- Set `backend-protocol: HTTPS` for end-to-end TLS
- Test NetworkPolicy enforcement with purpose-built test pods

---

### World 23 — Production Scenarios (Levels 221–230)

- Set up namespace-based multi-tenancy with ResourceQuota and RBAC per team
- Configure HPA scale-down stabilization window to prevent replica flapping
- Implement blue-green deployment with service selector switching
- Implement canary deployment using replica ratios (9 stable + 1 canary)
- Handle node drain when PDB blocks pod eviction
- Use readiness probes to stop rolling updates when new pods are unhealthy
- Right-size resource requests using `kubectl top` and VPA recommendations
- Create PriorityClass objects and protect critical workloads from eviction
- Create a VerticalPodAutoscaler with Auto update mode
- Diagnose and fix cascading production outages systematically

---

### World 24 — Advanced Scenarios (Levels 231–240)

- Simultaneously debug five independent cluster issues
- Apply a complete CKS hardening checklist to a new namespace from scratch
- Remediate RBAC audit findings: cluster-admin removal, wildcard replacement
- Restore a cluster from an etcd snapshot backup
- Upgrade a cluster from 1.27 to 1.28 using kubeadm
- Create a CRD with OpenAPI schema validation
- Create a ValidatingWebhookConfiguration for custom resources
- Understand the Kubernetes Operator pattern and deploy a database operator
- Configure IRSA / Workload Identity for keyless cloud authentication
- Apply the full CKS hardening checklist to a production cluster

---

### World 25 — Grand Finale (Levels 241–250)

- Complete a timed CKA simulation: NetworkPolicy, PV, Deployment, Service, scale
- Complete a timed CKA troubleshooting simulation: image typo, selector mismatch, RBAC typo
- Complete a timed CKS security simulation: pod hardening, PSA, NetworkPolicy, seccomp
- Configure ArgoCD with automated sync, prune, and selfHeal
- Deploy Istio with STRICT mTLS and VirtualService traffic splitting
- Understand multi-cluster architecture with ArgoCD ApplicationSet
- Right-size over-provisioned workloads and add HPA
- Deploy the kube-prometheus-stack with custom PrometheusRule alerts
- Complete an 8-task combined CKA+CKS simulation
- Build a production-ready application from scratch with all security and observability controls

---

## Exam Readiness Summary

| Certification | Covered by | Ready after |
|---------------|-----------|-------------|
| CKA | Worlds 1–15 | Level 150 |
| CKS | Worlds 16–22 + 24 | Level 220 |
| Both | Worlds 1–25 | Level 250 |

### CKA Domain Coverage

| Domain | Weight | Covered in |
|--------|--------|------------|
| Cluster Architecture, Installation & Configuration | 25% | Worlds 1, 5, 11 |
| Workloads & Scheduling | 15% | Worlds 2, 6, 12 |
| Services & Networking | 20% | Worlds 3, 7, 13 |
| Storage | 10% | Worlds 4, 10, 14 |
| Troubleshooting | 30% | Worlds 8, 9, 15 |

### CKS Domain Coverage

| Domain | Weight | Covered in |
|--------|--------|------------|
| Cluster Setup | 10% | World 16 |
| Cluster Hardening | 15% | World 17 |
| System Hardening | 15% | World 18 |
| Minimize Microservice Vulnerabilities | 20% | World 19 |
| Supply Chain Security | 20% | World 20 |
| Monitoring, Logging & Runtime Security | 20% | World 21 |

---

## Skills by Tool

| Tool | Levels where used |
|------|------------------|
| `kubectl` | All 250 levels |
| `etcdctl` | 105, 234 |
| `kubeadm` | 235 |
| `crictl` | 149 |
| `openssl` / CSR | 104, 126 |
| `trivy` | 191, 196, 198 |
| `cosign` | 193, 200 |
| `syft` / `grype` | 192, 200 |
| Falco | 176, 195, 201, 202, 209, 210 |
| Istio / `istioctl` | 188, 213, 216, 245 |
| ArgoCD | 244, 246 |
| Kyverno | 194, 200 |
| OPA Gatekeeper | 190 |
| Helm | 245, 248 |
| Prometheus / Grafana | 248 |
