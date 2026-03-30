## Level 92: Data Lost After PVC Delete

The three reclaim policies are:
- **Retain**: PV keeps data, requires manual cleanup
- **Delete**: PV and data deleted automatically
- **Recycle**: Deprecated

For production data, always use **Retain**.