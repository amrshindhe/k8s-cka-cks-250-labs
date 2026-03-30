## Level 225: Node Drain with PDB

When PDB blocks drain:

**Option 1** (preferred): Scale up to allow disruption
```bash
kubectl scale deployment svc --replicas=2
kubectl drain NODE --ignore-daemonsets
kubectl scale deployment svc --replicas=1
```

**Option 2** (maintenance window): Temporarily relax PDB

**Option 3** (emergency only): `--disable-eviction --force` (bypasses PDB!)

Never use --force in production without PDB/backup plan.