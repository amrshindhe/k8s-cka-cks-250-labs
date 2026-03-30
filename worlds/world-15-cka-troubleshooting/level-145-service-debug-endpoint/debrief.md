## Level 145: Service Endpoint Debugging

When a service has no endpoints despite running pods, it's always a selector mismatch. Debug workflow:
1. `kubectl get endpoints <svc>` - check if empty
2. `kubectl get pods --show-labels` - see actual labels
3. `kubectl get svc -o yaml` - see selector
4. Fix whichever is wrong (usually service selector)