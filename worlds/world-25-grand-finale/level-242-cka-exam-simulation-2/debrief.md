## Level 242: CKA Troubleshooting Patterns

Common CKA bugs:
1. **Image typos**: ngnix, nxing, nginx:lates
2. **Service selector mismatches**: label values don't match pod labels
3. **RBAC resource names**: singular vs plural ('pod' vs 'pods')
4. **Port mismatches**: targetPort != containerPort
5. **Missing tolerations**: NoSchedule taints blocking pods

Always: `kubectl describe` then `kubectl logs` then `kubectl get events`