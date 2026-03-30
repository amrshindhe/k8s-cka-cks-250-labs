## Level 148: Multi-Container Log Access

For pods with multiple containers, `kubectl logs <pod>` shows logs from the first container. To specify which container:
```bash
kubectl logs <pod> -c <container-name>
kubectl logs <pod> -c <container-name> --previous  # previous crash
kubectl logs <pod> --all-containers=true  # all containers
```
Check restart counts: `kubectl get pod -o wide` to identify which container is crashing.