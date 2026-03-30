## Level 118: PDB Selector Mismatch

A PDB with a selector that matches no pods is effectively inactive. Always verify with `kubectl get pdb` - check `ALLOWED DISRUPTIONS` and `EXPECTED PODS` columns. If EXPECTED is 0, the selector doesn't match anything. Use `kubectl get pods --show-labels` to see actual pod labels.