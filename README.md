# K8sQuest

[![Platform](https://img.shields.io/badge/platform-Linux%20%7C%20macOS%20%7C%20Windows-blue)]()
[![Kubernetes](https://img.shields.io/badge/kubernetes-1.28%2B-326CE5)]()
[![Levels](https://img.shields.io/badge/levels-250-brightgreen)]()
[![CKA](https://img.shields.io/badge/exam-CKA%20ready-orange)]()
[![CKS](https://img.shields.io/badge/exam-CKS%20ready-red)]()

Learn Kubernetes by fixing it.

K8sQuest is a **local, game-based Kubernetes training platform**. Each mission breaks something in a real cluster. Your job is to fix it. 250 progressive challenges take you from your first `kubectl` command to passing the CKA and CKS exams.

No cloud account. No subscriptions. No costs.

---

## What You Get

**250 levels across 25 worlds** covering every major Kubernetes and security topic:

- Broken pods, deployments, services, and storage
- RBAC misconfigurations and NetworkPolicy puzzles
- Real CKA exam scenarios with timed simulations
- Full CKS hardening challenges (AppArmor, Falco, etcd encryption, supply chain)
- Production patterns: blue-green deployments, canary releases, multi-tenancy
- A legendary Level 250 finale that tests everything

**Each level includes:**
- A mission briefing with difficulty, time estimate, and concepts
- A broken manifest you apply and fix with `kubectl`
- Progressive hints that reveal more detail as you need them
- A post-completion debrief that explains the real-world context

---

## Requirements

- Docker Desktop (running)
- `kubectl`
- `kind`
- Python 3.9+
- `bash`
- `jq`

---

## Quick Start

```bash
# Clone and install (one time)
git clone https://github.com/Manoj-engineer/k8squest.git
cd k8squest
./install.sh

# Play
./play.sh
```

---

## How to Play

1. Run `./play.sh` — keeps the game running in Terminal 1
2. Read the mission briefing — understand what's broken
3. Open a second terminal — use `kubectl` to investigate and fix
4. Return to Terminal 1 — run `validate` to check your solution
5. Earn XP and move to the next level

### In-game Commands

| Command | What it does |
|---------|-------------|
| `check` | Live-watch Kubernetes resources updating |
| `hints` | Progressive hints (each use reveals more) |
| `solution` | View the solution YAML |
| `validate` | Test if your fix is correct |
| `skip` | Skip to next level (no XP) |
| `quit` | Exit and save progress |

---

## Learning Path

### Foundation (Levels 1–50)

| World | Levels | Topics |
|-------|--------|--------|
| World 1: Core Basics | 1–10 | CrashLoopBackOff, ImagePullBackOff, labels, selectors, namespaces |
| World 2: Deployments | 11–20 | Rolling updates, rollbacks, HPA, liveness/readiness probes, PDB |
| World 3: Networking | 21–30 | ClusterIP, NodePort, DNS, Ingress, NetworkPolicy, session affinity |
| World 4: Storage | 31–40 | PV, PVC, StorageClass, StatefulSets, volume permissions |
| World 5: Security | 41–50 | RBAC, SecurityContext, PSA, ResourceQuota, taints, PriorityClass |

### Intermediate (Levels 51–100)

| World | Levels | Topics |
|-------|--------|--------|
| World 6: Advanced Workloads | 51–60 | DaemonSets, Jobs, CronJobs, topology spread, lifecycle hooks |
| World 7: Advanced Networking | 61–70 | Ingress TLS, multi-port services, headless services, ExternalName |
| World 8: Cluster Administration | 71–80 | ResourceQuota, LimitRange, PSA violations, wrong scheduler |
| World 9: Observability | 81–90 | Startup probes, OOMKilled, finalizers, CPU throttling, debug |
| World 10: Advanced Storage | 91–100 | PVC resize, reclaim policy, VolumeSnapshot, fsGroup, emptyDir |

### CKA Exam Track (Levels 101–150)

| World | Levels | Topics |
|-------|--------|--------|
| World 11: CKA Cluster Architecture | 101–110 | CoreDNS, kubeconfig, RBAC, CSR approval, etcd backup, kube-proxy |
| World 12: CKA Workloads | 111–120 | Pod affinity, HPA metrics-server, PDB, deployment strategies, init containers |
| World 13: CKA Networking | 121–130 | Service types, Ingress backends, NetworkPolicy DNS, externalTrafficPolicy |
| World 14: CKA Storage | 131–140 | Static PV, default StorageClass, PVC selectors, CSI drivers, hostPath |
| World 15: CKA Troubleshooting | 141–150 | CrashLoopBackOff, ImagePullBackOff, resource exhaustion, eviction, multi-issue |

### CKS Exam Track (Levels 151–210)

| World | Levels | Topics |
|-------|--------|--------|
| World 16: CKS Cluster Setup | 151–160 | Anonymous auth, etcd encryption, audit logging, TLS version, PSA |
| World 17: CKS Cluster Hardening | 161–170 | RBAC wildcards, SA tokens, privileged containers, capabilities, seccomp |
| World 18: CKS System Hardening | 171–180 | AppArmor, custom seccomp, non-root images, Falco rules, kernel modules |
| World 19: CKS Microservice Vulnerabilities | 181–190 | PSA restricted, NetworkPolicy, secrets in env vars, image pinning, gVisor |
| World 20: CKS Supply Chain | 191–200 | Trivy scanning, SBOM, Cosign signing, Kyverno policies, admission webhooks |
| World 21: CKS Runtime Security | 201–210 | Falco incident response, audit tamper protection, Kata Containers, PSP migration |

### Production & Advanced (Levels 211–250)

| World | Levels | Topics |
|-------|--------|--------|
| World 22: CKS Network Security | 211–220 | Zero-trust, HTTPS redirect, mTLS strict, egress restrictions, metadata API block |
| World 23: Production Scenarios | 221–230 | Multi-tenancy, HPA behavior, blue-green, canary, VPA, observability stack |
| World 24: Advanced Scenarios | 231–240 | Multi-issue debugging, etcd restore, cluster upgrade, CRDs, GitOps, Operators |
| World 25: Grand Finale | 241–250 | CKA exam sim, CKS exam sim, ArgoCD, Istio, combined exam, legendary Level 250 |

---

## XP System

| Milestone | XP | Achievement |
|-----------|----|-------------|
| Level 10 complete | ~1,000 XP | Core Kubernetes basics |
| Level 50 complete | ~10,200 XP | Foundation complete |
| Level 100 complete | ~22,000 XP | Intermediate mastery |
| Level 150 complete | ~38,000 XP | CKA-ready |
| Level 200 complete | ~55,000 XP | CKS-ready |
| Level 250 complete | ~75,000 XP | K8sQuest Master |

---

## Safety Guards

K8sQuest blocks dangerous operations by default:
- Cannot delete `kube-system`, `default`, or other critical namespaces
- Warns before cluster-wide destructive operations
- RBAC limits players to the `k8squest` namespace
- Confirms risky commands before execution

Disable (advanced users only): `K8SQUEST_SAFETY=off ./play.sh`

---

## Reset a Level

```bash
source venv/bin/activate

# Reset a single level
python3 engine/reset.py level-1-pods

# Reset everything
python3 engine/reset.py all
```

---

## Windows

K8sQuest runs on Windows via Git Bash:

1. Install [Docker Desktop](https://www.docker.com/products/docker-desktop/) with WSL2 backend
2. Install [Git for Windows](https://git-scm.com/download/win) (includes Git Bash)
3. Install `kubectl`, `kind`, `python3`, `jq` via Chocolatey or Scoop
4. Always use Git Bash — not PowerShell or CMD
5. Run `./install.sh` then `./play.sh`

For the best Windows experience, use WSL2 (Ubuntu) instead of Git Bash.

**Common Windows issues:**

| Problem | Fix |
|---------|-----|
| `TypeError: 'type' object is not subscriptable` | Upgrade to Python 3.9+ |
| `bash: command not found` | Use Git Bash, not PowerShell |
| `docker: command not found` | Start Docker Desktop first |
| Scripts show `^M` errors | Run `git config core.autocrlf input` then re-clone |

---

## Contributing

Add new levels by creating a directory under the appropriate world with these 8 files:

```
worlds/<world-name>/<level-slug>/
├── mission.yaml   ← name, description, objective, xp, difficulty, concepts
├── broken.yaml    ← the broken manifest
├── solution.yaml  ← the correct manifest
├── validate.sh    ← exits 0 on pass, exits 1 on fail (must be executable)
├── hint-1.txt     ← vague direction
├── hint-2.txt     ← specific clue
├── hint-3.txt     ← near-answer
└── debrief.md     ← real-world explanation
```

See [docs/contributing.md](docs/contributing.md) for the full contribution guide.

---

## Project Stats

- **250 levels** across **25 worlds**
- **2,000+ files** — manifests, validate scripts, hints, debriefs
- **~75,000 total XP** across all levels
- Covers all **CKA exam domains** and all **CKS exam domains**
- Difficulty range: beginner to legendary

---

## Credits

This project is built on top of the original **[K8sQuest](https://github.com/Manoj-engineer/k8squest)** by [@Manoj-engineer](https://github.com/Manoj-engineer), which provided the game engine, the first 50 levels, and the core learning framework. The additional 200 levels (worlds 6–25) covering the full CKA and CKS curriculum were added on top of that foundation.

---

## License

See [License](License) file.
