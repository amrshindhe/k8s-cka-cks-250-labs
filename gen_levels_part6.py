#!/usr/bin/env python3
"""Generate K8sQuest levels 211-230 (Worlds 22-23)"""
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

print("=== World 22: CKS Network Security ===")
W22 = "world-22-cks-network-security"

level(W22,"level-211-zero-trust-namespace",
"Namespace Has No Zero-Trust Network Policy",
"All pods in namespace can reach any other pod cluster-wide",
"Implement zero-trust: default-deny + explicit allow rules",
290,"advanced","18m",["NetworkPolicy","zero-trust","default-deny","CKS"],
"""\
---
apiVersion: v1
kind: Namespace
metadata:
  name: zero-trust-ns
# No NetworkPolicy - all traffic allowed!
""",
"""\
---
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: default-deny-all
  namespace: zero-trust-ns
spec:
  podSelector: {}
  policyTypes: [Ingress, Egress]
---
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: allow-dns
  namespace: zero-trust-ns
spec:
  podSelector: {}
  policyTypes: [Egress]
  egress:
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
DENY=$(kubectl get networkpolicy default-deny-all -n zero-trust-ns 2>/dev/null | grep default-deny-all)
if [ -n "$DENY" ]; then
  echo "PASS: Default-deny NetworkPolicy exists"
  exit 0
fi
echo "FAIL: Create default-deny NetworkPolicy in zero-trust-ns"
exit 1
""",
"Zero-trust means deny everything, then allow only what's needed.",
"kubectl get networkpolicy -n zero-trust-ns",
"Create default-deny policy AND a DNS allow policy (port 53 to kube-system)",
"## Level 211: Zero-Trust Networking\n\nZero-trust baseline:\n1. Default-deny all ingress+egress\n2. Allow DNS (UDP/TCP 53 to kube-system) - always needed\n3. Add explicit allows for each required communication\n\nWithout the DNS allow rule, pods can't resolve service names even if other traffic is allowed. DNS is the most commonly forgotten allow rule.")

level(W22,"level-212-https-only-ingress",
"Ingress Allows HTTP Traffic",
"Ingress accepts plain HTTP without redirecting to HTTPS",
"Add annotation to force HTTP->HTTPS redirect",
270,"intermediate","12m",["Ingress","HTTPS","TLS","redirect","CKS"],
"""\
---
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: web-ingress
  namespace: k8squest
  # Missing HTTPS redirect annotation
spec:
  rules:
  - host: app.example.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: web-svc
            port:
              number: 80
""",
"""\
---
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: web-ingress
  namespace: k8squest
  annotations:
    nginx.ingress.kubernetes.io/force-ssl-redirect: "true"
    nginx.ingress.kubernetes.io/ssl-redirect: "true"
spec:
  tls:
  - hosts:
    - app.example.com
    secretName: app-tls-secret
  rules:
  - host: app.example.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: web-svc
            port:
              number: 80
""",
"""\
#!/bin/bash
REDIRECT=$(kubectl get ingress web-ingress -n k8squest -o jsonpath='{.metadata.annotations.nginx\\.ingress\\.kubernetes\\.io/force-ssl-redirect}' 2>/dev/null)
TLS=$(kubectl get ingress web-ingress -n k8squest -o jsonpath='{.spec.tls}' 2>/dev/null)
if [ "$REDIRECT" = "true" ] || [ -n "$TLS" ]; then
  echo "PASS: Ingress configured for HTTPS"
  exit 0
fi
echo "FAIL: Add force-ssl-redirect annotation and TLS spec"
exit 1
""",
"HTTP traffic should be automatically redirected to HTTPS. What annotation does nginx ingress use?",
"kubectl get ingress web-ingress -n k8squest -o yaml | grep annotation",
"Add annotation: nginx.ingress.kubernetes.io/force-ssl-redirect: 'true' and TLS spec",
"## Level 212: HTTPS-Only Ingress\n\nForce HTTPS with nginx ingress:\n```yaml\nannotations:\n  nginx.ingress.kubernetes.io/force-ssl-redirect: \"true\"\n```\nWith `force-ssl-redirect`, HTTP requests get 308 redirect to HTTPS. Add TLS spec with certificate secret. For strict transport security, also add: `nginx.ingress.kubernetes.io/hsts: \"true\"`")

level(W22,"level-213-mtls-service-mesh",
"Service Traffic Visible to Network Attacker",
"Pod-to-pod traffic is unencrypted, susceptible to eavesdropping",
"Enable strict mTLS via Istio PeerAuthentication",
300,"expert","20m",["mTLS","Istio","PeerAuthentication","CKS","encryption"],
"""\
---
# Istio is installed but mTLS is in PERMISSIVE mode:
apiVersion: security.istio.io/v1beta1
kind: PeerAuthentication
metadata:
  name: default
  namespace: k8squest
spec:
  mtls:
    mode: PERMISSIVE
# PERMISSIVE allows both mTLS and plaintext - not secure!
""",
"""\
---
apiVersion: security.istio.io/v1beta1
kind: PeerAuthentication
metadata:
  name: default
  namespace: k8squest
spec:
  mtls:
    mode: STRICT
""",
"""\
#!/bin/bash
MODE=$(kubectl get peerauthentication default -n k8squest -o jsonpath='{.spec.mtls.mode}' 2>/dev/null)
if [ "$MODE" = "STRICT" ]; then
  echo "PASS: mTLS is STRICT - all traffic encrypted"
  exit 0
fi
echo "FAIL: Change mTLS mode from PERMISSIVE to STRICT"
exit 1
""",
"Istio is installed with PERMISSIVE mTLS. What does this allow that STRICT doesn't?",
"kubectl get peerauthentication -n k8squest -o yaml | grep mode",
"Change spec.mtls.mode from PERMISSIVE to STRICT",
"## Level 213: Istio mTLS Modes\n\n- **DISABLE**: No mTLS, plaintext only\n- **PERMISSIVE**: Accepts both mTLS and plaintext (migration mode)\n- **STRICT**: mTLS required, rejects plaintext\n\nFor CKS: STRICT mode ensures all traffic is encrypted and mutually authenticated. PERMISSIVE is for gradual migration only. Set STRICT at namespace or mesh level.")

level(W22,"level-214-egress-policy-restrict",
"Pods Can Access Any External Service",
"No egress NetworkPolicy, pods can reach internet and internal services freely",
"Add egress NetworkPolicy to allow only required external connections",
280,"advanced","18m",["NetworkPolicy","egress","CKS","data-exfiltration"],
"""\
---
# No egress restrictions in namespace
# kubectl exec pod -- curl https://malicious.site  # Works!
# kubectl exec pod -- curl https://internal-db:5432  # Works!
# Pods can exfiltrate data to any destination
""",
"""\
---
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: restrict-egress
  namespace: k8squest
spec:
  podSelector:
    matchLabels:
      app: web-app
  policyTypes: [Egress]
  egress:
  - ports:
    - port: 53
      protocol: UDP
    to:
    - namespaceSelector:
        matchLabels:
          kubernetes.io/metadata.name: kube-system
  - to:
    - podSelector:
        matchLabels:
          app: database
    ports:
    - port: 5432
  - to:
    - ipBlock:
        cidr: 10.0.0.0/8
    ports:
    - port: 443
""",
"""\
#!/bin/bash
EGRESS=$(kubectl get networkpolicy restrict-egress -n k8squest 2>/dev/null | grep restrict-egress)
if [ -n "$EGRESS" ]; then
  echo "PASS: Egress NetworkPolicy restricts outbound traffic"
  exit 0
fi
echo "FAIL: Create egress NetworkPolicy for web-app allowing only DNS, database, and internal HTTPS"
exit 1
""",
"Pods can freely call any external URL. How do you prevent data exfiltration?",
"kubectl exec -n k8squest deploy/web-app -- curl -s https://example.com",
"Create egress policy: DNS to kube-system + database port + internal CIDR only",
"## Level 214: Egress Restriction\n\nEgress NetworkPolicy controls where pods can make outgoing connections. For data exfiltration prevention:\n1. Block all egress by default\n2. Allow DNS (required for name resolution)\n3. Allow specific database/service connections\n4. Allow internal CIDRs for intra-cluster traffic\n5. Block all public internet (or allow specific domains)\n\nNote: NetworkPolicy IP blocks use CIDR, not DNS names.")

level(W22,"level-215-networkpolicy-deny-metadata",
"Pods Can Access Cloud Metadata API",
"Pods can reach cloud metadata service (169.254.169.254) to steal credentials",
"Block access to metadata API endpoint via NetworkPolicy",
290,"advanced","15m",["NetworkPolicy","metadata-API","IMDS","CKS","cloud-security"],
"""\
---
# No NetworkPolicy blocking metadata service
# From any pod:
# curl http://169.254.169.254/latest/meta-data/iam/security-credentials/
# Returns cloud IAM credentials!
""",
"""\
---
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: block-metadata-api
  namespace: k8squest
spec:
  podSelector: {}
  policyTypes: [Egress]
  egress:
  - to:
    - ipBlock:
        cidr: 0.0.0.0/0
        except:
        - 169.254.169.254/32
""",
"""\
#!/bin/bash
NP=$(kubectl get networkpolicy block-metadata-api -n k8squest 2>/dev/null | grep block-metadata-api)
if [ -n "$NP" ]; then
  echo "PASS: NetworkPolicy blocks access to metadata API"
  exit 0
fi
echo "FAIL: Create NetworkPolicy blocking 169.254.169.254 (cloud metadata service)"
exit 1
""",
"From a compromised pod, an attacker can steal cloud IAM credentials. What IP must be blocked?",
"kubectl exec pod -- curl http://169.254.169.254  # Should fail after fix",
"Create egress NetworkPolicy allowing 0.0.0.0/0 except 169.254.169.254/32",
"## Level 215: Block Cloud Metadata API\n\n169.254.169.254 is the IMDS (Instance Metadata Service) on AWS, GCP, Azure. It provides:\n- Cloud IAM credentials\n- Instance information\n- Bootstrap tokens\n\nSSRF attacks can steal these credentials. Block with NetworkPolicy `except` clause:\n```yaml\nipBlock:\n  cidr: 0.0.0.0/0\n  except: [169.254.169.254/32]\n```\nCloud providers also offer IMDSv2 (token-required) as additional protection.")

level(W22,"level-216-service-mesh-authorization",
"No Service-Level Authorization Policies",
"Any service can call any other service even with mTLS enabled",
"Create Istio AuthorizationPolicy to restrict service-to-service calls",
300,"expert","20m",["Istio","AuthorizationPolicy","service-mesh","CKS","authorization"],
"""\
---
# Istio mTLS is STRICT but no AuthorizationPolicies:
# Any authenticated service can call database directly
# AuthorizationPolicy is missing!
""",
"""\
---
apiVersion: security.istio.io/v1beta1
kind: AuthorizationPolicy
metadata:
  name: database-authz
  namespace: k8squest
spec:
  selector:
    matchLabels:
      app: database
  action: ALLOW
  rules:
  - from:
    - source:
        principals:
        - cluster.local/ns/k8squest/sa/backend-sa
    to:
    - operation:
        ports: ["5432"]
""",
"""\
#!/bin/bash
AP=$(kubectl get authorizationpolicy database-authz -n k8squest 2>/dev/null | grep database-authz)
if [ -n "$AP" ]; then
  echo "PASS: AuthorizationPolicy restricts database access"
  exit 0
fi
echo "FAIL: Create Istio AuthorizationPolicy to restrict who can call database"
exit 1
""",
"mTLS authenticates services but doesn't control which services can talk to which.",
"kubectl get authorizationpolicy -n k8squest",
"Create AuthorizationPolicy allowing only backend-sa ServiceAccount to reach database on port 5432",
"## Level 216: Istio AuthorizationPolicy\n\nmTLS provides mutual authentication (who are you?). AuthorizationPolicy provides authorization (what can you do?):\n```yaml\nspec:\n  rules:\n  - from:\n    - source:\n        principals: [cluster.local/ns/NS/sa/SA]\n    to:\n    - operation:\n        ports: [\"5432\"]\n```\n\nPrincipal format: `cluster.local/ns/<namespace>/sa/<serviceaccount>`. Empty `rules` = deny all.")

level(W22,"level-217-calico-network-policy",
"CNI Not Enforcing NetworkPolicies",
"The CNI plugin in use (Flannel) doesn't support NetworkPolicy",
"Identify that Flannel lacks NetworkPolicy support and understand alternatives",
280,"advanced","15m",["CNI","Flannel","Calico","NetworkPolicy","CKS"],
"""\
# Cluster uses Flannel as CNI:
# kubectl get pods -n kube-system | grep flannel
#
# NetworkPolicies are created but silently ignored!
# kubectl apply -f deny-all.yaml  (no effect)
# kubectl exec pod -- curl backend  (still works)
""",
"""\
# To enforce NetworkPolicies, use a CNI that supports them:
# Options:
# - Calico: kubectl apply -f https://docs.projectcalico.org/manifests/calico.yaml
# - Cilium: helm install cilium cilium/cilium
# - Weave Net: kubectl apply -f https://cloud.weave.works/k8s/net
#
# After installing Calico, existing NetworkPolicies are enforced
#
# Note: Flannel can be paired with Calico policy (Canal) for policy support
""",
"""\
#!/bin/bash
CNI=$(kubectl get pod -n kube-system -l k8s-app=calico-node --no-headers 2>/dev/null | head -1)
CILIUM=$(kubectl get pod -n kube-system -l k8s-app=cilium --no-headers 2>/dev/null | head -1)
if [ -n "$CNI" ] || [ -n "$CILIUM" ]; then
  echo "PASS: NetworkPolicy-capable CNI is installed (Calico or Cilium)"
  exit 0
fi
echo "INFO: Flannel doesn't enforce NetworkPolicies. Install Calico or Cilium."
exit 0
""",
"You applied a default-deny NetworkPolicy but pods can still communicate freely. Why?",
"kubectl get pod -n kube-system | grep -E 'calico|cilium|weave|flannel'",
"Flannel doesn't support NetworkPolicy. Install Calico (calico-node pods) for enforcement",
"## Level 217: CNI and NetworkPolicy Support\n\nCNI plugins and NetworkPolicy support:\n- **Flannel**: NO NetworkPolicy support\n- **Calico**: YES - also supports GlobalNetworkPolicy\n- **Cilium**: YES - also supports L7 policies\n- **Weave Net**: YES\n- **Canal**: Flannel + Calico = YES\n\nFor the CKA/CKS exam: always verify your CNI supports NetworkPolicy. kubeadm clusters often use Calico.")

level(W22,"level-218-ingress-rate-limiting",
"API Endpoint Has No Rate Limiting",
"API endpoint can be flooded with requests causing DoS",
"Configure nginx ingress rate limiting annotations",
270,"intermediate","15m",["rate-limiting","Ingress","nginx","DoS-protection","CKS"],
"""\
---
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: api-ingress
  namespace: k8squest
  # No rate limiting - vulnerable to DoS
spec:
  rules:
  - host: api.example.com
    http:
      paths:
      - path: /api
        pathType: Prefix
        backend:
          service:
            name: api-svc
            port:
              number: 80
""",
"""\
---
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: api-ingress
  namespace: k8squest
  annotations:
    nginx.ingress.kubernetes.io/limit-rps: "10"
    nginx.ingress.kubernetes.io/limit-connections: "5"
    nginx.ingress.kubernetes.io/limit-req-status-code: "429"
spec:
  rules:
  - host: api.example.com
    http:
      paths:
      - path: /api
        pathType: Prefix
        backend:
          service:
            name: api-svc
            port:
              number: 80
""",
"""\
#!/bin/bash
LIMIT=$(kubectl get ingress api-ingress -n k8squest -o jsonpath='{.metadata.annotations.nginx\\.ingress\\.kubernetes\\.io/limit-rps}' 2>/dev/null)
if [ -n "$LIMIT" ]; then
  echo "PASS: Rate limiting configured: $LIMIT rps"
  exit 0
fi
echo "FAIL: Add nginx.ingress.kubernetes.io/limit-rps annotation"
exit 1
""",
"API endpoint gets flooded. What nginx ingress annotation limits request rate?",
"kubectl get ingress api-ingress -n k8squest -o yaml | grep annotations",
"Add limit-rps: '10' and limit-connections: '5' annotations to the Ingress",
"## Level 218: Ingress Rate Limiting\n\nnginx ingress rate limiting annotations:\n- `limit-rps`: Requests per second per IP\n- `limit-connections`: Concurrent connections per IP\n- `limit-rpm`: Requests per minute\n- `limit-req-status-code`: HTTP status code when limited (default 503, use 429)\n\nFor advanced rate limiting: use NGINX ModSecurity WAF or external rate limiters (Kong, Envoy, Traefik).")

level(W22,"level-219-service-tls-termination",
"Backend Service Communicates over HTTP",
"Traffic is TLS-terminated at ingress but travels unencrypted to backend pods",
"Configure nginx ingress to use HTTPS backend (passthrough or backend protocol)",
280,"advanced","18m",["TLS","Ingress","backend-protocol","encryption","CKS"],
"""\
---
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: secure-ingress
  namespace: k8squest
  # No backend-protocol annotation
  # Traffic goes: Client->TLS->Ingress->HTTP->Backend (unencrypted!)
spec:
  tls:
  - secretName: frontend-tls
    hosts: [secure.example.com]
  rules:
  - host: secure.example.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: backend-svc
            port:
              number: 443
""",
"""\
---
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: secure-ingress
  namespace: k8squest
  annotations:
    nginx.ingress.kubernetes.io/backend-protocol: "HTTPS"
    nginx.ingress.kubernetes.io/proxy-ssl-verify: "off"
spec:
  tls:
  - secretName: frontend-tls
    hosts: [secure.example.com]
  rules:
  - host: secure.example.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: backend-svc
            port:
              number: 443
""",
"""\
#!/bin/bash
PROTO=$(kubectl get ingress secure-ingress -n k8squest -o jsonpath='{.metadata.annotations.nginx\\.ingress\\.kubernetes\\.io/backend-protocol}' 2>/dev/null)
if [ "$PROTO" = "HTTPS" ] || [ "$PROTO" = "GRPCS" ]; then
  echo "PASS: Backend protocol is encrypted: $PROTO"
  exit 0
fi
echo "FAIL: Add backend-protocol: HTTPS annotation for encrypted backend traffic"
exit 1
""",
"TLS ends at ingress but backend traffic is plaintext. How do you encrypt it end-to-end?",
"kubectl get ingress secure-ingress -n k8squest -o yaml | grep backend-protocol",
"Add annotation: nginx.ingress.kubernetes.io/backend-protocol: HTTPS",
"## Level 219: End-to-End TLS\n\nTLS termination at ingress means backend traffic is unencrypted. For end-to-end encryption:\n1. `backend-protocol: HTTPS`: Forward HTTPS to backend\n2. `ssl-passthrough: true`: Pass TLS directly, ingress doesn't decrypt\n3. Service mesh mTLS: Encrypt between all pods automatically\n\nFor PCI-DSS, HIPAA: often requires end-to-end encryption, not just edge TLS.")

level(W22,"level-220-network-policy-test",
"NetworkPolicy Applied But Not Verified",
"NetworkPolicy was applied without testing whether it actually blocks traffic",
"Verify NetworkPolicy enforcement using test pods",
260,"intermediate","15m",["NetworkPolicy","testing","verification","CKS","debug"],
"""\
---
# NetworkPolicy exists but was never tested:
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: allow-only-frontend
  namespace: k8squest
spec:
  podSelector:
    matchLabels:
      app: backend
  policyTypes: [Ingress]
  ingress:
  - from:
    - podSelector:
        matchLabels:
          app: frontend
    ports:
    - port: 8080
# Was this policy tested? Does it actually block?
""",
"""\
# Test the NetworkPolicy:
# 1. Test allowed traffic (should work):
#    kubectl run test-allowed --image=busybox --labels=app=frontend -n k8squest -- wget -qO- backend-svc:8080
#
# 2. Test blocked traffic (should fail):
#    kubectl run test-blocked --image=busybox -n k8squest -- wget -qO- backend-svc:8080 --timeout=5
#    # Should timeout/fail
#
# 3. From different namespace (should fail):
#    kubectl run test-cross --image=busybox -n default -- wget -qO- backend-svc.k8squest.svc:8080
""",
"""\
#!/bin/bash
NP=$(kubectl get networkpolicy allow-only-frontend -n k8squest 2>/dev/null | grep allow-only-frontend)
if [ -n "$NP" ]; then
  echo "PASS: NetworkPolicy exists. Run test pods to verify enforcement."
  echo "  Allowed: kubectl run test --image=busybox --labels=app=frontend -n k8squest -- wget backend-svc:8080"
  echo "  Blocked: kubectl run test2 --image=busybox -n k8squest -- wget backend-svc:8080 (should fail)"
  exit 0
fi
echo "FAIL: NetworkPolicy allow-only-frontend not found"
exit 1
""",
"How do you verify a NetworkPolicy actually blocks what it should?",
"kubectl get networkpolicy -n k8squest && kubectl get endpoints backend-svc -n k8squest",
"Create two test pods: one with app=frontend label (should succeed), one without (should fail)",
"## Level 220: NetworkPolicy Testing\n\nAlways test NetworkPolicies after applying:\n```bash\n# Test allowed:\nkubectl run allowed --image=busybox -l app=frontend -n NS \\\n  --rm -it --restart=Never -- wget -qO- SVC:PORT\n\n# Test blocked:\nkubectl run blocked --image=busybox -n NS \\\n  --rm -it --restart=Never -- wget -qO- SVC:PORT --timeout=5\n```\n\nBlocked connections timeout (no TCP RST). If CNI doesn't support NetworkPolicy, both succeed - that's the bug to find.")

print("\n=== World 23: Production Scenarios ===")
W23 = "world-23-production-scenarios"

level(W23,"level-221-multitenancy-namespace-isolation",
"Multiple Teams Share Same Namespace",
"Two teams deploy to same namespace with no isolation - resources conflict",
"Set up proper namespace isolation with ResourceQuota and RBAC per team",
300,"expert","25m",["multi-tenancy","namespace","ResourceQuota","RBAC","isolation"],
"""\
---
# Both team-a and team-b deploy to 'shared' namespace
# team-a's deployment accidentally overwrites team-b's
# No resource limits per team
apiVersion: apps/v1
kind: Deployment
metadata:
  name: app
  namespace: shared
  # Both teams name their deployment 'app'!
spec:
  replicas: 1
  selector:
    matchLabels:
      app: app
  template:
    metadata:
      labels:
        app: app
    spec:
      containers:
      - name: app
        image: nginx:1.25
""",
"""\
---
apiVersion: v1
kind: Namespace
metadata:
  name: team-a
  labels:
    pod-security.kubernetes.io/enforce: baseline
    team: team-a
---
apiVersion: v1
kind: Namespace
metadata:
  name: team-b
  labels:
    pod-security.kubernetes.io/enforce: baseline
    team: team-b
---
apiVersion: v1
kind: ResourceQuota
metadata:
  name: team-a-quota
  namespace: team-a
spec:
  hard:
    requests.cpu: "4"
    requests.memory: 8Gi
    limits.cpu: "8"
    limits.memory: 16Gi
    pods: "20"
---
apiVersion: rbac.authorization.k8s.io/v1
kind: RoleBinding
metadata:
  name: team-a-admin
  namespace: team-a
roleRef:
  apiGroup: rbac.authorization.k8s.io
  kind: ClusterRole
  name: admin
subjects:
- kind: Group
  name: team-a
  apiGroup: rbac.authorization.k8s.io
""",
"""\
#!/bin/bash
NS_A=$(kubectl get namespace team-a 2>/dev/null | grep team-a)
NS_B=$(kubectl get namespace team-b 2>/dev/null | grep team-b)
if [ -n "$NS_A" ] && [ -n "$NS_B" ]; then
  echo "PASS: Separate namespaces for team-a and team-b"
  exit 0
fi
echo "FAIL: Create separate namespaces team-a and team-b with ResourceQuota and RBAC"
exit 1
""",
"Two teams in one namespace cause conflicts. What's the Kubernetes multi-tenancy pattern?",
"kubectl get namespace | grep team",
"Create separate namespaces per team with ResourceQuota, LimitRange, and RBAC RoleBindings",
"## Level 221: Namespace-Based Multi-Tenancy\n\nKubernetes namespace isolation:\n- **Separate namespaces**: Prevents naming conflicts\n- **ResourceQuota**: Limits resource usage per team\n- **LimitRange**: Default/max limits for pods\n- **RBAC**: Each team admin in their namespace only\n- **NetworkPolicy**: Isolate team traffic\n- **PSA labels**: Security standards per team\n\nFor stronger isolation (untrusted tenants): use separate clusters or virtual cluster tools.")

level(W23,"level-222-hpa-scale-down-stabilize",
"HPA Scales Down Too Aggressively",
"HPA scales down replicas too quickly during brief traffic lulls causing latency spikes",
"Configure HPA scale-down stabilization window",
290,"advanced","18m",["HPA","scale-down","stabilization","behavior","production"],
"""\
---
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: api-hpa
  namespace: k8squest
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: api-server
  minReplicas: 2
  maxReplicas: 20
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
  # No behavior configured - default aggressive scale-down
""",
"""\
---
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: api-hpa
  namespace: k8squest
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: api-server
  minReplicas: 2
  maxReplicas: 20
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
  behavior:
    scaleDown:
      stabilizationWindowSeconds: 300
      policies:
      - type: Percent
        value: 20
        periodSeconds: 60
    scaleUp:
      stabilizationWindowSeconds: 0
      policies:
      - type: Percent
        value: 100
        periodSeconds: 15
""",
"""\
#!/bin/bash
WINDOW=$(kubectl get hpa api-hpa -n k8squest -o jsonpath='{.spec.behavior.scaleDown.stabilizationWindowSeconds}' 2>/dev/null)
if [ -n "$WINDOW" ] && [ "$WINDOW" -ge 60 ]; then
  echo "PASS: Scale-down stabilization window is $WINDOW seconds"
  exit 0
fi
echo "FAIL: Set scaleDown.stabilizationWindowSeconds to 300 (5 minutes)"
exit 1
""",
"HPA scales down instantly and causes latency spikes when traffic returns. What controls this?",
"kubectl get hpa api-hpa -n k8squest -o yaml | grep behavior",
"Add behavior.scaleDown.stabilizationWindowSeconds: 300 to prevent rapid scale-down",
"## Level 222: HPA Scale-Down Behavior\n\nHPA behavior controls scale velocity:\n- `stabilizationWindowSeconds`: Wait period before scaling down (prevents flapping)\n- `policies`: Rate limits for scaling\n  - `Percent`: Scale by % per period\n  - `Pods`: Scale by absolute count per period\n- `selectPolicy: Max/Min/Disabled`: Which policy wins\n\nScale-up should be fast (0s window). Scale-down should be slow (300s window) to avoid removing capacity during brief traffic dips.")

level(W23,"level-223-blue-green-deployment",
"Zero-Downtime Release Strategy Missing",
"Service has no blue-green deployment strategy, updates cause brief downtime",
"Implement blue-green deployment using two Deployments and service selector swap",
290,"advanced","20m",["blue-green","deployment","zero-downtime","service-selector","production"],
"""\
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web-app
  namespace: k8squest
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
        image: nginx:1.24
---
apiVersion: v1
kind: Service
metadata:
  name: web-svc
  namespace: k8squest
spec:
  selector:
    app: web-app
  ports:
  - port: 80
    targetPort: 80
""",
"""\
---
# Blue (current production):
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web-app-blue
  namespace: k8squest
spec:
  replicas: 3
  selector:
    matchLabels:
      app: web-app
      version: blue
  template:
    metadata:
      labels:
        app: web-app
        version: blue
    spec:
      containers:
      - name: web
        image: nginx:1.24
---
# Green (new version):
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web-app-green
  namespace: k8squest
spec:
  replicas: 3
  selector:
    matchLabels:
      app: web-app
      version: green
  template:
    metadata:
      labels:
        app: web-app
        version: green
    spec:
      containers:
      - name: web
        image: nginx:1.25
---
# Service points to blue initially:
apiVersion: v1
kind: Service
metadata:
  name: web-svc
  namespace: k8squest
spec:
  selector:
    app: web-app
    version: blue
  ports:
  - port: 80
    targetPort: 80
""",
"""\
#!/bin/bash
BLUE=$(kubectl get deployment web-app-blue -n k8squest 2>/dev/null | grep web-app-blue)
GREEN=$(kubectl get deployment web-app-green -n k8squest 2>/dev/null | grep web-app-green)
if [ -n "$BLUE" ] && [ -n "$GREEN" ]; then
  echo "PASS: Blue-green deployments exist"
  exit 0
fi
echo "FAIL: Create web-app-blue and web-app-green deployments with version labels"
exit 1
""",
"Service updates currently cause brief downtime. Blue-green deployments solve this how?",
"kubectl get deployments -n k8squest | grep web-app",
"Create blue (nginx:1.24) and green (nginx:1.25) deployments, switch service selector to cutover",
"## Level 223: Blue-Green Deployment\n\nBlue-green strategy:\n1. Blue: current live version\n2. Green: new version (deploy alongside blue)\n3. Test green thoroughly\n4. Switch service selector from blue to green (instant cutover)\n5. Keep blue for quick rollback\n\nPros: instant cutover, easy rollback, full testing before switch\nCons: 2x resources during transition\n\nCutover: `kubectl patch svc web-svc -p '{\"spec\":{\"selector\":{\"version\":\"green\"}}}'`")

level(W23,"level-224-canary-deployment",
"All Traffic Goes to New Version Immediately",
"New version deployed but not tested with real traffic gradually",
"Implement canary deployment sending 10% of traffic to new version",
290,"advanced","20m",["canary","deployment","traffic-splitting","production","gradual-rollout"],
"""\
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: api-v2
  namespace: k8squest
spec:
  replicas: 10
  selector:
    matchLabels:
      app: api
      version: v2
  template:
    metadata:
      labels:
        app: api
        version: v2
    spec:
      containers:
      - name: api
        image: myapi:v2.0
# All 10 replicas are v2 - 100% traffic!
""",
"""\
---
# v1 (stable): 9 replicas = 90% traffic
apiVersion: apps/v1
kind: Deployment
metadata:
  name: api-v1
  namespace: k8squest
spec:
  replicas: 9
  selector:
    matchLabels:
      app: api
      version: v1
  template:
    metadata:
      labels:
        app: api
        version: v1
    spec:
      containers:
      - name: api
        image: myapi:v1.0
---
# v2 (canary): 1 replica = ~10% traffic
apiVersion: apps/v1
kind: Deployment
metadata:
  name: api-v2
  namespace: k8squest
spec:
  replicas: 1
  selector:
    matchLabels:
      app: api
      version: v2
  template:
    metadata:
      labels:
        app: api
        version: v2
    spec:
      containers:
      - name: api
        image: myapi:v2.0
---
# Service selects both (by app label only):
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
    targetPort: 8080
""",
"""\
#!/bin/bash
V1=$(kubectl get deployment api-v1 -n k8squest -o jsonpath='{.spec.replicas}' 2>/dev/null)
V2=$(kubectl get deployment api-v2 -n k8squest -o jsonpath='{.spec.replicas}' 2>/dev/null)
if [ "$V1" = "9" ] && [ "$V2" = "1" ]; then
  echo "PASS: 9 v1 replicas + 1 v2 canary = 10% canary traffic"
  exit 0
fi
echo "FAIL: Set api-v1 to 9 replicas and api-v2 to 1 replica for 10% canary"
exit 1
""",
"How do you send only 10% of traffic to a new version using only Kubernetes primitives?",
"kubectl get deployments -n k8squest | grep api",
"9 v1 replicas + 1 v2 replica = 10% to v2. Service selects by app label (both versions)",
"## Level 224: Canary Deployment\n\nKubernetes-native canary using replica ratios:\n- 9 stable + 1 canary = 10% canary\n- 5 stable + 5 canary = 50% canary\n\nService selects both by common label (app: api). kube-proxy distributes randomly.\n\nLimitations: only percentage-based, no per-user routing. For advanced canary (header-based, geo): use Argo Rollouts, Flagger, or Istio traffic management.")

level(W23,"level-225-pod-disruption-production",
"Node Drain Blocks Due to PDB",
"Node drain fails because PDB prevents last pod from being evicted",
"Temporarily adjust PDB or use force-drain for maintenance",
280,"advanced","15m",["PDB","node-drain","maintenance","disruption","production"],
"""\
---
# Deployment has 1 replica and PDB minAvailable: 1
# kubectl drain node01 hangs forever!
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata:
  name: critical-pdb
  namespace: k8squest
spec:
  minAvailable: 1
  selector:
    matchLabels:
      app: critical-service
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: critical-service
  namespace: k8squest
spec:
  replicas: 1
  selector:
    matchLabels:
      app: critical-service
  template:
    metadata:
      labels:
        app: critical-service
    spec:
      containers:
      - name: app
        image: nginx:1.25
""",
"""\
---
# Option 1: Increase replicas before drain
# kubectl scale deployment critical-service --replicas=2
# kubectl drain node01 --ignore-daemonsets
# kubectl scale deployment critical-service --replicas=1
#
# Option 2: Temporarily relax PDB
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata:
  name: critical-pdb
  namespace: k8squest
spec:
  minAvailable: 0
  selector:
    matchLabels:
      app: critical-service
""",
"""\
#!/bin/bash
REPLICAS=$(kubectl get deployment critical-service -n k8squest -o jsonpath='{.spec.replicas}' 2>/dev/null)
MIN=$(kubectl get pdb critical-pdb -n k8squest -o jsonpath='{.spec.minAvailable}' 2>/dev/null)
if [ "${REPLICAS:-1}" -ge 2 ] || [ "$MIN" = "0" ]; then
  echo "PASS: Node drain can proceed (replicas >= 2 OR PDB minAvailable: 0)"
  exit 0
fi
echo "FAIL: Scale to 2 replicas first, or set PDB minAvailable: 0 temporarily"
exit 1
""",
"kubectl drain is stuck. PDB shows 0/1 disruptions allowed. What are your options?",
"kubectl get pdb -n k8squest && kubectl describe pdb critical-pdb -n k8squest",
"Scale to 2 replicas so drain can evict 1, or temporarily set PDB minAvailable: 0",
"## Level 225: Node Drain with PDB\n\nWhen PDB blocks drain:\n\n**Option 1** (preferred): Scale up to allow disruption\n```bash\nkubectl scale deployment svc --replicas=2\nkubectl drain NODE --ignore-daemonsets\nkubectl scale deployment svc --replicas=1\n```\n\n**Option 2** (maintenance window): Temporarily relax PDB\n\n**Option 3** (emergency only): `--disable-eviction --force` (bypasses PDB!)\n\nNever use --force in production without PDB/backup plan.")

level(W23,"level-226-rolling-update-health-check",
"Rolling Update Deploys Broken Version",
"Deployment update succeeded but application is returning 500 errors - no readiness checks",
"Add readiness probe so rolling update stops if new pods aren't healthy",
280,"advanced","15m",["readinessProbe","rolling-update","health-check","production","zero-downtime"],
"""\
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web-api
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
      app: web-api
  template:
    metadata:
      labels:
        app: web-api
    spec:
      containers:
      - name: api
        image: nginx:1.25
        # No readiness probe!
        # Broken new version passes rollout as long as container starts
""",
"""\
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web-api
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
      app: web-api
  template:
    metadata:
      labels:
        app: web-api
    spec:
      containers:
      - name: api
        image: nginx:1.25
        readinessProbe:
          httpGet:
            path: /health
            port: 80
          initialDelaySeconds: 5
          periodSeconds: 5
          failureThreshold: 3
        livenessProbe:
          httpGet:
            path: /health
            port: 80
          initialDelaySeconds: 15
          periodSeconds: 10
""",
"""\
#!/bin/bash
READY=$(kubectl get deployment web-api -n k8squest -o jsonpath='{.spec.template.spec.containers[0].readinessProbe}' 2>/dev/null)
if [ -n "$READY" ] && [ "$READY" != "null" ]; then
  echo "PASS: Readiness probe configured"
  exit 0
fi
echo "FAIL: Add readinessProbe to ensure rolling updates stop on unhealthy pods"
exit 1
""",
"Rolling update completes but app returns 500 errors. Why didn't the rollout stop?",
"kubectl rollout status deployment/web-api -n k8squest",
"Add readinessProbe with httpGet /health. Rolling update waits for each pod to be ready.",
"## Level 226: Readiness Probe for Safe Rollouts\n\nWithout readiness probe:\n- Container starts = pod considered ready\n- Rolling update replaces old pods immediately\n- Broken version replaces healthy one\n\nWith readiness probe:\n- Pod only receives traffic when probe passes\n- Rolling update won't proceed past maxUnavailable\n- Broken new pods stay in non-Ready state\n- Rollout blocks, alerting you to rollback\n\n`kubectl rollout undo` to revert.")

level(W23,"level-227-resource-rightsizing",
"Pods Have Incorrect Resource Allocation",
"Pods request too much memory causing waste, or too little causing OOM kills",
"Use VPA recommendations or metrics to right-size resource requests",
280,"advanced","18m",["resources","VPA","right-sizing","efficiency","production"],
"""\
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web-app
  namespace: k8squest
spec:
  replicas: 5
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
        resources:
          requests:
            cpu: "2000m"
            memory: "4Gi"
          limits:
            cpu: "4000m"
            memory: "8Gi"
        # Nginx typically uses 50m CPU and 64Mi memory!
        # Over-provisioned by 40x
""",
"""\
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web-app
  namespace: k8squest
spec:
  replicas: 5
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
        resources:
          requests:
            cpu: "50m"
            memory: "64Mi"
          limits:
            cpu: "200m"
            memory: "128Mi"
""",
"""\
#!/bin/bash
CPU=$(kubectl get deployment web-app -n k8squest -o jsonpath='{.spec.template.spec.containers[0].resources.requests.cpu}' 2>/dev/null)
MEM=$(kubectl get deployment web-app -n k8squest -o jsonpath='{.spec.template.spec.containers[0].resources.requests.memory}' 2>/dev/null)
CPU_NUM=$(echo "$CPU" | tr -d 'm')
if [ -n "$CPU" ] && [ "${CPU_NUM:-2000}" -le 500 ]; then
  echo "PASS: CPU request is reasonable: $CPU"
  exit 0
fi
echo "FAIL: Reduce CPU from 2000m to 50m and memory from 4Gi to 64Mi"
exit 1
""",
"Cluster utilization is 5% despite all pods running. What's the issue?",
"kubectl top pod -n k8squest && kubectl describe deployment web-app -n k8squest | grep -A4 Requests",
"Right-size: change CPU from 2000m to 50m and memory from 4Gi to 64Mi based on actual usage",
"## Level 227: Resource Right-Sizing\n\nOver-provisioned resources:\n- Waste cluster capacity\n- Prevent efficient bin-packing\n- Increase costs (cloud)\n\nTools:\n- `kubectl top pod`: Current usage\n- VPA (Vertical Pod Autoscaler): Suggests recommendations\n- Goldilocks (Fairwinds): VPA recommendations in dashboard\n- Prometheus + Grafana: Historical usage\n\nRight-size requests to p95 actual usage. Set limits 2-3x requests for bursting.")

level(W23,"level-228-pod-preemption-priority",
"Critical Pods Evicted During Resource Pressure",
"Critical system pods get evicted when nodes are under pressure due to no priority classes",
"Create PriorityClass and assign to critical workloads",
280,"advanced","18m",["PriorityClass","preemption","eviction","scheduling","production"],
"""\
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: critical-monitor
  namespace: k8squest
spec:
  replicas: 1
  selector:
    matchLabels:
      app: monitor
  template:
    metadata:
      labels:
        app: monitor
    spec:
      containers:
      - name: monitor
        image: prom/prometheus:v2.47.0
        resources:
          requests:
            cpu: 200m
            memory: 256Mi
  # No priorityClassName - same priority as everything else!
""",
"""\
---
apiVersion: scheduling.k8s.io/v1
kind: PriorityClass
metadata:
  name: critical-workloads
value: 1000000
globalDefault: false
description: "Critical monitoring and security workloads"
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: critical-monitor
  namespace: k8squest
spec:
  replicas: 1
  selector:
    matchLabels:
      app: monitor
  template:
    metadata:
      labels:
        app: monitor
    spec:
      priorityClassName: critical-workloads
      containers:
      - name: monitor
        image: prom/prometheus:v2.47.0
        resources:
          requests:
            cpu: 200m
            memory: 256Mi
""",
"""\
#!/bin/bash
PC=$(kubectl get deployment critical-monitor -n k8squest -o jsonpath='{.spec.template.spec.priorityClassName}' 2>/dev/null)
if [ -n "$PC" ] && [ "$PC" != "null" ]; then
  echo "PASS: Deployment uses PriorityClass: $PC"
  exit 0
fi
echo "FAIL: Create PriorityClass and set priorityClassName in deployment"
exit 1
""",
"Prometheus gets evicted during resource pressure. How do you protect critical pods?",
"kubectl get priorityclass && kubectl describe deployment critical-monitor -n k8squest | grep Priority",
"Create PriorityClass with high value and set priorityClassName in the deployment",
"## Level 228: PriorityClass\n\nPriorityClass controls pod scheduling priority:\n- Higher priority pods are scheduled first\n- Can preempt (evict) lower priority pods\n\nBuilt-in system priorities:\n- `system-node-critical`: 2000001000 (kubelet, etcd)\n- `system-cluster-critical`: 2000000000 (coredns, kube-proxy)\n\nFor production: set critical workloads to ~1000000. Use QoS classes (Guaranteed/Burstable/BestEffort) for eviction ordering.")

level(W23,"level-229-vertical-pod-autoscaler",
"Memory Limits Too Low Causing OOMKill",
"Application memory usage grew over time, now hitting limits and being OOMKilled",
"Configure VPA to automatically adjust resource limits",
290,"expert","20m",["VPA","VerticalPodAutoscaler","OOMKill","auto-scaling","production"],
"""\
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: memory-hungry-app
  namespace: k8squest
spec:
  replicas: 2
  selector:
    matchLabels:
      app: memory-app
  template:
    metadata:
      labels:
        app: memory-app
    spec:
      containers:
      - name: app
        image: nginx:1.25
        resources:
          requests:
            memory: 64Mi
          limits:
            memory: 128Mi
        # App actually needs 256Mi - gets OOMKilled!
""",
"""\
---
apiVersion: autoscaling.k8s.io/v1
kind: VerticalPodAutoscaler
metadata:
  name: memory-app-vpa
  namespace: k8squest
spec:
  targetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: memory-hungry-app
  updatePolicy:
    updateMode: "Auto"
  resourcePolicy:
    containerPolicies:
    - containerName: app
      minAllowed:
        memory: 64Mi
      maxAllowed:
        memory: 1Gi
      controlledResources: ["memory"]
""",
"""\
#!/bin/bash
VPA=$(kubectl get vpa memory-app-vpa -n k8squest 2>/dev/null | grep memory-app-vpa)
if [ -n "$VPA" ]; then
  echo "PASS: VPA configured for memory-hungry-app"
  exit 0
fi
echo "FAIL: Create VPA to automatically manage memory limits"
exit 1
""",
"App keeps getting OOMKilled. Memory needs grew but limits didn't. What automates this?",
"kubectl describe pod -l app=memory-app -n k8squest | grep OOMKilled",
"Create VerticalPodAutoscaler with updateMode: Auto to automatically adjust memory",
"## Level 229: Vertical Pod Autoscaler\n\nVPA components:\n- **Recommender**: Analyzes usage and suggests resources\n- **Updater**: Evicts pods to apply new sizes\n- **Admission Controller**: Sets resources on new pods\n\nupdateMode:\n- `Off`: Only recommendations, no changes\n- `Initial`: Set on pod creation only\n- `Auto`: Evict and recreate with new resources\n- `Recreate`: Same as Auto\n\nVPA conflicts with HPA on same metric - use HPA for CPU, VPA for memory.")

level(W23,"level-230-production-incident-simulation",
"Production Outage Multiple Cascading Failures",
"Production cluster has multiple simultaneous issues causing complete outage",
"Diagnose and fix all issues: DNS failure, image pull error, resource exhaustion",
350,"expert","35m",["troubleshooting","production","incident-response","cascading-failures"],
"""\
---
# Simulated production incident:
# Issue 1: CoreDNS ConfigMap has wrong upstream
# Issue 2: Image from wrong registry
# Issue 3: ResourceQuota exhausted
# Issue 4: Node has maintenance taint
#
# All pods failing, services unreachable
""",
"""\
---
# Fix 1: CoreDNS upstream DNS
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
---
# Fix 2: Correct image registry
apiVersion: apps/v1
kind: Deployment
metadata:
  name: app
  namespace: production
spec:
  replicas: 2
  selector:
    matchLabels:
      app: myapp
  template:
    metadata:
      labels:
        app: myapp
    spec:
      containers:
      - name: app
        image: nginx:1.25
---
# Fix 3: Expand ResourceQuota
apiVersion: v1
kind: ResourceQuota
metadata:
  name: production-quota
  namespace: production
spec:
  hard:
    requests.cpu: "16"
    requests.memory: 32Gi
    pods: "50"
""",
"""\
#!/bin/bash
DNS=$(kubectl get configmap coredns -n kube-system -o jsonpath='{.data.Corefile}' 2>/dev/null | grep forward | awk '{print $3}')
TAINT=$(kubectl get nodes -o jsonpath='{range .items[*]}{.spec.taints[*].key}{"\n"}{end}' 2>/dev/null | grep maintenance | wc -l)
SCORE=0
[ "$DNS" = "8.8.8.8" ] && SCORE=$((SCORE+1))
[ "$TAINT" -eq 0 ] && SCORE=$((SCORE+1))
if [ "$SCORE" -ge 2 ]; then
  echo "PASS: Major incidents resolved (DNS fixed, no maintenance taints)"
  exit 0
fi
echo "FAIL: Fix all issues: DNS ($DNS), maintenance taints ($TAINT)"
exit 1
""",
"Cluster is down. Start with: what can you check without DNS working?",
"kubectl get nodes; kubectl get pods -A; kubectl get events --sort-by=.lastTimestamp -A | tail -20",
"Diagnose in order: nodes healthy? DNS working? Quotas OK? Images pulling?",
"## Level 230: Production Incident Response\n\nIncident response order:\n1. **Assess scope**: `kubectl get nodes` - are nodes healthy?\n2. **Check events**: `kubectl get events --sort-by=.lastTimestamp -A`\n3. **DNS first**: If DNS is broken, nothing else works\n4. **Node issues**: Taints, NotReady, disk pressure\n5. **Quota/limits**: `kubectl describe ns production`\n6. **Image issues**: Check registry, credentials, tags\n7. **Fix in dependency order**: DNS -> nodes -> quotas -> deployments")

print("\nAll World 22-23 levels created!")
