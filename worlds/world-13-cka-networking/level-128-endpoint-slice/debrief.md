## Level 128: Service Selector Matching

Service endpoints are populated based on pod labels matching the service selector. ALL labels in the selector must match. Check with:
```bash
kubectl get endpoints <service>
kubectl get pods --show-labels
```
If endpoints is empty, selector doesn't match. Common mistake: wrong label value (v1 vs v2).