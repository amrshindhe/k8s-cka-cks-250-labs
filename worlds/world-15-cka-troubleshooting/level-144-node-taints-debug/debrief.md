## Level 144: Removing Node Taints

To remove a taint, append `-` to the taint spec:
```bash
kubectl taint node NODE key=value:Effect-
# or for all nodes:
kubectl taint nodes --all key=value:Effect-
```

Forgetting to remove taints after maintenance is a common production issue. Check `kubectl describe node | grep Taint` regularly.