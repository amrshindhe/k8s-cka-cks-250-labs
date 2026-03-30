## Level 150: Multi-Issue Debugging

Real-world pods often have multiple concurrent issues. Systematic approach:
1. Check pod status and reason
2. Read all events: `kubectl describe pod`
3. Check image pull status
4. Check resource scheduling events
5. Check container logs
6. Fix all issues before re-deploying

This is a CKA exam pattern - multiple bugs in one manifest.