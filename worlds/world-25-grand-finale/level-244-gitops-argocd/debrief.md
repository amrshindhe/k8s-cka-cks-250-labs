## Level 244: GitOps with ArgoCD

GitOps principles:
1. **Declarative**: All config in Git
2. **Version controlled**: Complete history
3. **Automated**: Sync on Git changes
4. **Self-healing**: Auto-correct drift

ArgoCD Application fields:
- `source`: Git repo + path
- `destination`: Cluster + namespace
- `syncPolicy.automated`: Auto-sync on Git push
- `selfHeal`: Revert manual kubectl changes
- `prune`: Delete resources removed from Git