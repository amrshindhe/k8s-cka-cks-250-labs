## Level 220: NetworkPolicy Testing

Always test NetworkPolicies after applying:
```bash
# Test allowed:
kubectl run allowed --image=busybox -l app=frontend -n NS \
  --rm -it --restart=Never -- wget -qO- SVC:PORT

# Test blocked:
kubectl run blocked --image=busybox -n NS \
  --rm -it --restart=Never -- wget -qO- SVC:PORT --timeout=5
```

Blocked connections timeout (no TCP RST). If CNI doesn't support NetworkPolicy, both succeed - that's the bug to find.