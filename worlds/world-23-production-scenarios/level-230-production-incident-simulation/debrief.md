## Level 230: Production Incident Response

Incident response order:
1. **Assess scope**: `kubectl get nodes` - are nodes healthy?
2. **Check events**: `kubectl get events --sort-by=.lastTimestamp -A`
3. **DNS first**: If DNS is broken, nothing else works
4. **Node issues**: Taints, NotReady, disk pressure
5. **Quota/limits**: `kubectl describe ns production`
6. **Image issues**: Check registry, credentials, tags
7. **Fix in dependency order**: DNS -> nodes -> quotas -> deployments