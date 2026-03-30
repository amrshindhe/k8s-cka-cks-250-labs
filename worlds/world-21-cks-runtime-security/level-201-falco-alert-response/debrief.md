## Level 201: Incident Response for Container Threats

Runbook for compromised container:
1. **Detect**: Falco/audit alert
2. **Assess**: How critical is the pod? What data can it access?
3. **Contain**: Label + NetworkPolicy to isolate
4. **Evidence**: Collect logs before deletion
5. **Eradicate**: Delete compromised pod
6. **Recover**: Deploy clean replacement
7. **Lessons**: Why was the attack possible? Fix root cause.