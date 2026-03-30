# K8sQuest — Claude Code Guide

## What Is This Project?

K8sQuest is a local, game-based Kubernetes learning platform. Players fix broken Kubernetes configurations through 250 progressive levels across 25 worlds. The game runs entirely locally using kind clusters — no cloud required.

## Project Layout

```
k8squest/
├── engine/
│   ├── engine.py          ← Main game loop, level loading, XP tracking
│   ├── retro_ui.py        ← Terminal UI (Rich library, retro styling)
│   ├── reset.py           ← Reset individual levels or full state
│   ├── safety.py          ← Guards against destructive kubectl commands
│   └── player_name.py     ← Player name input handler
├── worlds/
│   ├── world-1-basics/            ← Levels 1-10
│   ├── world-2-deployments/       ← Levels 11-20
│   ├── world-3-networking/        ← Levels 21-30
│   ├── world-4-storage/           ← Levels 31-40
│   ├── world-5-security/          ← Levels 41-50
│   ├── world-6-advanced-workloads/ ← Levels 51-60
│   ├── ...                        ← Worlds 7-25
│   └── world-25-grand-finale/     ← Levels 241-250
├── gen_levels_part1.py    ← Generator: worlds 6-7 (levels 51-70)
├── gen_levels_part2.py    ← Generator: worlds 8-9 (levels 71-90)
├── gen_levels_part3.py    ← Generator: worlds 10-13 (levels 91-130)
├── gen_levels_part4.py    ← Generator: worlds 14-17 (levels 131-170)
├── gen_levels_part5.py    ← Generator: worlds 18-21 (levels 171-210)
├── gen_levels_part6.py    ← Generator: worlds 22-23 (levels 211-230)
├── gen_levels_part7.py    ← Generator: worlds 24-25 (levels 231-250)
├── progress.json          ← Player save data (XP, completed levels)
├── play.sh                ← Entry point
└── install.sh             ← One-time setup
```

## Level File Structure

Every level directory (`worlds/<world>/<level>/`) contains exactly these 8 files:

| File | Purpose |
|------|---------|
| `mission.yaml` | Name, description, objective, XP, difficulty, concepts |
| `broken.yaml` | The intentionally broken Kubernetes manifest |
| `solution.yaml` | The correct fixed manifest |
| `validate.sh` | Executable script that exits 0 on success, 1 on failure |
| `hint-1.txt` | First hint (vague direction) |
| `hint-2.txt` | Second hint (specific clue) |
| `hint-3.txt` | Third hint (near-answer) |
| `debrief.md` | Post-completion explanation with real-world context |

## Adding or Modifying Levels

When creating new levels or editing existing ones, always maintain all 8 files. The `validate.sh` must be executable (`chmod +x`) and exit with code 0 for pass, 1 for fail.

The `mission.yaml` schema:
```yaml
name: "Level Title"
description: "One-sentence description of the broken scenario"
objective: "Exactly what the player must achieve"
xp: 200
difficulty: beginner|intermediate|advanced|expert|legendary
expected_time: 15m
concepts:
  - concept-1
  - concept-2
```

## World-to-Level Mapping

| World | Levels | Theme |
|-------|--------|-------|
| world-1-basics | 1-10 | Pods, Deployments, Services basics |
| world-2-deployments | 11-20 | Rolling updates, HPA, probes |
| world-3-networking | 21-30 | Services, DNS, Ingress, NetworkPolicy |
| world-4-storage | 31-40 | PV, PVC, StatefulSets, StorageClass |
| world-5-security | 41-50 | RBAC, SecurityContext, PSA |
| world-6-advanced-workloads | 51-60 | DaemonSets, Jobs, CronJobs |
| world-7-advanced-networking | 61-70 | Ingress TLS, multi-port, headless |
| world-8-cluster-administration | 71-80 | ResourceQuota, LimitRange, taints |
| world-9-observability | 81-90 | Probes, OOMKilled, finalizers |
| world-10-advanced-storage | 91-100 | PVC resize, VolumeSnapshot, fsGroup |
| world-11-cka-cluster-architecture | 101-110 | CoreDNS, kubeconfig, RBAC, etcd |
| world-12-cka-workloads | 111-120 | Affinity, PDB, HPA, sidecars |
| world-13-cka-networking | 121-130 | Service types, Ingress, NetworkPolicy |
| world-14-cka-storage | 131-140 | Static PV, StorageClass, StatefulSet |
| world-15-cka-troubleshooting | 141-150 | Multi-issue scenarios, eviction |
| world-16-cks-cluster-setup | 151-160 | Auth, etcd encryption, audit, PSA |
| world-17-cks-cluster-hardening | 161-170 | RBAC, SA tokens, seccomp |
| world-18-cks-system-hardening | 171-180 | AppArmor, Falco, read-only FS |
| world-19-cks-microservice-vulnerabilities | 181-190 | PSA, NetworkPolicy, secrets |
| world-20-cks-supply-chain | 191-200 | Trivy, Cosign, Kyverno, SBOM |
| world-21-cks-runtime-security | 201-210 | Falco rules, audit, RuntimeClass |
| world-22-cks-network-security | 211-220 | Zero-trust, mTLS, egress, metadata |
| world-23-production-scenarios | 221-230 | Multi-tenancy, HPA, blue-green |
| world-24-advanced-scenarios | 231-240 | CKA+CKS combined, etcd restore |
| world-25-grand-finale | 241-250 | Exam simulations, legendary finale |

## Engine Behavior

- `engine.py` loads worlds from the `worlds/` directory in alphabetical order
- XP bar max is `75000` (covers all 250 levels)
- Milestone celebrations trigger at levels 50, 125, 200, 249, and 250
- `progress.json` stores completed level slugs and total XP
- The game uses the `k8squest` namespace for all player operations

## Namespace Convention

All level manifests use `namespace: k8squest` unless testing cluster-scoped resources (PV, ClusterRole, Node operations). The game creates this namespace on startup.

## Validate Script Rules

- Must be a bash script starting with `#!/bin/bash`
- Must `exit 0` on success, `exit 1` on failure
- Should not assume resources exist — use `2>/dev/null` guards
- Should print a `PASS:` or `FAIL:` message before exiting
- Keep validation logic simple and idempotent

## Generator Scripts

The `gen_levels_part*.py` scripts are one-time generators — they created the level files and are not part of the runtime. Do not modify them unless regenerating levels from scratch. Running them again will overwrite existing level files.

## Common Development Tasks

**Check all levels have required files:**
```bash
for d in worlds/*/*/; do
  for f in mission.yaml broken.yaml solution.yaml validate.sh hint-1.txt hint-2.txt hint-3.txt debrief.md; do
    [ -f "$d$f" ] || echo "MISSING: $d$f"
  done
done
```

**Test a single validate script:**
```bash
bash worlds/world-1-basics/level-1-pods/validate.sh
```

**Check XP total across all levels:**
```bash
grep '^xp:' worlds/*/*/mission.yaml | awk -F: '{sum+=$2} END {print "Total XP:", sum}'
```

**Count levels per world:**
```bash
for w in worlds/*/; do echo "$(ls $w | wc -l) $(basename $w)"; done
```
